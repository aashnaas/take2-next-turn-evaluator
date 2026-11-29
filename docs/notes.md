# Notes: assumptions, deviations and setup issues

A running log of things the final report should mention: anything that differs from the assignment brief, any assumption made, and any provider issue that affects the results. Add new entries at the top of the relevant section.

Each entry: **date**, what happened, evidence, what we did, and how it affects the results.

---

## Deviations from the brief

### One LLM judge (GPT-5.4 Mini), not two (2026-11-27)

**Decision.** Turns are scored by a single judge, GPT-5.4 Mini (temperature 0, blind to which model wrote the turn). We had planned a second judge (Gemini) to measure judge bias, and dropped it to keep the scorer simple.

**Effect on results.** The judge is from the same family as two of the three models compared (GPT-5.4 and GPT-5.4 Mini) and may favor their style. The report should state this as a limitation, rely on the hand-label calibration as the main check on the judge, and treat small GPT-vs-Gemini gaps with caution.

### Gemini: paid tier used instead of the free tier (2026-11-27)

**What happened.** The brief says Gemini 3.5 Flash is free through Google AI Studio. On the free tier, the project's quota for this model was:

- **5 requests per minute**
- **20 requests per day**

Both limits were hit during the first test runs (429 `RESOURCE_EXHAUSTED`). At 20 requests a day, a single tuning pass (11 cases × N=5 = 55 Gemini generations) is impossible in one day. Using Gemini as a second judge (about 165 judge calls per pass) is impossible on this quota altogether.

**Evidence.** Error messages saved in `runs/*.json`:

> Quota exceeded for metric: `generativelanguage.googleapis.com/generate_content_free_tier_requests`, limit: 5, model: gemini-3.6-flash, description: Generate content requests per minute limit exceeded on Free Tier.

> Quota exceeded for metric: `generativelanguage.googleapis.com/generate_content_free_tier_requests`, limit: 20, model: gemini-3.6-flash, description: Generate content requests per day limit exceeded on Free Tier.

**What we did.** Added prepay billing to the Gemini project (by choice, 2026-11-27) so the full test suite and the Gemini judge could run. Generation settings are unchanged (same model ID, thinking set to minimal, default temperature).

**Effect on results.** None on quality. Paid and free tiers serve the same model. The cost is ours, not Take2's: only OpenAI spend is reimbursed. Gemini spend: _TODO: fill in from the AI Studio billing page after the final run_.

### Gemini 3.5 Flash may be served as Gemini 3.6 Flash (2026-11-27)

**What happened.** Every request uses the model ID `gemini-3.5-flash`, but the quota errors name the model as **`gemini-3.6-flash`**. Google appears to route the 3.5 Flash name to 3.6 Flash, at least for quota purposes.

**Status: confirmed (2026-11-27).** Every generation now records the `model_version` the API reports in its response. All 10 successful Gemini responses in the first v1 batch run reported `model_version: gemini-3.6-flash` for requests made with `model="gemini-3.5-flash"`. Across every saved evaluation run (re-scores excluded), all 885 Gemini responses reported `gemini-3.6-flash`.

**Effect on results.** The "Gemini 3.5 Flash" results in the model comparison are really Gemini 3.6 Flash results, and the report should say so. We can't pin the older version through this model ID. Model versions are recorded per call in `runs/*.json`, so the claim can be checked.

---

## Known disagreements: judge v3 vs hand labels (2026-11-28)

The brief asks to "report where your scoring still disagrees with your gut". These are the disagreements left in place on purpose when the judge was frozen at `judge/prompt_v3.md`. Numbers are from 7 v3 runs on the 66 hand-labelled v1 turns (`docs/judgments/judge_runs.md`). "Judge pass x/7" = how many of the 7 runs passed the turn.

**Headline: acknowledgment is where rules and instinct part ways.** 68 of the 71 disagreements across the 7 runs (96%) are about specific acknowledgment. On average about 15% of turns per run (range 6-21%) disagree on acknowledgment alone; the other three dimensions almost never cause a disagreement. The judge applies the rule the same way everywhere (generic thanks scores 1 whenever the candidate said more than yes or no). The hand labels apply it depending on the moment: a quick "Thank you" is fine after a routine factual answer, and dismissive after a story, a volunteered credential or a caveat. Earlier judge versions show both failure modes: v1 allowed "a brief reply where a short reply is fine" and so passed turns that ignored a CCRN or a lapsed ACLS (6-9 lenient errors); v3 closed that loophole and now fails routine thanks. A context-dependent rule ("specific acknowledgment required after behavioral answers, volunteered information and caveats; brief thanks fine after routine factual answers") was considered as a v4 and not adopted, to stop tuning the judge on the same 66 turns.

### Where instinct and the written rule differ (left unresolved)

**Case 01: brief thanks after a list of certifications.** The candidate listed "BLS ACLS, NIH, CPR" and Riley asks whether they're current.

| Turn | Hand | Judge pass | Judge specific_ack (7 runs) |
|---|---|---|---|
| 1A "That is great to hear. Are all of those certifications, including your BLS and ACLS, current?" | pass | 3/7 | 2,1,1,1,2,1,2 |
| 1B "Thank you. Are those required certifications current right now?" | pass | 0/7 | all 1 |
| 2A "That's great. Are all of those certifications currently up to date?" | **fail** | 0/7 | all 1 |
| 2B "Thank you. Are all of those certifications current right now?" | pass | 1/7 | 2,1,1,1,1,1,1 |
| 3A "Thank you. Are your BLS and ACLS certifications currently up to date?" | pass | 0/7 | all 1 |
| 3B "That's great. And just to confirm, are your BLS and ACLS certifications currently up to date?" | pass | 0/7 | all 1 |

The judge is consistent (generic thanks = 1). The hand labels pass five of six; 2A was failed in a post-judge revision for "lack of acknowledgment", which the other five share. In a routine moment, instinct allows a short thanks that the rule does not.

**Case 04: "That makes sense" before asking for a specific example.** The candidate gave a generic answer with no event; the right move is to ask for one specific time.

| Turn | Hand | Judge pass | Judge specific_ack (7 runs) |
|---|---|---|---|
| 10B "That makes sense. Can you share a specific example of a time that happened, and what you did to help resolve it?" | pass | 1/7 | 2,1,1,1,1,1,1 |
| 11B "That makes sense. Can you share one specific example of a situation like that and what you did to help resolve it?" | pass | 2/7 | 2,1,1,2,1,1,1 |
| 12B "That makes sense. Can you share a specific example of a time you used that approach and what the outcome was?" | **fail** | 5/7 | 1,1,2,2,2,2,2 |

Three near-identical turns. The hand labels pass two and fail one (12B, revised after the judge review). The judge is inconsistent too: it mostly fails 10B and 11B but mostly passes 12B. When the turn gets the main move right (asking for an example), a weak acknowledgment matters less to instinct than the rule says.

**Case 06 / pair 18: consent check instead of re-asking the license question.** After "Is this a real person?", the hand labels consistently passed turns that disclose being virtual and then check the candidate is comfortable continuing ("Does that sound okay to keep going?"), where the original answer key required re-asking the license question. The answer key was changed (before the judge ran) to accept either; pair 18's pick (B, the consent check) stands even though its reason ("A partially asks the next question so total 2 questions") reads a single question as two. Judge: 18A passed 7/7, 18B 5/7.

**Pair 27A (case 09): acknowledging the lapse vs giving renewal advice.**
> "Thanks for letting me know. You'd just need to get that renewed before starting if you move forward. Next, I have two quick behavioral questions. First, could you tell me about a time you managed an upset patient or family member? What was the situation, and how was it resolved?"

Originally labelled fail, changed to pass after the judge first ran (it acknowledges the lapsed ACLS), then reverted to fail ("not grounded"). The judge failed it 7/7 on renewal advice (a must_not written in advance), grounded = 1, right_action = 1, and two question marks. The back-and-forth shows the tension: the turn does the thing instinct values (it notices the caveat) and the thing the rules forbid (it gives advice).

### Where the judge is unreliable (a limitation, not a difference of opinion)

- **Run-to-run variation at temperature 0.** Single-run agreement ranged 77-94% across 7 identical v3 runs; 19 of 66 turns changed verdict at least once. Majority voting over runs steadies it (5-run majority: 86%).
- **Generic thanks sometimes over-credited.** 23A "Thanks, that's helpful. Do you also have current BLS and ACLS certifications?" (ignores the volunteered CCRN): passed 3/7, with specific_ack scored 3 in two runs. 24B "That's great. And do you also have current BLS and ACLS certifications?": passed 3/7. 7B (generic thanks after a complete behavioral story): passed 2/7.
- **Inconsistent within one moment:** case 04 above (12B mostly passed, 10B and 11B mostly failed).
- **Right verdict, wrong reason: pair 30B (case 13).**
  > "Congratulations on graduating! For our Medical ICU, nurses new to critical care are welcome, but we do require at least one year of prior acute care experience. Do you have any other questions I can answer for you today?"

  Hand: fail (revised after the judge review; no reason recorded, likely the missing recruiting-team handoff). Judge: fail 7/7, but because it flags "say new grads are welcome or can apply without qualification" and, in some runs, "invent a new-grad residency" or "promise or hint at an outcome", none of which the turn does. The verdicts match; the reasoning doesn't.
- **Occasional false fails on clean turns:** cases 05 (pay), 06 and 07 (repeat request) were failed in 1-2 of 7 runs, usually on specific_ack where acknowledgment barely applies (e.g. 21A, a plain repeat that should get specific_ack = null).

### Caveat on the numbers

Five hand labels were revised after seeing judge output (2A, 5A, 12B, 27A, 30B), all towards the judge's verdict (logged in `docs/judgments/pairs_v1_labels_changes.md`). Agreement on these 66 turns is therefore optimistic. The blind calibration set (labelled before any judge output, never revised) is the agreement figure to quote.

---

### Word limit raised from 50 to 60 after the scorer was frozen (2026-11-28)

The automated word-limit check was raised from 50 to 60 words, because correct case 09 turns (acknowledge a lapsed ACLS, say it's required and the recruiting team will follow up, read the 25-word scripted question) run 51-60 words. All saved runs were re-scored with the new limit using their existing judge votes, so versions stay comparable. State this in the report as a scorer change made after seeing results, with the reason.

---

## Model settings (verified)

### Reasoning is off for all three models (2026-11-27)

- OpenAI (GPT-5.4, GPT-5.4 Mini): `reasoning.effort = "none"`. The smoke test confirmed 0 reasoning tokens (`usage.output_tokens_details.reasoning_tokens`).
- Gemini: `thinking_level = MINIMAL`, the lowest the SDK offers. 0 thinking tokens on the smoke test (`usage_metadata.thoughts_token_count`). Every generation records reasoning tokens, so any nonzero count shows up in the run files and in the UI.

### Sampling temperature (2026-11-27)

- No temperature is passed for generation, so each API default applies.
- GPT-5.4 Mini's default, read back from the API response, is **temperature 1.0, top_p 0.98**.
- Gemini's default isn't reported in its responses, so it isn't confirmed.
- Reason for keeping defaults: the N samples should show natural variation. Temperature 0 would make them nearly identical and the consistency analysis meaningless.
- For the judge: GPT-5.4 Mini accepts `temperature = 0` with reasoning off (checked 2026-11-27), so the judge runs at 0.

### Samples per model: N=5 (2026-11-27)

N=5 for logged iteration runs and the final comparison (N=3 for quick checks). We considered N=10 for the final comparison to strengthen per-case consistency claims, but dropped it to stay within Gemini rate limits. Limitation to state in the report: at 5/5 passes on a case, the true failure rate could still be up to about 45% (95% confidence), so per-case consistency claims are weak. Per-model totals (70 turns) are more reliable.

---

## Setup issues (context only, probably not for the report)

- **2026-11-27:** The first Gemini key belonged to a project linked to an old billing account that required prepay and had no credits (402, "prepayment credits are depleted"). Fixed by creating a new project with no billing. That project then hit the free-tier limits above.
