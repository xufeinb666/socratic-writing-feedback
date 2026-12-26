"""Small OpenAI-compatible adapter used for DeepSeek and OpenAI models."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any


class LLMError(RuntimeError):
    """A learner-friendly error raised when an LLM call or parse fails."""


@dataclass(frozen=True)
class ProviderSpec:
    id: str
    display_name: str
    base_url: str | None
    default_model: str
    env_var: str
    suggested_models: tuple[str, ...]


PROVIDERS: dict[str, ProviderSpec] = {
    "deepseek": ProviderSpec(
        id="deepseek",
        display_name="DeepSeek",
        base_url="https://api.deepseek.com",
        default_model="deepseek-chat",
        env_var="DEEPSEEK_API_KEY",
        suggested_models=("deepseek-chat",),
    ),
    "openai": ProviderSpec(
        id="openai",
        display_name="OpenAI",
        base_url=None,
        default_model="gpt-4o-mini",
        env_var="OPENAI_API_KEY",
        suggested_models=("gpt-4o-mini", "gpt-4o", "gpt-5-mini"),
    ),
}


def parse_json_object(content: str) -> dict[str, Any]:
    """Parse a JSON object from model output, tolerating Markdown fences."""

    if not isinstance(content, str) or not content.strip():
        raise LLMError("模型返回了空内容，请稍后重试。")
    text = content.strip()
    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, flags=re.DOTALL | re.I)
    if fenced:
        text = fenced.group(1).strip()
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            raise LLMError("模型没有返回可解析的 JSON，请重试。") from None
        try:
            parsed = json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            raise LLMError("模型返回的 JSON 格式不完整，请重试。") from None
    if not isinstance(parsed, dict):
        raise LLMError("模型返回的 JSON 顶层不是对象，请重试。")
    return parsed


class OpenAICompatibleLLM:
    """Thin wrapper around the official OpenAI Python SDK.

    DeepSeek exposes an OpenAI-compatible Chat Completions endpoint, so the
    same adapter serves both providers.  The API key lives only in memory for
    the duration of the request and is never logged or written to disk.
    """

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        base_url: str | None = None,
        temperature: float = 0.2,
        max_tokens: int = 4096,
        timeout: float = 90.0,
        max_retries: int = 1,
    ) -> None:
        if not api_key or not api_key.strip():
            raise LLMError("还没有提供 API Key。请在左侧填写，或切换到离线演示模式。")
        if not model or not model.strip():
            raise LLMError("请填写模型名称。")
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - dependency check
            raise LLMError("缺少 openai 依赖，请先运行 pip install -r requirements.txt。") from exc
        self.model = model.strip()
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = OpenAI(
            api_key=api_key.strip(),
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
        )

    def complete_json(self, *, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        """Request one JSON-object completion and return the parsed mapping."""

        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                response_format={"type": "json_object"},
            )
        except Exception as exc:  # SDK exposes several provider-specific classes
            raise LLMError(self._friendly_error(exc)) from exc
        try:
            content = response.choices[0].message.content
        except (AttributeError, IndexError, TypeError) as exc:
            raise LLMError("模型响应结构异常，未能读取反馈内容，请稍后重试。") from exc
        return parse_json_object(content)

    @staticmethod
    def _friendly_error(exc: Exception) -> str:
        name = type(exc).__name__
        status = getattr(exc, "status_code", None)
        if name == "AuthenticationError" or status == 401:
            return "API Key 无效或已失效，请检查后重试；也可以使用离线演示模式。"
        if name == "PermissionDeniedError" or status == 403:
            return "当前 API Key 没有访问该模型的权限，请检查账户或模型设置。"
        if name == "RateLimitError" or status == 429:
            return "请求过于频繁，或账户额度不足。请稍后重试并检查服务商账户余额。"
        if name in {"APITimeoutError", "APIConnectionError", "TimeoutError"}:
            return "连接模型服务超时或网络异常。请检查网络后重试；你的作文只会发送给你选择的模型服务商。"
        if name == "BadRequestError" or status == 400:
            detail = str(exc).replace("\n", " ")[:180]
            return f"模型服务拒绝了本次请求（可能是模型名称或参数不被支持）：{detail}"
        if status is not None and status >= 500:
            return "模型服务暂时不可用，请稍后再试。"
        return f"调用模型服务失败（{name}）。请稍后重试，或切换到离线演示模式。"
