"""
app/gemini_service.py - Gemini AI Integration
----------------------------------------------
Communicates with the Google Gemini AI API, parses JSON responses,
and translates provider errors into safe HTTP exceptions.
"""

import json
from fastapi import HTTPException
from google.genai import errors, types
import httpx

from app.config import logger
from app.prompts import SYSTEM_INSTRUCTIONS, build_user_prompt
from app.schemas import SuggestRequest, SuggestResponse


def parse_and_validate_gemini_response(response) -> SuggestResponse:
    """
    Parses and validates Gemini API response into a SuggestResponse model.
    Handles parsed objects, raw JSON text, and markdown code fences.
    """
    # 1. Check if the SDK already populated the parsed model
    parsed = getattr(response, "parsed", None)
    if parsed is not None:
        if isinstance(parsed, SuggestResponse):
            return SuggestResponse.model_validate(parsed)
        if isinstance(parsed, dict):
            return SuggestResponse.model_validate(parsed)

    # 2. Extract raw text from the response
    raw_text = getattr(response, "text", None)
    if raw_text is None or not raw_text.strip():
        raise ValueError("AI provider returned an empty response.")

    raw = raw_text.strip()
    # Strip markdown code fences if present (e.g., ```json ... ```)
    if raw.startswith("```"):
        lines = raw.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        raw = "\n".join(lines).strip()

    # 3. Decode JSON string
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as jde:
        raise ValueError(f"Malformed JSON from AI provider: {jde}") from jde

    if not isinstance(data, dict):
        raise ValueError("AI provider response is not a valid JSON object.")

    # 4. Validate structure with Pydantic
    return SuggestResponse.model_validate(data)


def generate_suggestions(client, model: str, req: SuggestRequest) -> SuggestResponse:
    """
    Sends the prompt to Gemini and returns parsed suggestions, handling all API errors.
    """
    prompt = build_user_prompt(req)

    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTIONS,
                response_mime_type="application/json",
                response_schema=SuggestResponse,
                temperature=0.3,
            ),
        )
        return parse_and_validate_gemini_response(response)

    except HTTPException:
        # Re-raise explicit HTTP exceptions without modification
        raise

    except errors.APIError as api_err:
        code = getattr(api_err, "code", None)
        err_msg = str(api_err)
        logger.error("Gemini APIError: code=%s, type=%s", code, type(api_err).__name__)

        # Authentication / permission errors (401, 403)
        if code in (401, 403) or "API_KEY_INVALID" in err_msg or "PERMISSION_DENIED" in err_msg:
            raise HTTPException(
                status_code=502,
                detail="Authentication failed with the AI service. Please verify your GEMINI_API_KEY."
            ) from api_err

        # Rate limits or quota exhaustion (429)
        if code == 429 or "RESOURCE_EXHAUSTED" in err_msg or "quota" in err_msg.lower():
            raise HTTPException(
                status_code=429,
                detail="The AI service is busy (rate limit or quota exceeded). Please wait before trying again."
            ) from api_err

        # Model not found (404)
        if code == 404 or "NOT_FOUND" in err_msg or "is not found" in err_msg.lower():
            raise HTTPException(
                status_code=502,
                detail=f"Unable to generate replies right now. The configured model '{model}' was not found."
            ) from api_err

        # Upstream service server error (500, 503, etc.)
        if code and code >= 500:
            raise HTTPException(
                status_code=502,
                detail="Unable to generate replies right now. AI service is experiencing internal errors. Please try again."
            ) from api_err

        raise HTTPException(
            status_code=502,
            detail="Unable to generate replies right now. Please check your inputs and try again."
        ) from api_err

    except (httpx.TimeoutException, TimeoutError) as timeout_err:
        logger.error("Gemini request timed out: %s", type(timeout_err).__name__)
        raise HTTPException(
            status_code=504,
            detail="The AI request took too long (timed out). Please try again."
        ) from timeout_err

    except (httpx.NetworkError, ConnectionError) as net_err:
        logger.error("Gemini network error: %s", type(net_err).__name__)
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to the server or AI provider. Please check connectivity and try again."
        ) from net_err

    except (ValueError, json.JSONDecodeError) as val_err:
        logger.error("AI response validation error: %s: %s", type(val_err).__name__, val_err)
        raise HTTPException(
            status_code=502,
            detail="AI service returned an invalid or malformed response format. Please try again."
        ) from val_err

    except Exception as exc:
        logger.error("Unexpected error in suggest endpoint: %s", type(exc).__name__)
        raise HTTPException(
            status_code=500,
            detail="Unable to generate replies right now. Please try again."
        ) from exc
