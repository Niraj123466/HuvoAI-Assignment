"""
POST /api/chat

Receives a user message, maintains conversation history in the session store,
calls Gemini with the system prompt and the full history, handles the
book_site_visit function call if Gemini signals it, and returns the bot's reply.

Function-calling flow:
  1. Build tool definition for book_site_visit.
  2. Send history + new user message to Gemini.
  3. If response contains a function call → execute booking logic → send
     function result back to Gemini → get final text reply.
  4. If response is plain text → return directly.
"""

import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException

from app.core.facts import BLOCKED_SLOTS, get_facts_context
from app.core.llm import call_llm
from app.core.session_store import (
    BookingRecord,
    append_message,
    get_or_create_session,
    set_booking,
)
from app.core.system_prompt import SYSTEM_PROMPT
from app.models.schemas import ChatRequest, ChatResponse
from google.genai import types

router = APIRouter()

# ---------------------------------------------------------------------------
# Gemini function declaration for site-visit booking.
# The model calls this when it has collected name, phone, date, and time.
# ---------------------------------------------------------------------------

BOOK_VISIT_FUNCTION = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="book_site_visit",
            description=(
                "Book a site visit for the customer. Call this only when you have "
                "collected and confirmed the customer's full name, phone number, "
                "preferred date (YYYY-MM-DD), and preferred time (HH:MM 24-hour)."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "name": types.Schema(
                        type=types.Type.STRING,
                        description="Customer's full name",
                    ),
                    "phone": types.Schema(
                        type=types.Type.STRING,
                        description="Customer's phone number",
                    ),
                    "date": types.Schema(
                        type=types.Type.STRING,
                        description="Preferred visit date in YYYY-MM-DD format",
                    ),
                    "time": types.Schema(
                        type=types.Type.STRING,
                        description="Preferred visit time in HH:MM 24-hour format",
                    ),
                },
                required=["name", "phone", "date", "time"],
            ),
        )
    ]
)


def _execute_booking(
    session_id: str, name: str, phone: str, date: str, time: str
) -> dict:
    """
    Simulate booking logic: check against blocked slots, record on session.
    Returns a dict that gets fed back to Gemini as the function result.
    """
    # Normalise time to HH:MM 24-hour so "10:00 AM", "10:00", "10 AM" all match
    import re
    time_norm = time.strip()
    # Strip AM/PM suffix and convert if present
    am_pm = None
    m = re.match(r"(\d{1,2})(?::(\d{2}))?\s*(AM|PM)?", time_norm, re.IGNORECASE)
    if m:
        hour, minute, am_pm = int(m.group(1)), int(m.group(2) or 0), (m.group(3) or "").upper()
        if am_pm == "PM" and hour != 12:
            hour += 12
        elif am_pm == "AM" and hour == 12:
            hour = 0
        time_norm = f"{hour:02d}:{minute:02d}"

    slot_key = f"{date} {time_norm}"
    if slot_key in BLOCKED_SLOTS:
        return {
            "success": False,
            "reason": "slot_unavailable",
            "message": f"The slot {date} at {time} is not available. Please suggest an alternate date or time.",
        }

    booking_id = f"NS-{uuid.uuid4().hex[:8].upper()}"
    record = BookingRecord(
        booking_id=booking_id,
        name=name,
        phone=phone,
        date=date,
        time=time,
    )
    set_booking(session_id, record)
    return {
        "success": True,
        "booking_id": booking_id,
        "message": (
            f"Site visit booked successfully. Booking ID: {booking_id}. "
            f"Date: {date}, Time: {time}. "
            "The team will call to confirm."
        ),
    }


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Main chat endpoint. Manages session, calls Gemini, handles function calling.
    """
    # 1. Get or create session
    session = get_or_create_session(request.session_id)
    sid = session.session_id

    # 2. Append the new user message to history
    append_message(sid, "user", request.message)

    # 3. Build the full system prompt = base prompt + facts context
    full_system_prompt = SYSTEM_PROMPT + "\n\n" + get_facts_context()

    # 4. First Gemini call — may return text or a function call
    try:
        response = call_llm(
            messages=session.history,
            system_prompt=full_system_prompt,
            tools=[BOOK_VISIT_FUNCTION],
        )
    except Exception as exc:
        err_str = str(exc)
        if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
            raise HTTPException(
                status_code=429,
                detail="Gemini API rate limit reached. Please wait a moment and try again.",
            )
        raise HTTPException(status_code=500, detail=f"LLM error: {err_str[:300]}")

    candidate = response.candidates[0]

    # 5. Check for function call
    function_call = None
    for part in candidate.content.parts:
        if part.function_call is not None:
            function_call = part.function_call
            break

    if function_call and function_call.name == "book_site_visit":
        args = dict(function_call.args)

        # Execute the booking
        result = _execute_booking(
            session_id=sid,
            name=args.get("name", ""),
            phone=args.get("phone", ""),
            date=args.get("date", ""),
            time=args.get("time", ""),
        )

        # Append the model's function-call turn to history
        append_message(
            sid,
            "model",
            f"[function_call: book_site_visit({args})]",  # internal record
        )

        # Build a follow-up message with the function result so Gemini can
        # phrase the outcome naturally.
        # We send it as a user-role "function response" message.
        function_result_text = (
            f"[function_result: book_site_visit] {result['message']}"
        )
        append_message(sid, "user", function_result_text)

        # Second Gemini call — get the natural-language reply
        response2 = call_llm(
            messages=session.history,
            system_prompt=full_system_prompt,
            tools=[BOOK_VISIT_FUNCTION],
        )
        reply_text = response2.text
    else:
        # Plain text response
        reply_text = response.text

    if not reply_text:
        raise HTTPException(status_code=500, detail="Empty response from LLM")

    # 6. Save the model's reply to history
    append_message(sid, "model", reply_text)

    return ChatResponse(session_id=sid, reply=reply_text)
