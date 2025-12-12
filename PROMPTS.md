Prompt Tuning Guide

Where prompts live
- Default path: `prompts/mental_health_prompt.json`
- Override via environment: `PROMPT_PATH=prompts/my_prompt.json`

File format (JSON)
- Fields:
  - `role`: One‑line role description
  - `tone`: Array of tone bullets
  - `rules`: Array of guidance bullets
  - `safety`: Array of safety/refusal bullets
  - `examples`: Array of few‑shot `{ user, assistant }` pairs

Runtime wiring
- The microservice (`api/main.py`) creates `MentalHealthChatbot` with `prompt_path`.
- Existing sessions can be updated without restart:
  - `POST http://localhost:8010/api/prompt/reload` with optional body `{ "path": "prompts/another.json" }`.
  - Response reports how many sessions were updated.

Local iteration
1) Edit `prompts/mental_health_prompt.json` (or create a new file).
2) Call the reload endpoint (above) or restart the microservice.
3) Test via your UI (session API flows) or direct HTTP.

Notes
- The backend endpoints (under `backend/`) do not use OpenAI; prompt tuning affects the microservice (`api/`).
- Keep tone supportive, non‑diagnostic, and include clear safety language.

