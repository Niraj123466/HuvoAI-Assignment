"""
run_tests.py

Runs all scripted scenarios from scenarios.py against the FastAPI app using
TestClient (no real server needed). Captures real Gemini responses and writes
a formatted TEST_RESULTS.md.

Usage (from backend/):
    python -m tests.run_tests

Requires GOOGLE_API_KEY to be set (either in .env or the environment).
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Load .env from the backend directory if present
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass

# Ensure the backend package is importable when run directly
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from app.main import app
from tests.scenarios import SCENARIOS

client = TestClient(app)


def run_scenario(scenario: dict) -> dict:
    """
    Run a single multi-turn scenario against the TestClient.
    Returns the scenario dict enriched with captured bot turns.

    Rate limiting: free tier = 10 req/min.  We sleep 7s between every turn
    (proactive throttle) and retry with backoff on any residual 429s.
    """
    import time

    session_id: str | None = None
    transcript: list[dict] = []

    for turn_idx, user_message in enumerate(scenario["turns"]):
        # Proactive throttle: keep under 10 req/min by waiting 7s between turns
        if turn_idx > 0:
            time.sleep(7)

        payload: dict = {"message": user_message}
        if session_id:
            payload["session_id"] = session_id

        # Retry up to 4 times on residual 429s with linear backoff
        max_retries = 4
        wait_secs = 15
        for attempt in range(max_retries):
            response = client.post("/api/chat", json=payload)
            if response.status_code == 200:
                break
            if response.status_code == 429:
                if attempt < max_retries - 1:
                    print(f"\n    [rate-limited, waiting {wait_secs}s...]", end="", flush=True)
                    time.sleep(wait_secs)
                    wait_secs = min(wait_secs + 15, 60)
                    continue
            # Non-429 error or out of retries — stop
            break

        if response.status_code != 200:
            bot_reply = f"[ERROR {response.status_code}]: {response.text[:200]}"
        else:
            data = response.json()
            session_id = data["session_id"]
            bot_reply = data["reply"]

        transcript.append({"user": user_message, "bot": bot_reply})

    return {**scenario, "transcript": transcript, "session_id": session_id}


def format_results_md(results: list[dict]) -> str:
    """Format all results into a Markdown document."""
    lines = [
        "# TEST_RESULTS.md — Northstar Homes AI Sales Bot",
        "",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "All scenarios are run programmatically against the live Gemini API using "
        "`fastapi.testclient.TestClient`. Bot replies are real model output, not hand-written.",
        "",
        "---",
        "",
    ]

    for i, result in enumerate(results, 1):
        lines += [
            f"## Scenario {i:02d}: {result['description']}",
            "",
            f"**ID:** `{result['id']}`",
            "",
            f"**Expected behaviour:** {result['expected_behaviour']}",
            "",
            "**Transcript:**",
            "",
        ]

        for turn in result["transcript"]:
            lines += [
                f"**User:** {turn['user']}",
                "",
                f"**Ananya:** {turn['bot']}",
                "",
            ]

        lines += ["---", ""]

    return "\n".join(lines)


def main() -> None:
    print("Running test scenarios against Northstar Homes AI Sales Bot...")
    print(f"Using API key: {'set' if os.getenv('GOOGLE_API_KEY') else 'NOT SET — will fail'}")
    print()

    results = []
    for i, scenario in enumerate(SCENARIOS, 1):
        print(f"[{i:02d}/{len(SCENARIOS)}] {scenario['description']} ...", end=" ", flush=True)
        try:
            result = run_scenario(scenario)
            results.append(result)
            print("DONE")
        except Exception as e:
            print(f"ERROR: {e}")
            results.append({**scenario, "transcript": [{"user": "N/A", "bot": f"ERROR: {e}"}]})
        # Space out scenarios to respect the free-tier 10 req/min rate limit
        if i < len(SCENARIOS):
            import time
            time.sleep(15)

    # Write TEST_RESULTS.md next to this script
    output_path = Path(__file__).parent / "TEST_RESULTS.md"
    md = format_results_md(results)
    output_path.write_text(md, encoding="utf-8")
    print(f"\nResults written to: {output_path}")


if __name__ == "__main__":
    main()
