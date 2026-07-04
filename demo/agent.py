from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any
from urllib import request
import json

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

from client import EvalClient

API_BASE = "http://localhost:8000/api"


TRIP_TURNS = [
    {
        "user": "Plan a first day in Kyoto for food, temples, and easy transit.",
        "tool": "Kyoto station area has direct bus access to Kiyomizu-dera. Nishiki Market is best late morning. Gion is walkable after lunch.",
    },
    {
        "user": "Add a budget-friendly dinner option and avoid long taxi rides.",
        "tool": "Budget dinner options near Gion include Omen, Musashi Sushi, and local udon shops. Buses and trains cover most central routes.",
    },
    {
        "user": "Now include a rainy-day alternative.",
        "tool": "Rainy-day Kyoto alternatives include Kyoto Railway Museum, Kyoto National Museum, covered Nishiki Market, and tea ceremony workshops.",
    },
    {
        "user": "Make the second day slower with one scenic outdoor stop.",
        "tool": "Arashiyama bamboo grove is scenic early morning. Tenryu-ji garden is nearby. The Sagano train works well when booked ahead.",
    },
    {
        "user": "Suggest where to stay for easiest transit.",
        "tool": "Kyoto Station is best for transit and luggage. Shijo/Karasuma balances restaurants, subway access, and quieter evening walks.",
    },
    {
        "user": "Summarize the final itinerary with transit notes and food anchors.",
        "tool": "Final anchors: Kyoto Station lodging, Kiyomizu-dera, Nishiki Market, Gion dinner, rainy museum backup, Arashiyama morning, Shijo/Karasuma food options.",
    },
]


def create_run(name: str, trim_enabled: bool) -> int:
    body = json.dumps({"name": name, "trim_enabled": trim_enabled}).encode("utf-8")
    req = request.Request(
        f"{API_BASE}/runs",
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with request.urlopen(req, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return int(payload["run_id"])


def response_text(response: Any) -> str:
    parts: list[str] = []
    for block in getattr(response, "content", []):
        text = getattr(block, "text", "")
        if text:
            parts.append(text)
    return "\n".join(parts)


def run_trip(trim: bool) -> tuple[int, list[int]]:
    run_id = create_run("Trip planner trim=on" if trim else "Trip planner trim=off", trim)
    client = EvalClient(run_id=run_id, trim=trim, api_base_url=API_BASE)
    messages: list[dict[str, Any]] = []
    per_turn_tokens: list[int] = []

    for index, turn in enumerate(TRIP_TURNS, start=1):
        tool_result_id = f"toolu_trip_{index}"
        messages.append({"role": "user", "content": turn["user"]})
        messages.append(
            {
                "role": "assistant",
                "content": [
                    {
                        "type": "tool_use",
                        "id": tool_result_id,
                        "name": "trip_research",
                        "input": {"query": turn["user"]},
                    }
                ],
            }
        )
        messages.append(
            {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": tool_result_id,
                        "content": turn["tool"],
                    }
                ],
            }
        )

        response = client.messages_create(
            messages=messages,
            max_tokens=220,
            system="You are a precise trip planning agent. Ground every answer in the latest tool result.",
        )
        messages.append({"role": "assistant", "content": response_text(response)})
        usage = response.usage
        per_turn_tokens.append(int(usage.input_tokens) + int(usage.output_tokens))

    return run_id, per_turn_tokens


def print_summary(off_tokens: list[int], on_tokens: list[int]) -> None:
    print("\nPer-turn token summary")
    print("| Turn | Trim off | Trim on | Saved |")
    print("| ---: | ---: | ---: | ---: |")
    for idx, (off, on) in enumerate(zip(off_tokens, on_tokens), start=1):
        print(f"| {idx} | {off} | {on} | {off - on} |")
    print(f"| Total | {sum(off_tokens)} | {sum(on_tokens)} | {sum(off_tokens) - sum(on_tokens)} |")


if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY is required in .env or the environment")

    print("Running trim=off trip planning agent...")
    off_run, off = run_trip(trim=False)
    print(f"Recorded baseline run {off_run}")

    print("Running trim=on trip planning agent...")
    on_run, on = run_trip(trim=True)
    print(f"Recorded trimmed run {on_run}")

    print_summary(off, on)
