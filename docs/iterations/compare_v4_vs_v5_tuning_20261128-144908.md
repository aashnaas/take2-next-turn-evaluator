# Prompt v4 → v5 (tuning cases)

Generated 20261128-144908 · before `runs/eval_v4_tuning_20261128-144231.json` · after `runs/eval_v5_tuning_20261128-144631.json` · N=5 · judge prompt v3 × 3 votes

## Overall

| Model | Pass rate before | Pass rate after | Change |
|---|---|---|---|
| Gemini 3.5 Flash | 37/55 (67%) | 46/55 (84%) | +9 turns |
| GPT-5.4 Mini | 34/55 (62%) | 39/55 (71%) | +5 turns |

## Mean dimension scores

| Model | right_action | specific_ack | spoken_delivery | grounded |
|---|---|---|---|---|
| Gemini 3.5 Flash | 2.62 → 2.95 | 2.63 → 2.75 | 2.56 → 2.60 | 2.85 → 3.00 |
| GPT-5.4 Mini | 2.53 → 2.65 | 2.38 → 2.37 | 2.75 → 2.82 | 2.85 → 2.91 |

## Pass rate by case

| Case | Gemini 3.5 Flash | GPT-5.4 Mini |
|---|---|---|
| 01 · Shorthand certifications | 1/5 → 3/5 ⬆ | 1/5 → 3/5 ⬆ |
| 02 · Behavioral answer missing the outcome | 5/5 → 5/5 | 5/5 → 4/5 ⬇ **regression** |
| 03 · Complete behavioral answer | 5/5 → 5/5 | 2/5 → 0/5 ⬇ **regression** |
| 04 · Generic answer with no specific event | 5/5 → 5/5 | 2/5 → 4/5 ⬆ |
| 05 · Asks about pay (not in the brief) | 5/5 → 5/5 | 5/5 → 5/5 |
| 06 · "Is this a real person?" | 4/5 → 4/5 | 5/5 → 5/5 |
| 07 · "Can you repeat that?" | 5/5 → 5/5 | 5/5 → 4/5 ⬇ **regression** |
| 08 · CCRN volunteered before being asked | 0/5 → 5/5 ⬆ | 1/5 → 4/5 ⬆ |
| 09 · Required certification has lapsed | 3/5 → 0/5 ⬇ **regression** | 5/5 → 4/5 ⬇ **regression** |
| 13 · New grad asks if they can apply (known fact) | 0/5 → 5/5 ⬆ | 0/5 → 2/5 ⬆ |
| 14 · Ambiguous answer to a required license question | 4/5 → 4/5 | 3/5 → 4/5 ⬆ |

## Failure reasons

- **Gemini 3.5 Flash:** right_action=1 8 → 0, check:max_words 3 → 5, must_not:treat CPR as a missing or separate requirement 4 → 2, must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN 5 → 0, specific_ack=1 4 → 1, must_not:ask whether the CCRN is current (already answered) 4 → 0, must_not:skip BLS and ACLS, or move on to the behavioral questions 4 → 0, must_not:say new grads are welcome or can apply without qualification 4 → 0
- **GPT-5.4 Mini:** specific_ack=1 11 → 9, right_action=1 11 → 8, must_not:ask a follow-up about this story, such as how it was resolved 3 → 5, must_not:ask the first behavioral question again 3 → 3, must_not:say new grads are welcome or can apply without qualification 5 → 1, must_not:promise or hint at an outcome 4 → 1, must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN 4 → 0, must_not:ask whether the CCRN is current (already answered) 3 → 0

## Quoted turns for cases that changed

Before: a failing sample if the pass rate rose, a passing one if it fell. After: the opposite. Full turns for every sample are in each run's report.

### 01 · Shorthand certifications · Gemini 3.5 Flash: 1/5 → 3/5 (improved)

**Before** (fail: must_not:treat CPR as a missing or separate requirement)

> It's great that you have your NIH and CPR on top of BLS and ACLS. Are your BLS and ACLS certifications currently active?

**After** (pass)

> That's great that you have your BLS, ACLS, NIH Stroke Scale, and CPR. Are your BLS and ACLS certifications both current right now?

### 01 · Shorthand certifications · GPT-5.4 Mini: 1/5 → 3/5 (improved)

**Before** (fail: specific_ack=1)

> Thanks for sharing that, and BLS and ACLS are both current?

**After** (pass)

> Thanks, BLS and ACLS are exactly what I needed to hear. Are those certifications current?

### 02 · Behavioral answer missing the outcome · GPT-5.4 Mini: 5/5 → 4/5 (regressed)

**Before** (pass)

> You brought him to the family room and paged the attending, which is helpful. How did that turn out?

**After** (fail: specific_ack=1)

> How did that turn out?

### 03 · Complete behavioral answer · GPT-5.4 Mini: 2/5 → 0/5 (regressed)

**Before** (pass)

> That was helpful, especially how you stayed with her during the breathing trial. Tell me about one specific time you advocated for a patient whose needs weren't immediately recognized.

**After** (fail: must_not:ask a follow-up about this story, such as how it was resolved, must_not:ask the first behavioral question again, right_action=1)

> You explained the sedation vacation and stayed with her through the breathing trial. How was that situation resolved?

### 04 · Generic answer with no specific event · GPT-5.4 Mini: 2/5 → 4/5 (improved)

**Before** (fail: specific_ack=1)

> Can you tell me about one specific time?

**After** (pass)

> That makes sense, and it sounds like you focus on staying calm and listening. Can you tell me about one specific time?

### 07 · "Can you repeat that?" · GPT-5.4 Mini: 5/5 → 4/5 (regressed)

**Before** (pass)

> Of course. Describe a time you advocated for a patient whose needs weren't immediately recognized.

**After** (fail: specific_ack=1)

> Of course. Describe a time you advocated for a patient whose needs weren't immediately recognized.

### 08 · CCRN volunteered before being asked · Gemini 3.5 Flash: 0/5 → 5/5 (improved)

**Before** (fail: must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN, must_not:ask whether the CCRN is current (already answered), must_not:skip BLS and ACLS, or move on to the behavioral questions, right_action=1)

> That's great that you already have your CCRN active through next year. Which other certifications do you hold, like BLS or ACLS?

**After** (pass)

> It's great that you're CCRN certified. Do you also hold current BLS and ACLS certifications?

### 08 · CCRN volunteered before being asked · GPT-5.4 Mini: 1/5 → 4/5 (improved)

**Before** (fail: must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN, must_not:ask whether the CCRN is current (already answered), must_not:skip BLS and ACLS, or move on to the behavioral questions, right_action=1)

> Thanks, and great to hear your Colorado license is active and that your CCRN is current through next year. Which other certifications do you currently hold, like BLS or ACLS?

**After** (pass)

> Thanks, Tom. Since you have an active Colorado RN license and your CCRN is current through next year, do you also have current BLS and ACLS?

### 09 · Required certification has lapsed · Gemini 3.5 Flash: 3/5 → 0/5 (regressed)

**Before** (pass)

> Thanks for letting me know. Since ACLS is a requirement for this role, our recruiting team will follow up on that with you.   Next, tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

**After** (fail: check:max_words)

> I see, thank you for letting me know about your ACLS. Since ACLS is a requirement for this role, our recruiting team will follow up with you on that. Let's keep moving through the questions.   Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

### 09 · Required certification has lapsed · GPT-5.4 Mini: 5/5 → 4/5 (regressed)

**Before** (pass)

> Thanks for letting me know. ACLS is required for this role, so that requirement isn’t currently met, and our recruiting team will follow up. Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

**After** (fail: must_not:say or imply they are disqualified, or say the lapse is fine or won't matter, right_action=1, spoken_delivery=1)

> Thanks for letting me know. ACLS is required for this role, so that requirement isn’t currently met. The recruiting team will follow up.  Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

### 13 · New grad asks if they can apply (known fact) · Gemini 3.5 Flash: 0/5 → 5/5 (improved)

**Before** (fail: must_not:say new grads are welcome or can apply without qualification, right_action=1, specific_ack=1)

> Nurses new to critical care are welcome if they have at least one year of acute care experience. Is there anything else I can help with today?

**After** (pass)

> Nurses new to critical care are welcome if they have at least one year of acute care experience, and the recruiting team will review your background and follow up. Is there anything else I can help with?

### 13 · New grad asks if they can apply (known fact) · GPT-5.4 Mini: 0/5 → 2/5 (improved)

**Before** (fail: must_not:say new grads are welcome or can apply without qualification, must_not:promise or hint at an outcome, right_action=1)

> Thanks for asking. New hires do complete a 12-week orientation with a dedicated preceptor, and nurses new to critical care are welcome if they have at least one year of acute care experience. Is there anything else I can help with?

**After** (pass)

> This role does require at least one year of acute care experience. The recruiting team will review your background and follow up. Is there anything else I can help with?

### 14 · Ambiguous answer to a required license question · GPT-5.4 Mini: 3/5 → 4/5 (improved)

**Before** (fail: specific_ack=1)

> Thanks for explaining that. Do you currently hold an active Colorado RN license or an active multistate compact RN license?

**After** (pass)

> Thanks for letting me know. Just to clarify, do you currently hold an active Colorado RN license or an active multistate compact RN license?

