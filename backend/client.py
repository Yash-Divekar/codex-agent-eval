from __future__ import annotations

import json
from typing import Any
from urllib import request

import anthropic

from scorer import grounding_score, latest_tool_result, text_from_content
from trajectory import Trajectory
from trimmer import trim_messages

INPUT_COST_PER_TOKEN = 3 / 1_000_000
OUTPUT_COST_PER_TOKEN = 15 / 1_000_000


def estimate_message_tokens(messages: list[dict[str, Any]]) -> int:
    serialized = json.dumps(messages, default=str, ensure_ascii=False)
    return max(1, len(serialized) // 4)


class EvalClient:
    def __init__(
        self,
        run_id: int,
        trim: bool = False,
        api_base_url: str = "http://localhost:8000/api",
        model: str = "claude-sonnet-4-6",
    ) -> None:
        self.run_id = run_id
        self.trim = trim
        self.api_base_url = api_base_url.rstrip("/")
        self.model = model
        self.client = anthropic.Anthropic()
        self.turn_number = 0
        self.trajectory = Trajectory()

    def messages_create(self, messages: list[dict[str, Any]], **kwargs: Any) -> Any:
        self.turn_number += 1
        self.trajectory.observe_messages(messages)

        estimated_before = estimate_message_tokens(messages)
        prepared_messages = trim_messages(messages) if self.trim else messages
        response = self.client.messages.create(
            model=kwargs.pop("model", self.model),
            messages=prepared_messages,
            **kwargs,
        )

        input_tokens = int(getattr(response.usage, "input_tokens", 0) or 0)
        output_tokens = int(getattr(response.usage, "output_tokens", 0) or 0)
        cost_usd = round(
            input_tokens * INPUT_COST_PER_TOKEN
            + output_tokens * OUTPUT_COST_PER_TOKEN,
            8,
        )
        self.trajectory.add_cost(cost_usd)

        response_text = text_from_content(getattr(response, "content", ""))
        score = grounding_score(response_text, latest_tool_result(prepared_messages))
        actual_total_tokens = input_tokens + output_tokens
        tokens_before = (
            max(estimated_before + output_tokens, actual_total_tokens)
            if self.trim
            else actual_total_tokens
        )
        self._record_turn(
            {
                "turn_number": self.turn_number,
                "tokens_before": tokens_before,
                "tokens_after": actual_total_tokens,
                "grounding_score": score,
                "cost_usd": cost_usd,
            }
        )
        return response

    def _record_turn(self, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        req = request.Request(
            f"{self.api_base_url}/runs/{self.run_id}/turns",
            data=body,
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with request.urlopen(req, timeout=10) as response:
            response.read()
