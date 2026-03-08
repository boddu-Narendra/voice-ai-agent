# Real-Time Multilingual Voice AI Agent

## Setup Instructions

1. Clone or navigate to the project directory.

2. Create virtual environment: `python -m venv venv`

3. Activate: `.\venv\Scripts\Activate.ps1`

4. Install dependencies: `pip install -r requirements.txt`

5. Set environment variables: OPENAI_API_KEY

6. Start Redis: `redis-server`

7. Run server: `uvicorn backend.main:app --reload`

### Frontend UI
After the server is running you can open your browser to `http://localhost:8000/` (or `http://127.0.0.1:8000/`) to access a simple web UI that connects to the WebSocket endpoint. **Do not use `0.0.0.0` in the browser**; that address is only for binding the server. The static files are located in the `frontend/` directory.

## Architecture

- Backend: FastAPI with WebSockets
- STT: Whisper
- Agent: OpenAI GPT
- Memory: Redis
- TTS: gTTS

## Latency

Measured in WebSocket handler.

Target: <450ms