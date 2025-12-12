Single-Point Run: Backend + API + Frontend

What this does
- Starts FastAPI backend (backend/main.py) on http://localhost:8000
- Starts auxiliary API (api/main.py) on http://localhost:8010
- Runs the Blazor WebAssembly UI (frontend/ChatbotUI)
- Uses a local Python virtual environment at .venv

Prerequisites
- Windows PowerShell 7+ or Windows PowerShell 5.1
- .NET SDK 9.0 (for Blazor WebAssembly dev server)
- Python 3.10+ available as `py` or `python`
- An OpenAI key in `app/.env` or environment variable `OPENAI_API_KEY`

Quick start
1) From the repo root, run:
   powershell -ExecutionPolicy Bypass -File scripts/run-all.ps1

   Or double-click `scripts/run-all.bat`.

2) Open the UI when the dev server prints the URL, typically:
   https://localhost:5001/

Ports used
- 8000 → Mental Health Assistant backend (journaling, chat, websocket)
- 8010 → Auxiliary API (session-based chat microservice)
- 5001/5000 → Blazor dev server (HTTPS/HTTP)

Troubleshooting
- If Python packages fail to install, run:
  .\.venv\Scripts\python.exe -m pip install -r requirements.txt

- If ports are busy, stop existing processes or edit `scripts/run-all.ps1`
  to change the `--port` values.

Advanced
- Skip dependency install (faster subsequent runs):
  ./scripts/run-all.ps1 -SkipInstall

