# Teams AI Reply Assistant — Phase 4: Performance, UI & Quality

A beginner-friendly, modular workplace communication assistant prototype built with **Python**, **FastAPI**, **Google Gemini AI**, and vanilla **HTML / CSS / JavaScript**.

It analyzes an incoming message and a draft reply together, preserving the user's authentic intent and status (without hallucinating deadlines or commitments), and generates three distinct reply options: **Concise**, **Professional**, and **Collaborative**.

---

## What Changed in Phase 4

1. **Explicit, User-Triggered Generation**:
   - Removed automatic background requests triggered while typing (`debounce`).
   - Removed automatic generation on initial page load.
   - Requests to Gemini are now made **only** when the user explicitly clicks the **"Generate replies"** button.
2. **Prevent Duplicate Requests**:
   - The button is immediately disabled upon click with text updating to *"Generating replies…"*.
   - An internal `isGenerating` state guard drops any subsequent clicks while a request is in flight.
   - The button and input controls are safely restored in a `finally` block on success or failure.
3. **Improved User Interface & Styling**:
   - All inline styles have been removed from [static/index.html](file:///home/aaiadmin/project/teams_gemini_reply_assistant/static/index.html) and organized cleanly in [static/style.css](file:///home/aaiadmin/project/teams_gemini_reply_assistant/static/style.css).
   - Added clear visual states for the status container: normal, loading (blue pulse/box), success (green border), and error (red alert).
   - Cards display responsive option tags and high-contrast text.
4. **Enhanced Reply Card & Copy Behavior**:
   - Each card displays its style label, text, and an accessible "Copy reply" button.
   - Clicking "Copy reply" copies the exact text to the clipboard and gives instant visual feedback ("Copied").
   - Added graceful handling if clipboard permissions are restricted by the browser.
5. **Clear, Human-Friendly Error Messages**:
   - Missing incoming message: *"Please enter the incoming message."*
   - Missing draft: *"Please enter your draft reply."*
   - Rate limit / Quota: *"The AI service is busy. Please wait before trying again."*
   - Timeout: *"The AI request took too long. Please try again."*
   - Server or network error: *"Unable to connect to the server. Please try again."*

---

## Project Structure

```text
teams_gemini_reply_assistant/
│
├── requirements.txt         # 📦 Python library dependencies
├── .env                     # 🔑 Local environment secrets (API key & model) — Git ignored
├── .env.example             # 📄 Sample environment file with placeholders
├── .gitignore               # 🚫 Git ignore rules (.env, .venv, pycache)
├── README.md                # 📖 Documentation & beginner guide
├── test_app.py              # 🧪 Root test forwarder (python -m unittest test_app.py)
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
│   └── script.js            # Frontend logic, explicit API calls & clipboard copy
│
└── tests/                   # 🧪 Automated test suite
    ├── __init__.py          # Tests package marker
    └── test_app.py          # 18 automated unit and integration tests (mocked Gemini)
```

---

## Complete Request Flow

How data moves from your keystroke to Gemini and back to your screen:

```text
1. User types incoming message and draft in browser (index.html)
   │
   ▼
2. User clicks "Generate replies" (script.js disables button & displays loading indicator)
   │
   ▼
3. script.js sends POST /api/suggest with JSON payload
   │
   ▼
4. routes.py receives the request & validates data via schemas.py (Pydantic)
   │
   ▼
5. gemini_service.py formats the AI prompt using prompts.py
   │
   ▼
6. Google Gemini AI processes the prompt and returns structured JSON suggestions
   │
   ▼
7. gemini_service.py parses the response & validates against SuggestResponse
   │
   ▼
8. routes.py returns the clean JSON response to the browser
   │
   ▼
9. script.js renders the 3 suggestion cards and re-enables the Generate button
   │
   ▼
10. User clicks "Copy reply" to copy any suggestion directly to clipboard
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

# Install dependencies (if needed)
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

All 18 automated tests run in ~0.13 seconds without consuming API quota:

```bash
# Option 1: Discover tests
python -m unittest discover tests

# Option 2: Run tests package directly
python -m unittest tests/test_app.py

# Option 3: Run root test forwarder
python -m unittest test_app.py
```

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

## Performance Measurements

| Operation | Response Time | Description |
| :--- | :---: | :--- |
| **Health Check (`GET /api/health`)** | **~0.8 ms** | Local server health verification |
| **HTML Delivery (`GET /`)** | **~4.3 ms** | Static index page serving |
| **CSS Delivery (`GET /style.css`)** | **~1.5 ms** | External stylesheet serving |
| **JS Delivery (`GET /script.js`)** | **~1.3 ms** | External script serving |
| **Live AI Suggestion (`POST /api/suggest`)** | **~3.0 - 4.3 s** | End-to-end request to Gemini and back |
| **Typing Keystroke Requests** | **0 ms / 0 calls** | Eliminated all wasteful auto-calls while typing |
| **Duplicate Click Protection** | **Immediate** | Ignored by `isGenerating` guard |

---

## Live API Verification Example

```bash
curl -s -X POST http://127.0.0.1:8000/api/suggest \
  -H "Content-Type: application/json" \
  -d '{
    "incoming_message": "Have you completed the project?",
    "draft_message": "I am still working on it and need more time.",
    "context": "",
    "tone": "professional"
  }'
```

### Response Returned:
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

---

## Security & Best Practices

- **Never commit `.env`**: `.gitignore` is configured to prevent API keys from leaking to version control.
- **Never expose API keys in client-side JavaScript**: All AI communication occurs on the secure FastAPI backend.
- **Data validation**: All inputs are checked with Pydantic validators before being passed to AI prompts.
- **Review before sending**: Workplace messages should always be reviewed before sending to colleagues or clients.
