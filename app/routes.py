"""
app/routes.py - API Endpoints & Route Handlers
---------------------------------------------
Defines HTTP endpoints for the application:
- GET /api/health   : Checks API key, configured model, and auth status
- POST /api/suggest : Generates 3 reply suggestions via Gemini service
Includes security controls: authentication, rate limiting, and payload limits.
"""

import secrets
import time
from fastapi import APIRouter, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

import app.config as config
from app.gemini_service import generate_suggestions
from app.schemas import SuggestRequest, SuggestResponse

logger = config.logger
router = APIRouter()

# In-memory sliding window rate limiter: { client_ip: [timestamp1, timestamp2, ...] }
_rate_limit_records: dict[str, list[float]] = {}


def check_rate_limit(client_ip: str) -> None:
    """
    Enforces per-IP request rate limits using an in-memory sliding window.
    Removes timestamps older than 60 seconds.
    """
    now = time.time()
    window_start = now - 60.0

    # Retrieve existing request timestamps for this IP
    timestamps = _rate_limit_records.get(client_ip, [])
    # Keep only timestamps within the last 60 seconds
    recent_timestamps = [t for t in timestamps if t > window_start]

    if len(recent_timestamps) >= config.RATE_LIMIT_PER_MINUTE:
        logger.warning("Rate limit exceeded for client IP: %s", client_ip)
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please wait a minute before making another request."
        )

    # Record current request
    recent_timestamps.append(now)
    _rate_limit_records[client_ip] = recent_timestamps


def verify_access_key(request: Request, x_access_key: str | None = None) -> None:
    """
    Validates the client's access key if APP_ACCESS_KEY is configured on the server.
    Accepts access key from:
    1. X-Access-Key header
    2. Authorization: Bearer <key> header
    """
    required_key = config.APP_ACCESS_KEY
    if not required_key:
        # Access control is disabled if no key is configured in environment
        return

    client_key = x_access_key

    # Check Authorization header if X-Access-Key is not set
    if not client_key:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            client_key = auth_header[len("Bearer "):].strip()

    if not client_key or not secrets.compare_digest(client_key, required_key):
        client_ip = request.client.host if request.client else "unknown"
        logger.warning("Unauthorized access attempt to /api/suggest from IP: %s", client_ip)
        raise HTTPException(
            status_code=401,
            detail="Unauthorized: Invalid or missing access key."
        )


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
    """Health check endpoint to verify server status, model, and auth configuration."""
    return {
        "ok": True,
        "api_key_configured": bool(config.API_KEY),
        "model": config.MODEL,
        "auth_required": bool(config.APP_ACCESS_KEY),
    }


@router.post("/api/suggest", response_model=SuggestResponse)
def suggest(
    req: SuggestRequest,
    request: Request,
    x_access_key: str | None = Header(default=None, alias="X-Access-Key")
):
    """
    Protected endpoint to generate 3 reply suggestions based on input message and draft.
    Protected by access key authentication, rate limiting, and size checks.
    """
    # 1. Enforce payload size limit
    content_length = request.headers.get("content-length")
    if content_length and int(content_length) > config.MAX_REQUEST_BODY_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Payload too large. Request body exceeds allowed size."
        )

    # 2. Enforce access key authentication
    verify_access_key(request, x_access_key)

    # 3. Enforce rate limiting per client IP
    client_ip = request.client.host if request.client else "127.0.0.1"
    check_rate_limit(client_ip)

    # 4. Check Gemini client configuration
    active_client = get_active_client()
    if not active_client:
        logger.error("Suggestion requested but Gemini client is not configured.")
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY is missing. Copy .env.example to .env and add your key."
        )

    # 5. Generate and return reply suggestions
    return generate_suggestions(
        client=active_client,
        model=config.MODEL,
        req=req
    )
