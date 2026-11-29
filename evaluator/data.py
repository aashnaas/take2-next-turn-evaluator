"""Load call prompts and test cases from disk, and parse pasted transcripts."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PROMPTS_DIR = ROOT / "prompts"
CASES_DIR = ROOT / "cases"


@dataclass
class Case:
    id: str
    slug: str
    title: str
    held_out: bool
    transcript: list[dict]
    key: dict  # answer key: note, must_not, ... (never sent to the model under test)

    @property
    def label(self) -> str:
        return f"{self.id} · {self.title}" + ("  (held out)" if self.held_out else "")


def list_prompts() -> dict[str, Path]:
    """{"v1": Path(...), ...} sorted by name."""
    return {p.stem: p for p in sorted(PROMPTS_DIR.glob("*.md"))}


def load_prompt(name: str) -> str:
    return list_prompts()[name].read_text()


def parse_transcript(text: str) -> list[dict]:
    """Parse JSONL into turns. Raises ValueError with a line number on bad input."""
    turns = []
    for n, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            turn = json.loads(line)
        except json.JSONDecodeError as e:
            raise ValueError(f"Line {n}: not valid JSON ({e.msg})") from None
        if turn.get("role") not in ("agent", "user") or not isinstance(turn.get("utterance"), str):
            raise ValueError(f'Line {n}: needs "role" ("agent" or "user") and "utterance"')
        turns.append({"role": turn["role"], "utterance": turn["utterance"]})
    if not turns:
        raise ValueError("Transcript is empty")
    if turns[-1]["role"] != "user":
        raise ValueError("Transcript must end on a user turn")
    return turns


def load_cases() -> list[Case]:
    cases = []
    for jsonl in sorted(CASES_DIR.glob("*.jsonl")):
        key = yaml.safe_load(jsonl.with_suffix(".yaml").read_text())
        cases.append(
            Case(
                id=str(key["id"]),
                slug=jsonl.stem,
                title=key["title"],
                held_out=bool(key.get("held_out")),
                transcript=parse_transcript(jsonl.read_text()),
                key=key,
            )
        )
    return cases
