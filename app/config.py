"""
app/config.py - Application Configuration
------------------------------------------
Loads configuration from the .env file, sets up logging,
and initializes the Google Gemini AI client and security settings.
"""

import logging
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables from .env file
load_dotenv()

# Configure logging with standard timestamps and level names
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("teams_reply_assistant")

# Server configuration (supports cloud platforms like Render via PORT env var)
PORT = int(os.getenv("PORT", "8000"))

# Gemini API configuration
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# Security & Access Control configuration
# If set, clients must supply this key via the X-Access-Key or Authorization header
APP_ACCESS_KEY = os.getenv("APP_ACCESS_KEY", "").strip()
RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "10"))
MAX_REQUEST_BODY_BYTES = int(os.getenv("MAX_REQUEST_BODY_BYTES", "65536"))  # 64 KB

# Initialize the Gemini client if API_KEY is present
client = genai.Client(api_key=API_KEY) if API_KEY else None


def get_gemini_client():
    """Returns the initialized Gemini client, or None if unconfigured."""
    return client
