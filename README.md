# Teams AI Reply Assistant — Gemini Flash-Lite prototype

This prototype analyzes an incoming message, your draft, and optional prior conversation context. It returns three reply suggestions. It is a standalone web prototype, not yet a Microsoft Teams app.

## Requirements

- Python 3.10+
- Google AI Studio API key with access to the selected Gemini model
- Internet connection

## Ubuntu / Linux setup

```bash
cd teams_gemini_reply_assistant
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
nano .env
```

Put your API key in `.env`:

```text
GEMINI_API_KEY=your_actual_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Verify the model name and free-tier availability for your account in Google's model list and pricing docs. If unavailable, change `GEMINI_MODEL` to an eligible model.

Run:

```bash
uvicorn app:app --reload
```

Open http://127.0.0.1:8000

## Windows PowerShell setup

```powershell
cd teams_gemini_reply_assistant
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
uvicorn app:app --reload
```

If activation is blocked, run the venv interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --reload
```

## Project Structure & Code Arrangement

The codebase is organized into modular, single-responsibility files for clarity and maintainability:

```text
teams_gemini_reply_assistant/
│
├── config.py         # ⚙️ Configuration: Loads environment variables (.env), sets up logging & Gemini client
├── models.py         # 📋 Data Models: Pydantic schemas (SuggestRequest, SuggestResponse, ReplyOption) & validation
├── prompts.py        # 📝 AI Prompts: SYSTEM_INSTRUCTIONS and prompt builders
├── services.py       # 🤖 Gemini AI Service: API calls, JSON parsing, error handling & translations
├── routes.py         # 🌐 API Routes: /api/health and /api/suggest endpoints + 422 validation handler
├── app.py            # 🚀 Main Entrypoint: Assembles FastAPI app, mounts routes & static files
│
├── static/           # 🎨 Frontend Web UI
│   └── index.html    # Web interface for typing incoming messages and viewing 3 suggested replies
│
├── test_app.py       # 🧪 Unit & Integration Tests (18 test scenarios)
└── requirements.txt  # 📦 Python package dependencies
```

### Data Flow Diagram

```mermaid
graph LR
    Frontend["Web Browser / Client<br>(static/index.html)"] -->|POST /api/suggest| Routes["routes.py<br>(Endpoint & Validation)"]
    Routes --> Services["services.py<br>(AI Service & Parsing)"]
    Services --> Prompts["prompts.py<br>(System Instructions)"]
    Services --> Models["models.py<br>(Pydantic Validation)"]
    Services --> Gemini["Google Gemini AI<br>(gemini-3.5-flash-lite)"]
    Routes --> Config["config.py<br>(Keys & Logging)"]
```

## Performance notes

- The browser waits 450 ms after typing before calling the API.
- Old responses are ignored when a newer request has been made.
- For production, consider minimum draft length, request cancellation, caching, rate limits, and showing partial output if supported by the selected SDK/model.
- Each edit can consume API quota. The free tier is limited and changes by model/account.

## Teams integration — Phase 2

Microsoft Teams message extensions let users invoke actions from a message or compose area, and a message action can provide the selected message to your service. This does not grant unrestricted access to every keystroke in the native Teams compose box.

Next steps:
1. Scaffold a Teams app with Microsoft's current Teams development tooling / Agents Toolkit.
2. Add an action command on a selected message and a compose action for a user-provided draft.
3. Pass the selected message and draft to an authenticated backend endpoint.
4. Render three reply suggestions in a Teams-supported UI; allow the user to insert or copy a chosen reply.
5. Investigate whether a supported API or approved extension approach can access the live native draft. Do not assume this capability exists.
6. Add Entra ID authentication, HTTPS, authorization, rate limits, secret management, logging redaction, and organization approval before production.

Official docs:
- Gemini API quickstart: https://ai.google.dev/gemini-api/docs/quickstart
- Gemini model list: https://ai.google.dev/gemini-api/docs/models
- Gemini pricing: https://ai.google.dev/gemini-api/docs/pricing
- Teams message extensions: https://learn.microsoft.com/en-us/microsoftteams/platform/messaging-extensions/what-are-messaging-extensions

## Security

- Never expose the API key in browser JavaScript or commit `.env`.
- Use HTTPS and authentication before exposing the backend publicly.
- Don't send confidential workplace messages to a third-party API unless permitted by organizational policy.
- AI suggestions can be inaccurate. Always review before sending.
