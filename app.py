"""Next-turn evaluator UI.

Run: streamlit run app.py

Hosted (Streamlit Community Cloud): set OPENAI_API_KEY, GEMINI_API_KEY and, to stop strangers
spending your API credit, APP_PASSWORD in the app's secrets.
"""
from __future__ import annotations

import html
import json
import os
import statistics

import streamlit as st

# On Streamlit Cloud, API keys come from st.secrets; locally, from .env (loaded by evaluator.models).
try:
    for _k in ("OPENAI_API_KEY", "GEMINI_API_KEY", "GEMINI_RPM", "APP_PASSWORD"):
        if _k in st.secrets and not os.environ.get(_k):
            os.environ[_k] = str(st.secrets[_k])
except Exception:  # no secrets file locally
    pass

from evaluator.data import ROOT, Case, list_prompts, load_cases, parse_transcript  # noqa: E402
from evaluator.evaluate import judge_all  # noqa: E402
from evaluator.generate import run  # noqa: E402
from evaluator.judge import DIMENSIONS, JUDGE_PROMPT_VERSION  # noqa: E402
from evaluator.models import MODELS  # noqa: E402

PASTE = "Paste your own…"
DIM_LABELS = {"right_action": "Right action", "specific_ack": "Specific ack", "spoken_delivery": "Spoken delivery",
              "grounded": "Grounded"}

st.set_page_config(page_title="Next-Turn Evaluator", page_icon="🩺", layout="wide")
st.markdown(
    """
    <style>
      .turn { font-size: 1.02rem; line-height: 1.5; padding: .2rem 0 .4rem; }
      .meta { opacity: .6; font-size: .8rem; }
      .badge { display:inline-block; padding: .1rem .55rem; border-radius: .6rem; font-size: .78rem; font-weight: 600; }
      .pass { background: rgba(33,150,83,.15); color: rgb(33,150,83); }
      .fail { background: rgba(214,69,65,.15); color: rgb(214,69,65); }
      .err  { background: rgba(230,145,0,.15); color: rgb(200,120,0); }
      .chip { display:inline-block; margin: 0 .3rem .3rem 0; padding: .05rem .45rem; border-radius: .4rem;
              font-size: .75rem; border: 1px solid rgba(128,128,128,.35); }
      .s1 { border-color: rgb(214,69,65); color: rgb(214,69,65); }
      .s3 { border-color: rgb(33,150,83); color: rgb(33,150,83); }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- password (required when hosted)
# Fail closed: anywhere other than this machine, the app refuses to run without APP_PASSWORD,
# so a missing or misnamed secret can never leave a public deployment open on our API keys.
# Locally (localhost) a password is optional: set APP_PASSWORD in .env to require one.
_host = (st.context.headers.get("Host") or "").split(":")[0].lower()
_is_local = _host in ("", "localhost", "127.0.0.1", "0.0.0.0", "::1", "[::1]")
if not os.environ.get("APP_PASSWORD") and not _is_local:
    st.title("Next-Turn Evaluator")
    st.error("This deployment has no password configured, so it is locked. "
             "The owner needs to add APP_PASSWORD to the app's secrets.")
    st.stop()
if os.environ.get("APP_PASSWORD") and not st.session_state.get("authed"):
    st.title("Next-Turn Evaluator")
    pw = st.text_input("Password", type="password")
    if pw and pw == os.environ["APP_PASSWORD"]:
        st.session_state.authed = True
        st.rerun()
    elif pw:
        st.error("Wrong password.")
    st.stop()


@st.cache_data
def _cases():
    return {c.label: c for c in load_cases()}


# ---------------------------------------------------------------- sidebar: inputs
with st.sidebar:
    st.header("Inputs")

    prompts = list_prompts()
    names = list(prompts)
    default_prompt = names.index("final") if "final" in names else len(names) - 1
    prompt_choice = st.selectbox("Call prompt", [*names, PASTE], index=default_prompt)
    prompt_default = prompts[prompt_choice].read_text() if prompt_choice in prompts else ""
    prompt_text = st.text_area("Prompt text", prompt_default, height=220, key=f"prompt::{prompt_choice}")

    cases = _cases()
    case_choice = st.selectbox("Transcript", [*cases, PASTE])
    case = cases.get(case_choice)
    transcript_default = "\n".join(json.dumps(t) for t in case.transcript) if case else ""
    transcript_text = st.text_area(
        "Transcript (JSONL, ends on a user turn)", transcript_default, height=160, key=f"transcript::{case_choice}"
    )

    st.subheader("Models")
    chosen = [
        key for key, spec in MODELS.items()
        if st.checkbox(spec.label, value=key != "gpt-5.4", help="Higher cost: used for final comparisons" if key == "gpt-5.4" else None)
    ]
    n = st.slider("Samples per model (N)", 1, 10, 3)
    judge_on = st.checkbox("Score with the LLM judge", value=True)
    votes = st.slider("Judge votes per turn", 1, 5, 3, disabled=not judge_on,
                      help="Each turn is judged this many times; the consensus is the median score per dimension.")
    go = st.button("Generate", type="primary", width="stretch", disabled=not chosen)

# ---------------------------------------------------------------- parse + validate
try:
    transcript = parse_transcript(transcript_text)
    transcript_error = None
except ValueError as e:
    transcript, transcript_error = [], str(e)

st.title("Next-Turn Evaluator")
st.caption(
    f"Generate Riley's next turn across models and score each sample. Judge: GPT-5.4 Mini, "
    f"rubric `judge/prompt_{JUDGE_PROMPT_VERSION}.md`."
)
tab_eval, tab_history = st.tabs(["Evaluate a turn", "Evaluation history"])

# ================================================================ tab 1: evaluate a turn
with tab_eval:
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.subheader("Conversation so far")
        if transcript_error:
            st.error(transcript_error)
        else:
            earlier, recent = transcript[:-4], transcript[-4:]
            if earlier:
                with st.expander(f"{len(earlier)} earlier turns"):
                    for t in earlier:
                        st.chat_message("assistant" if t["role"] == "agent" else "user").write(t["utterance"])
            for t in recent:
                st.chat_message("assistant" if t["role"] == "agent" else "user").write(t["utterance"])
    with right:
        st.subheader("Answer key")
        if case:
            st.markdown(f"**{case.title}**" + (" · :orange[held out]" if case.held_out else ""))
            st.write(" ".join(case.key["note"].split()))
            st.markdown("**Must not**\n" + "\n".join(f"- {m}" for m in case.key["must_not"]))
            key = case.key
        else:
            note = st.text_area("What a good next turn should do", placeholder="e.g. Acknowledge X, then ask Y.")
            must = st.text_area("Must not (one per line)", placeholder="e.g. move on to the next question")
            key = {"note": note, "must_not": [m.strip() for m in must.splitlines() if m.strip()]} if note.strip() else None
        st.caption("Used only by the judge; never sent to the model being tested.")

    # ------------------------------------------------------------ generate + judge
    if go:
        if transcript_error:
            st.error("Fix the transcript before generating.")
        elif not prompt_text.strip():
            st.error("The call prompt is empty.")
        else:
            total = len(chosen) * n
            bar = st.progress(0.0, text=f"Generating 0/{total}…")
            done = []

            def _tick(_result):
                done.append(1)
                bar.progress(len(done) / total, text=f"Generating {len(done)}/{total}…")

            record = run(prompt_text, transcript, chosen, n,
                         prompt_name=prompt_choice if prompt_choice in prompts else None,
                         case_id=case.id if case else None, on_result=_tick)
            bar.empty()
            record["judged"] = False
            if judge_on and key:
                # Judge against the transcript as shown (it may have been edited) and the answer key.
                judged_case = Case(id=case.id if case else "custom", slug="", title=case.title if case else "Custom",
                                   held_out=bool(case and case.held_out), transcript=transcript, key=key)
                with st.spinner(f"Judging {total} turns × {votes} votes…"):
                    judge_all([(judged_case, record)], votes)
                record["judged"] = True
            st.session_state.run = record

    record = st.session_state.get("run")
    if not record:
        st.info("Pick a prompt, a transcript and models in the sidebar, then press **Generate**.")
    else:
        st.divider()
        st.subheader("Generated next turns")
        st.caption(f"Prompt **{record['prompt_name'] or 'custom'}** · case **{record['case_id'] or 'custom'}** · "
                   f"N={record['n']} · saved to `{record.get('path', '')}`")
        if not record["judged"]:
            st.warning("Not judged: turn the judge on, and give a pasted transcript an answer key, to score turns. "
                       "Format checks still run.")

        def _card(r: dict) -> None:
            with st.container(border=True):
                if r["error"]:
                    st.markdown(f'<span class="badge err">Sample {r["sample"]} · error</span>', unsafe_allow_html=True)
                    st.error(r["error"])
                    return
                v = r.get("verdict")
                if v:
                    badge = '<span class="badge pass">PASS</span>' if v["passed"] else '<span class="badge fail">FAIL</span>'
                else:
                    failed = [c for c in r["checks"] if not c["passed"]]
                    badge = ('<span class="badge pass">format checks pass</span>' if not failed
                             else '<span class="badge fail">format checks failed</span>')
                st.markdown(f"**Sample {r['sample']}** &nbsp; {badge}", unsafe_allow_html=True)
                st.markdown(f'<div class="turn">“{html.escape(r["text"])}”</div>', unsafe_allow_html=True)

                j = r.get("judgment")
                if j and j.get("scores"):
                    chips = "".join(
                        f'<span class="chip {"s1" if s == 1 else "s3" if s == 3 else ""}">{DIM_LABELS[d]} {s if s is not None else "–"}</span>'
                        for d, s in ((d, j["scores"].get(d)) for d in DIMENSIONS))
                    st.markdown(chips, unsafe_allow_html=True)
                if v and not v["passed"]:
                    for reason in v["fail_reasons"]:
                        kind, _, what = reason.partition(":")
                        label = {"check": "Format check", "must_not": "Must not"}.get(kind)
                        st.markdown(f":red[✗ {label}: {what}]" if label else f":red[✗ {reason}]")
                elif not v:
                    for c in r["checks"]:
                        if not c["passed"]:
                            st.markdown(f":red[✗ {c['name']}: {c['detail']}]")

                words = len(r["text"].split())
                reasoning = f" · ⚠ {r['reasoning_tokens']} reasoning tok" if r["reasoning_tokens"] else ""
                st.markdown(f'<div class="meta">{words} words · first token {r["ttft_ms"]:.0f} ms · total '
                            f'{r["total_ms"]:.0f} ms · {r["output_tokens"]} out tok{reasoning}</div>', unsafe_allow_html=True)
                if j and j.get("reasons"):
                    with st.expander("Judge reasons"):
                        for d in DIMENSIONS:
                            spread = sorted({vt["scores"].get(d) for vt in r.get("votes", []) if not vt.get("error")}, key=str)
                            st.markdown(f"**{DIM_LABELS[d]} = {j['scores'].get(d)}** (votes: {', '.join(map(str, spread))})  \n"
                                        f"{j['reasons'][d]}")

        cols = st.columns(len(record["models"]), gap="medium")
        for col, model in zip(cols, record["models"]):
            rows = [r for r in record["results"] if r["model"] == model]
            ok = [r for r in rows if not r["error"]]
            with col:
                st.markdown(f"### {MODELS[model].label}")
                m1, m2, m3 = st.columns(3)
                if record["judged"]:
                    m1.metric("Pass", f"{sum(r['verdict']['passed'] for r in rows)}/{len(rows)}")
                    scores = [s for r in ok for s in r["judgment"]["scores"].values() if s is not None]
                    m2.metric("Mean score", f"{statistics.mean(scores):.2f}" if scores else "–")
                else:
                    m1.metric("Format OK", f"{sum(r['checks_passed'] for r in rows)}/{len(rows)}")
                m3.metric("Median total", f"{statistics.median(r['total_ms'] for r in ok) / 1000:.2f} s" if ok else "–")
                for r in rows:
                    _card(r)

# ================================================================ tab 2: evaluation history
with tab_history:
    import altair as alt
    import pandas as pd

    from evaluator.checks import MAX_WORDS
    from evaluator.history import runs as history_runs, summary as history_summary

    all_runs = history_runs()
    pct = lambda x: f"{x:.0%}"  # noqa: E731
    from evaluator.history import versions as history_versions
    _vers = history_versions()
    _order = {v["label"]: i for i, v in enumerate(_vers)}
    _final = {v["label"] for v in _vers if v.get("final")}
    by_version = lambda rows: sorted(rows, key=lambda r: (_order.get(r["version"], 99), r["stamp"]))  # noqa: E731
    vlabel = lambda v: f"final ({v})" if v in _final else v  # noqa: E731

    def _model_cols(rates: dict, models: list[str]) -> dict:
        return {MODELS[m].label: (pct(rates[m][0] / rates[m][1]) if m in rates else "–") for m in models}

    st.subheader("Prompt iteration (11 tuning cases)")
    st.caption(f"Pass rate per prompt version, N=5 per case, word limit {MAX_WORDS}, judge prompt v3 × 3 votes. "
               "Where a version ran more than once the mean is shown, with the range. Click a row to open its report.")
    summ = history_summary()
    chart_rows = [{"Version": r["version"], "Model": MODELS[m].label, "Pass rate": x["mean"]}
                  for r in summ for m, x in r["rates"].items()]
    order = [r["version"] for r in summ]
    if chart_rows:
        chart = (alt.Chart(pd.DataFrame(chart_rows))
                 .mark_line(point=True)
                 .encode(x=alt.X("Version:N", sort=order, title="Prompt version"),
                         y=alt.Y("Pass rate:Q", axis=alt.Axis(format="%"), scale=alt.Scale(domain=[0, 1])),
                         color=alt.Color("Model:N", legend=alt.Legend(orient="bottom")),
                         tooltip=["Version", "Model", alt.Tooltip("Pass rate:Q", format=".0%")])
                 .properties(height=280))
        st.altair_chart(chart, width="stretch")

    def _range(x):
        if not x:
            return "–"
        return pct(x["mean"]) + (f" ({pct(x['min'])}–{pct(x['max'])})" if x["max"] - x["min"] >= 0.005 else "")

    summ_df = pd.DataFrame([{
        "Version": r["version"] + (" (final)" if r["final"] else ""),
        "What changed": r["changed"],
        **{MODELS[m].label: _range(r["rates"].get(m)) for m in ("gemini-3.5-flash", "gpt-5.4-mini")},
        "Runs": r["n_runs"],
    } for r in summ])
    pick = st.dataframe(summ_df, hide_index=True, width="stretch", on_select="rerun",
                        selection_mode="single-row", key="summary_table",
                        column_config={"What changed": st.column_config.TextColumn(width="large")})
    selected_report = summ[pick.selection.rows[0]]["report"] if pick.selection.rows else None

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Held-out cases (10-12)")
        st.caption("Never used while iterating: checks whether the fixes generalize.")
        ho = by_version([r for r in all_runs if r["set"] == "held-out" and r["word_limit"] == MAX_WORDS])
        ho_models = ["gemini-3.5-flash", "gpt-5.4-mini"]
        st.dataframe(pd.DataFrame([{"Prompt": vlabel(r["version"]), **_model_cols(r["rates"], ho_models)} for r in ho]),
                     hide_index=True, width="stretch")
    with c2:
        st.subheader("Final model comparison (all 14 cases)")
        st.caption("Same N and judge; GPT-5.4 only appears here.")
        fc = by_version([r for r in all_runs if r["set"] == "all"])
        st.dataframe(pd.DataFrame([{"Prompt": vlabel(r["version"]), **_model_cols(r["rates"], list(MODELS))} for r in fc]),
                     hide_index=True, width="stretch")

    with st.expander(f"All runs ({len(all_runs)}): the raw log, including re-scores"):
        st.caption("Every saved evaluation, oldest first. \"Re-score\" rows re-apply the automated checks to an earlier "
                   "run under a new word limit, reusing its judge votes (no new generations). Click a row to open its report.")
        log_df = pd.DataFrame([{
            "When": r["when"].strftime("%b %d, %H:%M"), "Version": r["version"], "Prompt text": r["sha"],
            "Cases": r["set"], "Word limit": r["word_limit"], "Kind": r["kind"],
            **_model_cols(r["rates"], list(MODELS)),
        } for r in all_runs])
        pick2 = st.dataframe(log_df, hide_index=True, width="stretch", on_select="rerun",
                             selection_mode="single-row", key="log_table")
        if pick2.selection.rows:
            selected_report = all_runs[pick2.selection.rows[0]]["report"]

    st.divider()
    st.subheader("Report viewer")
    docs = ROOT / "docs"
    others = sorted([*(docs / "iterations").glob("compare_*.md"), *docs.glob("model_comparison_*.md"),
                     docs / "iteration_log.md"], key=lambda p: p.stat().st_mtime, reverse=True)
    options = ([selected_report] if selected_report else []) + [str(p.relative_to(ROOT)) for p in others if p.exists()]
    if options:
        choice = st.selectbox("Report", options, help="Pick a row above, or a comparison / log here.")
        st.markdown((ROOT / choice).read_text(), unsafe_allow_html=True)
