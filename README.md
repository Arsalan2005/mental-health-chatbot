# Mental Health Chatbot

Minimal mental health chatbot backend and frontend for demo and integration.

See the in-repo docs for usage and integration:

- Project README: `README_CHATBOT.md`
- API integration: `API_INTEGRATION.md`
- UI quickstart: `UI_QUICKSTART.md`
- Running everything: `RUN_ALL.md`
- Prompts: `PROMPTS.md`

Quick start

1. Install dependencies:

```powershell
pip install -r requirements.txt
```

2. Start backend (example):

```powershell
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

3. Frontend: see `frontend/ChatbotUI` and `UI_QUICKSTART.md`.

Contributing and license

See `CONTRIBUTING.md` and `LICENSE` for contribution guidelines and project license.
