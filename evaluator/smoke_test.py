"""Phase 0 smoke test: confirm both API keys work, the three model IDs resolve,
and reasoning/thinking is actually off (reasoning tokens are the main cost risk).

Usage: python -m evaluator.smoke_test
"""
import os
import time

from dotenv import load_dotenv

load_dotenv()

MODELS = {
    "gemini-3.5-flash": "gemini",
    "gpt-5.4-mini": "openai",
    "gpt-5.4": "openai",
}
PROMPT = "Reply with exactly: ok"


def call_openai(model: str) -> tuple[str, int, int]:
    """Returns (text, output_tokens, reasoning_tokens)."""
    from openai import OpenAI

    client = OpenAI()
    resp = client.responses.create(
        model=model,
        input=PROMPT,
        reasoning={"effort": "none"},
        max_output_tokens=16,
    )
    u = resp.usage
    reasoning = u.output_tokens_details.reasoning_tokens if u.output_tokens_details else 0
    return resp.output_text, u.output_tokens, reasoning


def call_gemini(model: str) -> tuple[str, int, int]:
    """Returns (text, output_tokens, thinking_tokens)."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    resp = client.models.generate_content(
        model=model,
        contents=PROMPT,
        config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_level=types.ThinkingLevel.MINIMAL),
        ),
    )
    u = resp.usage_metadata
    return resp.text, u.candidates_token_count or 0, u.thoughts_token_count or 0


def main() -> None:
    for model, provider in MODELS.items():
        start = time.perf_counter()
        try:
            text, out_tok, reason_tok = (call_openai if provider == "openai" else call_gemini)(model)
            ms = (time.perf_counter() - start) * 1000
            flag = "reasoning OFF" if reason_tok == 0 else f"WARNING: {reason_tok} reasoning tokens"
            print(f"[OK]   {model:<18} {ms:6.0f} ms  output={out_tok:<3} {flag:<26} -> {(text or '').strip()!r}")
        except Exception as e:  # noqa: BLE001 - surface any failure plainly
            print(f"[FAIL] {model:<18} {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
