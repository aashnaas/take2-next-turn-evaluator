"""Model comparison report from two all-cases evaluation runs (v1 and final prompt).

    python -m evaluator.model_report runs/eval_v1_all_<stamp>.json runs/eval_final_all_<stamp>.json

Writes docs/model_comparison_<timestamp>.md (never overwritten).
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
from collections import Counter
from datetime import datetime

from .data import ROOT
from .judge import DIMENSIONS
from .models import MODELS

QUOTE_CASES = ["02", "03", "08", "09", "13", "14"]


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% confidence interval for a pass rate (Wilson score interval)."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def turns(run: dict, model: str, held_out: bool | None = None) -> list[dict]:
    return [r for c in run["cases"] if held_out is None or c["held_out"] == held_out
            for r in c["results"] if r["model"] == model]


def pct(x: float) -> str:
    return f"{x:.0%}"


def md(t: str) -> str:
    return (t or "").replace("|", "\\|").replace("\n", " ")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("v1")
    ap.add_argument("final")
    args = ap.parse_args()
    a = json.loads((ROOT / args.v1).read_text())
    b = json.loads((ROOT / args.final).read_text())
    models = b["models"]
    label = lambda m: MODELS[m].label  # noqa: E731
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    L = [f"# Model comparison: {', '.join(label(m) for m in models)}", "",
         f"Generated {stamp}. All 14 cases (11 tuning + 3 held-out), N={b['n']} samples per case per model, "
         f"judge `judge/prompt_{b['judge_prompt_version']}.md` (GPT-5.4 Mini) × {b['votes']} votes. "
         f"v1 run `{args.v1}` (prompt text {a.get('prompt_sha')}), final run `{args.final}` (prompt text {b.get('prompt_sha')}).", ""]

    # 1. pass rates
    L += ["## 1. Pass rate, v1 vs final prompt", "",
          "| Model | v1 | Final | 95% CI (final) | Change | Final, tuning cases | Final, held-out |",
          "|---|---|---|---|---|---|---|"]
    finals = {}
    for m in models:
        ta, tb = turns(a, m), turns(b, m)
        ka, kb = sum(r["verdict"]["passed"] for r in ta), sum(r["verdict"]["passed"] for r in tb)
        lo, hi = wilson(kb, len(tb))
        tt, th = turns(b, m, False), turns(b, m, True)
        finals[m] = kb / len(tb)
        L.append(f"| {label(m)} | {ka}/{len(ta)} ({pct(ka / len(ta))}) | **{kb}/{len(tb)} ({pct(kb / len(tb))})** | "
                 f"{pct(lo)}-{pct(hi)} | {(kb - ka) / len(tb) * 100:+.0f} pts | "
                 f"{sum(r['verdict']['passed'] for r in tt)}/{len(tt)} | {sum(r['verdict']['passed'] for r in th)}/{len(th)} |")
    v1r = {m: sum(r["verdict"]["passed"] for r in turns(a, m)) / len(turns(a, m)) for m in models}
    L += ["", f"Gap between best and worst model: v1 {(max(v1r.values()) - min(v1r.values())) * 100:.0f} pts, "
          f"final {(max(finals.values()) - min(finals.values())) * 100:.0f} pts.", ""]

    # 2. dimensions
    L += ["## 2. Mean dimension scores (1-3), v1 → final", "", "| Model | " + " | ".join(DIMENSIONS) + " |",
          "|---|" + "---|" * len(DIMENSIONS)]
    for m in models:
        cells = []
        for d in DIMENSIONS:
            def mean(run):
                v = [r["judgment"]["scores"][d] for r in turns(run, m)
                     if r["judgment"] and r["judgment"]["scores"].get(d) is not None]
                return statistics.mean(v) if v else float("nan")
            cells.append(f"{mean(a):.2f} → **{mean(b):.2f}**")
        L.append(f"| {label(m)} | " + " | ".join(cells) + " |")
    L += ["", "Share of final-prompt turns scoring 1 (fail) on each dimension:", "",
          "| Model | " + " | ".join(DIMENSIONS) + " |", "|---|" + "---|" * len(DIMENSIONS)]
    for m in models:
        tb = turns(b, m)
        L.append(f"| {label(m)} | " + " | ".join(
            pct(sum(1 for r in tb if r["judgment"] and r["judgment"]["scores"].get(d) == 1) / len(tb)) for d in DIMENSIONS) + " |")

    # 3. consistency
    L += ["", "## 3. Consistency across the 5 samples (final prompt)", "",
          "| Model | Cases 5/5 | Cases mixed (1-4/5) | Cases 0/5 | Mean pass rate per case ± SD |", "|---|---|---|---|---|"]
    for m in models:
        ks = [sum(r["verdict"]["passed"] for r in c["results"] if r["model"] == m) for c in b["cases"]]
        L.append(f"| {label(m)} | {sum(k == b['n'] for k in ks)} | {sum(0 < k < b['n'] for k in ks)} | {sum(k == 0 for k in ks)} | "
                 f"{statistics.mean(ks) / b['n']:.0%} ± {statistics.pstdev(ks) / b['n']:.0%} |")
    L += ["", "### Pass rate by case (final prompt; v1 in brackets)", "",
          "| Case | " + " | ".join(label(m) for m in models) + " |", "|---|" + "---|" * len(models)]
    ca = {c["case"]: c for c in a["cases"]}
    for c in b["cases"]:
        cells = []
        for m in models:
            kb = sum(r["verdict"]["passed"] for r in c["results"] if r["model"] == m)
            ka = sum(r["verdict"]["passed"] for r in ca[c["case"]]["results"] if r["model"] == m)
            cells.append(f"{kb}/5 ({ka}/5)")
        L.append(f"| {c['case']} · {md(c['title'])}{' (held out)' if c['held_out'] else ''} | " + " | ".join(cells) + " |")

    # 4. latency and size
    L += ["", "## 4. Latency and turn length (final prompt)", "",
          "| Model | First token, median | First token, p90 | Total, median | Total, p90 | Words per turn, median | Output tokens, median |",
          "|---|---|---|---|---|---|---|"]
    for m in models:
        tb = [r for r in turns(b, m) if r["total_ms"]]
        ft = sorted(r["ttft_ms"] for r in tb if r["ttft_ms"])
        tot = sorted(r["total_ms"] for r in tb)
        p90 = lambda xs: xs[int(0.9 * (len(xs) - 1))]  # noqa: E731
        L.append(f"| {label(m)} | {statistics.median(ft):.0f} ms | {p90(ft):.0f} ms | {statistics.median(tot):.0f} ms | "
                 f"{p90(tot):.0f} ms | {statistics.median(len(r['text'].split()) for r in tb):.0f} | "
                 f"{statistics.median(r['output_tokens'] for r in tb):.0f} |")
    versions = {m: sorted({r.get('model_version') for r in turns(b, m) if r.get('model_version')}) for m in models}
    L += ["", "Model versions reported by the APIs: " + "; ".join(f"{label(m)} = {', '.join(v)}" for m, v in versions.items()), ""]

    # 5. failure types
    L += ["## 5. How each model fails (final prompt)", ""]
    for m in models:
        tb = [r for r in turns(b, m) if not r["verdict"]["passed"]]
        reasons = Counter(fr for r in tb for fr in r["verdict"]["fail_reasons"])
        L += [f"**{label(m)}** ({len(tb)} failing turns): " + ", ".join(f"{k} ({v})" for k, v in reasons.most_common(6)), ""]
        by_case = {}
        for c in b["cases"]:
            for r in c["results"]:
                if r["model"] == m and not r["verdict"]["passed"]:
                    by_case.setdefault(c["case"], (c["title"], r))
        for cid, (title, r) in list(by_case.items())[:4]:
            L.append(f"- Case {cid} ({md(title)}): “{md(r['text'])}” — {', '.join(r['verdict']['fail_reasons'])}")
        L.append("")

    # 6. side by side
    L += ["## 6. Side by side: the same moment, three models (final prompt, sample 1)", ""]
    cb = {c["case"]: c for c in b["cases"]}
    for cid in QUOTE_CASES:
        c = cb[cid]
        L += [f"### Case {cid} · {c['title']}", "", "| Model | Turn | Verdict |", "|---|---|---|"]
        for m in models:
            r = next(r for r in c["results"] if r["model"] == m)
            v = "pass" if r["verdict"]["passed"] else "fail: " + ", ".join(r["verdict"]["fail_reasons"])
            L.append(f"| {label(m)} | “{md(r['text'])}” | {md(v)} |")
        L.append("")

    L += ["## 7. v1 vs final, same case (case 02, sample 1)", "", "| Model | v1 | Final |", "|---|---|---|"]
    for m in models:
        r1 = next(r for r in ca["02"]["results"] if r["model"] == m)
        r2 = next(r for r in cb["02"]["results"] if r["model"] == m)
        L.append(f"| {label(m)} | “{md(r1['text'])}” ({'pass' if r1['verdict']['passed'] else 'fail'}) | "
                 f"“{md(r2['text'])}” ({'pass' if r2['verdict']['passed'] else 'fail'}) |")

    out = ROOT / "docs" / f"model_comparison_{stamp}.md"
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L[:60]))
    print(f"\nReport: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
