"""Pydantic models for API request/response validation."""

from typing import List, Dict, Optional
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """Single chat message."""
    text: str = Field(..., min_length=1, description="The message text")
    session_id: Optional[str] = Field(None, description="Session ID for conversation continuity")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Response creativity")


class ChatResponse(BaseModel):
    """Response from the chatbot."""
    response: str = Field(..., description="The chatbot's response")
    session_id: str = Field(..., description="Session ID for this conversation")


class ConversationHistory(BaseModel):
    """Full conversation history."""
    session_id: str
    messages: List[Dict[str, str]]


class SessionRequest(BaseModel):
    """Request to manage a session."""
    session_id: str


class HealthCheck(BaseModel):
    """Health check response."""
    status: str
    service: str
    version: str
