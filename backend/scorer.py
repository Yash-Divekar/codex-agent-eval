from __future__ import annotations

import re
from typing import Any

WORD_RE = re.compile(r"[a-zA-Z0-9]+")


def text_from_content(content: Any) -> str:
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                block_type = block.get("type")
                if block_type in {"text", "tool_result"}:
                    parts.append(text_from_content(block.get("text") or block.get("content")))
            else:
                text = getattr(block, "text", None) or getattr(block, "content", None)
                if text:
                    parts.append(text_from_content(text))
        return "\n".join(part for part in parts if part)
    return str(content)


def tokenize(text: str) -> set[str]:
    return {word.lower() for word in WORD_RE.findall(text) if len(word) > 2}


def grounding_score(response_text: str, tool_result_text: str) -> float:
    response_words = tokenize(response_text)
    if not response_words:
        return 0.0

    tool_words = tokenize(tool_result_text)
    if not tool_words:
        return 0.0

    overlap = response_words.intersection(tool_words)
    return round(len(overlap) / len(response_words), 4)


def latest_tool_result(messages: list[dict[str, Any]]) -> str:
    for message in reversed(messages):
        content = message.get("content")
        if isinstance(content, list):
            for block in reversed(content):
                if isinstance(block, dict) and block.get("type") == "tool_result":
                    return text_from_content(block.get("content"))
    return ""
