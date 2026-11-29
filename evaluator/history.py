"""Evaluation history: every saved evaluation run, labelled by prompt version.

Builds two views from runs/eval_*.json and prompts/versions.yaml:
  - runs():     one row per saved run or re-score (the raw log)
  - summary():  one row per prompt version on the tuning cases, under the current word limit

    python -m evaluator.history     # writes docs/iterations/summary_<timestamp>.md (for the report)
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import statistics
from datetime import datetime

import yaml

from .checks import MAX_WORDS
from .data import ROOT
from .models import MODELS

WORD_LIMIT_CHANGED = "20261128-145300"  # runs generated before this used the 50-word limit


def versions() -> list[dict]:
    return yaml.safe_load((ROOT / "prompts" / "versions.yaml").read_text())


def _report_for_raw() -> dict[str, str]:
    """Map raw JSON path -> report path, from each report's header line."""
    out = {}
    for md in (ROOT / "docs" / "iterations").glob("eval_*.md"):
        head = md.read_text()[:1500]
        m = re.search(r"raw `([^`]+\.json)`", head)
        if m and (m.group(1) not in out or md.stem == pathlib.Path(m.group(1)).stem):
            out[m.group(1)] = str(md.relative_to(ROOT))  # prefer the report named after its raw file
    return out


def runs() -> list[dict]:
    """Every saved evaluation run (original runs and re-scores), oldest first."""
    labels = {str(v["sha"]): v["label"] for v in versions()}
    reports = _report_for_raw()
    rows = []
    for f in sorted((ROOT / "runs").glob("eval_*.json")):
        d = json.loads(f.read_text())
        sha = hashlib.sha1(d["prompt_text"].encode()).hexdigest()[:8]
        stamp = re.search(r"(\d{8}-\d{6})", f.stem).group(1)
        rescored = bool(d.get("rescored_from"))
        limit = d.get("max_words") or (50 if stamp < WORD_LIMIT_CHANGED else 60)
        rates = {}
        for m in d["models"]:
            rs = [r for c in d["cases"] for r in c["results"] if r["model"] == m]
            rates[m] = (sum(r["verdict"]["passed"] for r in rs), len(rs))
        rel = str(f.relative_to(ROOT))
        rows.append({
            "file": rel, "stamp": stamp, "when": datetime.strptime(stamp, "%Y%m%d-%H%M%S"),
            "version": labels.get(sha, f"? ({d['prompt']})"), "sha": sha, "set": d["set"],
            "word_limit": limit, "kind": "re-score" if rescored else "run", "rates": rates,
            "report": reports.get(rel),
        })
    return rows


def summary(case_set: str = "tuning", word_limit: int = MAX_WORDS) -> list[dict]:
    """One row per prompt version: mean pass rate per model over its runs, under one word limit."""
    rows = [r for r in runs() if r["set"] == case_set and r["word_limit"] == word_limit]
    out = []
    for v in versions():
        mine = [r for r in rows if r["version"] == v["label"]]
        if not mine:
            continue
        rates = {}
        for m in MODELS:
            vals = [r["rates"][m][0] / r["rates"][m][1] for r in mine if m in r["rates"]]
            if vals:
                rates[m] = {"mean": statistics.mean(vals), "min": min(vals), "max": max(vals)}
        latest = max(mine, key=lambda r: r["stamp"])
        out.append({"version": v["label"], "sha": str(v["sha"]), "changed": v["changed"], "final": v.get("final", False),
                    "n_runs": len(mine), "rates": rates, "report": latest["report"]})
    return out


def _cell(x: dict | None) -> str:
    if not x:
        return "–"
    s = f"{x['mean']:.0%}"
    return s + (f" ({x['min']:.0%}–{x['max']:.0%})" if x["max"] - x["min"] >= 0.005 else "")


def main() -> None:
    models = [m for m in MODELS if m != "gpt-5.4"]
    label = lambda m: MODELS[m].label  # noqa: E731
    L = ["# Prompt iteration summary", "",
         f"Tuning cases (11), N=5 per case, word limit {MAX_WORDS}, judge prompt v3 × 3 votes. Where a version ran more "
         "than once, the mean is shown with the range in brackets. Versions are matched to runs by a fingerprint of the "
         "prompt text (`prompts/versions.yaml`); each version's exact text is in `prompts/history/`.", "",
         "| Version | What changed | " + " | ".join(label(m) for m in models) + " | Runs | Report |",
         "|---|---|" + "---|" * len(models) + "---|---|"]
    for r in summary():
        L.append(f"| **{r['version']}**{' (final)' if r['final'] else ''} | {r['changed']} | "
                 + " | ".join(_cell(r["rates"].get(m)) for m in models) + f" | {r['n_runs']} | `{r['report']}` |")
    out = ROOT / "docs" / "iterations" / f"summary_{datetime.now():%Y%m%d-%H%M%S}.md"
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"\nWrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
