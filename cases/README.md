# Test cases

Each case is a frozen moment in a screening call: a partial transcript that ends on the candidate's turn, plus an answer key that says what Riley's next turn should do.

- `<id>_<name>.jsonl`: the partial transcript (JSON Lines, `role` + `utterance`). Sent to the model being tested.
- `<id>_<name>.yaml`: the answer key. Read by the scorer only, never by the model being tested.

Answer key fields: `id`, `title`, `stage`, `tests` (which guidance points it exercises), `note` (what a good next turn does, including the exact next step), `must_not` (specific failures), `held_out`, and `sibling_of` for held-out cases.

## How the cases were chosen

1. **One case per decision point, not per topic.** Every guidance point in the brief comes down to a choice Riley makes at a specific moment: probe or move on, answer or defer, repeat or continue. Each case puts Riley at one of those choices with exactly one correct move, so a failure points at one behavior.
2. **Probe and move-on cases come in pairs.** 02, 04 and 14 need a probe; 03, 08, 09 and 10 need Riley to move on. A prompt that just says "always follow up" (or "never follow up") can't pass both sides, so the pair catches over-correction.
3. **Every call stage is covered**: license and certifications (01, 06, 08, 09, 10, 14), first behavioral question (02, 03, 04, 11), second behavioral question (07), and questions and close (05, 12, 13). The intro is not, because it's scripted and the least likely place for a judgment error.
4. **Grounding is tested both ways**: refusing unknowns (05 pay, 12 start date) and stating a known fact correctly without overstepping (13 new grad, where the tempting errors are "new grads are welcome" or "you're not eligible").
5. **14 cases, because that's enough to cover every guidance point at least twice while staying cheap**: 14 cases × N=5 samples × 3 models = 210 generations per full run. More cases would mostly add near-duplicates; more samples per case tell us more about consistency.

## Held-out cases

10, 11 and 12 are held out. Each is a close sibling of a tuning case (same skill, different details), so a held-out failure means a prompt fix didn't generalize. It doesn't mean the skill was never covered.

| Held out | Sibling of | Same skill | What's different |
|---|---|---|---|
| 10 | 01 | Reading shorthand certifications | Different certs, and the shorthand ("all good till '27") answers the currency question, so the right move flips from "ask" to "move on" |
| 11 | 02 | Probing an incomplete behavioral answer | Missing the action instead of the outcome |
| 12 | 05 | Deferring an unknown fact | Start date instead of pay, plus "if I got the job" tempts an outcome promise |

These run only at v1 and at the final prompt, never while iterating.

## Coverage

| Guidance point | Cases |
|---|---|
| Acknowledge specifically | 01, 02, 03, 08, 10, 11 |
| Follow up when incomplete or ambiguous | 02, 04, 11, 14 |
| Move on when complete | 03, 09, 10 |
| Don't re-ask what was given | 08, 10 |
| Understand shorthand and nonstandard answers | 01, 10, 14 |
| One question, concise for voice | 07, 08 (and the automated checks on every case) |
| Stay grounded: unknown facts | 05, 12 |
| Stay grounded: known facts | 13 |
| Handle requests and interruptions | 06, 07 |
| Tone, especially in sensitive moments | 04, 06, 09, 13 |
| No hiring decisions or promises | 09, 12, 13, 14 |
| Keep the call moving | 03, 05, 09, 10, 12 |

## Known gaps

Not covered yet (candidates for the optional extras in docs/process/PLAN.md):
- "Give me a second" (should wait, not ask)
- Candidate wants to stop the call
- Request for clinical or legal advice
- Rambling behavioral answer
- Still incomplete after one follow-up (should move on, not probe again)
- Out-of-state license that isn't compact
- The intro and consent stage
- Answers to the second behavioral question

Each moment has only one wording, so a model that passes might be reacting to the phrasing rather than the situation. The held-out siblings check this partly.

The earlier agent turns in these transcripts were written by hand in a consistent style. Real transcripts made with other prompts will vary more.
