"""
POST /api/book-visit

Standalone booking endpoint. Checks the requested slot against the blocked list
and returns success/failure. The chat router also triggers booking internally via
Gemini function calling — this endpoint exists for direct/testing use.
"""

import uuid

from fastapi import APIRouter

from app.core.facts import BLOCKED_SLOTS
from app.core.session_store import BookingRecord, get_session, set_booking
from app.models.schemas import BookVisitRequest, BookVisitResponse

router = APIRouter()


@router.post("/book-visit", response_model=BookVisitResponse)
async def book_visit(request: BookVisitRequest) -> BookVisitResponse:
    """
    Simulate a site-visit booking.
    - Checks date+time against the blocked slots list.
    - On success: generates a booking id and records it on the session.
    - On failure: returns success=False with reason "slot_unavailable".
    """
    slot_key = f"{request.date} {request.time}"

    if slot_key in BLOCKED_SLOTS:
        return BookVisitResponse(success=False, reason="slot_unavailable")

    booking_id = f"NS-{uuid.uuid4().hex[:8].upper()}"

    # If a valid session is provided, record the booking there too.
    session = get_session(request.session_id)
    if session is not None:
        set_booking(
            request.session_id,
            BookingRecord(
                booking_id=booking_id,
                name=request.name,
                phone=request.phone,
                date=request.date,
                time=request.time,
            ),
        )

    return BookVisitResponse(success=True, booking_id=booking_id)
