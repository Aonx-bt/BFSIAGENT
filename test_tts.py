import asyncio
import os
from dotenv import load_dotenv
load_dotenv()

from livekit.plugins import sarvam

async def test():
    tts = sarvam.TTS(
        target_language_code="en-IN", 
        model="bulbul:v3", 
        speaker="aditya"
    )
    stream = tts.synthesize("Hello how are you")
    count = 0
    async for event in stream:
        if event.frame:
            count += 1
    print(f"Got {count} audio frames")
    if count == 0:
        print("ERROR: Sarvam TTS returned 0 audio frames!")
    else:
        print("SUCCESS: Sarvam TTS is working!")

asyncio.run(test())
