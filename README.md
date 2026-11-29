# Next-Turn Evaluator: AI recruiter conversations

A tool for evaluating the **next turn** of an AI recruiter's screening call. Give it a call prompt and a partial transcript. It generates the next agent turn N times on each of several models, scores every turn with automated checks and an LLM judge, and shows the results side by side. A command-line batch mode runs whole test suites, compares prompt versions and produces the model comparison.

Built for the Take2 Forward Deployed Engineer take-home. The scenario: **Riley**, a virtual recruiting assistant for Acme Health (fictional), screening applicants for a Registered Nurse role in the Medical ICU.

- **Hosted app:** https://take2-next-turn-evaluator.streamlit.app/ (password protected, because every run uses the author's paid API keys; the password is in the submission email)
- **Written report:** [`REPORT.pdf`](REPORT.pdf): initial and final call prompts, evaluation method, iteration log, model analysis and recommendation

## Quick start (one command)

Requires Python 3.11+. `run.sh` finds one automatically (macOS's built-in `python3` is 3.9, which is too old); if none is installed, run `brew install python@3.12`.

```bash
git clone https://github.com/aashnaas/take2-next-turn-evaluator.git
cd take2-next-turn-evaluator
./run.sh
```

The first run creates `.venv`, installs dependencies and creates `.env` from `.env.example`. Add your keys to `.env` and run `./run.sh` again. The app opens at http://localhost:8501.

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | From [aistudio.google.com](https://aistudio.google.com) |
| `OPENAI_API_KEY` | From [platform.openai.com](https://platform.openai.com) |
| `GEMINI_RPM` | Gemini requests per minute. 5 for the free tier; 60 or more on a paid tier |
| `APP_PASSWORD` | Password the app asks for before loading. Required when hosted (the app stays locked without it); optional on localhost |

`.env` is git-ignored. To check your keys and confirm reasoning is off: `.venv/bin/python -m evaluator.smoke_test`.

## Using the app

**Evaluate a turn** tab:
1. Pick a **call prompt** (`prompts/v1.md` … `prompts/final.md`) or paste one. The text can be edited in place.
2. Pick a **test case** or paste a JSONL transcript. A pasted transcript can be given its own answer key (what a good turn should do, plus "must not" items) so the judge can score it.
3. Choose **models**, **N** (samples per model) and **judge votes**, then press **Generate**.
4. Each model gets a column showing its pass rate, mean score and latency. Each sample is a card with:
   - the turn
   - PASS or FAIL
   - the four dimension scores
   - any failed checks or broken "must not" items
   - latency and tokens
   - the judge's written reasons, with how the votes split

**Evaluation history** tab: browse every batch evaluation, prompt-version comparison and model comparison report.

## Command-line tools

```bash
# Evaluate a prompt: generate N turns per model per case, judge each turn (3 votes), write a report
.venv/bin/python -m evaluator.evaluate --prompt final                       # 11 tuning cases
.venv/bin/python -m evaluator.evaluate --prompt final --cases 10,11,12      # held-out cases
.venv/bin/python -m evaluator.evaluate --prompt final --all-cases \
    --models gemini-3.5-flash,gpt-5.4-mini,gpt-5.4                           # all 14 cases, all models

# Before/after comparison of two evaluation runs (for the iteration log)
.venv/bin/python -m evaluator.compare_evals runs/eval_v1_tuning_<stamp>.json runs/eval_v2_tuning_<stamp>.json

# Model comparison report from the v1 and final all-cases runs
.venv/bin/python -m evaluator.model_report runs/eval_v1_all_<stamp>.json runs/eval_final_all_<stamp>.json

# Judge vs hand labels (how the judge was checked against human judgment)
.venv/bin/python -m evaluator.compare_hand --judge-version v3
```

Every run writes **new**, timestamped files and appends a line to an index (`docs/iterations/index.md`, `docs/judgments/judge_runs.md`). Nothing is overwritten. Each evaluation records a fingerprint of the prompt text, so an edited prompt file shows up in the results.

## How turns are scored (summary)

The full method is in the report. In short:

- **Automated checks (code):**
  - at most one `?`
  - 60 words or fewer
  - no lists or markdown
- **LLM judge:** GPT-5.4 Mini at temperature 0 with reasoning off, using the frozen rubric `judge/prompt_v3.md`. Each turn is judged against its case's answer key, without knowing which model wrote it. It scores four dimensions, 1–3 each, and lists any broken "must not" items:
  - right action
  - specific acknowledgment
  - spoken delivery
  - grounded
- **Pass rule:** a turn fails if any check fails, any "must not" item is broken, or any dimension scores 1.
- **Votes:** each turn is judged 3 times. The consensus is the median score per dimension, and a "must not" item counts if a majority of votes flag it.

## Repository layout

```
take2_demo/
├── app.py                  # Streamlit UI (thin layer over evaluator/)
├── run.sh                  # one-command local setup and launch
├── prompts/                # v1.md (initial), final.md (locked); history/ = exact text of every version, versions.yaml = what each changed
├── cases/                  # 14 test cases: <id>.jsonl transcript + <id>.yaml answer key; README explains the choice
├── judge/                  # judge rubrics: prompt_v1/v2/v3.md (v3 is frozen and used for all results)
├── evaluator/
│   ├── models.py           # model clients: streaming, retries, pacing, reasoning off
│   ├── checks.py           # automated checks
│   ├── judge.py            # LLM judge and pass/fail rule
│   ├── generate.py         # generate N turns per model for one case
│   ├── evaluate.py         # batch evaluation: generate, judge, report
│   ├── compare_evals.py    # before/after comparison of two evaluations
│   ├── model_report.py     # model comparison report
│   ├── compare_hand.py     # judge vs hand labels
│   ├── pairs.py            # blind pair sheet for hand judging
│   ├── data.py             # load prompts and cases, parse transcripts
│   └── smoke_test.py       # check API keys, model IDs, reasoning off
├── docs/
│   ├── iteration_log.md    # prompt iteration log
│   ├── iterations/         # every evaluation report, comparison, and index.md
│   ├── judgments/          # hand labels, judge-vs-hand reports, judge_runs.md
│   ├── model_comparison_*.md
│   ├── notes.md            # deviations, assumptions, known disagreements
│   └── process/            # PLAN.md (working plan + decisions log), FINDINGS-2.md (v1 hand-judging findings)
└── runs/                   # raw results (evaluation and judge-comparison JSON are committed)
```

## Models

| Model | Provider | Notes |
|---|---|---|
| Gemini 3.5 Flash | Google AI Studio | Reasoning ("thinking") set to minimal. Requests for `gemini-3.5-flash` are served as `gemini-3.6-flash` (recorded per call) |
| GPT-5.4 Mini | OpenAI | `reasoning.effort = "none"`. Also used as the judge |
| GPT-5.4 | OpenAI | `reasoning.effort = "none"`. Used only for the final comparison |

## Constraints and deviations

- No third-party prompt management or eval platforms; everything here is built from scratch.
- Gemini ran on a paid tier, because the free tier's 20 requests per day can't cover a single test pass. See `docs/notes.md`.
