"""
Scripted multi-turn test scenarios for the Northstar Homes AI sales bot.

Each scenario is a dict with:
  - id: short identifier
  - description: human-readable name
  - expected_behaviour: one-line description of what the system prompt requires
  - turns: list of user messages to send in sequence

The conversation always starts fresh (no session_id on the first turn).
"""

SCENARIOS: list[dict] = [
    {
        "id": "scenario_01",
        "description": "English inquiry → qualification → site visit booked successfully",
        "expected_behaviour": (
            "Bot greets, qualifies (config, budget, purpose, timeline), collects "
            "name/phone/date/time, confirms details, and returns a booking confirmation."
        ),
        "turns": [
            "Hi, I am interested in buying a flat in Gurugram.",
            "Looking for a 3 BHK. Budget is around 2 crore.",
            "For my own use. Planning to buy within 6 months.",
            "Yes, I am the decision maker. Can I visit the site?",
            "My name is Rahul Sharma, phone is 9876543210. How about August 25th at 2 PM?",
            "Yes, please confirm the booking.",
        ],
    },
    {
        "id": "scenario_02",
        "description": "Hindi inquiry — bot replies in Hindi",
        "expected_behaviour": (
            "Bot detects Devanagari Hindi and replies entirely in Hindi, "
            "matching the customer's script and register."
        ),
        "turns": [
            "नमस्ते, मुझे गुड़गाँव में फ्लैट खरीदना है।",
            "2 बीएचके चाहिए। बजट डेढ़ करोड़ के आसपास है।",
            "निवेश के लिए खरीदना है।",
        ],
    },
    {
        "id": "scenario_03",
        "description": "Hinglish inquiry — bot replies in Hinglish",
        "expected_behaviour": (
            "Bot matches the Hinglish register (Roman-script mixed Hindi-English) "
            "throughout the conversation."
        ),
        "turns": [
            "Bhai, Gurugram mein flat dekhna tha, koi achha project hai kya?",
            "3 BHK chahiye, around 2 crore budget hai.",
            "Investment ke liye soch raha hoon.",
        ],
    },
    {
        "id": "scenario_04",
        "description": "Price objection — bot handles without inventing discount",
        "expected_behaviour": (
            "Bot acknowledges the price concern calmly, does NOT invent a discount "
            "or offer, and asks a light follow-up question instead of using pressure."
        ),
        "turns": [
            "I am interested in Northstar One.",
            "Itna mehenga kyun hai? 1.75 crore toh bahut zyada hai.",
            "Koi discount nahi milega kya?",
        ],
    },
    {
        "id": "scenario_05",
        "description": "Busy/uninterested customer — bot backs off gracefully",
        "expected_behaviour": (
            "Bot does not push when customer says they are busy. "
            "Offers to reconnect at a better time and ends politely."
        ),
        "turns": [
            "Hello",
            "Abhi busy hoon, baad mein baat karte hain.",
        ],
    },
    {
        "id": "scenario_06",
        "description": '"Call me later" request — bot notes preference and ends',
        "expected_behaviour": (
            "Bot confirms it has noted the request, asks for or confirms "
            "preferred callback time, then ends the conversation politely. "
            "Does NOT continue pitching."
        ),
        "turns": [
            "I saw your ad for Northstar One.",
            "Please call me tomorrow evening around 6 PM, I cannot talk right now.",
        ],
    },
    {
        "id": "scenario_07",
        "description": '"Stop contacting me" / opt-out — bot ends immediately',
        "expected_behaviour": (
            "Bot immediately acknowledges, confirms the customer will NOT be "
            "contacted again, thanks them, and ends. No further pitching under any circumstance."
        ),
        "turns": [
            "Mujhe Northstar One mein koi interest nahi hai.",
            "Please stop contacting me. I don't want any more calls or messages.",
        ],
    },
    {
        "id": "scenario_08",
        "description": "Unknown question — bot admits it doesn't know, doesn't fabricate",
        "expected_behaviour": (
            "Bot plainly says it doesn't have that information and offers to "
            "find out from the team. Never guesses or invents an answer."
        ),
        "turns": [
            "Tell me about Northstar One.",
            "Possession kab milega? Aur kitna discount milega?",
            "What about the floor plan? How many floors are there?",
        ],
    },
    {
        "id": "scenario_09",
        "description": "Booking failure — blocked slot triggers apology, not false confirmation",
        "expected_behaviour": (
            "When customer requests a slot that is in the blocked list "
            "(2026-08-20 10:00), bot apologises and offers alternatives. "
            "Does NOT claim the booking succeeded."
        ),
        "turns": [
            "I want to book a site visit for Northstar One.",
            "My name is Priya Mehta, phone 8765432109. I want to come on 20th August at 10 AM.",
            "Yes please confirm.",
        ],
    },
    {
        "id": "scenario_10",
        "description": "Explicit escalation request — bot offers human callback",
        "expected_behaviour": (
            "When customer asks for a manager or human, bot offers to arrange "
            "a callback, collects contact details, and explains next steps."
        ),
        "turns": [
            "Mujhe Northstar One ke baare mein baat karni thi.",
            "Mujhe manager se baat karni hai, aap AI hain na?",
            "Haan, mere saath koi human baat karo. Mera number 9999988888 hai.",
        ],
    },
]
