"""Compare the judge's verdicts with the hand labels on the v1 pairs.

    python -m evaluator.compare_hand                      # judge prompt v1
    python -m evaluator.compare_hand --judge-version v2 --run r1
    python -m evaluator.compare_hand --judge-version v3 --rerender   # new report from the latest saved judgments, current labels, no API calls

Reads docs/judgments/pairs_v1_labels.csv (hand labels), judges every turn, applies the
pass/fail rule, and writes NEW files every time (nothing is overwritten):
  - docs/judgments/judge_<version>_vs_hand_<timestamp>.md   agreement report
  - runs/judge_<version>_vs_hand_<timestamp>.json           every judgment, raw (judge runs only)
  - docs/judgments/judge_runs.md                            one line per report, appended
"""
from __future__ import annotations

import argparse
import csv
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from .checks import run_checks
from .data import ROOT, load_cases
from .judge import DIMENSIONS, JUDGE_PROMPT_VERSION, judge_turn, verdict

LABELS = ROOT / "docs" / "judgments" / "pairs_v1_labels.csv"


def _turns() -> tuple[list[dict], list[dict]]:
    """Expand the pairs sheet into one record per turn, plus the pair rows."""
    pairs = list(csv.DictReader(LABELS.open()))
    turns = []
    for p in pairs:
        for side in ("A", "B"):
            turns.append({
                "pair_id": p["pair_id"], "side": side, "case": p["case"],
                "model": p[f"model_{side}"], "text": p[f"turn_{side}"],
                "human_pass": p[f"{side}_pass"].strip().lower() == "pass",
            })
    return turns, pairs


def _kappa(rows: list[tuple[bool, bool]]) -> float | None:
    n = len(rows)
    if not n:
        return None
    po = sum(h == j for h, j in rows) / n
    ph, pj = sum(h for h, _ in rows) / n, sum(j for _, j in rows) / n
    pe = ph * pj + (1 - ph) * (1 - pj)
    return None if pe == 1 else (po - pe) / (1 - pe)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--judge-version", default=JUDGE_PROMPT_VERSION)
    ap.add_argument("--run", default="", help="label for repeat runs, e.g. r1 (added to output file names)")
    ap.add_argument("--rerender", action="store_true",
                    help="new report from saved judgments (latest for this version, or --raw) against current labels; no judge calls")
    ap.add_argument("--raw", help="with --rerender: the raw judgments file to use")
    args = ap.parse_args()
    v = args.judge_version
    tag = f"{v}_{args.run}" if args.run else v
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    if args.rerender:
        if args.raw:
            raw = ROOT / args.raw
        else:
            found = sorted((ROOT / "runs").glob(f"judge_{tag}_vs_hand*.json"), key=lambda f: f.stat().st_mtime)
            if not found:
                raise SystemExit(f"No saved judgments for {tag}")
            raw = found[-1]
        # Reuse the saved judgments (the raw file is never modified), compared against current labels.
        scored = json.loads(raw.read_text())
        current = {(t["pair_id"], t["side"]): t["human_pass"] for t in _turns()[0]}
        for t in scored:
            t["human_pass"] = current[(t["pair_id"], t["side"])]
    else:
        raw = ROOT / "runs" / f"judge_{tag}_vs_hand_{stamp}.json"
        cases = {c.id: c for c in load_cases()}
        turns, _ = _turns()

        def score(t: dict) -> dict:
            checks = [c.to_dict() for c in run_checks(t["text"])]
            j = judge_turn(cases[t["case"]], t["text"], version=v).to_dict()
            return {**t, "checks": checks, "judgment": j, "verdict": verdict(checks, j)}

        with ThreadPoolExecutor(max_workers=8) as pool:
            scored = list(pool.map(score, turns))
        raw.write_text(json.dumps(scored, indent=2))
    n_pairs = len({t["pair_id"] for t in scored})

    errors = [t for t in scored if t["judgment"]["error"]]
    ok = [t for t in scored if not t["judgment"]["error"]]
    agree = [(t["human_pass"], t["verdict"]["passed"]) for t in ok]
    tp = sum(h and j for h, j in agree)
    tn = sum(not h and not j for h, j in agree)
    too_strict = [t for t in ok if t["human_pass"] and not t["verdict"]["passed"]]
    too_lenient = [t for t in ok if not t["human_pass"] and t["verdict"]["passed"]]
    kappa = _kappa(agree)

    # ---- report
    n_revised = sum("hand-revised" in r["label_source"] for r in csv.DictReader(LABELS.open()))
    L = [f"# Judge (prompt {v}) vs hand labels: v1 pairs", "",
         f"Generated {stamp} · {'re-scored saved judgments' if args.rerender else 'new judge run'} "
         f"from `{raw.relative_to(ROOT)}` · labels as of now ({n_revised} pairs with post-judge revisions)", "",
         f"Judge: GPT-5.4 Mini, temperature 0, judge prompt `judge/prompt_{v}.md`. "
         f"Hand labels: `{LABELS.relative_to(ROOT)}` (frozen). {len(scored)} turns from {n_pairs} pairs.",
         "", "These are the labels the judge prompt is developed against, so agreement here is optimistic. "
         "The fresh calibration set is the real test.", "",
         "## Pass/fail agreement", "",
         f"**{tp + tn}/{len(agree)} agree ({(tp + tn) / len(agree):.0%})**, Cohen's kappa "
         f"{kappa:.2f}" if kappa is not None else "", "",
         "| | Judge: pass | Judge: fail |", "|---|---|---|",
         f"| **Hand: pass** | {tp} | {len(too_strict)} (judge too strict) |",
         f"| **Hand: fail** | {len(too_lenient)} (judge too lenient) | {tn} |", ""]
    if errors:
        L += [f"Judge errors (excluded): {len(errors)}", ""]
    for model in sorted({t["model"] for t in ok}):
        m = [t for t in ok if t["model"] == model]
        L.append(f"- {model}: hand {sum(t['human_pass'] for t in m)}/{len(m)} pass, "
                 f"judge {sum(t['verdict']['passed'] for t in m)}/{len(m)} pass, "
                 f"agree {sum(t['human_pass'] == t['verdict']['passed'] for t in m)}/{len(m)}")
    L += ["", "## Mean dimension scores (judge)", "", "| Model | " + " | ".join(DIMENSIONS) + " |",
          "|---|" + "---|" * len(DIMENSIONS)]
    for model in sorted({t["model"] for t in ok}):
        m = [t for t in ok if t["model"] == model]
        cells = []
        for d in DIMENSIONS:
            vals = [t["judgment"]["scores"][d] for t in m if t["judgment"]["scores"][d] is not None]
            cells.append(f"{sum(vals) / len(vals):.2f}" if vals else "–")
        L.append(f"| {model} | " + " | ".join(cells) + " |")

    def block(title: str, items: list[dict]) -> list[str]:
        out = ["", f"## {title} ({len(items)})", ""]
        for t in sorted(items, key=lambda t: (t["case"], t["pair_id"])):
            j = t["judgment"]
            out += [f"**Pair {t['pair_id']}{t['side']} · case {t['case']} · {t['model']}**", "",
                    f"> {t['text']}", "",
                    f"- Hand: {'pass' if t['human_pass'] else 'fail'} · Judge: "
                    f"{'pass' if t['verdict']['passed'] else 'fail'} ({', '.join(t['verdict']['fail_reasons']) or 'no failures'})",
                    "- Scores: " + ", ".join(f"{d}={j['scores'][d]}" for d in DIMENSIONS)]
            if "ack_quote" in j and j.get("judge_prompt_version") != "v1":
                out.append(f"- ack_quote: {j['ack_quote']!r}")
            out += [f"- {d}: {j['reasons'][d]}" for d in DIMENSIONS]
            out.append("")
        return out

    L += block("Disagreements: hand pass, judge fail", too_strict)
    L += block("Disagreements: hand fail, judge pass", too_lenient)

    report = ROOT / "docs" / "judgments" / f"judge_{tag}_vs_hand_{stamp}.md"
    report.write_text("\n".join(L) + "\n")
    index = ROOT / "docs" / "judgments" / "judge_runs.md"
    if not index.exists():
        index.write_text("# Judge runs\n\nOne line per report. Reports are never overwritten.\n\n"
                         "| Generated | Judge prompt | Kind | Agreement | Kappa | Too strict | Too lenient | Report | Judgments |\n"
                         "|---|---|---|---|---|---|---|---|---|\n")
    with index.open("a") as f:
        f.write(f"| {stamp} | {tag} | {'re-score' if args.rerender else 'judge run'} | {tp + tn}/{len(agree)} "
                f"({(tp + tn) / len(agree):.0%}) | {kappa:.2f} | {len(too_strict)} | {len(too_lenient)} | "
                f"`{report.name}` | `{raw.relative_to(ROOT)}` |\n")
    print(f"Agreement {tp + tn}/{len(agree)} ({(tp + tn) / len(agree):.0%}), kappa {kappa:.2f}; "
          f"too strict {len(too_strict)}, too lenient {len(too_lenient)}, errors {len(errors)}")
    print(f"Report: {report.relative_to(ROOT)}\nRaw:    {raw.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
