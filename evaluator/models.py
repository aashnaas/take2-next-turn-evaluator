"""Model clients: generate one next agent turn from a call prompt + transcript.

Both providers are called with streaming so we can record time to first token.
Reasoning/thinking is kept off (OpenAI effort "none", Gemini thinking "minimal")
because hidden reasoning tokens are the main cost risk.
"""
from __future__ import annotations

import os
import random
import re
import threading
import time
from dataclasses import asdict, dataclass

from dotenv import load_dotenv

load_dotenv()

MAX_OUTPUT_TOKENS = 300  # a spoken turn is ~10-60 words; this is a safety cap
MAX_ATTEMPTS = 4
RETRYABLE_STATUS = {429, 500, 502, 503, 504}


@dataclass(frozen=True)
class ModelSpec:
    key: str
    label: str
    provider: str  # "openai" | "gemini"
    api_id: str


MODELS: dict[str, ModelSpec] = {
    m.key: m
    for m in [
        ModelSpec("gemini-3.5-flash", "Gemini 3.5 Flash", "gemini", "gemini-3.5-flash"),
        ModelSpec("gpt-5.4-mini", "GPT-5.4 Mini", "openai", "gpt-5.4-mini"),
        ModelSpec("gpt-5.4", "GPT-5.4", "openai", "gpt-5.4"),
    ]
}

# Cap concurrent requests per provider (Gemini's free tier has tight rate limits).
_SEMAPHORES = {"gemini": threading.BoundedSemaphore(3), "openai": threading.BoundedSemaphore(8)}
MAX_RETRY_WAIT_S = 90  # longer waits (e.g. a daily quota reset) are reported, not waited out


class _Pacer:
    """Spaces requests evenly to stay under a requests-per-minute limit."""

    def __init__(self, rpm: float):
        self.interval = 60.0 / rpm
        self._next = 0.0
        self._lock = threading.Lock()

    def wait(self) -> None:
        with self._lock:
            now = time.monotonic()
            slot = max(now, self._next)
            self._next = slot + self.interval
        time.sleep(max(0.0, slot - now))


# Gemini's free tier allows 5 requests/minute. Set GEMINI_RPM higher in .env on a paid tier.
_PACERS = {"gemini": _Pacer(float(os.environ.get("GEMINI_RPM", "5")))}


@dataclass
class Generation:
    model: str
    text: str = ""
    ttft_ms: float | None = None
    total_ms: float | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    reasoning_tokens: int = 0
    model_version: str | None = None  # the model the provider says actually served the request
    attempts: int = 0
    error: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


_CLIENTS: dict[str, object] = {}
_CLIENT_LOCK = threading.Lock()


def _client(provider: str):
    """One shared client per provider. The lock stops two threads from each building
    one at the same time (a discarded Gemini client closes the shared connection and
    breaks in-flight requests)."""
    with _CLIENT_LOCK:
        if provider not in _CLIENTS:
            if provider == "openai":
                from openai import OpenAI

                _CLIENTS[provider] = OpenAI()
            else:
                from google import genai

                _CLIENTS[provider] = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
        return _CLIENTS[provider]


def _call_openai(spec: ModelSpec, system_prompt: str, transcript: list[dict], gen: Generation) -> None:
    messages = [
        {"role": "assistant" if t["role"] == "agent" else "user", "content": t["utterance"]}
        for t in transcript
    ]
    start = time.perf_counter()
    stream = _client("openai").responses.create(
        model=spec.api_id,
        instructions=system_prompt,
        input=messages,
        reasoning={"effort": "none"},
        max_output_tokens=MAX_OUTPUT_TOKENS,
        stream=True,
    )
    parts: list[str] = []
    for event in stream:
        if event.type == "response.output_text.delta":
            if gen.ttft_ms is None:
                gen.ttft_ms = (time.perf_counter() - start) * 1000
            parts.append(event.delta)
        elif event.type == "response.completed" and event.response.usage:
            gen.model_version = event.response.model
            u = event.response.usage
            gen.input_tokens = u.input_tokens
            gen.output_tokens = u.output_tokens
            if u.output_tokens_details:
                gen.reasoning_tokens = u.output_tokens_details.reasoning_tokens or 0
    gen.total_ms = (time.perf_counter() - start) * 1000
    gen.text = "".join(parts).strip()


def _call_gemini(spec: ModelSpec, system_prompt: str, transcript: list[dict], gen: Generation) -> None:
    from google.genai import types

    contents = [
        types.Content(role="model" if t["role"] == "agent" else "user", parts=[types.Part(text=t["utterance"])])
        for t in transcript
    ]
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        max_output_tokens=MAX_OUTPUT_TOKENS,
        thinking_config=types.ThinkingConfig(thinking_level=types.ThinkingLevel.MINIMAL),
    )
    start = time.perf_counter()
    parts: list[str] = []
    for chunk in _client("gemini").models.generate_content_stream(
        model=spec.api_id, contents=contents, config=config
    ):
        if chunk.text:
            if gen.ttft_ms is None:
                gen.ttft_ms = (time.perf_counter() - start) * 1000
            parts.append(chunk.text)
        if chunk.model_version:
            gen.model_version = chunk.model_version
        if chunk.usage_metadata:
            u = chunk.usage_metadata
            gen.input_tokens = u.prompt_token_count or 0
            gen.output_tokens = u.candidates_token_count or 0
            gen.reasoning_tokens = u.thoughts_token_count or 0
    gen.total_ms = (time.perf_counter() - start) * 1000
    gen.text = "".join(parts).strip()


_CALLERS = {"openai": _call_openai, "gemini": _call_gemini}


def _status_code(exc: Exception) -> int | None:
    # openai errors expose .status_code; google-genai errors expose .code
    return getattr(exc, "status_code", None) or getattr(exc, "code", None)


def _retry_wait(exc: Exception, attempt: int) -> float | None:
    """Seconds to wait before retrying, or None if retrying won't help."""
    msg = str(exc)
    if "per day" in msg:  # daily quota: resets in hours, retrying only burns more quota
        return None
    if _status_code(exc) in RETRYABLE_STATUS:
        hinted = re.search(r"retry in ([\d.]+)s", msg)  # Gemini says how long to wait
        wait = float(hinted.group(1)) + 1 if hinted else 2**attempt + random.random()
        return wait if wait <= MAX_RETRY_WAIT_S else None
    if type(exc).__name__ in {"APIConnectionError", "APITimeoutError", "ConnectError", "ReadTimeout"}:
        return 2**attempt + random.random()
    return None


def generate_turn(model_key: str, system_prompt: str, transcript: list[dict]) -> Generation:
    """Generate one next agent turn. Never raises: failures land in Generation.error."""
    spec = MODELS[model_key]
    for attempt in range(1, MAX_ATTEMPTS + 1):
        gen = Generation(model=model_key, attempts=attempt)
        try:
            if spec.provider in _PACERS:
                _PACERS[spec.provider].wait()
            with _SEMAPHORES[spec.provider]:
                _CALLERS[spec.provider](spec, system_prompt, transcript, gen)
            if not gen.text:
                gen.error = "Empty response"
            return gen
        except Exception as exc:  # noqa: BLE001 - provider SDKs raise many types
            gen.error = f"{type(exc).__name__}: {exc}"
            wait = _retry_wait(exc, attempt)
            if attempt == MAX_ATTEMPTS or wait is None:
                return gen
            time.sleep(wait)
    return gen  # unreachable, keeps type checkers happy
