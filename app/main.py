"""
app/main.py - Application Startup & Assembly
--------------------------------------------
Creates the FastAPI application instance, registers security middleware,
route handlers, validation error handlers, and mounts the static frontend.
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.routes import router, validation_exception_handler

# Create FastAPI application
app = FastAPI(
    title="Teams AI Reply Assistant",
    description="Context-aware workplace reply assistant powered by Gemini AI",
    version="1.0.0"
)

# Configure CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Adds standard security headers to all HTTP responses."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


# Register custom exception handler for validation errors
app.add_exception_handler(RequestValidationError, validation_exception_handler)

# Register API routes (/api/health, /api/suggest)
app.include_router(router)

# Mount frontend files (index.html, style.css, script.js)
app.mount("/", StaticFiles(directory="static", html=True), name="static")
