"""Hand-judged pairs: build a blind sheet of turn pairs to judge, then turn the
filled sheet into a report table.

    python -m evaluator.pairs build            # writes docs/judgments/pairs.csv (+ pairs_key.csv)
    python -m evaluator.pairs report           # writes docs/judgments/pairs.md

The sheet is blind: it shows two turns as A and B with no model names. Which model
wrote each turn is kept in pairs_key.csv and only joined back in by `report`.
Held-out cases are never included, so you don't see their outputs while tuning.
"""
from __future__ import annotations

import argparse
import csv
import difflib
import itertools
import json
import random
from collections import Counter, defaultdict

from .data import ROOT, load_cases
from .models import MODELS

OUT_DIR = ROOT / "docs" / "judgments"
SHEET = OUT_DIR / "pairs.csv"
KEY = OUT_DIR / "pairs_key.csv"
REPORT = OUT_DIR / "pairs.md"

SHEET_COLS = ["pair_id", "case", "moment", "riley_asked", "candidate_said", "turn_a", "turn_b", "better", "why"]
KEY_COLS = ["pair_id", "model_a", "model_b", "run_a", "run_b"]


def _collect_turns(prompt_name: str) -> dict[str, list[dict]]:
    """{case_id: [{text, model, run}, ...]} with duplicate texts removed."""
    turns: dict[str, dict[str, dict]] = defaultdict(dict)
    for path in sorted((ROOT / "runs").glob("*.json")):
        run = json.loads(path.read_text())
        if run.get("prompt_name") != prompt_name or not run.get("case_id"):
            continue
        for r in run["results"]:
            if not r["error"] and r["text"]:
                turns[run["case_id"]].setdefault(r["text"], {"text": r["text"], "model": r["model"], "run": path.name})
    return {case: list(t.values()) for case, t in turns.items()}


def _pick_pairs(turns: list[dict], rng: random.Random) -> list[tuple[dict, dict]]:
    """All candidate pairs for one case, best first: cross-model pairs, then the
    most different texts (similar pairs teach us little)."""
    pairs = list(itertools.combinations(turns, 2))
    rng.shuffle(pairs)  # break ties randomly
    return sorted(
        pairs,
        key=lambda p: (
            p[0]["model"] == p[1]["model"],
            difflib.SequenceMatcher(None, p[0]["text"], p[1]["text"]).ratio(),
        ),
    )


def build(prompt_name: str, n_pairs: int, seed: int, force: bool) -> None:
    if SHEET.exists() and not force:
        raise SystemExit(f"{SHEET.relative_to(ROOT)} already exists (it may hold your judgments). Use --force to overwrite.")

    rng = random.Random(seed)
    cases = {c.id: c for c in load_cases() if not c.held_out}
    by_case = {cid: _pick_pairs(t, rng) for cid, t in _collect_turns(prompt_name).items() if cid in cases and len(t) >= 2}
    if not by_case:
        raise SystemExit(f"No saved runs with 2+ distinct turns for prompt {prompt_name!r}.")

    # Round-robin across cases so pairs are spread over as many moments as possible,
    # and avoid showing the same turn in two pairs.
    chosen, used = [], set()
    while len(chosen) < n_pairs and any(by_case.values()):
        for cid in sorted(by_case):
            while by_case[cid]:
                a, b = by_case[cid].pop(0)
                if a["text"] not in used and b["text"] not in used:
                    if rng.random() < 0.5:  # randomize which side each model lands on
                        a, b = b, a
                    chosen.append((cid, a, b))
                    used.update((a["text"], b["text"]))
                    break
            if len(chosen) == n_pairs:
                break

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with SHEET.open("w", newline="") as fs, KEY.open("w", newline="") as fk:
        sheet, key = csv.DictWriter(fs, SHEET_COLS), csv.DictWriter(fk, KEY_COLS)
        sheet.writeheader()
        key.writeheader()
        for i, (cid, a, b) in enumerate(chosen, start=1):
            case = cases[cid]
            pid = f"P{i:02d}"
            sheet.writerow({
                "pair_id": pid,
                "case": cid,
                "moment": case.title,
                "riley_asked": case.transcript[-2]["utterance"] if len(case.transcript) > 1 else "",
                "candidate_said": case.transcript[-1]["utterance"],
                "turn_a": a["text"],
                "turn_b": b["text"],
                "better": "",
                "why": "",
            })
            key.writerow({"pair_id": pid, "model_a": a["model"], "model_b": b["model"], "run_a": a["run"], "run_b": b["run"]})

    spread = Counter(cid for cid, _, _ in chosen)
    print(f"Wrote {len(chosen)} pairs to {SHEET.relative_to(ROOT)} across cases {dict(sorted(spread.items()))}")
    print(f"Model mapping kept separately in {KEY.relative_to(ROOT)} (don't open it until you've judged).")


def _md(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def report() -> None:
    sheet = list(csv.DictReader(SHEET.open()))
    key = {r["pair_id"]: r for r in csv.DictReader(KEY.open())}
    judged = [r for r in sheet if r["better"].strip()]
    bad = [r["pair_id"] for r in judged if r["better"].strip().upper() not in {"A", "B", "TIE"}]
    if bad:
        raise SystemExit(f"'better' must be A, B or tie. Fix: {', '.join(bad)}")

    label = lambda m: MODELS[m].label if m in MODELS else m  # noqa: E731
    lines = [
        "# Hand-judged pairs",
        "",
        f"{len(judged)} of {len(sheet)} pairs judged. Turns were shown blind (A/B, no model names); "
        "model names were joined back in afterwards.",
        "",
        "| Pair | Case | Turn A | Turn B | Better | Why |",
        "|---|---|---|---|---|---|",
    ]
    wins: Counter = Counter()
    for r in sheet:
        k = key[r["pair_id"]]
        pick = r["better"].strip().upper()
        if pick == "A":
            wins[k["model_a"]] += 1
        elif pick == "B":
            wins[k["model_b"]] += 1
        a = f"“{_md(r['turn_a'])}” *({label(k['model_a'])})*"
        b = f"“{_md(r['turn_b'])}” *({label(k['model_b'])})*"
        lines.append(f"| {r['pair_id']} | {r['case']} · {_md(r['moment'])} | {a} | {b} | {pick or '–'} | {_md(r['why'])} |")

    if wins:
        lines += ["", "Wins by model (cross-model and same-model pairs combined): "
                  + ", ".join(f"{label(m)} {c}" for m, c in wins.most_common())]
    REPORT.write_text("\n".join(lines) + "\n")
    print(f"Wrote {REPORT.relative_to(ROOT)} ({len(judged)}/{len(sheet)} judged)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="create the blind judging sheet from saved runs")
    b.add_argument("--prompt", default="v1")
    b.add_argument("--n-pairs", type=int, default=15)
    b.add_argument("--seed", type=int, default=7)
    b.add_argument("--force", action="store_true", help="overwrite an existing sheet")
    sub.add_parser("report", help="turn the filled sheet into a Markdown table")
    args = parser.parse_args()
    if args.cmd == "build":
        build(args.prompt, args.n_pairs, args.seed, args.force)
    else:
        report()


if __name__ == "__main__":
    main()
