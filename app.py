"""
Main Application Entry Point
----------------------------
Assembles configuration, models, routes, and static assets into the FastAPI application.
Provides backward-compatible exports for all core models and utilities.
"""

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles

import config
from models import (
    AllowedTone,
    DraftStatus,
    ReplyOption,
    SuggestionLabel,
    SuggestRequest,
    SuggestResponse,
)
from prompts import SYSTEM_INSTRUCTIONS
from routes import router, validation_exception_handler
from services import generate_suggestions, parse_and_validate_gemini_response

# Export config attributes at module level for easy access and testing
API_KEY = config.API_KEY
MODEL = config.MODEL
client = config.client
logger = config.logger

# Initialize FastAPI application
app = FastAPI(title="Teams AI Reply Assistant")

# Register custom exception handler for validation errors
app.add_exception_handler(RequestValidationError, validation_exception_handler)

# Include API endpoints (/api/health, /api/suggest)
app.include_router(router)

# Mount static frontend assets
app.mount("/", StaticFiles(directory="static", html=True), name="static")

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
