"""
Pydantic v2 request and response schemas for all API endpoints.
"""

from typing import Literal, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# /api/chat
# ---------------------------------------------------------------------------


class ChatRequest(BaseModel):
    session_id: Optional[str] = Field(
        default=None,
        description="Omit on first message; returned by the previous response.",
    )
    message: str = Field(..., description="The user's chat message.")


class ChatResponse(BaseModel):
    session_id: str
    reply: str


# ---------------------------------------------------------------------------
# /api/book-visit
# ---------------------------------------------------------------------------


class BookVisitRequest(BaseModel):
    session_id: str
    name: str
    phone: str
    date: str = Field(..., description="YYYY-MM-DD")
    time: str = Field(..., description="HH:MM (24-hour)")


class BookVisitResponse(BaseModel):
    success: bool
    booking_id: Optional[str] = None
    reason: Optional[str] = None  # e.g. "slot_unavailable"


# ---------------------------------------------------------------------------
# /api/analytics — post-conversation structured extraction
# ---------------------------------------------------------------------------


class ConversationAnalytics(BaseModel):
    conversation_id: str
    timestamp_ended: str
    language_used: Literal["english", "hindi", "hinglish", "mixed"]
    configuration_interest: Literal["2BHK", "3BHK", "both", "unclear"]
    budget_mentioned: Optional[str] = None
    purpose: Literal["end-use", "investment", "unclear"]
    timeline: Optional[str] = None
    is_decision_maker: Optional[bool] = None
    interest_level: Literal["high", "medium", "low", "not-interested"]
    objections_raised: list[str] = Field(default_factory=list)
    site_visit_status: Literal["booked", "failed", "declined", "not-requested"]
    site_visit_datetime: Optional[str] = None
    follow_up_required: bool
    follow_up_preference: Optional[str] = None
    opted_out: bool
    escalated_to_human: bool
    escalation_reason: Optional[str] = None
    conversation_summary: str
    lead_score: int = Field(..., ge=0, le=100, description="Lead quality score 0–100")


class AnalyticsRequest(BaseModel):
    session_id: str


class AnalyticsResponse(BaseModel):
    analytics: ConversationAnalytics
