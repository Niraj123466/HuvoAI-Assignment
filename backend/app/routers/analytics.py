"""
POST /api/analytics

After the user ends the conversation, this endpoint takes the session's full
transcript and sends it to Gemini with a structured-extraction system prompt.
Uses Gemini's structured output (response_mime_type="application/json" +
response_schema) so the response is guaranteed to match ConversationAnalytics —
no fragile JSON-in-prose parsing needed.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from app.core.llm import call_llm_structured
from app.core.session_store import get_session
from app.models.schemas import AnalyticsRequest, AnalyticsResponse, ConversationAnalytics

router = APIRouter()

ANALYTICS_SYSTEM_PROMPT = """You are a CRM data-extraction assistant for Northstar Homes.
You will receive a sales conversation transcript between an AI assistant (Ananya) and a prospective buyer.
Extract the requested fields as accurately as possible from the conversation.
If a field cannot be determined from the transcript, use null or the most appropriate default.
Do not invent information — only extract what is present in the conversation.
For lead_score (0-100): 100 = highly interested, ready to book; 0 = opted out or completely uninterested.
Base the score on: interest level, qualification data collected, site-visit outcome, and objections raised."""


@router.post("/analytics", response_model=AnalyticsResponse)
async def get_analytics(request: AnalyticsRequest) -> AnalyticsResponse:
    """
    Extract structured analytics from a completed conversation session.
    """
    session = get_session(request.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    if not session.history:
        raise HTTPException(status_code=400, detail="Session has no conversation history")

    # Build a readable transcript string for the extraction prompt.
    transcript_lines = []
    for msg in session.history:
        role_label = "Customer" if msg["role"] == "user" else "Ananya (bot)"
        # Skip internal function-call records from the transcript
        if msg["text"].startswith("[function_call:") or msg["text"].startswith("[function_result:"):
            continue
        transcript_lines.append(f"{role_label}: {msg['text']}")

    transcript = "\n".join(transcript_lines)

    # Pass transcript as a single user message to the analytics model.
    messages = [
        {"role": "user", "text": f"Please extract analytics from this conversation:\n\n{transcript}"}
    ]

    raw = call_llm_structured(
        messages=messages,
        system_prompt=ANALYTICS_SYSTEM_PROMPT,
        response_schema=ConversationAnalytics,
    )

    # Inject required fields that the model can't know.
    raw["conversation_id"] = request.session_id
    raw["timestamp_ended"] = datetime.now(timezone.utc).isoformat()

    analytics = ConversationAnalytics(**raw)
    return AnalyticsResponse(analytics=analytics)
