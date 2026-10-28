import json
import os
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()

app = FastAPI(title="Contextual AI Reply Assistant")
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
client = genai.Client(api_key=API_KEY) if API_KEY else None


class SuggestRequest(BaseModel):
    incoming_message: str = Field(min_length=1, max_length=5000)
    draft_message: str = Field(min_length=1, max_length=3000)
    context: str = Field(default="", max_length=6000)
    tone: Literal["professional", "polite", "concise", "friendly"] = "professional"


class ReplyOption(BaseModel):
    label: str
    reply: str


class SuggestResponse(BaseModel):
    detected_intent: str
    detected_draft_status: Literal[
        "completed", "in_progress", "not_started", "blocked", "agreement",
        "disagreement", "question", "greeting", "other", "unclear"
    ]
    suggestions: list[ReplyOption]


SYSTEM_INSTRUCTIONS = """
You are a contextual workplace reply assistant for Microsoft Teams.
Analyze the incoming message, the user's draft, and any provided prior conversation context.
The sender may be anyone: manager, teammate, colleague, client, friend, or another participant.
The incoming message may be about any topic: question, request, greeting, feedback, disagreement,
technical discussion, meeting, deadline, apology, thanks, or casual conversation.

Generate exactly THREE distinct reply suggestions that respond to the incoming message and preserve
the user's intended meaning from their draft.

Critical truthfulness rules:
- Never contradict the factual status in the user's draft.
- Never say a task is complete if the draft says it is in progress, blocked, not started, or unclear.
- Do not invent deadlines, delivery dates, promises, accomplishments, reasons, or commitments.
- If the draft is ambiguous, stay cautious and do not assume facts.
- Use previous context only if it is supplied. Do not pretend to know missing messages.
- The three options should be meaningfully different: e.g. concise, professional, and collaborative/proactive
  when appropriate. Match the requested tone.
- Do not force a work-status format onto greetings, jokes, opinions, or other unrelated messages.
- Keep replies natural and reasonably concise.
- Do not include analysis or chain-of-thought in the response. Return only the required JSON.

Return valid JSON with this exact shape:
{
  "detected_intent": "short description of what the incoming message is doing",
  "detected_draft_status": "completed|in_progress|not_started|blocked|agreement|disagreement|question|greeting|other|unclear",
  "suggestions": [
    {"label": "Concise", "reply": "reply text"},
    {"label": "Professional", "reply": "reply text"},
    {"label": "Collaborative", "reply": "reply text"}
  ]
}
"""


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "api_key_configured": bool(API_KEY),
        "model": MODEL
    }


@app.post("/api/suggest", response_model=SuggestResponse)
def suggest(req: SuggestRequest):
    if not client:
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY is missing. Copy .env.example to .env and add your key."
        )

    prompt = f"""
Requested tone: {req.tone}

INCOMING MESSAGE:
<incoming_message>
{req.incoming_message}
</incoming_message>

USER'S DRAFT REPLY:
<draft_message>
{req.draft_message}
</draft_message>

RELEVANT PRIOR CONVERSATION CONTEXT (may be empty):
<conversation_context>
{req.context or "(No additional context supplied)"}
</conversation_context>

Analyze all supplied fields and return exactly three suggestions in the required JSON format.
"""
    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTIONS,
                response_mime_type="application/json",
                temperature=0.3,
            ),
        )
        raw = response.text or "{}"
        data = json.loads(raw)
        result = SuggestResponse.model_validate(data)
        if len(result.suggestions) != 3:
            raise ValueError("Model did not return exactly three suggestions.")
        return result
    except HTTPException:
        raise
    except Exception as exc:
        # Keep provider details and secrets out of the browser response.
        print(f"Gemini request failed: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=502,
            detail="Gemini request failed. Check the server terminal, model name, API key, and quota."
        ) from exc


app.mount("/", StaticFiles(directory="static", html=True), name="static")
