from __future__ import annotations

import copy
import hashlib
import json
from typing import Any


def _stable_content_hash(message: dict[str, Any]) -> str:
    payload = {
        "role": message.get("role"),
        "content": message.get("content"),
    }
    encoded = json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _has_tool_result(message: dict[str, Any]) -> bool:
    content = message.get("content")
    return isinstance(content, list) and any(
        isinstance(block, dict) and block.get("type") == "tool_result"
        for block in content
    )


def dedupe_messages(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    deduped: list[dict[str, Any]] = []
    for message in messages:
        content_hash = _stable_content_hash(message)
        if content_hash in seen:
            continue
        seen.add(content_hash)
        deduped.append(copy.deepcopy(message))
    return deduped


def drop_old_tool_results(
    messages: list[dict[str, Any]], keep_last_tool_turns: int = 3
) -> list[dict[str, Any]]:
    tool_indexes = [idx for idx, message in enumerate(messages) if _has_tool_result(message)]
    keep_indexes = set(tool_indexes[-keep_last_tool_turns:])
    return [
        copy.deepcopy(message)
        for idx, message in enumerate(messages)
        if not _has_tool_result(message) or idx in keep_indexes
    ]


def trim_messages(
    messages: list[dict[str, Any]], keep_last_tool_turns: int = 3
) -> list[dict[str, Any]]:
    return drop_old_tool_results(
        dedupe_messages(messages), keep_last_tool_turns=keep_last_tool_turns
    )
