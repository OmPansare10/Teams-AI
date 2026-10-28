"""
app/routes.py - API Endpoints & Route Handlers
---------------------------------------------
Defines HTTP endpoints for the application:
- GET /api/health   : Checks API key and configured model
- POST /api/suggest : Generates 3 reply suggestions via Gemini service
"""

from fastapi import APIRouter, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

import app.config as config
from app.gemini_service import generate_suggestions
from app.schemas import SuggestRequest, SuggestResponse

logger = config.logger
router = APIRouter()


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Formats 422 validation errors into clear, human-readable error messages.
    """
    errors_list = exc.errors()
    messages = []
    for err in errors_list:
        loc = [str(x) for x in err.get("loc", []) if x != "body"]
        field = ": ".join(loc) if loc else "request"
        msg = err.get("msg", "Invalid value")
        if msg.startswith("Value error, "):
            msg = msg[len("Value error, "):]
        if field:
            messages.append(f"{field}: {msg}")
        else:
            messages.append(msg)
    detail_str = "; ".join(messages) if messages else "Invalid request data."
    logger.warning("Request validation failed: %s", detail_str)
    return JSONResponse(status_code=422, content={"detail": detail_str})


def get_active_client():
    """
    Returns the active Gemini client.
    Supports runtime overrides on app.client for automated testing.
    """
    import app
    if hasattr(app, "client"):
        return app.client
    return config.client


@router.get("/api/health")
def health():
    """Health check endpoint to verify server status and model configuration."""
    return {
        "ok": True,
        "api_key_configured": bool(config.API_KEY),
        "model": config.MODEL
    }


@router.post("/api/suggest", response_model=SuggestResponse)
def suggest(req: SuggestRequest):
    """Endpoint to generate 3 reply suggestions based on input message and draft."""
    active_client = get_active_client()

    if not active_client:
        logger.error("Suggestion requested but Gemini client is not configured.")
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY is missing. Copy .env.example to .env and add your key."
        )

    return generate_suggestions(
        client=active_client,
        model=config.MODEL,
        req=req
    )
