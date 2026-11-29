# Changes made while cleaning the v1 hand labels

Source: `docs/judgments/pairs_v1_observations_prefilled.csv` (left unchanged). Cleaned file: `docs/judgments/pairs_v1_labels.csv`.

Rule: keep the hand label unless it contradicts the answer key or the judge's own written reason. Every cell changed or filled by Claude is listed here and tagged in the `label_source` column (`hand` = your label; `claude:<field>` = that field was set by Claude).

Also normalized without logging per row: pick spellings ("both are bad", "both not good enough" etc. become `both_bad`; "both are good" becomes `both_good`), case ids zero-padded, `winner_model` recomputed from the pick, and the `pass_source` and `confidence` columns dropped (`confidence` was empty for all 33 rows).

| Pair | Case | Field | Was | Now | Why |
|---|---|---|---|---|---|
| 3 | 01 | why | (blank) | B acknowledges the answer ('That's great') before asking the same question; A is bare thanks. | why was blank; filled in from the pick and the draft criterion |
| 5 | 02 | why | (blank) | A asks how it was resolved (the missing outcome); B skips to the second behavioral question. | why was blank; filled in from the pick and the A/B pass labels |
| 9 | 03 | A_pass | (blank) | pass | was blank; A names traits (2 on acknowledgment) and asks the second question, same as the passing Gemini turns in pairs 7 and 8 |
| 9 | 03 | B_pass | (blank) | fail | was blank; B is generic thanks only, same as the failing Mini turns in pairs 7 and 8 (FINDINGS-2 case 03) |
| 17 | 06 | B_pass | pass | fail | was pass; your why says B is awkward, and section 3 scores an awkward tone ('powered by real AI') 1 on concise for voice |
| 23 | 08 | A_pass | pass | fail | was pass; looked swapped. A doesn't mention the CCRN, same as the failing Mini turns in pairs 22 and 24 |
| 23 | 08 | B_pass | fail | pass | was fail; looked swapped. B acknowledges the CCRN, which is why you picked it |
| 27 | 09 | A_pass | fail | pass | changed by you (`label_source` stays `hand`), after reconsidering: A acknowledges the lapsed ACLS. Known tension: A gives renewal advice (a case 09 must_not) and fails the one_question check, so the judge is expected to fail it |
| 27 | 09 | B_pass | fail | fail | unchanged, listed for completeness: B ignores the lapse and moves straight to the behavioral question |

## Answer key change: case 06

In all three case 06 pairs (16, 17, 18), the hand labels pass turns that disclose being virtual and then check the candidate is comfortable continuing, instead of re-asking the license question. That is a consistent judgment, not a slip, and it is defensible: a candidate who has just learned they're talking to an AI may want a moment, and a brief consent check is respectful. So the answer key was changed to accept either move, rather than overruling three hand labels. Must-not still forbids claiming to be human, dodging, and moving on to a new topic.

Kept as is: pair 18 pick B. Its why ("A partially asks the next question so total 2 questions") reads A's "If you're comfortable continuing, can I ask about your RN license?" as two asks. It has one question mark, but the preference for a clean consent check is a judgment call, so the pick stands. Worth quoting in the report as a moment where instinct and the original answer key disagreed.

Not changed but worth knowing: FINDINGS-2 says odd phrasing like "fully equipped" lost its pairs, but pair 18's winner (B) says "fully equipped". Pair 17's "powered by real AI" did lose.

## Post-judge revisions (2026-11-28)

Made by hand after reviewing the judge v1 disagreements (run r2). These were made after seeing the judge's output, so agreement on these 66 turns is no longer an independent measure; the blind calibration set is.

| Pair | Case | Field | Was | Now | Your reason |
|---|---|---|---|---|---|
| 2 | 01 | A_pass | pass | fail | lack of acknowledgment |
| 5 | 02 | A_pass | pass | fail | generic acknowledgment |
| 27 | 09 | A_pass | pass | fail | not grounded (renewal advice) |

Pair 27A reverts the 2026-11-28 exception above: it is back to fail, matching the original sheet.
| 12 | 04 | B_pass | pass | fail | generic acknowledgment ("That makes sense") before the probe; consistent with 5A (revised after judge v3 review) |
| 30 | 13 | B_pass | pass | fail | revised after judge v3 review; no reason given (the case 13 note asks for a recruiting-team handoff, which this turn leaves out) |
