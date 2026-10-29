# Teams AI Reply Assistant — Phase 5: Secure Cloud Deployment with HTTPS

A modular, beginner-friendly workplace communication assistant prototype built with **Python 3.12**, **FastAPI**, **Google Gemini AI**, and vanilla **HTML / CSS / JavaScript**.

It analyzes an incoming message and a draft reply together, preserving authentic user intent and status without hallucinating progress or promises, and generates three distinct reply options: **Concise**, **Professional**, and **Collaborative**.

---

## Project Structure

```text
teams_gemini_reply_assistant/
│
├── requirements.txt         # 📦 Python library dependencies
├── .env                     # 🔑 Local environment secrets (API key & model) — Git ignored
├── .env.example             # 📄 Sample environment file with placeholders
├── .gitignore               # 🚫 Git ignore rules (.env, .venv, pycache)
├── README.md                # 📖 Beginner documentation & deployment guide
├── run.py                   # 🚀 Server runner (reads dynamic PORT in production)
├── test_app.py              # 🧪 Root test runner forwarder (python -m unittest test_app.py)
│
├── app/                     # 🐍 Python backend package
│   ├── __init__.py          # Package initializer & convenient re-exports
│   ├── main.py              # Application startup, security middleware & static mounting
│   ├── config.py            # Environment configuration, logging & security settings
│   ├── schemas.py           # Pydantic data models & request/response validation
│   ├── prompts.py           # System instructions & structured prompt builder
│   ├── gemini_service.py    # Gemini API communication, JSON parsing & error translation
│   └── routes.py            # API route handlers (/api/health, /api/suggest) & auth
│
├── static/                  # 🎨 Frontend Web UI
│   ├── index.html           # Page structure, form inputs & reply display panels
│   ├── style.css            # Clean, responsive CSS styling
│   └── script.js            # Frontend behavior, auth token handling & clipboard copy
│
└── tests/                   # 🧪 Automated test suite
    ├── __init__.py          # Tests package marker
    └── test_app.py          # 22 automated unit and integration tests (mocked Gemini)
```

---

## Security & Production Hardening (Phase 5)

Before deploying to the public internet, the following security controls have been added:

1. **Access Control (`APP_ACCESS_KEY`)**:
   - Protects your Gemini API quota from public abuse or bot scraping.
   - When configured in `.env` or cloud settings, incoming requests must supply this key via the `X-Access-Key` header or `Authorization: Bearer <key>`.
   - The web interface securely prompts you for this key on first use and remembers it in browser `localStorage`.
   - If `APP_ACCESS_KEY` is not set (e.g., during local testing), authentication is disabled.
2. **Rate Limiting**:
   - In-memory sliding window limiter restricts requests to **10 requests per minute per IP** (configurable via `RATE_LIMIT_PER_MINUTE`).
   - Prevents rapid API quota exhaustion. Returns `HTTP 429 Too Many Requests`.
3. **Request Body Size Limit**:
   - Rejects payloads larger than **64 KB** with `HTTP 413 Payload Too Large`.
4. **Security Headers**:
   - Responses include `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: strict-origin-when-cross-origin`.
5. **No Secret Leaks**:
   - Error messages never expose API keys, internal paths, or stack traces.
   - `/api/health` reports status flags without exposing secret values.

---

## Cloud Hosting Comparison & Recommendation

| Provider | Python Support | HTTPS | Free Tier | Beginner Ease | Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Render (Recommended)** | ✅ Yes | ✅ Free Auto-TLS | ✅ Free Web Service | ⭐⭐⭐⭐⭐ Easiest | Auto-deploys from GitHub. Zero credit card needed. Free tier sleeps after 15m idle. |
| **Railway** | ✅ Yes | ✅ Free Auto-TLS | ❌ $5 trial credit | ⭐⭐⭐⭐ Moderate | Very fast, but requires credit card registration. |
| **Google Cloud Run** | ✅ Yes | ✅ Free Auto-TLS | ✅ Generous free tier | ⭐⭐⭐ Complex | Requires Docker, GCP console setup, and gcloud CLI. |
| **Fly.io** | ✅ Yes | ✅ Free Auto-TLS | ❌ Credit card required | ⭐⭐⭐ Moderate | Container-based with CLI tool (`flyctl`). |

### Why Render is Recommended:
- **Free HTTPS**: Automatically creates a secure `https://<service-name>.onrender.com` URL with Let's Encrypt certificates.
- **Easy Git Integration**: Connect your private GitHub repository, and Render automatically builds and deploys on every push.
- **Zero Configuration**: Render reads `requirements.txt` and automatically detects Python.
- **Cost**: **$0/month** on the Free tier. (Note: Free tier spins down after 15 minutes of inactivity; first request takes ~30 seconds to wake up).

---

## Step-by-Step Render Deployment Guide

### Step 1: Push Code to a Private GitHub Repository
1. Log into your [GitHub account](https://github.com).
2. Create a new **Private** repository (e.g., `teams_gemini_reply_assistant`).
3. Push your code:
   ```bash
   cd ~/project/teams_gemini_reply_assistant
   git remote add origin https://github.com/<your-username>/teams_gemini_reply_assistant.git
   git branch -M master
   git push -u origin master
   ```

### Step 2: Create a Web Service on Render
1. Sign up or log into [Render](https://render.com) (free, no credit card required).
2. In the Render Dashboard, click **New +** and select **Web Service**.
3. Choose **Build and deploy from a Git repository**, and select your private repository.
4. Fill in the service configuration:
   - **Name**: `teams-reply-assistant` (or a name of your choice)
   - **Region**: Choose the region closest to you (e.g., Oregon, Frankfurt, Singapore)
   - **Branch**: `master` (or `main`)
   - **Language**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT` (or `python run.py`)
   - **Instance Type**: **Free**

### Step 3: Configure Environment Variables in Render
In the **Environment Variables** section of Render, add:
- `GEMINI_API_KEY`: *(paste your real Google AI Studio key)*
- `GEMINI_MODEL`: `gemini-3.5-flash-lite`
- `APP_ACCESS_KEY`: *(create a secret password, e.g., `MySecretPass123`)*

> [!IMPORTANT]
> Never commit your real API key or `.env` file to Git! Render injects these variables securely into the container environment.

### Step 4: Deploy and Verify
1. Click **Create Web Service**.
2. Wait 2–3 minutes for the build to finish.
3. Once the dashboard shows **Live**, find your HTTPS URL at the top (e.g., `https://teams-reply-assistant.onrender.com`).
4. Open the URL in any browser or phone to verify!

---

## Local Development & Testing

### 1. Setup & Activate
```bash
cd ~/project/teams_gemini_reply_assistant
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### 2. Run All Automated Tests
```bash
# Run 22 comprehensive tests (takes ~0.3s):
python -m unittest discover tests

# Or run via root forwarder:
python -m unittest test_app.py
```

### 3. Run Locally
```bash
# Local development server:
uvicorn app.main:app --reload --port 8000

# Or using the production runner:
python run.py
```
Open **http://127.0.0.1:8000** in your browser.

---

## Key Rotation & Secret Management

If you ever suspect an API key has leaked:
1. **Google Gemini Key**:
   - Go to [Google AI Studio API Keys](https://aistudio.google.com/app/apikey).
   - Create a new API key and delete the compromised one.
   - In Render Dashboard: Go to **Environment** ➔ Edit `GEMINI_API_KEY` ➔ Save Changes. Render automatically redeploys in seconds with zero downtime.
2. **Access Key**:
   - In Render Dashboard: Update `APP_ACCESS_KEY` to a new passphrase and Save Changes.
   - When users next click "Generate replies", the browser will prompt for the new key.
