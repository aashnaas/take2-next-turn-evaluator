"""Generate N next turns per model for one prompt + transcript, run checks, save the run.

CLI:
    python -m evaluator.generate --prompt v1 --case 02 --models gemini-3.5-flash,gpt-5.4-mini --n 3
    python -m evaluator.generate --prompt v1 --all --n 5          # every tuning case
    python -m evaluator.generate --prompt v1 --all --include-held-out --n 5
    python -m evaluator.generate --prompt v1 --all --n 1 --sheet docs/judgments/v1_review.csv
"""
from __future__ import annotations

import argparse
import csv
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Callable

from .checks import run_checks
from .data import ROOT, load_cases, load_prompt
from .models import MODELS, generate_turn

RUNS_DIR = ROOT / "runs"


def run(
    prompt_text: str,
    transcript: list[dict],
    model_keys: list[str],
    n: int,
    *,
    prompt_name: str | None = None,
    case_id: str | None = None,
    on_result: Callable[[dict], None] | None = None,
    save: bool = True,
) -> dict:
    """Generate n samples for each model in parallel. Returns the run record."""
    jobs = [(m, i) for m in model_keys for i in range(n)]
    results: list[dict] = []

    with ThreadPoolExecutor(max_workers=min(len(jobs), 12)) as pool:
        futures = {pool.submit(generate_turn, m, prompt_text, transcript): (m, i) for m, i in jobs}
        for fut in as_completed(futures):
            model, sample = futures[fut]
            gen = fut.result()
            checks = [c.to_dict() for c in run_checks(gen.text)] if not gen.error else []
            result = {
                "model": model,
                "sample": sample + 1,
                **gen.to_dict(),
                "checks": checks,
                "checks_passed": not gen.error and all(c["passed"] for c in checks),
            }
            results.append(result)
            if on_result:
                on_result(result)

    results.sort(key=lambda r: (model_keys.index(r["model"]), r["sample"]))
    record = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "prompt_name": prompt_name,
        "prompt_text": prompt_text,
        "case_id": case_id,
        "transcript": transcript,
        "models": model_keys,
        "n": n,
        "results": results,
    }
    if save:
        RUNS_DIR.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        path = RUNS_DIR / f"{stamp}_{prompt_name or 'custom'}_{case_id or 'custom'}.json"
        path.write_text(json.dumps(record, indent=2))
        record["path"] = str(path.relative_to(ROOT))
    return record


SHEET_COLS = [
    "case", "moment", "riley_asked", "candidate_said", "model", "sample", "generated_turn",
    "format_checks", "your_rank", "your_comments", "answer_key", "must_not", "run_file",
]


def write_review_sheet(path, cases_and_records: list) -> int:
    """One row per generated turn, grouped by case, with empty columns for a human
    ranking within the case (1 = best) and comments. The answer key comes after the
    input columns so the reader forms a view before reading it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = 0
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, SHEET_COLS)
        w.writeheader()
        for case, record in cases_and_records:
            for r in record["results"]:
                failed = [f"{c['name']} ({c['detail']})" for c in r["checks"] if not c["passed"]]
                w.writerow({
                    "case": case.id,
                    "moment": case.title,
                    "model": MODELS[r["model"]].label,
                    "sample": r["sample"],
                    "riley_asked": case.transcript[-2]["utterance"] if len(case.transcript) > 1 else "",
                    "candidate_said": case.transcript[-1]["utterance"],
                    "generated_turn": r["error"] and f"ERROR: {r['error']}" or r["text"],
                    "format_checks": "error" if r["error"] else ("pass" if not failed else "FAIL: " + "; ".join(failed)),
                    "answer_key": " ".join(case.key["note"].split()),
                    "must_not": "; ".join(case.key["must_not"]),
                    "your_rank": "",
                    "your_comments": "",
                    "run_file": record.get("path", ""),
                })
                rows += 1
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--prompt", default="v1", help="prompt name in prompts/ (default: v1)")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--case", help="case id, e.g. 02")
    target.add_argument("--all", action="store_true", help="run every tuning case")
    parser.add_argument("--include-held-out", action="store_true", help="with --all, also run held-out cases")
    parser.add_argument("--models", default="gemini-3.5-flash,gpt-5.4-mini", help=f"comma-separated: {', '.join(MODELS)}")
    parser.add_argument("--n", type=int, default=3)
    parser.add_argument("--sheet", help="also write a review CSV (one row per turn) to this path")
    parser.add_argument("--force", action="store_true", help="with --sheet, overwrite an existing file")
    args = parser.parse_args()
    sheet = ROOT / args.sheet if args.sheet else None
    if sheet and sheet.exists() and not args.force:
        parser.error(f"{args.sheet} already exists (it may hold your comments). Use --force to overwrite.")

    all_cases = load_cases()
    if args.all:
        cases = [c for c in all_cases if args.include_held_out or not c.held_out]
    else:
        cases = [c for c in all_cases if c.id == args.case]
        if not cases:
            parser.error(f"no case with id {args.case!r}")
    models = [m.strip() for m in args.models.split(",")]
    unknown = [m for m in models if m not in MODELS]
    if unknown:
        parser.error(f"unknown model(s): {unknown}")

    prompt_text = load_prompt(args.prompt)
    done = []
    for case in cases:
        record = run(prompt_text, case.transcript, models, args.n, prompt_name=args.prompt, case_id=case.id)
        _print_record(case, record)
        done.append((case, record))
    if sheet:
        rows = write_review_sheet(sheet, done)
        print(f"\nReview sheet: {sheet.relative_to(ROOT)} ({rows} rows)")


def _print_record(case, record: dict) -> None:
    print(f"\nCase {case.label}\nLast candidate turn: {case.transcript[-1]['utterance']!r}\n")
    for r in record["results"]:
        status = "ERROR" if r["error"] else ("pass " if r["checks_passed"] else "FAIL ")
        timing = f"{r['ttft_ms']:.0f}/{r['total_ms']:.0f} ms" if r["total_ms"] else "-"
        print(f"[{status}] {r['model']:<18} #{r['sample']}  {timing:>13}  {r['error'] or r['text']}")
        for c in r["checks"]:
            if not c["passed"]:
                print(f"           x {c['name']}: {c['detail']}")
    print(f"Saved {record.get('path')}", flush=True)


if __name__ == "__main__":
    main()
