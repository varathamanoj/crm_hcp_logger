"""
Pydantic models used at the API boundary (request/response validation)
and as the structured contract the LLM tools must fill in.
"""
from __future__ import annotations
from datetime import date as DateType, time as TimeType
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class InteractionType(str, Enum):
    MEETING = "Meeting"
    CALL = "Call"
    EMAIL = "Email"
    CONFERENCE = "Conference"
    VIRTUAL = "Virtual Meeting"


class Sentiment(str, Enum):
    POSITIVE = "Positive"
    NEUTRAL = "Neutral"
    NEGATIVE = "Negative"


class Intent(str, Enum):
    NEW_LOG = "NEW_LOG"
    EDIT = "EDIT"
    FOLLOW_UP = "FOLLOW_UP"
    QUESTION = "QUESTION"


class InteractionForm(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[InteractionType] = None
    date: Optional[DateType] = None
    time: Optional[TimeType] = None
    attendees: list[str] = Field(default_factory=list)
    topics_discussed: Optional[str] = None
    materials_shared: list[str] = Field(default_factory=list)
    samples_distributed: list[str] = Field(default_factory=list)
    sentiment: Optional[Sentiment] = None
    outcomes: Optional[str] = None
    follow_up_actions: list[str] = Field(default_factory=list)

    class Config:
        use_enum_values = True


class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    current_form: InteractionForm = Field(default_factory=InteractionForm)
    chat_history: list[ChatMessage] = Field(default_factory=list)


class ChatResponse(BaseModel):
    updated_form: InteractionForm
    assistant_message: str
    tool_used: str
    intent: str
    validation_errors: list[str] = Field(default_factory=list)
    suggested_follow_ups: list[str] = Field(default_factory=list)


class SavedInteractionOut(BaseModel):
    id: int
    hcp_name: str
    interaction_type: str
    date: DateType
    sentiment: str
    
    class Config:
        from_attributes = True
