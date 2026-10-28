"""
API Routes Module
-----------------
Defines the FastAPI endpoints for health checks and reply suggestions,
along with request validation exception handlers.
"""

from fastapi import APIRouter, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

import config
from models import SuggestRequest, SuggestResponse
from services import generate_suggestions

logger = config.logger
router = APIRouter()


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Formats 422 validation errors into user-friendly error messages.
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
    """Generates three context-aware reply suggestions using Gemini AI."""
    import app
    current_client = getattr(app, "client", config.client)

    if not current_client:
        logger.error("Suggestion requested but Gemini client is not configured.")
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY is missing. Copy .env.example to .env and add your key."
        )

    return generate_suggestions(
        client=current_client,
        model=config.MODEL,
        req=req
    )
