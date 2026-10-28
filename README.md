# Teams AI Reply Assistant — Phase 3

A beginner-friendly, modular workplace communication assistant prototype built with **Python**, **FastAPI**, **Google Gemini AI**, and vanilla **HTML / CSS / JavaScript**.

It analyzes an incoming message and a draft reply together, preserving the user's authentic intent and status (without hallucinating deadlines or commitments), and generates three distinct reply options: **Concise**, **Professional**, and **Collaborative**.

---

## Project Structure & Architecture

The application is structured into single-responsibility modules so each part is easy to locate and understand:

```text
teams_gemini_reply_assistant/
│
├── requirements.txt         # 📦 Python library dependencies
├── .env                     # 🔑 Local environment secrets (API key & model) - git ignored
├── .env.example             # 📄 Sample environment file with placeholders
├── .gitignore               # 🚫 Git ignore rules (.env, .venv, pycache)
├── README.md                # 📖 Documentation & beginner guide
│
├── app/                     # 🐍 Python backend package
│   ├── __init__.py          # Package initializer & convenient re-exports
│   ├── main.py              # Application startup, mounts routes and static files
│   ├── config.py            # Loads .env, configures logging, initializes Gemini client
│   ├── schemas.py           # Pydantic data models & request/response validation
│   ├── prompts.py           # System instructions & structured prompt builder
│   ├── gemini_service.py    # Gemini API communication, JSON parsing & error translation
│   └── routes.py            # API route handlers (/api/health, /api/suggest)
│
├── static/                  # 🎨 Frontend Web UI
│   ├── index.html           # Page structure, form inputs & reply display panels
│   ├── style.css            # Clean, responsive CSS styling
│   └── script.js            # Frontend logic, debounced API calls & clipboard copy
│
└── tests/                   # 🧪 Automated test suite
    ├── __init__.py          # Tests package marker
    └── test_app.py          # 18 automated unit and integration tests (mocked Gemini)
```

---

## Detailed File Responsibilities

| File | Responsibility |
| :--- | :--- |
| **`app/main.py`** | Creates the `FastAPI()` application instance, registers custom validation error handlers, includes route endpoints, and mounts the `static/` directory. |
| **`app/config.py`** | Reads environment variables from `.env`, configures secure application logging, and initializes the `genai.Client`. |
| **`app/schemas.py`** | Uses Pydantic to validate input payloads (`SuggestRequest`) and output structures (`SuggestResponse`), ensuring incoming messages and drafts are non-empty and labels are unique. |
| **`app/prompts.py`** | Houses `SYSTEM_INSTRUCTIONS` enforcing strict truthfulness (no fake progress, no invented deadlines) and `build_user_prompt` which formats inputs cleanly. |
| **`app/gemini_service.py`** | Calls `client.models.generate_content`, strips markdown code fences if needed, decodes JSON, and translates Gemini API errors (rate limits, timeouts, bad keys) into safe HTTP exceptions. |
| **`app/routes.py`** | Defines `GET /api/health` and `POST /api/suggest`, delegating AI logic to `gemini_service.py`. |
| **`static/index.html`** | Simple HTML markup containing textareas for the incoming message, draft, context, tone selection, and response containers. |
| **`static/style.css`** | Clean layout, responsive cards, buttons, and status indicator styles. |
| **`static/script.js`** | Listens for user input, debounces requests by 450ms, calls `POST /api/suggest`, renders option cards, and implements the "Copy reply" button. |
| **`tests/test_app.py`** | 18 automated tests verifying status classifications, error handling, prompt rules, and frontend static assets without calling live APIs or consuming quota. |

---

## Complete Request Flow

How data moves from your keystroke to Gemini and back to your screen:

```text
1. User types in browser (index.html)
   │
   ▼
2. script.js waits 450ms (debounce) & sends POST /api/suggest
   │
   ▼
3. routes.py receives the HTTP request & validates it using schemas.py (Pydantic)
   │
   ▼
4. gemini_service.py takes the request & formats the prompt using prompts.py
   │
   ▼
5. Google Gemini AI processes the prompt & returns JSON suggestions
   │
   ▼
6. gemini_service.py parses & validates the AI response against SuggestResponse
   │
   ▼
7. routes.py sends the JSON response back to the browser
   │
   ▼
8. script.js renders the 3 suggestion cards and activates "Copy reply" buttons
```

---

## Setup & Running the Application

### 1. Prerequisites
- Python 3.10+ (tested on Python 3.12)
- Google AI Studio API key

### 2. Environment Setup (Linux / macOS)

```bash
# Navigate to the project directory
cd ~/project/teams_gemini_reply_assistant

# Activate the virtual environment
source .venv/bin/activate

# Install dependencies (if not already installed)
pip install -r requirements.txt

# Configure your API key in .env
cp .env.example .env
nano .env
```

Ensure your `.env` contains:
```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

### 3. Windows PowerShell Setup

```powershell
cd ~/project/teams_gemini_reply_assistant
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

---

## Running the Automated Tests

The automated test suite uses mocks and does not consume API quota:

```bash
# Run tests using unittest discover
python -m unittest discover tests

# Or run the test file directly
python -m unittest tests/test_app.py
```

All 18 tests will execute in ~0.2 seconds with `OK` status.

---

## Starting the Application Server

Start the FastAPI application with Uvicorn:

```bash
# Standard startup command
uvicorn app.main:app --reload --port 8000

# Shortcut (via app/__init__.py)
uvicorn app:app --reload --port 8000
```

Once started, open your web browser at:
👉 **http://127.0.0.1:8000**

---

## Verification & Live API Testing Example

To test the live backend directly:

```bash
# 1. Check server health
curl -s http://127.0.0.1:8000/api/health

# 2. Request suggestions with live Gemini API
curl -s -X POST http://127.0.0.1:8000/api/suggest \
  -H "Content-Type: application/json" \
  -d '{
    "incoming_message": "Have you completed the project?",
    "draft_message": "I am still working on it and need more time.",
    "context": "",
    "tone": "professional"
  }'
```

### Expected Output:
```json
{
  "detected_intent": "Inquiring about the completion status of the project",
  "detected_draft_status": "in_progress",
  "suggestions": [
    {
      "label": "Concise",
      "reply": "I am still working on the project and need more time."
    },
    {
      "label": "Professional",
      "reply": "The project is still in progress, and I require a bit more time to complete it."
    },
    {
      "label": "Collaborative",
      "reply": "I'm still working through the details and will need some additional time to ensure everything is done properly. I'll keep you updated on my progress."
    }
  ]
}
```

Notice that the suggestions preserve that work is in progress without hallucinating fake completion or fabricated deadlines.

---

## Security & Best Practices

- **Never commit `.env`**: `.gitignore` is configured to prevent API keys from leaking to version control.
- **Never expose API keys in client-side JavaScript**: All AI communication occurs on the secure FastAPI backend.
- **Data validation**: All inputs are checked with Pydantic validators before being passed to AI prompts.
- **Review before sending**: Workplace messages should always be reviewed before sending to colleagues or clients.
