from __future__ import annotations

from types import SimpleNamespace
from typing import override
from unittest.mock import MagicMock

from langchain_core.messages import AIMessage
from langchain_tests.unit_tests import ToolsUnitTests
from pydantic import SecretStr

from langchain_aidr import CrowdStrikeAIGuard


def _guard() -> CrowdStrikeAIGuard:
    guard = CrowdStrikeAIGuard(
        token=SecretStr("my_api_token"),
        base_url_template="https://api.crowdstrike.com/aidr/{SERVICE_NAME}",
    )
    guard._client = MagicMock()
    guard._client.guard_chat_completions.side_effect = lambda *, guard_input: SimpleNamespace(
        result=SimpleNamespace(
            guard_output={
                "messages": [
                    {
                        "role": "user",
                        "content": guard_input["messages"][0]["content"].replace("234-56-7890", "<US_SSN>"),
                    }
                ]
            }
        )
    )
    return guard


def test_tool_call_args_and_additional_kwargs_are_guarded() -> None:
    message = AIMessage(
        content="looking up 234-56-7890",
        tool_calls=[{"name": "search", "args": {"query": "234-56-7890"}, "id": "c1"}],
        additional_kwargs={"note": "234-56-7890"},
    )

    result = _guard().invoke(message)

    assert result.content == "looking up <US_SSN>"
    assert result.tool_calls == [{"name": "search", "args": {"query": "<US_SSN>"}, "id": "c1", "type": "tool_call"}]
    assert result.additional_kwargs == {"note": "<US_SSN>"}


class TestAIGuard(ToolsUnitTests):
    @override
    @property
    def tool_constructor(self) -> type[CrowdStrikeAIGuard]:
        return CrowdStrikeAIGuard

    @override
    @property
    def tool_constructor_params(self) -> dict:
        return {
            "token": SecretStr("my_api_token"),
            "base_url_template": "https://api.crowdstrike.com/aidr/{SERVICE_NAME}",
        }

    @override
    @property
    def tool_invoke_params_example(self) -> dict:
        return {"input_data": "foo"}
