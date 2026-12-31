from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping


def map_strings(value: Any, transform: Callable[[str], str]) -> Any:
    """Recursively apply `transform` to every string in `value`."""
    if isinstance(value, str):
        return transform(value)
    if isinstance(value, list):
        return [map_strings(item, transform) for item in value]
    if isinstance(value, tuple):
        return tuple(map_strings(item, transform) for item in value)
    if isinstance(value, dict):
        return {key: map_strings(item, transform) for key, item in value.items()}
    return value


def guarded_content(guard_output: Mapping[str, object] | None, default: str) -> str:
    """
    Extract the content of the last message in an AI Guard `guard_output`,
    falling back to `default` if it is absent or malformed.
    """

    if not guard_output:
        return default

    messages = guard_output.get("messages")
    if not isinstance(messages, list) or not messages:
        return default

    last = messages[-1]
    if not isinstance(last, dict):
        return default

    content = last.get("content")
    return content if isinstance(content, str) else default
