"""Evaluate a call prompt: generate N turns per model per case, judge every turn, report.

    python -m evaluator.evaluate --prompt v1                       # 11 tuning cases, N=5, Gemini + Mini
    python -m evaluator.evaluate --prompt v1 --cases 10,11,12      # held-out cases only
    python -m evaluator.evaluate --prompt v2 --models gemini-3.5-flash,gpt-5.4-mini,gpt-5.4

Each turn is judged `--votes` times by the frozen judge (default 3). The consensus is the
median score per dimension and the must_not items flagged by a majority of votes; the
pass/fail rule (docs/process/PLAN.md section 5) is applied to that consensus.

Writes new files every time (nothing is overwritten):
  - runs/eval_<prompt>_<set>_<timestamp>.json            every turn, check, vote and verdict
  - docs/iterations/eval_<prompt>_<set>_<timestamp>.md   report
  - docs/iterations/index.md                             one line per evaluation, appended
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import statistics
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from .checks import MAX_WORDS, run_checks
from .data import ROOT, load_cases, load_prompt
from .generate import run as generate_run
from .judge import DIMENSIONS, JUDGE_PROMPT_VERSION, judge_turn, verdict
from .models import MODELS

OUT_DIR = ROOT / "docs" / "iterations"


def consensus(votes: list[dict]) -> dict:
    """Combine several judgments of the same turn: median score per dimension (null if most
    votes say null), must_not items flagged by a majority, reasons from the closest vote."""
    ok = [v for v in votes if not v.get("error")]
    if not ok:
        return {"scores": {}, "reasons": {}, "must_not_violated": [], "error": votes[0].get("error")}
    scores = {}
    for d in DIMENSIONS:
        vals = [v["scores"][d] for v in ok if v["scores"].get(d) is not None]
        scores[d] = statistics.median_low(vals) if len(vals) * 2 > len(ok) else None
    flagged = Counter(m for v in ok for m in v["must_not_violated"])
    must_not = [m for m, c in flagged.items() if c * 2 > len(ok)]
    # Reasons: from the vote whose scores are closest to the consensus, so the text matches the numbers.
    closest = min(ok, key=lambda v: sum(v["scores"].get(d) != scores[d] for d in DIMENSIONS))
    return {"scores": scores, "reasons": closest["reasons"], "must_not_violated": must_not, "error": None}


def judge_all(cases_records: list, votes: int) -> None:
    """Judge every successful turn `votes` times, in place."""
    jobs = []
    for case, record in cases_records:
        for r in record["results"]:
            if not r["error"]:
                jobs += [(case, r) for _ in range(votes)]
    with ThreadPoolExecutor(max_workers=8) as pool:
        out = list(pool.map(lambda job: judge_turn(job[0], job[1]["text"]).to_dict(), jobs))
    for (case, r), j in zip(jobs, out):
        r.setdefault("votes", []).append(j)
    for case, record in cases_records:
        for r in record["results"]:
            if r["error"]:
                r["judgment"], r["verdict"] = None, {"passed": False, "fail_reasons": ["generation_error"]}
            else:
                r["judgment"] = consensus(r["votes"])
                r["verdict"] = verdict(r["checks"], r["judgment"])


def _md(t: str) -> str:
    return t.replace("|", "\\|").replace("\n", " ")


def write_report(path, meta: dict, cases_records: list) -> dict:
    models = meta["models"]
    label = lambda m: MODELS[m].label  # noqa: E731
    rows = [(c, r) for c, rec in cases_records for r in rec["results"]]
    L = [f"# Evaluation: prompt {meta['prompt']} · {meta['set']}", "",
         f"Generated {meta['stamp']} · models {', '.join(label(m) for m in models)} · N={meta['n']} per case · "
         f"judge `judge/prompt_{JUDGE_PROMPT_VERSION}.md` × {meta['votes']} votes (consensus: median score, majority must_not) · "
         f"raw `{meta['raw']}`", ""]

    # overall
    summary = {}
    L += ["## Overall", "", "| Model | Pass rate | " + " | ".join(DIMENSIONS) + " | Mixed cases |",
          "|---|---|" + "---|" * len(DIMENSIONS) + "---|"]
    for m in models:
        mine = [r for _, r in rows if r["model"] == m]
        passed = sum(r["verdict"]["passed"] for r in mine)
        dims = []
        for d in DIMENSIONS:
            vals = [r["judgment"]["scores"][d] for r in mine if r["judgment"] and r["judgment"]["scores"].get(d) is not None]
            dims.append(f"{statistics.mean(vals):.2f}" if vals else "–")
        mixed = sum(0 < sum(r["verdict"]["passed"] for r in rec["results"] if r["model"] == m) < meta["n"]
                    for _, rec in cases_records)
        summary[m] = {"passed": passed, "total": len(mine)}
        L.append(f"| {label(m)} | **{passed}/{len(mine)} ({passed / len(mine):.0%})** | " + " | ".join(dims) + f" | {mixed} |")
    L += ["", "Dimension columns are the mean consensus score (1-3). Mixed cases: cases where the model passed some "
          "but not all N samples (a consistency signal).", ""]

    # per case
    L += ["## Pass rate by case", "", "| Case | " + " | ".join(label(m) for m in models) + " |",
          "|---|" + "---|" * len(models)]
    for case, rec in cases_records:
        cells = []
        for m in models:
            k = sum(r["verdict"]["passed"] for r in rec["results"] if r["model"] == m)
            n = sum(r["model"] == m for r in rec["results"])
            cells.append(f"{k}/{n}")
        L.append(f"| {case.id} · {_md(case.title)} | " + " | ".join(cells) + " |")

    # failure reasons
    L += ["", "## Most common failure reasons", ""]
    for m in models:
        c = Counter(fr for _, r in rows if r["model"] == m for fr in r["verdict"]["fail_reasons"])
        L.append(f"- **{label(m)}:** " + (", ".join(f"{k} ({v})" for k, v in c.most_common(6)) or "none"))

    # every turn
    L += ["", "## All turns", ""]
    for case, rec in cases_records:
        L += [f"### {case.id} · {case.title}", "", f"Candidate: “{_md(case.transcript[-1]['utterance'])}”", ""]
        for r in rec["results"]:
            v = r["verdict"]
            s = r["judgment"]["scores"] if r["judgment"] else {}
            status = "✅ pass" if v["passed"] else "❌ fail"
            scores = " ".join(f"{d.split('_')[0][:5]}={s.get(d)}" for d in DIMENSIONS) if s else ""
            L.append(f"- **{label(r['model'])} #{r['sample']}** {status} · {scores}"
                     + (f" · {', '.join(v['fail_reasons'])}" if not v["passed"] else ""))
            L.append(f"  > {_md(r['text'] or r.get('error') or '')}")
            if r["judgment"] and r["judgment"].get("reasons"):
                votes = r.get("votes", [])
                spread = {d: sorted({v["scores"].get(d) for v in votes if not v.get("error")}, key=str) for d in DIMENSIONS}
                L.append("")
                L.append("  <details><summary>Judge reasons</summary>")
                L.append("")
                for d in DIMENSIONS:
                    L.append(f"  - **{d}** = {s.get(d)} (votes: {', '.join(map(str, spread[d]))}): {_md(r['judgment']['reasons'][d])}")
                if r["judgment"]["must_not_violated"]:
                    L.append(f"  - **must_not violated:** {'; '.join(r['judgment']['must_not_violated'])}")
                L.append("")
                L.append("  </details>")
                L.append("")
        L.append("")
    path.write_text("\n".join(L) + "\n")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prompt", default="v1")
    ap.add_argument("--cases", help="comma-separated case ids (default: all tuning cases)")
    ap.add_argument("--all-cases", action="store_true", help="all 14 cases, tuning and held-out (final model comparison)")
    ap.add_argument("--models", default="gemini-3.5-flash,gpt-5.4-mini")
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--votes", type=int, default=3)
    ap.add_argument("--report-from", help="write a new report from a saved eval JSON (no API calls)")
    ap.add_argument("--rescore", help="re-apply the current automated checks to a saved eval JSON, reusing its judge votes; "
                                      "writes a new raw file, report and index line (no API calls)")
    args = ap.parse_args()

    if args.rescore:
        saved = json.loads((ROOT / args.rescore).read_text())
        by_id = {c.id: c for c in load_cases()}
        for c in saved["cases"]:
            for r in c["results"]:
                if not r["error"]:
                    r["checks"] = [x.to_dict() for x in run_checks(r["text"])]
                    r["checks_passed"] = all(x["passed"] for x in r["checks"])
                    r["judgment"] = consensus(r["votes"])
                    r["verdict"] = verdict(r["checks"], r["judgment"])
        saved["rescored_from"], saved["max_words"] = args.rescore, MAX_WORDS
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        base = pathlib.Path(args.rescore).stem
        raw = ROOT / "runs" / f"{base}_w{MAX_WORDS}.json"
        raw.write_text(json.dumps(saved, indent=2))
        cr = [(by_id[c["case"]], {"results": c["results"]}) for c in saved["cases"]]
        label = f"{saved['prompt']} (text {saved.get('prompt_sha', '?')})"
        meta = {"prompt": label, "set": saved["set"], "models": saved["models"], "n": saved["n"], "votes": saved["votes"],
                "stamp": stamp, "raw": raw.relative_to(ROOT)}
        out = OUT_DIR / f"{base}_w{MAX_WORDS}.md"  # named after the source run, so re-scores can't collide
        summary = write_report(out, meta, cr)
        with (OUT_DIR / "index.md").open("a") as f:
            rates = "; ".join(f"{MODELS[m].label} {s['passed']}/{s['total']}" for m, s in summary.items())
            f.write(f"| {stamp} | {label} | {saved['set']} | {saved['n']} | {saved['votes']} | {rates} "
                    f"(re-scored from `{base}`, word limit {MAX_WORDS}) | `{out.name}` |\n")
        print(f"{base}: " + rates)
        return

    if args.report_from:
        saved = json.loads((ROOT / args.report_from).read_text())
        by_id = {c.id: c for c in load_cases()}
        cr = [(by_id[c["case"]], {"results": c["results"]}) for c in saved["cases"]]
        for _, rec in cr:  # recompute consensus with the current rule (reasons from the closest vote)
            for r in rec["results"]:
                if not r["error"]:
                    r["judgment"] = consensus(r["votes"])
                    r["verdict"] = verdict(r["checks"], r["judgment"])
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        meta = {"prompt": saved["prompt"], "set": saved["set"], "models": saved["models"], "n": saved["n"],
                "votes": saved["votes"], "stamp": stamp, "raw": args.report_from}
        out = OUT_DIR / f"{pathlib.Path(args.report_from).stem}_report_{stamp}.md"
        write_report(out, meta, cr)
        print(f"Report: {out.relative_to(ROOT)}")
        return

    all_cases = load_cases()
    if args.all_cases:
        cases, set_name = all_cases, "all"
    elif args.cases:
        ids = [c.strip() for c in args.cases.split(",")]
        cases = [c for c in all_cases if c.id in ids]
        held = [c.id for c in cases if c.held_out]
        set_name = "held-out" if held and len(held) == len(cases) else "custom"
    else:
        cases, set_name = [c for c in all_cases if not c.held_out], "tuning"
    models = [m.strip() for m in args.models.split(",")]
    assert all(m in MODELS for m in models), models

    prompt_text = load_prompt(args.prompt)
    prompt_sha = hashlib.sha1(prompt_text.encode()).hexdigest()[:8]  # catches edits to a prompt file between runs
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    print(f"Generating: prompt {args.prompt}, {len(cases)} cases × {len(models)} models × N={args.n}", flush=True)
    cases_records = []
    for case in cases:
        rec = generate_run(prompt_text, case.transcript, models, args.n, prompt_name=args.prompt, case_id=case.id)
        errs = sum(bool(r["error"]) for r in rec["results"])
        print(f"  case {case.id}: {len(rec['results']) - errs} turns" + (f", {errs} errors" if errs else ""), flush=True)
        cases_records.append((case, rec))
    print(f"Judging × {args.votes} votes…", flush=True)
    judge_all(cases_records, args.votes)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw = ROOT / "runs" / f"eval_{args.prompt}_{set_name}_{stamp}.json"
    raw.write_text(json.dumps({
        "prompt": args.prompt, "prompt_sha": prompt_sha, "prompt_text": prompt_text, "set": set_name, "models": models, "n": args.n,
        "votes": args.votes, "judge_prompt_version": JUDGE_PROMPT_VERSION, "stamp": stamp, "max_words": MAX_WORDS,
        "cases": [{"case": c.id, "title": c.title, "held_out": c.held_out, "results": rec["results"]} for c, rec in cases_records],
    }, indent=2))
    meta = {"prompt": f"{args.prompt} (text {prompt_sha})", "set": set_name, "models": models, "n": args.n, "votes": args.votes,
            "stamp": stamp, "raw": raw.relative_to(ROOT)}
    report = OUT_DIR / f"eval_{args.prompt}_{set_name}_{stamp}.md"
    summary = write_report(report, meta, cases_records)

    index = OUT_DIR / "index.md"
    if not index.exists():
        index.write_text("# Evaluations\n\nOne line per evaluation. Reports are never overwritten.\n\n"
                         "| Generated | Prompt | Cases | N | Votes | Pass rate by model | Report |\n|---|---|---|---|---|---|---|\n")
    with index.open("a") as f:
        rates = "; ".join(f"{MODELS[m].label} {s['passed']}/{s['total']}" for m, s in summary.items())
        f.write(f"| {stamp} | {args.prompt} (text {prompt_sha}) | {set_name} | {args.n} | {args.votes} | {rates} | `{report.name}` |\n")
    for m, s in summary.items():
        print(f"{MODELS[m].label}: {s['passed']}/{s['total']} pass ({s['passed'] / s['total']:.0%})")
    print(f"Report: {report.relative_to(ROOT)}\nRaw:    {raw.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
