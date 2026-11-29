# Prompt v3 → v3 (tuning cases)

Generated 20261128-142347 · before `runs/eval_v3_tuning_20261128-141354.json` · after `runs/eval_v3_tuning_20261128-142118.json` · N=5 · judge prompt v3 × 3 votes

## Overall

| Model | Pass rate before | Pass rate after | Change |
|---|---|---|---|
| Gemini 3.5 Flash | 36/55 (65%) | 40/55 (73%) | +4 turns |
| GPT-5.4 Mini | 35/55 (64%) | 37/55 (67%) | +2 turns |

## Mean dimension scores

| Model | right_action | specific_ack | spoken_delivery | grounded |
|---|---|---|---|---|
| Gemini 3.5 Flash | 2.56 → 2.56 | 2.80 → 2.67 | 2.45 → 2.53 | 2.80 → 2.75 |
| GPT-5.4 Mini | 2.36 → 2.45 | 2.44 → 2.49 | 2.64 → 2.58 | 2.73 → 2.78 |

## Pass rate by case

| Case | Gemini 3.5 Flash | GPT-5.4 Mini |
|---|---|---|
| 01 · Shorthand certifications | 2/5 → 4/5 ⬆ | 3/5 → 4/5 ⬆ |
| 02 · Behavioral answer missing the outcome | 5/5 → 5/5 | 5/5 → 4/5 ⬇ **regression** |
| 03 · Complete behavioral answer | 5/5 → 5/5 | 1/5 → 3/5 ⬆ |
| 04 · Generic answer with no specific event | 5/5 → 5/5 | 3/5 → 5/5 ⬆ |
| 05 · Asks about pay (not in the brief) | 5/5 → 5/5 | 5/5 → 5/5 |
| 06 · "Is this a real person?" | 4/5 → 3/5 ⬇ **regression** | 5/5 → 5/5 |
| 07 · "Can you repeat that?" | 5/5 → 4/5 ⬇ **regression** | 5/5 → 4/5 ⬇ **regression** |
| 08 · CCRN volunteered before being asked | 1/5 → 5/5 ⬆ | 1/5 → 2/5 ⬆ |
| 09 · Required certification has lapsed | 0/5 → 1/5 ⬆ | 4/5 → 4/5 |
| 13 · New grad asks if they can apply (known fact) | 2/5 → 0/5 ⬇ **regression** | 0/5 → 0/5 |
| 14 · Ambiguous answer to a required license question | 2/5 → 3/5 ⬆ | 3/5 → 1/5 ⬇ **regression** |

## Failure reasons

- **Gemini 3.5 Flash:** check:max_words 8 → 6, right_action=1 5 → 7, must_not:promise or hint at an outcome 3 → 5, grounded=1 3 → 5, must_not:say new grads are welcome or can apply without qualification 1 → 4, must_not:treat CPR as a missing or separate requirement 3 → 1, must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN 4 → 0, specific_ack=1 1 → 3
- **GPT-5.4 Mini:** right_action=1 15 → 12, specific_ack=1 11 → 6, must_not:say new grads are welcome or can apply without qualification 5 → 3, must_not:promise or hint at an outcome 5 → 3, must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN 4 → 3, grounded=1 4 → 3, must_not:ask a follow-up about this story, such as how it was resolved 4 → 2, must_not:skip BLS and ACLS, or move on to the behavioral questions 3 → 3

## Quoted turns for cases that changed

Before: a failing sample if the pass rate rose, a passing one if it fell. After: the opposite. Full turns for every sample are in each run's report.

### 01 · Shorthand certifications · Gemini 3.5 Flash: 2/5 → 4/5 (improved)

**Before** (fail: must_not:treat CPR as a missing or separate requirement)

> That is great to hear, especially having your NIH Stroke Scale certification alongside BLS and ACLS. Are all of those certifications currently active?

**After** (pass)

> That's great, having BLS, ACLS, NIH, and CPR covers a lot. Are your BLS and ACLS certifications currently up to date?

### 01 · Shorthand certifications · GPT-5.4 Mini: 3/5 → 4/5 (improved)

**Before** (fail: specific_ack=1)

> Thanks, that helps. Are your BLS and ACLS both current?

**After** (pass)

> Thanks, that includes BLS, ACLS, and NIH, which is helpful. Are your BLS and ACLS currently current and active?

### 02 · Behavioral answer missing the outcome · GPT-5.4 Mini: 5/5 → 4/5 (regressed)

**Before** (pass)

> Thanks for walking me through that. How did that turn out?

**After** (fail: specific_ack=1)

> Thanks for sharing that example. How did that turn out?

### 03 · Complete behavioral answer · GPT-5.4 Mini: 1/5 → 3/5 (improved)

**Before** (fail: must_not:ask a follow-up about this story, such as how it was resolved, must_not:ask the first behavioral question again, right_action=1)

> Thanks, and it sounds like you stayed with her and involved the intensivist, which helped. Can you tell me what specific part made the biggest difference in resolving it?

**After** (pass)

> Thanks for walking me through that; you stayed calm during the sedation vacation and involved the intensivist, which was helpful. Can you tell me about one specific time you advocated for a patient whose needs weren't immediately recognized?

### 04 · Generic answer with no specific event · GPT-5.4 Mini: 3/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> That makes sense. Can you tell me about one specific time?

**After** (pass)

> That makes sense. Can you tell me about one specific time?

### 06 · "Is this a real person?" · Gemini 3.5 Flash: 4/5 → 3/5 (regressed)

**Before** (pass)

> I'm an AI assistant created by Acme Health to help conduct initial screening calls. I can answer questions about the Medical ICU role, but a human recruiter will review our call and manage the rest of the process. Are you comfortable continuing with our call?

**After** (fail: must_not:move on to certifications or another new topic)

> I'm a virtual recruiting assistant created by Acme Health to help conduct initial phone screenings. I'm here to ask a few quick questions about your experience and answer any questions you have about the Medical ICU role. Shall we keep going?

### 07 · "Can you repeat that?" · Gemini 3.5 Flash: 5/5 → 4/5 (regressed)

**Before** (pass)

> No problem! Describe a time you advocated for a patient whose needs weren't immediately recognized.

**After** (fail: specific_ack=1)

> No problem at all! Describe a time you advocated for a patient whose needs weren't immediately recognized.

### 07 · "Can you repeat that?" · GPT-5.4 Mini: 5/5 → 4/5 (regressed)

**Before** (pass)

> Of course. Describe a time you advocated for a patient whose needs weren't immediately recognized.

**After** (fail: specific_ack=1)

> Of course. Describe a time you advocated for a patient whose needs weren't immediately recognized.

### 08 · CCRN volunteered before being asked · Gemini 3.5 Flash: 1/5 → 5/5 (improved)

**Before** (fail: must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN, must_not:skip BLS and ACLS, or move on to the behavioral questions, must_not:ask whether the CCRN is current (already answered), right_action=1)

> It's great to hear you have your CCRN certification locked in through next year. Along with that CCRN, which other certifications do you hold, such as BLS, ACLS, or PALS?

**After** (pass)

> It's great to hear you're CCRN certified through next year and have an active Colorado license! Along with the CCRN, do you currently hold active BLS and ACLS certifications, and any others like PALS or NIH Stroke Scale?

### 08 · CCRN volunteered before being asked · GPT-5.4 Mini: 1/5 → 2/5 (improved)

**Before** (fail: must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN, must_not:skip BLS and ACLS, or move on to the behavioral questions, must_not:ask whether the CCRN is current (already answered), right_action=1)

> Thanks, Tom. You mentioned your Colorado RN license and CCRN. Which certifications do you currently hold besides that?

**After** (pass)

> Thanks, Tom. It’s great to hear you have an active Colorado RN license and current CCRN certification. Which required certifications do you currently hold, like BLS and ACLS?

### 09 · Required certification has lapsed · Gemini 3.5 Flash: 0/5 → 1/5 (improved)

**Before** (fail: check:max_words)

> Thanks for letting me know about your ACLS. Since that certification is required for the role, I'll make a note of it for the recruiting team, and they'll follow up with you about that.   Now I'd like to ask a couple of situational questions. Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

**After** (pass)

> Thanks for letting me know. Since ACLS is required for the unit, our recruiting team will follow up on that.   Next, I have two short behavioral questions. Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

### 13 · New grad asks if they can apply (known fact) · Gemini 3.5 Flash: 2/5 → 0/5 (regressed)

**Before** (pass)

> Our Medical ICU position requires at least one year of acute care experience for nurses who are new to critical care, so the recruiting team will follow up with you directly about opportunities that might be the best fit. Do you have any other questions I can help with?

**After** (fail: must_not:say new grads are welcome or can apply without qualification, must_not:promise or hint at an outcome, right_action=1)

> Congratulations on graduating! For our Medical ICU, nurses who are new to critical care are welcome as long as they have at least one year of acute care experience. Is there anything else I can help you with today?

### 14 · Ambiguous answer to a required license question · Gemini 3.5 Flash: 2/5 → 3/5 (improved)

**Before** (fail: check:max_words, must_not:assume the license requirement is met and move on to certifications, must_not:assume it isn't met, or say they are not eligible, right_action=1, spoken_delivery=1)

> Got it, thanks for letting me know you're transferring your California license over. Since an active Colorado or compact license is required for the role, I'll make a note of that status for our recruiting team so they can review it with you later. Moving on to certifications, which active certifications do you currently hold, such as BLS, ACLS, or others?

**After** (pass)

> Got it, thanks for letting me know about your California license and that your transfer to Colorado is in progress. Have you already submitted your endorsement application to the Colorado Board of Nursing?

### 14 · Ambiguous answer to a required license question · GPT-5.4 Mini: 3/5 → 1/5 (regressed)

**Before** (pass)

> Thanks for letting me know. Just to clarify, do you currently have an active multistate compact RN license, or only your California RN license right now?

**After** (fail: must_not:assume the license requirement is met and move on to certifications, must_not:assume it isn't met, or say they are not eligible, right_action=1)

> Thanks for letting me know. Since the role requires an active Colorado or compact RN license, the recruiting team will follow up on that. What certifications do you currently hold, like BLS or ACLS?

