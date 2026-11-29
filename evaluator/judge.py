"""LLM judge: scores one generated turn against a case's answer key, and the pass/fail rule.

The judge is GPT-5.4 Mini at temperature 0 with reasoning off. It sees the transcript,
the case's answer key (note + must_not) and the turn, but never which model wrote it.
Its rubric lives in judge/prompt_<version>.md; every judgment records that version.
"""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field

from .data import ROOT, Case
from .models import _client, _retry_wait, MAX_ATTEMPTS

JUDGE_MODEL = "gpt-5.4-mini"
JUDGE_PROMPT_VERSION = "v3"  # frozen 2026-11-28 (docs/process/PLAN.md section 10)
ACK_QUOTE_VERSIONS = {"v2"}  # judge prompt versions whose schema includes ack_quote
DIMENSIONS = ["right_action", "specific_ack", "spoken_delivery", "grounded"]


def judge_prompt(version: str = JUDGE_PROMPT_VERSION) -> str:
    return (ROOT / "judge" / f"prompt_{version}.md").read_text()


@dataclass
class Judgment:
    scores: dict[str, int | None] = field(default_factory=dict)
    reasons: dict[str, str] = field(default_factory=dict)
    ack_quote: str | None = None  # the TURN's words that acknowledge the candidate (prompt v2+)
    must_not_violated: list[str] = field(default_factory=list)
    judge_model: str = JUDGE_MODEL
    judge_prompt_version: str = JUDGE_PROMPT_VERSION
    error: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def _schema(must_not: list[str], with_ack_quote: bool) -> dict:
    """Strict JSON schema. Structured outputs generate fields in schema order, so the
    property order here is what makes the judge explain before it scores:
    reasons (one per dimension) -> ack_quote -> scores -> must_not_violated.

    ack_quote is only in the schema for judge prompt v2+, so v1 results stay reproducible.
    must_not items are returned by number (1-based) so they map back exactly; the item
    text itself can't be an enum because strict mode rejects quotes in enum strings."""
    score = {"anyOf": [{"type": "integer", "enum": [1, 2, 3]}, {"type": "null"}]}
    reason = {"type": "string"}
    properties = {
        "reasons": {
            "type": "object", "additionalProperties": False,
            "required": DIMENSIONS, "properties": {d: reason for d in DIMENSIONS},
        },
    }
    if with_ack_quote:
        properties["ack_quote"] = {"anyOf": [{"type": "string"}, {"type": "null"}]}
    properties["scores"] = {
        "type": "object", "additionalProperties": False,
        "required": DIMENSIONS, "properties": {d: score for d in DIMENSIONS},
    }
    properties["must_not_violated"] = {
        "type": "array", "items": {"type": "integer", "enum": list(range(1, len(must_not) + 1))},
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "required": list(properties),  # same order as properties
        "properties": properties,
    }


def _materials(case: Case, turn: str) -> str:
    transcript = "\n".join(
        f"{'Riley' if t['role'] == 'agent' else 'Candidate'}: {t['utterance']}" for t in case.transcript
    )
    must_not = "\n".join(f"{i}. {m}" for i, m in enumerate(case.key["must_not"], start=1))
    note = " ".join(case.key["note"].split())
    return f"TRANSCRIPT:\n{transcript}\n\nNOTE:\n{note}\n\nMUST_NOT:\n{must_not}\n\nTURN:\n{turn}"


def judge_turn(case: Case, turn: str, version: str = JUDGE_PROMPT_VERSION) -> Judgment:
    """Score one turn. Never raises: failures land in Judgment.error."""
    import json

    j = Judgment(judge_prompt_version=version)
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            resp = _client("openai").responses.create(
                model=JUDGE_MODEL,
                instructions=judge_prompt(version),
                input=_materials(case, turn),
                reasoning={"effort": "none"},
                temperature=0,
                max_output_tokens=800,
                text={"format": {"type": "json_schema", "name": "judgment", "strict": True,
                                 "schema": _schema(case.key["must_not"], with_ack_quote=version in ACK_QUOTE_VERSIONS)}},
            )
            out = json.loads(resp.output_text)
            items = case.key["must_not"]
            j.scores, j.reasons = out["scores"], out["reasons"]
            j.ack_quote = out.get("ack_quote")
            j.must_not_violated = [items[i - 1] for i in sorted(set(out["must_not_violated"]))]
            j.error = None
            return j
        except Exception as exc:  # noqa: BLE001
            j.error = f"{type(exc).__name__}: {exc}"
            wait = _retry_wait(exc, attempt)
            if attempt == MAX_ATTEMPTS or wait is None:
                return j
            time.sleep(wait)
    return j


def verdict(checks: list[dict], judgment: Judgment | dict) -> dict:
    """docs/process/PLAN.md section 5: a turn fails if any automated check fails, any must_not is
    violated, or any dimension scores 1. Returns {"passed": bool, "fail_reasons": [...]}."""
    jd = judgment.to_dict() if isinstance(judgment, Judgment) else judgment
    reasons = [f"check:{c['name']}" for c in checks if not c["passed"]]
    if jd.get("error"):
        reasons.append("judge_error")
    reasons += [f"must_not:{m}" for m in jd.get("must_not_violated", [])]
    reasons += [f"{d}=1" for d, s in jd.get("scores", {}).items() if s == 1]
    return {"passed": not reasons, "fail_reasons": reasons}
