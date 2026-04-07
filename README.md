# BFSI Voice Agent (LiveKit + Groq + Sarvam)

Professional voice assistant for banking and debt collection, built with LiveKit Agents, Groq (LLM), and Sarvam (STT/TTS).

## Features
- **Latency Optimized**: Tokens are streamed end-to-end to ensure the agent starts speaking immediately.
- **Tuned VAD**: Silero-powered Voice Activity Detection for natural turn-taking.
- **Cost Protection**: Maximum duration limit to prevent looping calls.
- **Windows Compatible**: Runs natively on Windows using Python 3.11+.

## Setup Checklist
To get this agent running, you need:

1.  **LiveKit Cloud Account**: Create a project at [cloud.livekit.io](https://cloud.livekit.io).
    *   Get `LIVEKIT_URL`, `LIVEKIT_API_KEY`, and `LIVEKIT_API_SECRET`.
2.  **Groq API Key**: Get it from [console.groq.com](https://console.groq.com).
3.  **Sarvam API Key**: Get it from [dashboard.sarvam.ai](https://dashboard.sarvam.ai).
4.  **Twilio SIP Setup** (For Phone Calls):
    *   Create a Twilio number.
    *   Set up a SIP Trunk or use LiveKit's **SIP Inbound** feature.
    *   Point Twilio to the LiveKit SIP endpoint.

## Environment Variables (.env)
Create a `.env` file based on `.env.example`:

| Variable | Description |
| :--- | :--- |
| `LIVEKIT_URL` | Your project's WebSocket URL (starts with wss://) |
| `LIVEKIT_API_KEY` | LiveKit API Key for authentication |
| `LIVEKIT_API_SECRET` | LiveKit API Secret |
| `GROQ_API_KEY` | Groq's high-speed inference key |
| `SARVAM_API_KEY` | Sarvam AI key for STT and TTS |
| `MAX_CALL_DURATION_SECONDS` | Auto-disconnect after this many seconds (Cost protection) |
| `VAD_THRESHOLD` | Sensitivity for Silero VAD (Default: 0.5) |

## Installation & Running

### Using `uv` (Recommended for speed)
```powershell
uv init .
uv add "livekit-agents[sarvam,groq,silero]" python-dotenv loguru
uv run python agent.py dev
```

### Using standard pip
```powershell
pip install -r requirements.txt
python agent.py dev
```

## Deployment Note (Vercel)
Vercel is primarily a **Serverless** platform. This agent is a **persistent long-running process**. 
-   **Vercel Serverless Functions will NOT work** for this agent because they time out after 10-60 seconds.
-   **Vercel's "Persistent" approach**: You can use Vercel for the *front-end* only. The *agent* should run on a VPS (like DigitalOcean, AWS EC2, or Railway) using Docker or a long-running Python process.

## Security
- `Twilio validation` happens at the LiveKit SIP gateway level.
- All secrets are loaded via environment variables; never commit real tokens to Git.
