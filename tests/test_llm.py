"""Tests for JSON parsing and the OpenAI-compatible HTTP adapter (local mock)."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Iterator

import pytest

from socratic.llm import LLMError, OpenAICompatibleLLM, parse_json_object


def test_parse_json_object_plain_fenced_and_wrapped() -> None:
    assert parse_json_object('{"a": 1}') == {"a": 1}
    assert parse_json_object('```json\n{"a": 2}\n```') == {"a": 2}
    assert parse_json_object('Here is the result: {"a": {"b": 3}} Thanks.') == {"a": {"b": 3}}


@pytest.mark.parametrize("bad", ["", "no json here", "[1, 2]", "{broken"])
def test_parse_json_object_rejects_invalid(bad: str) -> None:
    with pytest.raises(LLMError):
        parse_json_object(bad)


class _MockState:
    status = 200
    content = '{"ok": true}'
    requests: list[dict[str, Any]] = []


class _Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802 - required by BaseHTTPRequestHandler
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        _MockState.requests.append(
            {"path": self.path, "authorization": self.headers.get("Authorization"), "body": body}
        )
        if _MockState.status == 200:
            payload = {
                "id": "chatcmpl-local-test",
                "object": "chat.completion",
                "created": 0,
                "model": body.get("model", "mock-model"),
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": _MockState.content},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
            }
        else:
            payload = {
                "error": {
                    "message": "Incorrect API key provided.",
                    "type": "invalid_request_error",
                    "param": None,
                    "code": "invalid_api_key",
                }
            }
        data = json.dumps(payload).encode("utf-8")
        self.send_response(_MockState.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


@pytest.fixture()
def mock_server() -> Iterator[str]:
    _MockState.status = 200
    _MockState.content = '{"ok": true}'
    _MockState.requests = []
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/v1"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_adapter_sends_openai_compatible_json_request(mock_server: str) -> None:
    llm = OpenAICompatibleLLM(
        api_key="test-key-not-real",
        model="mock-model",
        base_url=mock_server,
        max_retries=0,
    )
    result = llm.complete_json(system_prompt="You are a tutor.", user_prompt="Return JSON.")
    assert result == {"ok": True}
    assert len(_MockState.requests) == 1
    sent = _MockState.requests[0]
    assert sent["path"] == "/v1/chat/completions"
    assert sent["authorization"] == "Bearer test-key-not-real"
    assert sent["body"]["model"] == "mock-model"
    assert sent["body"]["response_format"] == {"type": "json_object"}
    assert sent["body"]["messages"] == [
        {"role": "system", "content": "You are a tutor."},
        {"role": "user", "content": "Return JSON."},
    ]
    assert sent["body"]["temperature"] == 0.2
    assert sent["body"]["max_tokens"] == 4096


def test_adapter_maps_authentication_failure_to_friendly_error(mock_server: str) -> None:
    _MockState.status = 401
    llm = OpenAICompatibleLLM(
        api_key="bad-key-not-real",
        model="mock-model",
        base_url=mock_server,
        max_retries=0,
    )
    with pytest.raises(LLMError, match="API Key 无效"):
        llm.complete_json(system_prompt="s", user_prompt="u")
    # The key never appears in the message shown to a learner.
    assert "bad-key-not-real" not in str(LLMError)


def test_adapter_rejects_non_json_model_content(mock_server: str) -> None:
    _MockState.content = "Sorry, I cannot provide JSON today."
    llm = OpenAICompatibleLLM(api_key="test-key", model="mock-model", base_url=mock_server, max_retries=0)
    with pytest.raises(LLMError, match="JSON"):
        llm.complete_json(system_prompt="s", user_prompt="u")


@pytest.mark.parametrize(("key", "model"), [("", "deepseek-chat"), ("sk-test", "   ")])
def test_adapter_requires_key_and_model(key: str, model: str) -> None:
    with pytest.raises(LLMError):
        OpenAICompatibleLLM(api_key=key, model=model)


def test_provider_specs() -> None:
    llm = OpenAICompatibleLLM(api_key="not-used", model="deepseek-chat", base_url="https://api.deepseek.com")
    assert llm.model == "deepseek-chat"
