"""Before/after comparison of two evaluation runs (e.g. prompt v1 vs v2) for the iteration log.

    python -m evaluator.compare_evals runs/eval_v1_tuning_<stamp>.json runs/eval_v2_tuning_<stamp>.json

Writes docs/iterations/compare_<a>_vs_<b>_<timestamp>.md (never overwritten): overall and
per-dimension changes, per-case pass rates with improvements and regressions, and quoted
turns before and after for every case that changed.
"""
from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter
from datetime import datetime

from .data import ROOT
from .judge import DIMENSIONS
from .models import MODELS

OUT_DIR = ROOT / "docs" / "iterations"


def _load(path: str) -> dict:
    return json.loads((ROOT / path).read_text())


def _by_case(run: dict) -> dict:
    return {c["case"]: c for c in run["cases"]}


def _rate(results: list[dict], model: str) -> tuple[int, int]:
    rs = [r for r in results if r["model"] == model]
    return sum(r["verdict"]["passed"] for r in rs), len(rs)


def _dim_mean(run: dict, model: str, d: str) -> float | None:
    vals = [r["judgment"]["scores"][d] for c in run["cases"] for r in c["results"]
            if r["model"] == model and r["judgment"] and r["judgment"]["scores"].get(d) is not None]
    return statistics.mean(vals) if vals else None


def _md(t: str) -> str:
    return (t or "").replace("|", "\\|").replace("\n", " ")


def _example(results: list[dict], model: str, passed: bool | None) -> dict | None:
    rs = [r for r in results if r["model"] == model]
    if passed is not None:
        rs = [r for r in rs if r["verdict"]["passed"] == passed] or rs
    return rs[0] if rs else None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before")
    ap.add_argument("after")
    args = ap.parse_args()
    a, b = _load(args.before), _load(args.after)
    models = [m for m in a["models"] if m in b["models"]]
    ca, cb = _by_case(a), _by_case(b)
    cases = [c for c in ca if c in cb]
    label = lambda m: MODELS[m].label  # noqa: E731
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    L = [f"# Prompt {a['prompt']} → {b['prompt']} ({a['set']} cases)", "",
         f"Generated {stamp} · before `{args.before}` · after `{args.after}` · N={b['n']} · "
         f"judge prompt {b['judge_prompt_version']} × {b['votes']} votes", "",
         "## Overall", "", "| Model | Pass rate before | Pass rate after | Change |", "|---|---|---|---|"]
    for m in models:
        pa = [_rate(ca[c]["results"], m) for c in cases]
        pb = [_rate(cb[c]["results"], m) for c in cases]
        ka, na = sum(k for k, _ in pa), sum(n for _, n in pa)
        kb, nb = sum(k for k, _ in pb), sum(n for _, n in pb)
        L.append(f"| {label(m)} | {ka}/{na} ({ka / na:.0%}) | {kb}/{nb} ({kb / nb:.0%}) | {kb - ka:+d} turns |")

    L += ["", "## Mean dimension scores", "", "| Model | " + " | ".join(DIMENSIONS) + " |",
          "|---|" + "---|" * len(DIMENSIONS)]
    for m in models:
        cells = []
        for d in DIMENSIONS:
            x, y = _dim_mean(a, m, d), _dim_mean(b, m, d)
            cells.append(f"{x:.2f} → {y:.2f}" if x is not None and y is not None else "–")
        L.append(f"| {label(m)} | " + " | ".join(cells) + " |")

    L += ["", "## Pass rate by case", "", "| Case | " + " | ".join(label(m) for m in models) + " |",
          "|---|" + "---|" * len(models)]
    changed = []
    for c in cases:
        cells = []
        for m in models:
            ka, na = _rate(ca[c]["results"], m)
            kb, nb = _rate(cb[c]["results"], m)
            mark = " ⬆" if kb > ka else " ⬇ **regression**" if kb < ka else ""
            cells.append(f"{ka}/{na} → {kb}/{nb}{mark}")
            if kb != ka:
                changed.append((c, m, ka, kb))
        L.append(f"| {c} · {_md(cb[c]['title'])} | " + " | ".join(cells) + " |")

    L += ["", "## Failure reasons", ""]
    for m in models:
        fa = Counter(fr for c in cases for r in ca[c]["results"] if r["model"] == m for fr in r["verdict"]["fail_reasons"])
        fb = Counter(fr for c in cases for r in cb[c]["results"] if r["model"] == m for fr in r["verdict"]["fail_reasons"])
        keys = [k for k, _ in (fa + fb).most_common(8)]
        L.append(f"- **{label(m)}:** " + ", ".join(f"{k} {fa[k]} → {fb[k]}" for k in keys))

    L += ["", "## Quoted turns for cases that changed", "",
          "Before: a failing sample if the pass rate rose, a passing one if it fell. After: the opposite. "
          "Full turns for every sample are in each run's report.", ""]
    for c, m, ka, kb in changed:
        up = kb > ka
        before = _example(ca[c]["results"], m, passed=not up)
        after = _example(cb[c]["results"], m, passed=up)
        L += [f"### {c} · {cb[c]['title']} · {label(m)}: {ka}/5 → {kb}/5 {'(improved)' if up else '(regressed)'}", ""]
        for tag, r in (("Before", before), ("After", after)):
            v = r["verdict"]
            L += [f"**{tag}** ({'pass' if v['passed'] else 'fail: ' + ', '.join(v['fail_reasons'])})", "",
                  f"> {_md(r['text'])}", ""]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"compare_{a['prompt']}_vs_{b['prompt']}_{b['set']}_{stamp}.md"
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L[:40]))
    print(f"\nReport: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
