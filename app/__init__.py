"""
app Package Initialization
--------------------------
Exposes key objects for easy import across modules and tests.
Enables running the server with both `uvicorn app.main:app` and `uvicorn app:app`.
"""

from app.config import API_KEY, MODEL, client, logger
from app.gemini_service import (
    generate_suggestions,
    parse_and_validate_gemini_response,
)
from app.main import app
from app.prompts import SYSTEM_INSTRUCTIONS
from app.routes import validation_exception_handler
from app.schemas import (
    AllowedTone,
    DraftStatus,
    ReplyOption,
    SuggestionLabel,
    SuggestRequest,
    SuggestResponse,
)

__all__ = [
    "app",
    "client",
    "API_KEY",
    "MODEL",
    "logger",
    "SuggestRequest",
    "SuggestResponse",
    "ReplyOption",
    "AllowedTone",
    "DraftStatus",
    "SuggestionLabel",
    "SYSTEM_INSTRUCTIONS",
    "parse_and_validate_gemini_response",
    "generate_suggestions",
    "validation_exception_handler",
]
