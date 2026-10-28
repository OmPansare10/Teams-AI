"""
app/main.py - Application Startup & Assembly
--------------------------------------------
Creates the FastAPI application instance, registers the route handlers
and validation error handlers, and mounts the static frontend directory.
"""

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles

from app.routes import router, validation_exception_handler

# Create FastAPI application
app = FastAPI(title="Teams AI Reply Assistant")

# Register custom exception handler for validation errors
app.add_exception_handler(RequestValidationError, validation_exception_handler)

# Register API routes (/api/health, /api/suggest)
app.include_router(router)

# Mount frontend files (index.html, style.css, script.js)
app.mount("/", StaticFiles(directory="static", html=True), name="static")
