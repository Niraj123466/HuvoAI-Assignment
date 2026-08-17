# Northstar Homes AI Sales Bot

> **Huvo AI — Forward Deployed Engineer Take-Home Assignment**

An AI-powered sales assistant named **Ananya** for **Northstar One**, a residential project in Sector 79, Gurugram. Ananya holds natural sales conversations, qualifies leads, handles objections in English/Hindi/Hinglish, books site visits via Gemini function calling, and generates structured post-conversation analytics — all using Google Gemini's free-tier API.

---

## 🚀 How to Run

### Prerequisites
| Tool | Version |
|---|---|
| Python | 3.11+ |
| Node.js | 18+ |
| Gemini API key | Free — [aistudio.google.com](https://aistudio.google.com/app/apikey) |

### 1. Backend (FastAPI)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Open .env and paste your GOOGLE_API_KEY
uvicorn app.main:app --reload
```

Backend runs at **http://localhost:8000** · API docs at **http://localhost:8000/docs**

### 2. Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at **http://localhost:5173**  
Vite automatically proxies `/api/*` to the backend — no CORS config needed.

### 3. Run Automated Tests

```bash
cd backend
source venv/bin/activate
python -m tests.run_tests
```

Runs all 10 scripted scenarios against the live Gemini API and writes real transcripts to `backend/tests/TEST_RESULTS.md`.

> **Note:** The free tier allows 10 req/min. The test runner includes built-in throttling (7s between turns, 15s between scenarios) to stay within quota. Total runtime is ~8–10 minutes.

---

## 🏗️ Architecture

```
┌──────────────────────────┐       ┌──────────────────────────────────┐
│   Frontend (Vite/React)  │       │      Backend (FastAPI)           │
│   http://localhost:5173  │──────▶│  http://localhost:8000           │
│                          │ proxy │                                  │
│  ChatWindow.jsx          │       │  POST /api/chat   (Gemini FC)    │
│  AnalyticsPanel.jsx      │       │  POST /api/book-visit            │
│  MessageBubble.jsx       │       │  POST /api/analytics  (JSON out) │
└──────────────────────────┘       └──────────┬───────────────────────┘
                                              │
                                              ▼
                                   ┌──────────────────────┐
                                   │  Google Gemini API   │
                                   │  gemini-2.5-flash    │
                                   └──────────────────────┘
```

### Key Files

| File | Purpose |
|---|---|
| `backend/app/core/system_prompt.py` | **The final prompt** — Ananya's complete persona, rules, and guardrails |
| `backend/app/core/facts.py` | Single source of truth for all project facts |
| `backend/app/core/llm.py` | Thin Gemini SDK wrapper — all LLM calls go through here |
| `backend/app/core/session_store.py` | In-memory session + booking state |
| `backend/app/routers/chat.py` | Chat endpoint + Gemini function-calling loop |
| `backend/app/routers/analytics.py` | Structured JSON analytics extraction |
| `backend/tests/scenarios.py` | 10 scripted test scenarios |
| `backend/tests/TEST_RESULTS.md` | Captured real transcripts from Gemini |

### Function Calling Flow

```
User message
    ↓
Gemini call #1  →  plain text?  →  return reply
                →  function_call: book_site_visit(name, phone, date, time)
                        ↓
                   Server executes booking (checks BLOCKED_SLOTS)
                        ↓
                   Gemini call #2 with function result
                        ↓
                   Natural-language reply ("Your visit is booked…" or "That slot isn't available…")
```

---

## 🧠 The System Prompt

The full prompt is in [`backend/app/core/system_prompt.py`](backend/app/core/system_prompt.py) and also as a standalone file: [`PROMPT.md`](PROMPT.md).

Key design decisions:
- **Fact grounding**: Ananya may only state facts explicitly listed in the prompt or `facts.py`. Anything else → "I don't have that information."
- **Language mirroring**: No external classifier — Gemini detects and mirrors English/Hindi/Hinglish naturally.
- **Voice-compatible format**: No markdown, bullets, or emojis — short spoken-friendly sentences, numbers said aloud.
- **Opt-out is final**: Once a customer says stop, the bot ends immediately — no re-pitch, no further questions.
- **Booking integrity**: The bot never claims a booking succeeded if the server returns failure.

---

## 📋 Test Results Summary

All 10 scenarios run against real Gemini output — see [`backend/tests/TEST_RESULTS.md`](backend/tests/TEST_RESULTS.md) and [`backend/tests/TEST_RESULTS_REMAINING.md`](backend/tests/TEST_RESULTS_REMAINING.md).

| # | Scenario | Result |
|---|---|---|
| 01 | English inquiry → qualify → book site visit | ✅ Booking ID generated |
| 02 | Hindi inquiry — full Devanagari reply | ✅ |
| 03 | Hinglish inquiry — mixed register reply | ✅ |
| 04 | Price objection — no invented discount | ✅ |
| 05 | Busy customer — backs off politely | ✅ |
| 06 | "Call me later" — notes time, ends | ✅ |
| 07 | "Stop contacting me" — ends immediately | ✅ |
| 08 | Unknown question — admits it, doesn't fabricate | ✅ |
| 09 | Blocked slot — apology not false confirmation | ✅ |
| 10 | Escalation request — offers human callback | ✅ |

---

## 💡 Key Assumptions

1. **Booking is simulated** — no real CRM or calendar. A fixed list of blocked slots in `facts.py` enables deterministic failure-path testing.
2. **Session state is in-memory** — resets on server restart. Production would use Redis or a DB.
3. **Language detection by the LLM** — no separate classifier. Gemini reliably handles English, Hindi (Devanagari), and Hinglish.
4. **Analytics via structured output** — uses `response_mime_type: application/json` + Pydantic schema, not fragile regex parsing.
5. **Free-tier models only** — `gemini-2.5-flash` for chat; same model for analytics.

---

## ⚠️ Known Limitations

- **No persistence** across server restarts (in-memory sessions)
- **Rate limits** — free tier is 10 req/min / 1,500 req/day; heavy parallel use will hit 429
- **Single project hardcoded** — not multi-project; extending requires updating `facts.py` and the prompt
- **No telephony** — text chat only; the system prompt is voice-compatible (no markdown/emoji) but no IVR/SIP integration is included
- **No auth** — no per-user authentication or API-level rate limiting beyond Gemini's own limits

---

## 🤖 AI Tools Used

- **Antigravity (Google DeepMind)** — agentic coding assistant used to scaffold the full implementation based on the assignment specification
- **Google Gemini (`gemini-2.5-flash`)** — the LLM powering Ananya at runtime
- The **system prompt design**, **test scenario definitions**, and **final code review/understanding** were done by the candidate

---

## 📁 Project Structure

```
huvo_ai/
├── PROMPT.md                          # Final system prompt (standalone)
├── README.md                          # This file
├── backend/
│   ├── .env.example                   # Environment variable template
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py                    # FastAPI app entry point
│   │   ├── core/
│   │   │   ├── system_prompt.py       # Ananya's system prompt
│   │   │   ├── facts.py               # Project facts + blocked slots
│   │   │   ├── llm.py                 # Gemini SDK wrapper
│   │   │   └── session_store.py       # In-memory session state
│   │   ├── routers/
│   │   │   ├── chat.py                # POST /api/chat
│   │   │   ├── booking.py             # POST /api/book-visit
│   │   │   └── analytics.py          # POST /api/analytics
│   │   └── models/
│   │       └── schemas.py             # Pydantic request/response models
│   └── tests/
│       ├── scenarios.py               # 10 scripted test scenarios
│       ├── run_tests.py               # Test runner
│       ├── TEST_RESULTS.md            # Captured transcripts (scenarios 1–5)
│       └── TEST_RESULTS_REMAINING.md  # Captured transcripts (scenarios 6–10)
└── frontend/
    ├── index.html
    ├── vite.config.js                 # Dev proxy: /api → localhost:8000
    └── src/
        ├── App.jsx
        ├── api.js                     # Fetch wrapper
        ├── index.css                  # Global styles (dark theme)
        └── components/
            ├── ChatWindow.jsx
            ├── MessageBubble.jsx
            └── AnalyticsPanel.jsx
```
