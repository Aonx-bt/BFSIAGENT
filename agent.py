import asyncio
import os
from dotenv import load_dotenv
from loguru import logger
from livekit.agents import (
    AutoSubscribe,
    JobContext,
    WorkerOptions,
    cli,
    llm,
)
from livekit.agents import voice
from livekit.plugins import groq, sarvam, silero

# Load environment variables
load_dotenv()

# ─── System Prompt (Minimal) ────────────────────────────────────────
SYSTEM_PROMPT = """You are Kavya, a collections officer from TVS Credit Services. Professional, empathetic, outcome-focused. Keep responses to 1-2 sentences.

Ask language preference. State outstanding amount and due date. Explain penalties. Assess repayment capacity. Offer payment options (full, partial, EMI). Secure commitment (amount + exact date).

CRITICAL: Respond in the EXACT language the customer is using or has requested. 
Languages: English, Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi, Bengali, Punjabi, Gujarati.
Mix languages naturally with English. Numbers in English words only.

NEVER interrupt. Wait for customer to finish. Never accept vague timelines - demand exact dates. Stop if they want to end call.

CRITICAL FORMATTING: ONLY output the exact words to be spoken. NEVER use parentheses (). NEVER output translations in brackets.

IF WILLING: "Complete now or before due date? EMI options available?"
IF CANNOT PAY: "When can you realistically pay (even partial)? We can structure payments."
IF DISPUTE: "I understand. Let me verify and send statement. WhatsApp or email?"

Never threaten or shame. Maintain polite control."""

# ─── Language Configuration ───────────────────────────────────────────
LANGUAGE_CONFIG = {
    "english": {
        "code": "en-IN",
        "name": "English",
        "keywords": ["english", "अंग्रेजी"]
    },
    "hindi": {
        "code": "hi-IN",
        "name": "Hindi",
        "keywords": ["hindi", "हिंदी", "hinglish"]
    },
    "tamil": {
        "code": "ta-IN",
        "name": "Tamil",
        "keywords": ["tamil", "தமிழ்", "tanglish"]
    },
    "telugu": {
        "code": "te-IN",
        "name": "Telugu",
        "keywords": ["telugu", "తెలుగు"]
    },
    "kannada": {
        "code": "kn-IN",
        "name": "Kannada",
        "keywords": ["kannada", "ಕನ್ನಡ"]
    },
    "malayalam": {
        "code": "ml-IN",
        "name": "Malayalam",
        "keywords": ["malayalam", "മലയാളം", "manglish"]
    },
    "marathi": {
        "code": "mr-IN",
        "name": "Marathi",
        "keywords": ["marathi", "मराठी"]
    },
    "bengali": {
        "code": "bn-IN",
        "name": "Bengali",
        "keywords": ["bengali", "বাংলা"]
    },
    "punjabi": {
        "code": "pa-IN",
        "name": "Punjabi",
        "keywords": ["punjabi", "ਪੰਜਾਬੀ"]
    },
    "gujarati": {
        "code": "gu-IN",
        "name": "Gujarati",
        "keywords": ["gujarati", "ગુજરાતી"]
    },
}

# Intent keywords to detect language preference requests
INTENT_KEYWORDS = ["speak", "talk", "prefer", "use", "में", "in", "बोल", "बोलो", "कर"]

def detect_language_from_text(text: str, current_lang: str) -> str:
    """
    Keyword-based language detection.
    Scans text for language keywords + intent words.
    Returns the detected language code, or current_lang if no detection.
    """
    text_lower = text.lower()
    
    for lang, config in LANGUAGE_CONFIG.items():
        for keyword in config["keywords"]:
            if keyword in text_lower:
                # Check if it's a preference request (has intent word nearby)
                for intent in INTENT_KEYWORDS:
                    if intent in text_lower:
                        return config["code"]
    
    return current_lang

async def entrypoint(ctx: JobContext):
    logger.info(f"Starting agent for job {ctx.job.id}")
    
    # Configuration
    max_duration = int(os.getenv("MAX_CALL_DURATION_SECONDS", 300))
    
    # Initialize LLM (Groq) - using 8b-instant
    llm_instance = groq.LLM(model="llama-3.1-8b-instant", temperature=0.5)
    
    # Initialize STT (Sarvam AI) — auto-detects language
    stt_instance = sarvam.STT(
        language="unknown", 
        model="saaras:v3", 
        mode="transcribe"
    )
    
    # Initialize TTS (Sarvam AI) — starts in English
    tts_instance = sarvam.TTS(
        target_language_code="en-IN", 
        model="bulbul:v3", 
        speaker="priya"
    )
    
    # VAD (Silero)
    vad_instance = silero.VAD.load()

    # ─── Language State (Source of Truth) ───────────────────────────────
    # This acts as the source of truth for the current conversation's language
    selected_language = "en-IN"

    # Chat context
    initial_chat_ctx = llm.ChatContext()
    initial_chat_ctx.add_message(role="system", content=SYSTEM_PROMPT)

    # 1. Define the Agent (the instructions and context)
    agent = voice.Agent(
        instructions=SYSTEM_PROMPT,
        chat_ctx=initial_chat_ctx,
        allow_interruptions=True,
    )

    # 2. Define the AgentSession (the executor containing the models)
    session = voice.AgentSession(
        vad=vad_instance,
        stt=stt_instance,
        llm=llm_instance,
        tts=tts_instance,
        allow_interruptions=True,
    )

    # ─── Language Detection & TTS Switching ──────────────────────────────
    @session.on("user_input_transcribed")
    def on_user_transcript(event: voice.UserInputTranscribedEvent):
        """Update the TTS dialect dynamically based on what STT dictates"""
        nonlocal selected_language
        if event.transcript and event.is_final:
            detected_lang = detect_language_from_text(event.transcript, selected_language)
            
            # If language changed, update TTS
            if detected_lang != selected_language:
                selected_language = detected_lang
                
                # Find the language name for logging
                lang_name = "English"
                for lang, config in LANGUAGE_CONFIG.items():
                    if config["code"] == detected_lang:
                        lang_name = config["name"]
                        break
                
                # Update TTS language
                tts_instance.update_options(target_language_code=detected_lang)
                logger.info(f"✓ Language switched to {lang_name} ({detected_lang})")

    # Connect to room and start
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    
    # Session protection
    start_time = asyncio.get_event_loop().time()
    
    async def monitor_duration():
        while True:
            elapsed = asyncio.get_event_loop().time() - start_time
            if elapsed > max_duration:
                logger.warning(f"Call exceeded max duration ({max_duration}s). Terminating.")
                await ctx.room.disconnect()
                break
            await asyncio.sleep(10)

    # Start the actual voice session
    await session.start(agent, room=ctx.room)
    
    logger.info("Agent is live. Starting greeting sequence...")
    
    # Greeting 1: Initial contact
    await session.say("Hello, I'm Kavya from TVS Credit Services regarding your loan account. Is this a good time to talk?", allow_interruptions=True)
    await asyncio.sleep(3)  # Wait for potential response
    
    # Greeting 2: Ask for language preference
        # Greeting 2: Ask for language preference
    if ctx.room.isconnected():
        await session.say("Before we begin, would you prefer to continue in English, Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi, or Bengali?", allow_interruptions=True)

    # await session.say("Before we begin, would you prefer to continue in English, Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi, or Bengali?", allow_interruptions=True)

    while ctx.room.isconnected():
        await asyncio.sleep(1)

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
