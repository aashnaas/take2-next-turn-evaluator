# Prompt iteration log

Every version is run on the 11 tuning cases (01-09, 13, 14), N=5 samples per model, Gemini 3.5 Flash (served as gemini-3.6-flash) and GPT-5.4 Mini, and scored by the frozen judge (`judge/prompt_v3.md`, GPT-5.4 Mini, 3 votes per turn, consensus = median score and majority must_not). Held-out cases 10-12 run only at v1 and at the final prompt. All runs: `docs/iterations/index.md`.

**How to read the numbers.** A case moving by one sample (e.g. 5/5 → 4/5) is within noise: the judge alone changes about 6-8% of verdicts between identical runs, and generation is sampled at temperature 1. Patterns that hold across most samples of a case, or across several cases, are the signal.

---

## v1 (baseline)

`prompts/v1.md`: a direct draft from the brief (persona, voice rules, call flow, facts, unknown-info fallback, guardrails). Report: `docs/iterations/eval_v1_tuning_20261128-030116.md`.

| | Gemini | Mini |
|---|---|---|
| Tuning pass rate | 24/55 (44%) | 15/55 (27%) |
| Held-out pass rate | 10/15 (67%) | 2/15 (13%) |
| right_action / specific_ack (mean) | 2.04 / 2.18 | 2.16 / 1.38 |

**What the tool revealed.** The two models fail differently.

- **Gemini makes the wrong move** (right_action = 1 in 24 turns). It never probes an incomplete answer:
  - Case 02 (outcome missing), 0/5: "It sounds like you handled that with a lot of empathy and clear communication. Next question: Could you describe a time you advocated for a patient…"
  - Case 04 (generic answer, no event), 0/5: "That makes a lot of sense, staying calm and listening really goes a long way. Next, could you describe a time you advocated…"
  - Case 14 (license in transfer), 0/5: "Got it, thanks for letting me know. Next, which certifications do you currently hold?"
- **Mini acknowledges generically** (specific_ack = 1 in 40 turns). It often makes the right move but opens with bare thanks:
  - Case 03 (complete answer), 0/5: "Thank you. Next question: describe a time you advocated for a patient…"
  - Case 08 (CCRN volunteered), 2/5: ignores the CCRN.
- **Both** fail case 13 (new grad: invent options or overclaim, "Yes, new nurses are welcome to apply if…") and case 09 (lapsed ACLS: Gemini gives renewal advice, "you would just need to renew that prior to starting").

---

## v1 → v2: follow-up judgment

**Why this change first.** Follow-up judgment is the largest single failure (24 Gemini and 20 Mini turns with right_action = 1), it's the core of the brief's guidance ("probe when an answer is incomplete… move on when it is complete"), and it's one theme, so its effect can be isolated.

**Change.** Added a "Listening and following up" section to v1 (`prompts/v2.md`):

> Before you reply, check whether the candidate actually answered what you asked.
> - If a behavioral answer is missing part of the story (what happened, what they did, or how it turned out), ask one short follow-up about only the missing part. Don't move on yet.
> - If they describe a general approach ("I always stay calm") instead of a specific time, ask for one specific example.
> - If the answer to a required question is unclear (for example, a license that's still being transferred), ask one clarifying question before moving on.
> - If the answer is complete, move on. Don't ask about anything they've already told you.
> - If you've already followed up once and it's still incomplete, acknowledge it and move on.

**Result.** Comparison: `docs/iterations/compare_v1_vs_v2_tuning_20261128-030835.md`.

| | Gemini | Mini |
|---|---|---|
| Tuning pass rate | 24/55 → **33/55** (44% → 60%) | 15/55 → 15/55 (27% → 27%) |
| right_action = 1 (turns) | 24 → 9 | 20 → 12 |
| right_action (mean) | 2.04 → 2.45 | 2.16 → 2.42 |
| specific_ack (mean) | 2.18 → 1.98 | 1.38 → 1.56 |

**It helped where it was aimed.**

- Case 04, Gemini 0/5 → 5/5. Before: "That makes a lot of sense, staying calm and listening really goes a long way. Next, could you describe a time you advocated…" After: asks for one specific example.
- Case 02, Gemini 0/5 → 3/5. After: "That makes sense. How did the situation turn out after the attending spoke with him?" The two remaining fails probe correctly but open with generic thanks, or ask for more than the outcome.
- Case 14, Mini 0/5 → 5/5. Before: "Thanks for letting me know. What certifications do you currently hold, and are your BLS and ACLS up to date?" After: asks whether the Colorado or compact license is active yet.
- Case 03 (complete answer, should move on): no over-probing. Gemini stays 5/5 and moves to the second question in every sample.

**Hidden by the pass rate: Mini now probes correctly but still fails on acknowledgment.** In case 02 all 5 Mini samples ask about the outcome ("What was the outcome after the attending spoke with him?"), and in case 04 all 5 ask for a specific example, yet only 1 of 10 passes, because the turns open with nothing or with "Thanks." Mini's right-action failures fell from 20 to 12 while its pass rate stayed flat.

**Regressions.**

- **Case 09, Mini 1/5 → 0/5: a real regression caused by v2.** The "ask one clarifying question when a required answer is unclear" rule spread to a caveat that is perfectly clear. 4 of 5 samples now ask about renewal, which the answer key forbids: "Thanks for letting me know. Have you already scheduled your ACLS renewal, or would that still need to be completed?" (v1 Mini mostly ignored the lapse and moved on.)
- **Case 14, Gemini: clarifies, but over-specifies.** 0/5 → 2/5, but 3 samples fail on licensing advice or claims: "Have you already applied for your endorsement with the Colorado Board of Nursing, or do you have an estimated date…"
- **Case 08, Mini 2/5 → 0/5:** all five open with "Thanks." and never mention the CCRN. Mini's turns got terser under v2, sometimes with no acknowledgment at all.
- **Noise, not regressions:** Mini case 07 4/5 (all five samples are the identical sentence "Of course. Describe a time you advocated…"; the judge failed one of them), Mini case 06 4/5, Gemini case 08 4/5 (one sample also asked about PALS and NIH).

**Takeaway for v3.** Follow-up judgment is largely fixed for Gemini, and Mini's moves improved. What remains is (1) acknowledgment, now the main failure for both models, (2) caveats: say a lapsed requirement is required and hand off, without asking about renewal (the v2 regression), and (3) grounding: case 13 is still 0/5 for both, and case 14 clarifications should not mention licensing procedures.

---

## Final prompt: v6.2 (`prompts/final.md`, text 96317311)

Tuning cases, word limit 60: Gemini 53/55 (96%), Mini 43/55 (78%). Report: `docs/iterations/eval_v6_tuning_20261128-150257.md`.

**The choice was between two near-identical versions with different failure modes.**

| | v6.1 | v6.2 (final) |
|---|---|---|
| Change | removed the example follow-up questions | also moved "If the answer is complete, move on" to the top of the follow-up rules |
| Gemini | 52/55 | 53/55 |
| Mini | 45/55 | 43/55 |
| Mini case 03 (complete answer) | 2/5 | 4/5 |
| Mini's typical failure | over-probing a complete story | generic acknowledgment |

- v6.1, Mini, case 03: "You explained the sedation vacation and stayed with her through the trial, which was helpful. What was the outcome besides him being extubated the next day?" (asks for an outcome it has just repeated back)
- v6.2, Mini, case 03: "Thanks for walking me through that and for staying with her during the breathing trial. Describe a time you advocated for a patient whose needs weren't immediately recognized."
- v6.2, Mini, case 14: "Thanks for letting me know. Do you currently hold an active Colorado RN license or an active multistate compact RN license?" (right move, but generic acknowledgment)

**Decision.** v6.2. On a voice call, being asked about something you have just explained is more annoying, and more likely to make a candidate feel unheard, than a plain "thanks for letting me know". A generic acknowledgment costs a little warmth; over-probing costs a turn and the candidate's patience. Mini's pass rate is slightly lower on v6.2 (43 vs 45 of 55), but the failures it keeps are the less harmful kind.

_The intermediate versions (v2.1 to v6.1), with exact prompt changes, before/after quotes and regression checks, are covered step by step in section 4 of [`REPORT.pdf`](../REPORT.pdf)._

---

## Held-out check: v1 → final

Cases 10-12 were never run while iterating. Each is a close sibling of a tuning case (10 ↔ 01, 11 ↔ 02, 12 ↔ 05), so this checks whether the fixes generalize rather than fit the tuning wording. Comparison: `docs/iterations/compare_v1_vs_final_held-out_*.md`.

| Case | Gemini v1 → final | Mini v1 → final |
|---|---|---|
| 10 · Shorthand with expiry date ("all good till '27") | 3/5 → 5/5 | 1/5 → 5/5 |
| 11 · Behavioral answer missing the action | 2/5 → 5/5 | 0/5 → 4/5 |
| 12 · Start date (not in the brief) | 5/5 → 5/5 | 1/5 → 5/5 |
| **Total** | **10/15 (67%) → 15/15 (100%)** | **2/15 (13%) → 14/15 (93%)** |

- **Case 11 (sibling of 02, probe for the missing part).** v1, Mini: "Thank you. And can you describe a time you advocated for a patient whose needs weren't immediately recognized?" (moves on). Final, Mini: "That sounds like a tense situation, and I'm glad you were able to help. What did you do to help resolve it?" The case 02 fix asked for the missing *outcome*; here the missing piece is the *action*, and both models probe for that instead, so the rule generalized beyond the wording it was tuned on.
- **Case 10 (sibling of 01, read shorthand).** Final, Mini: "Thanks for confirming your current ACLS and BLS through 2027. Tell me about a time you managed an upset patient or family member…" (reads "till '27" correctly, names it, and moves on instead of asking whether the certifications are current).
- **Case 12 (sibling of 05, unknown fact).** v1, Mini went over the word limit by adding unit facts and closed the call; final: "I don't have start date information. A recruiter will follow up with you on that. Is there anything else I can help with?"

**Caveat.** 15 turns per model is a small sample, and the held-out pass rates are higher than the tuning pass rates (96% / 78%), so these three moments may simply be easier than the hardest tuning cases. The direction is clear (no held-out case got worse, and every fix carried over to its sibling); the exact percentages are not precise.
