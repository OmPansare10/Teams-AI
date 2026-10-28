"""
app/schemas.py - Data Validation & Pydantic Models
--------------------------------------------------
Defines the structure and validation rules for requests and responses.
Uses Pydantic to ensure all data is clean, safe, and formatted correctly.
"""

from typing import Literal
from pydantic import BaseModel, Field, field_validator

# Allowed reply tones for the user to choose from
AllowedTone = Literal["professional", "polite", "concise", "friendly"]

# Allowed draft statuses detected from the user's draft reply
DraftStatus = Literal[
    "completed", "in_progress", "not_started", "blocked", "agreement",
    "disagreement", "question", "greeting", "other", "unclear"
]

# Required suggestion labels for the 3 distinct output options
SuggestionLabel = Literal["Concise", "Professional", "Collaborative"]


class SuggestRequest(BaseModel):
    """Data sent from the frontend to request reply suggestions."""
    incoming_message: str = Field(..., max_length=5000, description="The message received")
    draft_message: str = Field(..., max_length=3000, description="The user's rough reply")
    context: str = Field(default="", max_length=6000, description="Optional previous conversation context")
    tone: AllowedTone = Field(default="professional", description="Desired reply tone")

    @field_validator("incoming_message")
    @classmethod
    def validate_incoming_message(cls, v: str) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("Incoming message is required and cannot be blank.")
        return v.strip()

    @field_validator("draft_message")
    @classmethod
    def validate_draft_message(cls, v: str) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("Draft reply is required and cannot be blank.")
        return v.strip()

    @field_validator("context")
    @classmethod
    def validate_context(cls, v: str) -> str:
        if v is None:
            return ""
        if not isinstance(v, str):
            raise ValueError("Context must be a string.")
        return v.strip()


class ReplyOption(BaseModel):
    """A single reply option containing its style label and reply text."""
    label: SuggestionLabel
    reply: str = Field(..., min_length=1)

    @field_validator("reply")
    @classmethod
    def validate_reply(cls, v: str) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("Reply text cannot be empty or whitespace only.")
        return v.strip()


class SuggestResponse(BaseModel):
    """Data returned to the frontend containing intent, status, and 3 replies."""
    detected_intent: str = Field(..., min_length=1)
    detected_draft_status: DraftStatus
    suggestions: list[ReplyOption]

    @field_validator("detected_intent")
    @classmethod
    def validate_intent(cls, v: str) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("Detected intent cannot be empty or whitespace only.")
        return v.strip()

    @field_validator("suggestions")
    @classmethod
    def validate_suggestions(cls, v: list[ReplyOption]) -> list[ReplyOption]:
        if len(v) != 3:
            raise ValueError(f"Suggestions must contain exactly 3 items, got {len(v)}.")
        labels = [item.label for item in v]
        if len(set(labels)) != 3:
            raise ValueError(f"Suggestions must contain unique labels, got duplicate labels in {labels}.")
        expected_labels = {"Concise", "Professional", "Collaborative"}
        if set(labels) != expected_labels:
            raise ValueError(f"Suggestions labels must match {expected_labels}, got {set(labels)}.")
        return v
