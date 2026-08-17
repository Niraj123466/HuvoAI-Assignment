"""
Single source of truth for Northstar One project facts and blocked booking slots.
Import this wherever project facts are needed — never hardcode facts elsewhere.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectFacts:
    name: str
    developer: str
    location: str
    configurations: list[str]
    price_2bhk_starting: str
    price_3bhk_starting: str


# The one and only project this bot knows about.
PROJECT: ProjectFacts = ProjectFacts(
    name="Northstar One",
    developer="Northstar Homes",
    location="Sector 79, Gurugram",
    configurations=["2 BHK", "3 BHK"],
    price_2bhk_starting="1.35 crore",
    price_3bhk_starting="1.75 crore",
)

# Hardcoded blocked slots for deterministic booking-failure test cases.
# Format: "YYYY-MM-DD HH:MM" (24-hour). Any booking request matching one of
# these will return success=False with reason "slot_unavailable".
BLOCKED_SLOTS: list[str] = [
    "2026-08-20 10:00",
    "2026-08-21 14:00",
    "2026-08-22 11:00",
]


def get_facts_context() -> str:
    """
    Returns a short text block appended after the system prompt so the model
    always has the current facts in scope without duplicating them in the prompt.
    """
    return (
        f"PROJECT FACTS (authoritative, do not deviate from these):\n"
        f"Project: {PROJECT.name}\n"
        f"Developer: {PROJECT.developer}\n"
        f"Location: {PROJECT.location}\n"
        f"Configurations: {', '.join(PROJECT.configurations)}\n"
        f"Starting price 2 BHK: {PROJECT.price_2bhk_starting} onwards\n"
        f"Starting price 3 BHK: {PROJECT.price_3bhk_starting} onwards"
    )
