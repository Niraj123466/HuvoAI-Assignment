"""
run_tests_remaining.py — runs only scenarios 6-10 (the ones that hit rate limits)
and APPENDS their results to TEST_RESULTS.md.
"""

import sys
import os
from pathlib import Path
from datetime import datetime

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from app.main import app
from tests.scenarios import SCENARIOS
from tests.run_tests import run_scenario, format_results_md

client = TestClient(app)

import time

def main():
    # Only run scenarios 6-10 (index 5-9)
    remaining = SCENARIOS[5:]
    print(f"Running remaining {len(remaining)} scenarios (6-10)...")
    print(f"Using API key: {'set' if os.getenv('GOOGLE_API_KEY') else 'NOT SET'}")
    print()

    results = []
    for i, scenario in enumerate(remaining, 6):
        print(f"[{i:02d}/10] {scenario['description']} ...", end=" ", flush=True)
        try:
            result = run_scenario(scenario)
            results.append(result)
            print("DONE")
        except Exception as e:
            print(f"ERROR: {e}")
            results.append({**scenario, "transcript": [{"user": "N/A", "bot": f"ERROR: {e}"}]})

        if i < 10:
            print(f"  [waiting 20s between scenarios]")
            time.sleep(20)

    # Write a separate results file for the remaining scenarios
    output_path = Path(__file__).parent / "TEST_RESULTS_REMAINING.md"
    lines = [
        "# TEST_RESULTS — Scenarios 6–10 (Re-run)",
        "",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "---",
        "",
    ]
    for i, result in enumerate(results, 6):
        lines += [
            f"## Scenario {i:02d}: {result['description']}",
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

    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nResults written to: {output_path}")

if __name__ == "__main__":
    main()
