from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Trajectory:
    tool_calls: int = 0
    backtrack_count: int = 0
    cost_usd: float = 0.0
    _seen_tool_ids: set[str] = field(default_factory=set)

    def observe_messages(self, messages: list[dict[str, Any]]) -> None:
        for message in messages:
            content = message.get("content")
            if not isinstance(content, list):
                continue

            for block in content:
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "tool_use":
                    tool_id = str(block.get("id") or f"tool-{self.tool_calls}")
                    if tool_id not in self._seen_tool_ids:
                        self._seen_tool_ids.add(tool_id)
                        self.tool_calls += 1

            text = str(content).lower()
            if any(marker in text for marker in ("backtrack", "try again", "reconsider")):
                self.backtrack_count += 1

    def add_cost(self, cost_usd: float) -> None:
        self.cost_usd = round(self.cost_usd + cost_usd, 8)

    def snapshot(self) -> dict[str, float | int]:
        return {
            "tool_calls": self.tool_calls,
            "backtrack_count": self.backtrack_count,
            "cost_usd": self.cost_usd,
        }
