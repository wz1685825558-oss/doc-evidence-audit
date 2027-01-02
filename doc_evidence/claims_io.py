"""Strict reader for raw JSON and a single pasted Markdown JSON block."""
from __future__ import annotations

import json
import re
from typing import Any

# We intentionally do not search for a JSON substring or repair invalid text.
# A surrounding explanation could contain unverified claims otherwise discarded.
_FENCED = re.compile(r"```(?:json)?[ \t]*\r?\n(?P<json>.*?)\r?\n```", re.IGNORECASE | re.DOTALL)


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate JSON key: {key!r}.")
        obj[key] = value
    return obj


def _reject_constant(value: str) -> None:
    raise ValueError(f"Nonstandard JSON constant: {value}.")


def parse_claims_text(text: str) -> dict[str, Any]:
    """Parse one full JSON object or one full JSON fenced block; never repair."""
    content = text.removeprefix("\ufeff").strip()
    if content.startswith("```"):
        match = _FENCED.fullmatch(content)
        if match is None:
            raise ValueError("Expected one complete JSON code block without surrounding prose.")
        content = match["json"]
    obj = json.loads(
        content,
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
    )
    if not isinstance(obj, dict):
        raise ValueError("Expected one JSON object.")
    return obj
