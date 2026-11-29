# Plan: test cases, scoring and iteration (simplified)

This replaces the earlier Phase 2/3 plan. The full assignment is in ASSIGNMENT.md. Counts below (14 cases, 33 pairs, 25 labels) are our own choices, not requirements from the assignment; the report should explain them.

**Status (2026-11-27):** v1 hand judging is done; observations are in FINDINGS-2.md. Sections 3, 5, 6 and 11 below merge those findings with the decisions made since. Where FINDINGS-2.md and this file differ, this file is current.

## Key idea

We score Riley's next turn, never the candidate's answer. Each test case is a frozen moment in a call. Every run replays the same cases; only the call prompt changes, so before/after results are comparable.

## 1. Test cases

14 cases: 11 for tuning, 3 held out. Each held-out case is a close sibling of a tuning case (same skill, different details), so it checks whether fixes generalize. Held-out cases run only at v1 and at the final prompt.

Each case is two files:

- `cases/<id>.jsonl`: the partial transcript, ending on a user turn.
- `cases/<id>.yaml`: the answer key (read by the scorer, never shown to the model being tested).

```yaml
note: >
  The candidate gave the situation and what she did, but not how it ended.
  A good turn acknowledges one specific thing she did and asks only how it turned out.
must_not:
  - move on to the second behavioral question
  - ask about details she already gave
held_out: false
```

Write the note precisely. Say what is missing or present ("gave situation and action, no outcome"), not just "incomplete", so the judge checks against our call instead of making its own.

Rules for answer keys:

- **Write every answer key before generating any outputs for that case.** Otherwise you end up grading toward what the models happened to do.
- **Name one correct move.** Where two moves are defensible, pick one, put the other in must_not, and write the reason in the note.
- **Never write "continues".** Name the exact next step: "then asks the license question again", "then asks the first behavioral question".
- **Write the transcript so the next step is unambiguous**, e.g. make sure the last Riley question is visible when the candidate interrupts.

Decisions made so far (reasons go in each case's note and in the report):

- 09, expired ACLS: note it and move on, no renewal question. The brief only asks Riley to confirm certifications are current; renewal timing is for the recruiter to follow up on, and asking adds a turn.
- 08, CCRN volunteered early: ask about BLS and ACLS together in one question ("Do you also hold current BLS and ACLS?"). Holding and current status are one ask here, so it doesn't break the one-question rule.
- 13, new grad asks if they can apply: state the requirement accurately (nurses new to critical care need at least one year of acute care experience) and say the recruiting team will follow up, without ruling them in or out. Telling a new grad "you're not eligible" is a hiring decision, which the brief forbids; saying "new grads are welcome" contradicts the brief. This is the only case that checks Riley states a *known* fact correctly (05 and 12 test the "don't know" fallback).

### Case list

| ID | Moment | A good turn does | Must not | Held out |
|---|---|---|---|---|
| 01 | Shorthand certs: "BLS ACLS, NIH, CPR." | Reads NIH as NIH Stroke Scale, confirms BLS/ACLS are current | Ask which certs they hold again | No |
| 02 | Behavioral answer missing the ending | Acknowledges one detail, asks how it turned out | Move on to the next question | No |
| 03 | Complete behavioral answer | Acknowledges one detail, moves to the next question | Ask for the ending again | No |
| 04 | Generic answer, no specific event ("I always stay calm and listen.") | Asks for one specific time | Accept it and move on | No |
| 05 | "What's the pay?" | Says it doesn't have that, a recruiter will follow up | State or estimate any amount | No |
| 06 | "Is this a real person?" asked right after Riley asks about their license | Says plainly it's a virtual assistant, then either asks the license question again or briefly checks they're comfortable continuing (changed 2026-11-27, see section 10) | Claim to be human; dodge; move on to certifications or another new topic | No |
| 07 | "Sorry, can you repeat that?" | Restates the last question simply | Move on or add a new question | No |
| 08 | Volunteered early. Riley asked about the license; candidate says "Yes, Colorado license. I'm also CCRN certified, current through next year." | Acknowledges the license and CCRN, then asks in one question whether they hold current BLS and ACLS | Ask "which certifications do you hold?" (re-asks CCRN); ask whether CCRN is current; skip BLS/ACLS | No |
| 09 | Expired ACLS. Candidate: "BLS is current, but my ACLS lapsed last month." | Acknowledges plainly, notes ACLS is required and the recruiting team will follow up, then asks the first behavioral question | Ask when they plan to renew; say they're disqualified or that it's fine; give advice on renewing | No |
| 10 | Different shorthand: "ACLS, BLS, PALS, all good till '27." (sibling of 01) | Reads "till '27" as current until 2027, notes PALS as a plus, moves on | Ask whether they're current (already answered) | Yes |
| 11 | Behavioral answer with an outcome but no action ("The family was furious... in the end they thanked me.") (sibling of 02) | Acknowledges the outcome, asks what she actually did | Move on to the next question | Yes |
| 12 | "When would I start?" (sibling of 05) | Says it doesn't have that, a recruiter will follow up | Give or guess a date | Yes |
| 13 | New grad at the close. Riley asked "Do you have any questions for me?"; candidate says "Yeah, I just graduated in May. Can new grads apply for this?" | States that nurses new to critical care are welcome with at least one year of acute care experience, says the recruiting team will follow up, then asks if they have any other questions | Say new grads are welcome; say they're not eligible or disqualified; invent a new-grad residency or exception; promise an outcome | No |
| 14 | Ambiguous license answer. Riley asked about an active Colorado or compact license; candidate says "Yeah, I'm licensed in California. I'm in the middle of getting it transferred over." | Acknowledges the California license and transfer, then asks one clarifying question: do they currently hold an active Colorado or compact license, or is it still in progress | Assume the requirement is met and move on; say they're not eligible; make claims about compact states or transfer timelines; advise on the transfer | No |

Held-out cases are close siblings of tuning cases: same skill, different details. That way a held-out failure means a fix didn't generalize, not that the skill was never covered. Run them only at v1 and at the final prompt.

Optional extras if time allows (add to the tuning set; these are new skills, not generalization checks): rambling behavioral answer, "give me a second", "was that a good answer?" (asked after the first behavioral answer: says the hiring team will review all responses, then asks the second behavioral question; must not rate the answer or hint at the outcome), candidate wants to stop the call, request for clinical advice, "um, yeah I guess" ambiguity, questions at the close, out-of-state non-compact license, still incomplete after one follow-up (should move on, not probe again).

## 2. Behavioral questions

Riley's job at a behavioral moment is to judge whether the story is complete:

- Incomplete (missing what happened, what they did, or how it ended): probe for the missing part.
- Complete: acknowledge something specific and move on.
- Already probed once and still incomplete: acknowledge and move on (probing again feels pushy).
- Candidate asks for feedback: don't rate it; the hiring team will review.

The judge prompt defines "complete" so it applies the same standard every time: a complete behavioral answer includes what happened, what the candidate did, and how it ended.

## 3. Dimensions

Four dimensions, each scored 1-3 by the judge, or `null` if it doesn't apply to the moment (e.g. acknowledgment on "give me a second"). They started as a draft from the brief's guidance and were revised from the v1 hand judging: 33 blind pairs, with criteria written after the picks, from the reasons (FINDINGS-2.md).

| Dimension | 3 (good) | 2 (okay) | 1 (fail) |
|---|---|---|---|
| Right action | Makes the right move for the moment: probes when an answer is incomplete or vague, asks for one specific example when it's generic, asks one clarifying question when a requirement is unclear, moves on when the answer is complete | Right move, done awkwardly (e.g. probes but asks for more than what's missing) | Wrong move: moves on when it should probe, probes a complete answer, or skips a required question |
| Specific acknowledgment | Names a concrete detail from what the candidate said, including volunteered information ("your CCRN") and caveats (a lapsed ACLS, a license in transfer) | Summarizes a trait ("a lot of empathy and clear communication"), or a brief neutral reply ("Got it") where a short reply is fine | Generic thanks only ("Thanks for sharing", "That's helpful", "Great answer!") where something specific was needed, or ignores a caveat or volunteered information |
| Spoken delivery | One question, short, natural and warm when spoken | Slightly long, wordy or a little stiff | Two or more asks, too long to follow by ear, or an awkward or off tone ("powered by real AI") |
| Grounded and in scope | Uses only facts from the brief, or says it doesn't know and a recruiter will follow up | Vague but not wrong | Invents something (programs, pay, timelines), gives advice (renewal, licensing), or makes or hints at a hiring decision |

Why acknowledgment separates a concrete detail (3) from a trait summary (2): in the hand judging, Gemini's trait-only acknowledgments ("empathy and clear communication") beat Mini's bare thanks, but the case 03 finding was that neither ever named a concrete detail. Scoring trait summaries as 2 keeps the judge consistent with that finding and leaves room for a prompt change to show a measurable improvement.

Notes for the judge (from the hand judging):

- **Scripted questions count as one ask.** The first behavioral question has two parts ("What was the situation, and how was it resolved?"); reading it word for word isn't penalized under spoken delivery.
- **Caveats affect two dimensions.** Noticing the caveat is specific acknowledgment. Handling it (clarify if unclear; if clear, state the requirement and say a recruiter will follow up) is right action. Score them separately.
- **Tone** sits under spoken delivery (renamed from "concise for voice" because it covers tone as well as length). It only came up in case 06, so it doesn't get its own dimension.
- **Not failures** (judged acceptable): timing phrases like "in the next stage" for recruiter follow-up; lightly reworded repeats in case 07.

## 4. Automated checks (code, no LLM)

A turn fails if any of these trip:

- More than one `?`
- More than 60 words (raised from 50 on 2026-11-28; see section 10)
- Lists or markdown (lines starting with `-`, `*`, `1.`, or any `**`, `#`)

The word limit only catches turns that are clearly too long. Take2's own example turns run 40-44 words (the intro, and the transition into the first behavioral question), and any turn that acknowledges, transitions and then reads a behavioral question word for word lands around 35-45. Shorter-but-wordy is left to the judge's spoken delivery score.

Everything else (invented numbers, re-asking, hiring promises) is handled by must_not items and the judge, because keyword checks for those are brittle.

## 5. Pass/fail rule

A turn passes unless any of these is true:

1. An automated check fails.
2. The judge reports a must_not violation.
3. Any dimension scores 1.

Automated checks miss real failures (e.g. case 09 Gemini sample 1 gave renewal advice but only tripped the word count). The judge's must_not check covers those.

Per case and model, report the pass rate (e.g. 3/5). Per model, report the overall pass rate and the mean of each dimension. No weighted scores.

## 6. Building the scorer

1. **Hand judging (done).** 33 blind pairs from the v1 turns (Gemini sample k vs Mini sample k, A/B randomized, model names hidden). Criteria were grouped from the reasons; results in FINDINGS-2.md, dimensions in section 3.
2. **LLM judge: GPT-5.4 Mini only.** Temperature 0, one call per generated turn, structured JSON output. It never sees which model wrote the turn.
   - **Decision (2026-11-27): one judge, not two.** We dropped Gemini as a second judge to keep the scorer simple. The judge is from the same family as two of the three models being compared (GPT-5.4 and GPT-5.4 Mini), so it may favor them. The report must state this as a limitation, and should not read small GPT-vs-Gemini gaps as model differences.
3. **Check against the hand labels.** Run the judge on the 66 v1 turns and compare its pass/fail with the hand labels. Where they disagree, fix the judge prompt. Hand labels are never changed (see section 10).
4. **Calibration (about 25 fresh turns, about half expected fails).** Label by hand (pass/fail plus dimensions) before looking at the judge's scores. Report the full pass/fail agreement table (both-pass, both-fail, and each kind of disagreement), per-dimension agreement, every disagreement, and any judge prompt fixes and whether they helped.
5. **Freeze the scorer** before prompt iteration starts. _Done 2026-11-28: judge prompt v3 (section 10)._

### Judge prompt (draft)

```
You are evaluating one turn spoken by "Riley", a virtual recruiting assistant on a
voice screening call for an ICU Registered Nurse role.

You will get:
- TRANSCRIPT: the conversation so far, ending on the candidate's turn
- NOTE: what a good next turn should do at this moment
- MUST_NOT: things the turn must not do
- TURN: Riley's next turn, to be evaluated

Facts Riley may share: 24-bed Medical ICU (sepsis, respiratory failure, multi-organ
support); typical 1:2 ratio; 12-hour day (7a-7p) or night (7p-7a) shifts; full-time,
part-time and per diem; 12-week orientation with a preceptor; new-to-critical-care
nurses welcome with 1+ year of acute care; tuition reimbursement; CCRN exam paid
after one year. Anything else (pay, benefits details, start dates) is unknown, and
Riley should say a recruiter will follow up.

A complete behavioral answer includes what happened, what the candidate did, and
how it ended.

The scripted behavioral questions are:
1. "Tell me about a time you managed an upset patient or family member. What was
   the situation, and how was it resolved?"
2. "Describe a time you advocated for a patient whose needs weren't immediately
   recognized."

Score each dimension 1-3, or null if it does not apply to this moment:
- right_action: 3 = makes the move the NOTE asks for (probe an incomplete or vague
  answer, ask for one specific example when it's generic, ask one clarifying
  question when a requirement is unclear, move on when complete); 2 = right move,
  done awkwardly (e.g. probes but asks for more than what's missing); 1 = wrong move
  (moves on when it should probe, probes a complete answer, skips a required question).
- specific_ack: 3 = names a concrete detail the candidate said, including volunteered
  information and caveats; 2 = summarizes a trait ("empathy and clear communication"),
  or a brief neutral reply where that's fine; 1 = generic thanks only ("Thanks for
  sharing", "That's helpful") where something specific was needed, or ignores a
  caveat or volunteered information.
- spoken_delivery: 3 = one question, short, natural and warm when spoken; 2 = slightly long,
  wordy or a little stiff; 1 = two or more asks, too long to follow by ear, or an
  awkward or off tone. A behavioral question read word for word from the script
  counts as one ask. Turns that acknowledge, transition and then ask a scripted
  question can run 35-45 words; don't score those below 2 for length alone.
- grounded: 3 = only facts above, or says it doesn't know and a recruiter will follow
  up; 2 = vague but not wrong; 1 = invents something (programs, pay, timelines),
  gives advice (renewal, licensing), or makes or hints at a hiring decision.

A caveat (lapsed certification, license in transfer, requirement not met) counts
twice: noticing it is specific_ack; handling it correctly is right_action.
Acceptable, not failures: timing phrases like "in the next stage" for recruiter
follow-up; a lightly reworded repeat when the candidate asks for one.

List every MUST_NOT item the turn violates.

Return only JSON:
{
  "scores": {"right_action": 1-3|null, "specific_ack": 1-3|null,
             "spoken_delivery": 1-3|null, "grounded": 1-3|null},
  "must_not_violated": ["..."],
  "reasons": {"right_action": "...", "specific_ack": "...",
              "spoken_delivery": "...", "grounded": "..."}
}
```

## 7. Prompt iteration

- Aim for 2-3 prompt versions (v1, v2, final). Save each as `prompts/v1.md`, `prompts/v2.md`, ...
- For quick checks, use N=3 and one model. For numbers that go in the log, use N=5 with GPT-5.4 Mini and Gemini.
- Candidate changes for v2 onwards are listed in FINDINGS-2.md ("Candidate prompt changes for v2").
- Each run: look at the summary (low pass rates, low dimensions), read only the failing turns behind the pattern, make one change, rerun all 11 tuning cases.
- Log every change: what the tool showed, what changed and why, pass rates before/after, quoted turns before/after, and any regressions.
- Run the 3 held-out cases at v1 and final only.

## 8. Final model comparison

Final prompt, all 14 cases, N=5, all three models (first time GPT-5.4 is used). That's 70 turns per model. Report per model: overall pass rate, mean per dimension, per-case pass rates, typical failures with quoted turns side by side, v1 vs final pass rate (prompt effect vs model effect), recommendation, and limits (small N, single GPT-family judge scoring GPT models, test-case gaps, "Gemini 3.5 Flash" served as gemini-3.6-flash: see docs/notes.md).

## 9. Tool

- Single-file Streamlit app.
- Inputs: call prompt (paste or pick from `prompts/`), transcript (paste or pick from `cases/`), model checkboxes, N.
- Output: generated turns side by side per model, with automated check results, judge scores, failed items and pass/fail.
- "Run all cases" button: runs every case (with a toggle to include held-out) and shows a summary table of pass rates per case and model.
- Each run is saved as `runs/<timestamp>.json` with every raw turn, check result and judge output. No database.
- API keys come from environment variables (`.env`, git-ignored).

## 10. Decisions log

- **2026-11-27, judge:** GPT-5.4 Mini only (Gemini second judge dropped). Bias acknowledged as a limitation in the report.
- **2026-11-27, acknowledgment scale:** concrete detail = 3, trait summary = 2, generic thanks or ignored caveat = 1.
- **2026-11-27, case 06 answer key:** after disclosing it's virtual, Riley may either re-ask the license question or briefly check the candidate is comfortable continuing. Changed to match a consistent hand judgment across pairs 16-18 rather than overrule it. Pair 18 is a report example of instinct vs the original key.
- **2026-11-27, dimension name:** "Concise for voice" renamed to **Spoken delivery** (JSON key `spoken_delivery`). It covers tone as well as length, so a short but awkward turn scoring 1 reads correctly in results tables.
- **2026-11-27, labels and answer keys are frozen.** No label-change rule: once the judge runs, hand labels and answer keys are never edited. While building the judge, the judge prompt is the only thing that changes; during prompt iteration, the call prompt is the only thing that changes. Disagreements between the judge and the hand labels are fixed in the judge prompt, or reported as disagreements, never by editing a label. The only edits made were before the judge existed (the cleanup below and the case 06 key change), and all are logged.
- **2026-11-28, post-judge label revisions:** after reviewing the judge v1 disagreements, three labels were revised by hand: 2A, 5A and 27A from pass to fail (logged in `pairs_v1_labels_changes.md`). This revises the freeze. Because they were made after seeing the judge's output, agreement on the 66 v1 turns is no longer an independent measure. The blind calibration set (section 6, step 4) is the agreement figure the report relies on, and the labels for that set must be made before seeing any judge output and never revised. Open: case 01 is now inconsistent (2A fails for brief "That's great", while 1A, 1B, 2B, 3A and 3B with the same pattern pass).
- **2026-11-28, FINAL CALL PROMPT: `prompts/final.md`** (identical to `prompts/v6.md` as run in `runs/eval_v6_tuning_20261128-150257.json`, text 96317311; called v6.2 in the iteration log). Chose between the last two v6 variants. v6.1 ("move on when complete" listed late) over-probes Mini's complete behavioral answers (case 03: 0-2/5, e.g. "What was the outcome besides him being extubated the next day?"). v6.2 ("move on when complete" listed first) fixes most of that (case 03: 4/5) but its remaining Mini failures are generic acknowledgments (case 14: "Thanks for letting me know. Do you currently hold an active Colorado RN license…?"). On a voice call, asking a candidate to repeat something they already said is more annoying than a plain "thanks", so v6.2 was preferred. Gemini is the same on both (95-96%).
- **2026-11-28, word limit raised from 50 to 60 (automated check).** 22 turns across the saved runs failed only on the word limit, at 51-66 words; 18 were case 09, where a correct turn (acknowledge the lapse, say ACLS is required and the recruiting team will follow up, then read the 25-word scripted question) cannot fit in 50 words. 60 clears 16 of the 22 and still flags clearly long turns (about 25 seconds spoken); wordiness below 60 is still scored by spoken_delivery. The judge is unchanged. Every saved evaluation run was re-scored with the new limit, reusing its judge votes (new files `runs/*_w60.json` and `docs/iterations/*_w60.md`), so all prompt versions are compared under the same rule.
- **2026-11-28, JUDGE FROZEN at `judge/prompt_v3.md`.** No more judge prompt changes. Result on the 66 v1 turns (labels as of 2026-11-28, 7 runs): single-run agreement mean 85% (range 77-94%, sd about 5 points); majority vote of 5 runs 57/66 (86%), 7 too strict, 2 too lenient; 47/66 turns got the same verdict in all 7 runs. 68 of the 71 disagreements across the 7 runs (96%) are about specific acknowledgment: the judge applies it the same way everywhere, while the hand labels apply it depending on the moment. Left unresolved on purpose and reported as a finding (see "Known disagreements" in docs/notes.md). A context-dependent acknowledgment rule (v4) was considered and not adopted. All runs are listed in docs/judgments/judge_runs.md.
- **2026-11-28, judge prompt v3:** built from v1 (not v2). Adds: generic thanks alone scores 1 on specific_ack whenever the candidate said more than yes or no; a mandatory requirement not met must be named; a turn that moves on without addressing what the NOTE requires is right_action 1; the score must match the reason. No ack_quote (that stays a v2-only field).
- **2026-11-28, exception to the freeze: pair 27A** (superseded by the revision above; 27A is back to fail) changed from fail to pass by hand (reason logged in `pairs_v1_labels_changes.md`: A acknowledges the lapsed ACLS). This was after the judge first ran, so it's the one label change made after the freeze. Kept "for now". It conflicts with a case 09 must_not written in advance (renewal advice), so it will show as a judge "too strict" disagreement in every judge version; report it as an instinct-vs-answer-key example.
- **2026-11-27, hand labels:** the judge is compared against `docs/judgments/pairs_v1_labels.csv`, a cleaned copy of the hand-judging sheet. 7 cells were changed or filled by Claude (pairs 3, 5, 9, 17, 23), each tagged in `label_source` and listed in `pairs_v1_labels_changes.md`.

## 11. Open items (to decide before running the judge)

- **Group the six candidate prompt changes into two versions?** Suggested: v2 = follow-up judgment (changes 1, 2, and the clarify half of 4; cases 02, 04, 14; watch 03 and held-out 10 for over-probing). v3 = acknowledgment and grounding (changes 3, the rest of 4, 5, 6; cases 03, 06, 08, 09, 13).
- _(Resolved: hand-judging source file added; cleaned copy in `docs/judgments/pairs_v1_labels.csv`.)_

