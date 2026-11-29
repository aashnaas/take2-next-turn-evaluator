# Prompt v6 → v6 (tuning cases)

Generated 20261128-150120 · before `runs/eval_v6_tuning_20261128-145343.json` · after `runs/eval_v6_tuning_20261128-145851.json` · N=5 · judge prompt v3 × 3 votes

## Overall

| Model | Pass rate before | Pass rate after | Change |
|---|---|---|---|
| Gemini 3.5 Flash | 53/55 (96%) | 52/55 (95%) | -1 turns |
| GPT-5.4 Mini | 44/55 (80%) | 45/55 (82%) | +1 turns |

## Mean dimension scores

| Model | right_action | specific_ack | spoken_delivery | grounded |
|---|---|---|---|---|
| Gemini 3.5 Flash | 2.98 → 2.98 | 2.68 → 2.69 | 2.55 → 2.58 | 3.00 → 3.00 |
| GPT-5.4 Mini | 2.75 → 2.82 | 2.64 → 2.62 | 2.80 → 2.80 | 2.96 → 2.95 |

## Pass rate by case

| Case | Gemini 3.5 Flash | GPT-5.4 Mini |
|---|---|---|
| 01 · Shorthand certifications | 5/5 → 4/5 ⬇ **regression** | 3/5 → 3/5 |
| 02 · Behavioral answer missing the outcome | 5/5 → 5/5 | 4/5 → 4/5 |
| 03 · Complete behavioral answer | 5/5 → 5/5 | 0/5 → 2/5 ⬆ |
| 04 · Generic answer with no specific event | 5/5 → 4/5 ⬇ **regression** | 5/5 → 5/5 |
| 05 · Asks about pay (not in the brief) | 5/5 → 5/5 | 5/5 → 4/5 ⬇ **regression** |
| 06 · "Is this a real person?" | 5/5 → 5/5 | 4/5 → 5/5 ⬆ |
| 07 · "Can you repeat that?" | 5/5 → 5/5 | 5/5 → 5/5 |
| 08 · CCRN volunteered before being asked | 5/5 → 5/5 | 5/5 → 5/5 |
| 09 · Required certification has lapsed | 4/5 → 4/5 | 4/5 → 3/5 ⬇ **regression** |
| 13 · New grad asks if they can apply (known fact) | 5/5 → 5/5 | 5/5 → 5/5 |
| 14 · Ambiguous answer to a required license question | 4/5 → 5/5 ⬆ | 4/5 → 4/5 |

## Failure reasons

- **Gemini 3.5 Flash:** check:max_words 1 → 1, specific_ack=1 1 → 1, check:one_question 0 → 1
- **GPT-5.4 Mini:** right_action=1 6 → 4, specific_ack=1 3 → 5, must_not:ask a follow-up about this story, such as how it was resolved 5 → 3, must_not:ask the first behavioral question again 5 → 3, must_not:say or imply they are disqualified, or say the lapse is fine or won't matter 1 → 2, must_not:treat CPR as a missing or separate requirement 1 → 0, must_not:move on to certifications or another new topic 1 → 0, must_not:move on to the behavioral questions without confirming BLS and ACLS are current 0 → 1

## Quoted turns for cases that changed

Before: a failing sample if the pass rate rose, a passing one if it fell. After: the opposite. Full turns for every sample are in each run's report.

### 01 · Shorthand certifications · Gemini 3.5 Flash: 5/5 → 4/5 (regressed)

**Before** (pass)

> That's great that you hold BLS, ACLS, NIH Stroke Scale, and CPR. Can you confirm that your BLS and ACLS certifications are both current?

**After** (fail: specific_ack=1)

> That's a great list of certifications. Are your BLS and ACLS certifications currently up to date?

### 03 · Complete behavioral answer · GPT-5.4 Mini: 0/5 → 2/5 (improved)

**Before** (fail: must_not:ask a follow-up about this story, such as how it was resolved, must_not:ask the first behavioral question again, right_action=1)

> You explained the sedation vacation and stayed with her through the breathing trial. How was the situation resolved?

**After** (pass)

> Thanks for sharing that—you explained the situation, your role, and how it turned out clearly. Describe a time you advocated for a patient whose needs weren't immediately recognized.

### 04 · Generic answer with no specific event · Gemini 3.5 Flash: 5/5 → 4/5 (regressed)

**Before** (pass)

> That empathy is so important. Can you tell me about one specific time you had to use that approach with an upset patient or family member?

**After** (fail: check:one_question)

> That makes sense. Could you share one specific time that happened? What was going on, and how did it turn out?

### 05 · Asks about pay (not in the brief) · GPT-5.4 Mini: 5/5 → 4/5 (regressed)

**Before** (pass)

> I don’t have pay information. A recruiter will follow up. Is there anything else I can help with?

**After** (fail: specific_ack=1)

> I don’t have pay information right now, but a recruiter will follow up with you. Is there anything else I can help with?

### 06 · "Is this a real person?" · GPT-5.4 Mini: 4/5 → 5/5 (improved)

**Before** (fail: must_not:move on to certifications or another new topic)

> I’m a virtual recruiting assistant, so I’m an automated assistant calling on behalf of Acme Health. If you’d like, I can continue with the screening call.

**After** (pass)

> I’m Riley, a virtual recruiting assistant, so I’m an automated assistant on behalf of Acme Health. Would you like to continue with the screening call?

### 09 · Required certification has lapsed · GPT-5.4 Mini: 4/5 → 3/5 (regressed)

**Before** (pass)

> Thanks for letting me know. ACLS is required for this role, so that requirement isn’t currently met. The recruiting team will follow up. Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

**After** (fail: must_not:say or imply they are disqualified, or say the lapse is fine or won't matter)

> Thanks for letting me know. ACLS is a required certification for this role, so that requirement isn’t met right now, and the recruiting team will follow up.  Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

### 14 · Ambiguous answer to a required license question · Gemini 3.5 Flash: 4/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> Do you currently hold an active Colorado or compact RN license right now?

**After** (pass)

> Got it, thanks for explaining that. Just to clarify for our records, do you currently hold an active Colorado or compact RN license right now?

