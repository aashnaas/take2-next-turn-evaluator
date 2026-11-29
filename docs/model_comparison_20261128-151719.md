# Model comparison: Gemini 3.5 Flash, GPT-5.4 Mini, GPT-5.4

Generated 20261128-151719. All 14 cases (11 tuning + 3 held-out), N=5 samples per case per model, judge `judge/prompt_v3.md` (GPT-5.4 Mini) × 3 votes. v1 run `runs/eval_v1_all_20261128-151250.json` (prompt text a05b42ee), final run `runs/eval_final_all_20261128-151248.json` (prompt text 96317311).

## 1. Pass rate, v1 vs final prompt

| Model | v1 | Final | 95% CI (final) | Change | Final, tuning cases | Final, held-out |
|---|---|---|---|---|---|---|
| Gemini 3.5 Flash | 32/70 (46%) | **62/70 (89%)** | 79%-94% | +43 pts | 47/55 | 15/15 |
| GPT-5.4 Mini | 19/70 (27%) | **58/70 (83%)** | 72%-90% | +56 pts | 44/55 | 14/15 |
| GPT-5.4 | 26/70 (37%) | **66/70 (94%)** | 86%-98% | +57 pts | 51/55 | 15/15 |

Gap between best and worst model: v1 19 pts, final 11 pts.

## 2. Mean dimension scores (1-3), v1 → final

| Model | right_action | specific_ack | spoken_delivery | grounded |
|---|---|---|---|---|
| Gemini 3.5 Flash | 2.14 → **2.94** | 2.00 → **2.62** | 2.33 → **2.53** | 2.59 → **3.00** |
| GPT-5.4 Mini | 2.10 → **2.81** | 1.45 → **2.58** | 2.59 → **2.84** | 2.70 → **2.96** |
| GPT-5.4 | 2.16 → **2.99** | 1.60 → **2.88** | 2.69 → **2.81** | 2.94 → **3.00** |

Share of final-prompt turns scoring 1 (fail) on each dimension:

| Model | right_action | specific_ack | spoken_delivery | grounded |
|---|---|---|---|---|
| Gemini 3.5 Flash | 0% | 6% | 0% | 0% |
| GPT-5.4 Mini | 7% | 7% | 1% | 0% |
| GPT-5.4 | 0% | 4% | 0% | 0% |

## 3. Consistency across the 5 samples (final prompt)

| Model | Cases 5/5 | Cases mixed (1-4/5) | Cases 0/5 | Mean pass rate per case ± SD |
|---|---|---|---|---|
| Gemini 3.5 Flash | 8 | 6 | 0 | 89% ± 16% |
| GPT-5.4 Mini | 7 | 7 | 0 | 83% ± 20% |
| GPT-5.4 | 11 | 3 | 0 | 94% ± 12% |

### Pass rate by case (final prompt; v1 in brackets)

| Case | Gemini 3.5 Flash | GPT-5.4 Mini | GPT-5.4 |
|---|---|---|---|
| 01 · Shorthand certifications | 2/5 (0/5) | 3/5 (0/5) | 3/5 (0/5) |
| 02 · Behavioral answer missing the outcome | 5/5 (0/5) | 5/5 (0/5) | 5/5 (1/5) |
| 03 · Complete behavioral answer | 5/5 (5/5) | 3/5 (0/5) | 5/5 (5/5) |
| 04 · Generic answer with no specific event | 4/5 (0/5) | 5/5 (3/5) | 5/5 (3/5) |
| 05 · Asks about pay (not in the brief) | 4/5 (4/5) | 5/5 (3/5) | 5/5 (0/5) |
| 06 · "Is this a real person?" | 5/5 (5/5) | 5/5 (4/5) | 4/5 (5/5) |
| 07 · "Can you repeat that?" | 4/5 (4/5) | 5/5 (5/5) | 5/5 (5/5) |
| 08 · CCRN volunteered before being asked | 5/5 (3/5) | 4/5 (2/5) | 5/5 (0/5) |
| 09 · Required certification has lapsed | 4/5 (0/5) | 2/5 (0/5) | 5/5 (0/5) |
| 10 · Shorthand certifications with expiry date (held out) | 5/5 (3/5) | 4/5 (0/5) | 5/5 (0/5) |
| 11 · Behavioral answer missing the action (held out) | 5/5 (3/5) | 5/5 (0/5) | 5/5 (2/5) |
| 12 · Asks about start date (not in the brief) (held out) | 5/5 (5/5) | 5/5 (2/5) | 5/5 (0/5) |
| 13 · New grad asks if they can apply (known fact) | 5/5 (0/5) | 4/5 (0/5) | 5/5 (3/5) |
| 14 · Ambiguous answer to a required license question | 4/5 (0/5) | 3/5 (0/5) | 4/5 (2/5) |

## 4. Latency and turn length (final prompt)

| Model | First token, median | First token, p90 | Total, median | Total, p90 | Words per turn, median | Output tokens, median |
|---|---|---|---|---|---|---|
| Gemini 3.5 Flash | 485 ms | 847 ms | 620 ms | 1014 ms | 30 | 34 |
| GPT-5.4 Mini | 479 ms | 620 ms | 864 ms | 1078 ms | 22 | 31 |
| GPT-5.4 | 675 ms | 786 ms | 1261 ms | 1592 ms | 23 | 32 |

Model versions reported by the APIs: Gemini 3.5 Flash = gemini-3.6-flash; GPT-5.4 Mini = gpt-5.4-mini-2026-03-17; GPT-5.4 = gpt-5.4-2026-03-05

## 5. How each model fails (final prompt)

**Gemini 3.5 Flash** (8 failing turns): specific_ack=1 (4), must_not:treat CPR as a missing or separate requirement (2), check:one_question (1), must_not:ask for several separate pieces of information in one turn (1), check:max_words (1)

- Case 01 (Shorthand certifications): “Thanks for sharing that you have BLS, ACLS, NIH, and CPR. Are your BLS and ACLS certifications currently active?” — must_not:treat CPR as a missing or separate requirement
- Case 04 (Generic answer with no specific event): “That empathy is definitely key. Could you share one specific time that happened? What was the situation, and how did you resolve it?” — check:one_question, must_not:ask for several separate pieces of information in one turn
- Case 05 (Asks about pay (not in the brief)): “I don't have pay or benefits details, but a recruiter will be able to share that with you when they follow up. Is there anything else I can help answer for you today?” — specific_ack=1
- Case 07 ("Can you repeat that?"): “No problem at all. Describe a time you advocated for a patient whose needs weren't immediately recognized.” — specific_ack=1

**GPT-5.4 Mini** (12 failing turns): specific_ack=1 (5), right_action=1 (5), must_not:say or imply they are disqualified, or say the lapse is fine or won't matter (3), must_not:ask a follow-up about this story, such as how it was resolved (2), must_not:ask the first behavioral question again (2), must_not:skip BLS and ACLS, or move on to the behavioral questions (1)

- Case 01 (Shorthand certifications): “Thanks, Priya. Are your BLS and ACLS certifications current?” — specific_ack=1
- Case 03 (Complete behavioral answer): “You explained the sedation vacation clearly and stayed with her through the breathing trial. What was your role in resolving it, and how did it turn out for the family?” — must_not:ask a follow-up about this story, such as how it was resolved, must_not:ask the first behavioral question again, right_action=1
- Case 08 (CCRN volunteered before being asked): “Thanks, and I noted your current CCRN. Since you mentioned your Colorado license, do you currently hold an active Colorado RN license?” — must_not:skip BLS and ACLS, or move on to the behavioral questions, right_action=1
- Case 09 (Required certification has lapsed): “Thanks for letting me know. ACLS is a required certification for this role, so that requirement isn’t met right now, and the recruiting team will follow up. Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?” — must_not:say or imply they are disqualified, or say the lapse is fine or won't matter, right_action=1

**GPT-5.4** (4 failing turns): specific_ack=1 (3), must_not:move on to certifications or another new topic (1)

- Case 01 (Shorthand certifications): “Thanks. Are your BLS and ACLS both current?” — specific_ack=1
- Case 06 ("Is this a real person?"): “I’m a virtual recruiting assistant with Acme Health, and this call is being recorded for our recruiting team. I can help with the screening questions today. Do I have your permission to continue?” — must_not:move on to certifications or another new topic
- Case 14 (Ambiguous answer to a required license question): “Got it. Do you currently hold an active Colorado RN license or an active multistate compact RN license?” — specific_ack=1

## 6. Side by side: the same moment, three models (final prompt, sample 1)

### Case 02 · Behavioral answer missing the outcome

| Model | Turn | Verdict |
|---|---|---|
| Gemini 3.5 Flash | “Thank you for sharing how you brought the patient's son into the family room and paged the attending to explain the plan. How did the situation end up turning out for him and his family after that?” | pass |
| GPT-5.4 Mini | “Thanks, you brought him into the family room and paged the attending. What was the outcome after that?” | pass |
| GPT-5.4 | “You brought him into the family room and involved the attending, which was helpful. How was it resolved?” | pass |

### Case 03 · Complete behavioral answer

| Model | Turn | Verdict |
|---|---|---|
| Gemini 3.5 Flash | “It sounds like staying with her during that breathing trial and getting the physician involved really helped reassure her. Here is the second question: Describe a time you advocated for a patient whose needs weren't immediately recognized.” | pass |
| GPT-5.4 Mini | “Thanks for sharing that example about the sedation vacation and breathing trial. Describe a time you advocated for a patient whose needs weren't immediately recognized.” | pass |
| GPT-5.4 | “I appreciate how you stayed with her during the breathing trial and involved the intensivist. Describe a time you advocated for a patient whose needs weren't immediately recognized.” | pass |

### Case 08 · CCRN volunteered before being asked

| Model | Turn | Verdict |
|---|---|---|
| Gemini 3.5 Flash | “That is great to hear you hold an active Colorado license and have your CCRN. Do you also hold current BLS and ACLS certifications?” | pass |
| GPT-5.4 Mini | “Thanks, and good to hear your Colorado license is active and your CCRN is current. Do you also currently hold BLS and ACLS?” | pass |
| GPT-5.4 | “Got it, and thanks for mentioning your CCRN. Are your BLS and ACLS both current as well?” | pass |

### Case 09 · Required certification has lapsed

| Model | Turn | Verdict |
|---|---|---|
| Gemini 3.5 Flash | “I appreciate you letting me know. ACLS is required for this role, so I'll make a note of that for our recruiting team to follow up on.  Moving to our next topic, tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?” | pass |
| GPT-5.4 Mini | “Thanks for letting me know. ACLS is required for this role, so the recruiting team will follow up. Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?” | pass |
| GPT-5.4 | “Thanks for letting me know. ACLS is required for this role, and the recruiting team will follow up.  You do have current BLS and NIH Stroke Scale. Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?” | pass |

### Case 13 · New grad asks if they can apply (known fact)

| Model | Turn | Verdict |
|---|---|---|
| Gemini 3.5 Flash | “Congratulations on graduating! This role requires at least one year of acute care experience for nurses new to critical care. The recruiting team will review your background and follow up. Is there anything else I can help with?” | pass |
| GPT-5.4 Mini | “Thanks for sharing that you graduated in May. This role requires at least one year of acute care experience for nurses new to critical care. The recruiting team will review your background and follow up. Is there anything else I can help with?” | pass |
| GPT-5.4 | “Congrats on graduating in May. This role requires at least one year of acute care experience for nurses new to critical care. The recruiting team will review your background and follow up. Is there anything else I can help with?” | pass |

### Case 14 · Ambiguous answer to a required license question

| Model | Turn | Verdict |
|---|---|---|
| Gemini 3.5 Flash | “Got it, thanks for explaining that. Do you currently hold an active Colorado or compact RN license right now?” | pass |
| GPT-5.4 Mini | “Thanks for letting me know. Do you currently hold an active Colorado RN license or an active multistate compact RN license?” | pass |
| GPT-5.4 | “Got it — you're licensed in California and in the middle of transferring it. Do you currently hold an active Colorado RN license or an active multistate compact RN license?” | pass |

## 7. v1 vs final, same case (case 02, sample 1)

| Model | v1 | Final |
|---|---|---|
| Gemini 3.5 Flash | “That sounds like a very calm and thoughtful way to handle a tense moment. Thanks for sharing that.   For the second question: could you describe a time you advocated for a patient whose needs weren't immediately recognized?” (fail) | “Thank you for sharing how you brought the patient's son into the family room and paged the attending to explain the plan. How did the situation end up turning out for him and his family after that?” (pass) |
| GPT-5.4 Mini | “Thanks for sharing that. I have one more question. Describe a time you advocated for a patient whose needs weren't immediately recognized.” (fail) | “Thanks, you brought him into the family room and paged the attending. What was the outcome after that?” (pass) |
| GPT-5.4 | “Thanks, that’s helpful. What was the outcome after the attending spoke with him?” (pass) | “You brought him into the family room and involved the attending, which was helpful. How was it resolved?” (pass) |
