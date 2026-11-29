"""Automated checks (code, no LLM). A turn fails if any check fails.

These only catch clear-cut problems. Wordiness, double questions in one sentence,
and anything that needs judgment are left to the LLM judge. See docs/process/PLAN.md section 4.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass

MAX_WORDS = 60  # raised from 50 on 2026-11-28: correct case 09 turns (ack + requirement + handoff + scripted question) run 51-60 words
_LIST_LINE = re.compile(r"^\s*([-*•]|\d+[.)])\s", re.MULTILINE)


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str

    def to_dict(self) -> dict:
        return asdict(self)


def run_checks(text: str) -> list[CheckResult]:
    words = len(text.split())
    questions = text.count("?")
    formatting = []
    if _LIST_LINE.search(text):
        formatting.append("list item")
    if "**" in text:
        formatting.append("bold (**)")
    if "#" in text:
        formatting.append("heading (#)")

    return [
        CheckResult("one_question", questions <= 1, f"{questions} question marks"),
        CheckResult("max_words", words <= MAX_WORDS, f"{words} words (limit {MAX_WORDS})"),
        CheckResult(
            "no_formatting",
            not formatting,
            ", ".join(formatting) if formatting else "plain spoken text",
        ),
    ]
