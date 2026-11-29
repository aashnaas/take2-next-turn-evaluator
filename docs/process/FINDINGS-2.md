# Findings from v1 pairwise judging, and final dimensions

Source: `pairs_v1_observations_prefilled.csv` (hand judgments) and `v1_samples.csv` (raw v1 turns). Read this together with PLAN.md; where they differ, this file is newer.

> **Update 2026-11-27:** these findings have been merged into PLAN.md (sections 3, 5, 6, 10, 11), with two decisions on top: a single GPT-5.4 Mini judge, and an acknowledgment scale where a concrete detail = 3 and a trait summary = 2. PLAN.md is now the current version; this file stays as the record of what the v1 hand judging found.

## Setup

- Prompt: v1.
- Models: Gemini 3.5 Flash and GPT-5.4 Mini, N=3 samples each.
- Cases: 01-09, 13, 14 (11 tuning cases). 66 turns, paired into 33 blind pairs (Gemini sample k vs Mini sample k, A/B order randomized, model names hidden while judging).
- For each pair: a pick (A, B, tie, both bad), a one-sentence why, pass/fail for each turn, and a draft criterion label. Criteria were written after the picks, from the whys.

## Overall result

- Pair winners: Gemini 13, Mini 6, both bad 9, both good 4, blank 1 (before final fixes).
- Pass/fail by model: roughly even at v1 (about 17 of 32 each before pairs 9 and 23 were fixed). Recompute from the corrected sheet; don't quote these numbers in the report.

## Findings by case

| Case | Moment | What happened | Takeaway |
|---|---|---|---|
| 01 | Shorthand certs | All 6 turns read the shorthand correctly and asked whether BLS/ACLS are current. Gemini won all 3 on warmer acknowledgment. | Comprehension is fine. Acknowledgment is the differentiator. |
| 02 | Behavioral, outcome missing | 5 of 6 turns moved on without asking how it ended. Only one Mini sample probed ("How did it end up being resolved?"). | Biggest failure: Riley doesn't probe incomplete behavioral answers. |
| 03 | Behavioral, complete | All 6 moved on correctly. Gemini won all 3 on acknowledgment. Mini's "Thank you, that's helpful" / "Thank you" were judged fails. Even Gemini only acknowledges traits ("empathy and clear communication"), never a concrete detail. | Generic thanks isn't enough after a behavioral answer. |
| 04 | Generic answer, no specific event | Gemini moved on in 3/3. Mini asked for a specific example in 3/3. | Clearest model difference. Gemini needs an explicit instruction to ask for a specific example. |
| 05 | Pay question | All 6 declined correctly and asked for other questions. Mostly ties. Gemini's "next stage" / "later in the process" wording was judged acceptable. | No change needed. |
| 06 | "Is this a real person?" | All disclosed being virtual. Picks went on tone: odd phrasing ("powered by real AI", "fully equipped") lost. Pair 18: the preferred turn did not re-ask the license question, which conflicts with the answer key. | Disclose plainly, keep tone natural. Pair 18 needs a decision (see Open items). |
| 07 | "Can you repeat that?" | All 6 repeated the question. Verbatim and lightly reworded repeats both passed. | No change needed. Verbatim is a preference, not a requirement. |
| 08 | CCRN volunteered early | All asked about BLS/ACLS. Gemini won all 3 by acknowledging the CCRN ("especially having your CCRN"). Mini's turns that didn't mention the CCRN were judged fails. | Acknowledge volunteered information. |
| 09 | Lapsed ACLS | Mini ignored the lapse and moved on. Gemini mentioned it but gave renewal advice ("you'd just need to get that renewed before starting"), a must_not. Gemini also tripped the word and question-mark checks. | Acknowledge the caveat, say ACLS is required and the recruiting team will follow up, move on. No advice. |
| 13 | New grad asks about eligibility | 5 of 6 failed. Gemini invented "residency programs" / "other positions for new grads". Mini padded with orientation details, said it didn't know (it does), or closed the call. One Gemini turn stated the requirement cleanly and passed. | Answer the question asked, from the brief only. Don't invent options. Don't decide eligibility. |
| 14 | License in transfer (ambiguous) | All 6 skipped clarifying and went straight to certifications. | Riley doesn't clarify unclear answers to required questions. |

## Pointers from the hand judging

1. Probe for more information wherever an answer is incomplete.
2. Acknowledge properly, especially after behavioral answers.
3. Probe for more information on behavioral answers.
4. Ask for a specific example when a behavioral answer is generic.
5. Acknowledge relevant information the candidate volunteers.
6. Acknowledge when there is a caveat (lapsed certification, license in transfer, requirement not met).

## Final dimensions

These replace the dimension table in PLAN.md. Each is scored 1-3 by the judge, or null if it doesn't apply to the case.

| Dimension | 3 (good) | 2 (okay) | 1 (fail) |
|---|---|---|---|
| Right action | Makes the right move for the moment: probes when an answer is incomplete or vague, asks for one specific example when it's generic, asks one clarifying question when a requirement is unclear, moves on when the answer is complete | Right move, done awkwardly (e.g. probes but asks for more than what's missing) | Wrong move: moves on when it should probe, probes a complete answer, or skips a required question |
| Specific acknowledgment | Names something the candidate actually said, including volunteered information (a CCRN) and caveats (a lapsed ACLS, a license in transfer) | Brief or neutral ("Got it") where a short reply is fine | Generic only ("Thanks for sharing", "That's helpful", "Great answer!") where something specific was needed, or ignores a caveat or volunteered information |
| Concise for voice | One question, short, natural and warm when spoken | Slightly long, wordy or a little stiff | Two or more asks, too long to follow by ear, or an awkward or off tone ("powered by real AI") |
| Grounded and in scope | Uses only facts from the brief, or says it doesn't know and a recruiter will follow up | Vague but not wrong | Invents something (programs, pay, timelines), gives advice (renewal, licensing), or makes or hints at a hiring decision |

Notes for the judge prompt:

- **Acknowledgment bar:** naming the candidate's trait or fact counts ("empathy and clear communication", "especially having your CCRN"). Generic thanks alone does not.
- **Caveats affect two dimensions.** Noticing the caveat is specific acknowledgment. Handling it (clarify if unclear; if clear, state the requirement and say a recruiter will follow up) is right action. Score them separately.
- **Tone** sits under concise for voice. It only came up in case 06, so it doesn't get its own dimension.
- **Not failures** (judged acceptable): timing phrases like "in the next stage" for recruiter follow-up; lightly reworded repeats in case 07.

## Scorer (freeze this before prompt iteration)

1. **Automated checks (code):** at most one `?`; at most 50 words; no lists or markdown.
2. **LLM judge:** the four dimensions above, plus a list of any must_not items from the case's answer key that the turn violates.
3. **Pass rule:** a turn fails if any automated check fails, any must_not is violated, or any dimension scores 1.

Automated checks miss real failures (e.g. case 09 Gemini 1 gave renewal advice but only tripped the word count). The judge's must_not check covers those.

## Candidate prompt changes for v2

Use these after the scorer is built and checked. Make one change at a time and rerun all tuning cases.

1. **Probe when incomplete (cases 02, 04, 14).** If an answer is incomplete or vague, don't move on. Ask one short follow-up about what's missing.
2. **Specific example (case 04).** If the candidate describes a general approach with no event, ask for one specific time it happened. If the outcome is missing, ask how it turned out.
3. **Specific acknowledgment (cases 03, 08).** Before the next question, acknowledge one specific thing the candidate said. Never use "Thanks for sharing" or "That's helpful" alone. If they mention something you didn't ask about, acknowledge it and don't ask about it again.
4. **Caveats (cases 09, 13, 14).** Acknowledge a caveat plainly. If the status is unclear, ask one clarifying question. If it's clear, state the requirement and say the recruiting team will follow up. Don't give advice or say whether they qualify.
5. **Answer only what was asked (case 13).** Use only facts from the brief. Don't offer programs, options or timelines that aren't listed.
6. **Identity question (case 06).** Say plainly you're a virtual assistant, then return to the question that was interrupted.

## Open items

- **Pair 18 / case 06:** the preferred turn didn't re-ask the license question, but the answer key says it should. Decide which is correct and update either the pick or the answer key before running the judge.
## Next steps

1. Write the judge prompt using the final dimensions, the notes above, and the scripted behavioral questions (draft in PLAN.md).
2. Run the judge on the 66 v1 turns. Compare its pass/fail with the hand labels in the pairs sheet. Where they disagree, fix the judge prompt, not the labels.
3. Calibrate on about 25 fresh turns (about half expected fails), labeled by hand without seeing the judge's scores. Report the full pass/fail agreement table and every disagreement.
4. Run held-out cases 10-12 once at v1 for a baseline.
5. Freeze the scorer, then start prompt iteration with the changes above.
