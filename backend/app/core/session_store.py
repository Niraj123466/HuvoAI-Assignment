"""
In-memory session / conversation store.

Keyed by session_id (UUID string). Holds the full conversation history and
any booking record for the session.

KNOWN LIMITATION: state resets on server restart and does not scale across
multiple backend processes. Acceptable for a 24-hour take-home assignment;
a production deployment would use Redis or a persistent DB.
"""

import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BookingRecord:
    booking_id: str
    name: str
    phone: str
    date: str
    time: str


@dataclass
class SessionData:
    session_id: str
    # Conversation history: list of {"role": "user"|"model", "text": "..."}
    history: list[dict[str, str]] = field(default_factory=list)
    booking: Optional[BookingRecord] = None


# The single in-memory store — module-level singleton.
_sessions: dict[str, SessionData] = {}


def create_session() -> SessionData:
    """Create a new session and return it."""
    sid = str(uuid.uuid4())
    session = SessionData(session_id=sid)
    _sessions[sid] = session
    return session


def get_session(session_id: str) -> Optional[SessionData]:
    """Retrieve an existing session by id, or None if not found."""
    return _sessions.get(session_id)


def get_or_create_session(session_id: Optional[str]) -> SessionData:
    """
    Return an existing session if session_id is provided and valid,
    otherwise create a new one. Used by the chat router on every request.
    """
    if session_id:
        session = get_session(session_id)
        if session:
            return session
    return create_session()


def append_message(session_id: str, role: str, text: str) -> None:
    """Append a message to a session's history. role must be 'user' or 'model'."""
    session = _sessions.get(session_id)
    if session is None:
        raise KeyError(f"Session {session_id!r} not found")
    session.history.append({"role": role, "text": text})


def set_booking(session_id: str, booking: BookingRecord) -> None:
    """Record a completed booking on the session."""
    session = _sessions.get(session_id)
    if session is None:
        raise KeyError(f"Session {session_id!r} not found")
    session.booking = booking
