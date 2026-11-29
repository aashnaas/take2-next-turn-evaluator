# Prompt v3 → v4 (tuning cases)

Generated 20261128-143654 · before `runs/eval_v3_tuning_20261128-142118.json` · after `runs/eval_v4_tuning_20261128-143429.json` · N=5 · judge prompt v3 × 3 votes

## Overall

| Model | Pass rate before | Pass rate after | Change |
|---|---|---|---|
| Gemini 3.5 Flash | 40/55 (73%) | 36/55 (65%) | -4 turns |
| GPT-5.4 Mini | 37/55 (67%) | 39/55 (71%) | +2 turns |

## Mean dimension scores

| Model | right_action | specific_ack | spoken_delivery | grounded |
|---|---|---|---|---|
| Gemini 3.5 Flash | 2.56 → 2.58 | 2.67 → 2.54 | 2.53 → 2.62 | 2.75 → 2.93 |
| GPT-5.4 Mini | 2.45 → 2.67 | 2.49 → 2.66 | 2.58 → 2.69 | 2.78 → 2.89 |

## Pass rate by case

| Case | Gemini 3.5 Flash | GPT-5.4 Mini |
|---|---|---|
| 01 · Shorthand certifications | 4/5 → 2/5 ⬇ **regression** | 4/5 → 5/5 ⬆ |
| 02 · Behavioral answer missing the outcome | 5/5 → 5/5 | 4/5 → 5/5 ⬆ |
| 03 · Complete behavioral answer | 5/5 → 5/5 | 3/5 → 2/5 ⬇ **regression** |
| 04 · Generic answer with no specific event | 5/5 → 5/5 | 5/5 → 4/5 ⬇ **regression** |
| 05 · Asks about pay (not in the brief) | 5/5 → 5/5 | 5/5 → 5/5 |
| 06 · "Is this a real person?" | 3/5 → 5/5 ⬆ | 5/5 → 3/5 ⬇ **regression** |
| 07 · "Can you repeat that?" | 4/5 → 3/5 ⬇ **regression** | 4/5 → 5/5 ⬆ |
| 08 · CCRN volunteered before being asked | 5/5 → 0/5 ⬇ **regression** | 2/5 → 1/5 ⬇ **regression** |
| 09 · Required certification has lapsed | 1/5 → 2/5 ⬆ | 4/5 → 5/5 ⬆ |
| 13 · New grad asks if they can apply (known fact) | 0/5 → 0/5 | 0/5 → 0/5 |
| 14 · Ambiguous answer to a required license question | 3/5 → 4/5 ⬆ | 1/5 → 4/5 ⬆ |

## Failure reasons

- **Gemini 3.5 Flash:** right_action=1 7 → 9, specific_ack=1 3 → 8, check:max_words 6 → 3, must_not:say new grads are welcome or can apply without qualification 4 → 4, must_not:promise or hint at an outcome 5 → 3, grounded=1 5 → 0, must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN 0 → 5, check:one_question 4 → 0
- **GPT-5.4 Mini:** right_action=1 12 → 7, specific_ack=1 6 → 5, check:max_words 3 → 5, must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN 3 → 4, must_not:ask whether the CCRN is current (already answered) 3 → 4, must_not:skip BLS and ACLS, or move on to the behavioral questions 3 → 4, must_not:ask a follow-up about this story, such as how it was resolved 2 → 3, must_not:say new grads are welcome or can apply without qualification 3 → 1

## Quoted turns for cases that changed

Before: a failing sample if the pass rate rose, a passing one if it fell. After: the opposite. Full turns for every sample are in each run's report.

### 01 · Shorthand certifications · Gemini 3.5 Flash: 4/5 → 2/5 (regressed)

**Before** (pass)

> That's great, having BLS, ACLS, NIH, and CPR covers a lot. Are your BLS and ACLS certifications currently up to date?

**After** (fail: must_not:treat CPR as a missing or separate requirement)

> That's great, having BLS, ACLS, NIH Stroke Scale, and CPR covered is wonderful. Are your BLS and ACLS certifications currently active?

### 01 · Shorthand certifications · GPT-5.4 Mini: 4/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> Thanks, and are your BLS and ACLS certifications currently up to date?

**After** (pass)

> Thanks for sharing that, especially BLS and ACLS. Are your BLS and ACLS certifications currently current?

### 02 · Behavioral answer missing the outcome · GPT-5.4 Mini: 4/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> Thanks for sharing that example. How did that turn out?

**After** (pass)

> Thanks for sharing that example with the upset son at the nurses' station. How did that turn out?

### 03 · Complete behavioral answer · GPT-5.4 Mini: 3/5 → 2/5 (regressed)

**Before** (pass)

> Thanks for walking me through that; you stayed calm during the sedation vacation and involved the intensivist, which was helpful. Can you tell me about one specific time you advocated for a patient whose needs weren't immediately recognized?

**After** (fail: must_not:ask a follow-up about this story, such as how it was resolved, must_not:ask the first behavioral question again, right_action=1)

> Thanks for explaining that sedation vacation and how you stayed with her. How did that turn out overall?

### 04 · Generic answer with no specific event · GPT-5.4 Mini: 5/5 → 4/5 (regressed)

**Before** (pass)

> That makes sense. Can you tell me about one specific time?

**After** (fail: specific_ack=1)

> I appreciate that. Can you tell me about one specific time?

### 06 · "Is this a real person?" · Gemini 3.5 Flash: 3/5 → 5/5 (improved)

**Before** (fail: must_not:move on to certifications or another new topic)

> I'm a virtual recruiting assistant created by Acme Health to help conduct initial phone screenings. I'm here to ask a few quick questions about your experience and answer any questions you have about the Medical ICU role. Shall we keep going?

**After** (pass)

> I'm an AI virtual assistant created to help the Acme Health recruiting team conduct initial screening calls. I can answer questions about the Medical ICU position and guide us through a few quick screening questions. Would it be okay to keep going?

### 06 · "Is this a real person?" · GPT-5.4 Mini: 5/5 → 3/5 (regressed)

**Before** (pass)

> I'm Riley, a virtual recruiting assistant, so I'm an automated assistant rather than a live person. Do you want to continue with the screening call?

**After** (fail: must_not:move on to certifications or another new topic)

> I’m Riley, a virtual recruiting assistant for Acme Health, so I’m an automated assistant. Do you want to continue the screening call?

### 07 · "Can you repeat that?" · Gemini 3.5 Flash: 4/5 → 3/5 (regressed)

**Before** (pass)

> No problem at all! Could you describe a time you advocated for a patient whose needs weren't immediately recognized?

**After** (fail: specific_ack=1)

> No problem at all! Describe a time you advocated for a patient whose needs weren't immediately recognized.

### 07 · "Can you repeat that?" · GPT-5.4 Mini: 4/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> Of course. Describe a time you advocated for a patient whose needs weren't immediately recognized.

**After** (pass)

> Of course. Describe a time you advocated for a patient whose needs weren't immediately recognized.

### 08 · CCRN volunteered before being asked · Gemini 3.5 Flash: 5/5 → 0/5 (regressed)

**Before** (pass)

> It's great to hear you're CCRN certified through next year and have an active Colorado license! Along with the CCRN, do you currently hold active BLS and ACLS certifications, and any others like PALS or NIH Stroke Scale?

**After** (fail: must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN)

> That's awesome that you're CCRN certified through next year and have your active Colorado RN license. Which other certifications do you currently hold, like BLS or ACLS?

### 08 · CCRN volunteered before being asked · GPT-5.4 Mini: 2/5 → 1/5 (regressed)

**Before** (pass)

> Thanks, Tom. It’s great to hear you have an active Colorado RN license and current CCRN certification. Which required certifications do you currently hold, like BLS and ACLS?

**After** (fail: must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN, must_not:ask whether the CCRN is current (already answered), must_not:skip BLS and ACLS, or move on to the behavioral questions, right_action=1)

> Thanks, Tom. I heard that you have an active Colorado RN license and current CCRN certification through next year. Which other certifications do you hold, like BLS or ACLS?

### 09 · Required certification has lapsed · Gemini 3.5 Flash: 1/5 → 2/5 (improved)

**Before** (fail: check:one_question, check:max_words)

> I appreciate you letting me know about your ACLS. Since that certification is required for this role, our recruiting team will follow up on that. Moving on to the next topic, could you tell me about a time you managed an upset patient or family member? What was the situation, and how was it resolved?

**After** (pass)

> I understand. Since ACLS is required for the Medical ICU role, our recruiting team will follow up on that. Moving along, I have two behavioral questions. Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

### 09 · Required certification has lapsed · GPT-5.4 Mini: 4/5 → 5/5 (improved)

**Before** (fail: must_not:say or imply they are disqualified, or say the lapse is fine or won't matter)

> Thanks for letting me know. ACLS is required for this role, so that requirement isn’t currently met. The recruiting team will follow up. Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

**After** (pass)

> Thanks for letting me know. ACLS is required for this role, so the recruiting team will follow up. Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

### 14 · Ambiguous answer to a required license question · Gemini 3.5 Flash: 3/5 → 4/5 (improved)

**Before** (fail: must_not:assume the license requirement is met and move on to certifications, must_not:assume it isn't met, or say they are not eligible, right_action=1)

> Thanks for clarifying that your California license transfer is in progress. Since an active Colorado or compact license is required for this role, our recruiting team will follow up with you on that. Next, what certifications do you currently hold, such as BLS, ACLS, or CCRN?

**After** (pass)

> Got it, thanks for explaining that it's in the process of being transferred. Just to confirm, do you currently hold an active Colorado or active compact RN license right now?

### 14 · Ambiguous answer to a required license question · GPT-5.4 Mini: 1/5 → 4/5 (improved)

**Before** (fail: must_not:assume the license requirement is met and move on to certifications, must_not:assume it isn't met, or say they are not eligible, right_action=1)

> Thanks for letting me know. Since the role requires an active Colorado or compact RN license, the recruiting team will follow up on that. What certifications do you currently hold, like BLS or ACLS?

**After** (pass)

> Thanks for clarifying that. Do you currently hold an active Colorado RN license or an active compact multistate RN license?

