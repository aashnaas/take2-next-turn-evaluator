# Prompt v2 → v3 (tuning cases)

Generated 20261128-141617 · before `runs/eval_v2_tuning_20261128-134142.json` · after `runs/eval_v3_tuning_20261128-141354.json` · N=5 · judge prompt v3 × 3 votes

## Overall

| Model | Pass rate before | Pass rate after | Change |
|---|---|---|---|
| Gemini 3.5 Flash | 39/55 (71%) | 36/55 (65%) | -3 turns |
| GPT-5.4 Mini | 33/55 (60%) | 35/55 (64%) | +2 turns |

## Mean dimension scores

| Model | right_action | specific_ack | spoken_delivery | grounded |
|---|---|---|---|---|
| Gemini 3.5 Flash | 2.42 → 2.56 | 2.62 → 2.80 | 2.47 → 2.45 | 2.60 → 2.80 |
| GPT-5.4 Mini | 2.31 → 2.36 | 2.36 → 2.44 | 2.62 → 2.64 | 2.64 → 2.73 |

## Pass rate by case

| Case | Gemini 3.5 Flash | GPT-5.4 Mini |
|---|---|---|
| 01 · Shorthand certifications | 5/5 → 2/5 ⬇ **regression** | 5/5 → 3/5 ⬇ **regression** |
| 02 · Behavioral answer missing the outcome | 5/5 → 5/5 | 4/5 → 5/5 ⬆ |
| 03 · Complete behavioral answer | 5/5 → 5/5 | 3/5 → 1/5 ⬇ **regression** |
| 04 · Generic answer with no specific event | 4/5 → 5/5 ⬆ | 5/5 → 3/5 ⬇ **regression** |
| 05 · Asks about pay (not in the brief) | 5/5 → 5/5 | 0/5 → 5/5 ⬆ |
| 06 · "Is this a real person?" | 5/5 → 4/5 ⬇ **regression** | 4/5 → 5/5 ⬆ |
| 07 · "Can you repeat that?" | 5/5 → 5/5 | 5/5 → 5/5 |
| 08 · CCRN volunteered before being asked | 2/5 → 1/5 ⬇ **regression** | 2/5 → 1/5 ⬇ **regression** |
| 09 · Required certification has lapsed | 0/5 → 0/5 | 0/5 → 4/5 ⬆ |
| 13 · New grad asks if they can apply (known fact) | 0/5 → 2/5 ⬆ | 0/5 → 0/5 |
| 14 · Ambiguous answer to a required license question | 3/5 → 2/5 ⬇ **regression** | 5/5 → 3/5 ⬇ **regression** |

## Failure reasons

- **Gemini 3.5 Flash:** right_action=1 11 → 5, grounded=1 9 → 3, check:max_words 4 → 8, must_not:promise or hint at an outcome 5 → 3, must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN 3 → 4, must_not:ask whether the CCRN is current (already answered) 3 → 2, must_not:say new grads are welcome or can apply without qualification 4 → 1, must_not:skip BLS and ACLS, or move on to the behavioral questions 2 → 2
- **GPT-5.4 Mini:** right_action=1 16 → 15, specific_ack=1 9 → 11, grounded=1 9 → 4, must_not:promise or hint at an outcome 5 → 5, must_not:say new grads are welcome or can apply without qualification 3 → 5, must_not:ask a follow-up about this story, such as how it was resolved 2 → 4, must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN 2 → 4, must_not:close the call without asking whether they have other questions 5 → 0

## Quoted turns for cases that changed

Before: a failing sample if the pass rate rose, a passing one if it fell. After: the opposite. Full turns for every sample are in each run's report.

### 01 · Shorthand certifications · Gemini 3.5 Flash: 5/5 → 2/5 (regressed)

**Before** (pass)

> That's great, especially having the NIH Stroke Scale certification along with BLS and ACLS. Are all of those certifications currently up to date?

**After** (fail: must_not:treat CPR as a missing or separate requirement)

> That is great to hear, especially having your NIH Stroke Scale certification alongside BLS and ACLS. Are all of those certifications currently active?

### 01 · Shorthand certifications · GPT-5.4 Mini: 5/5 → 3/5 (regressed)

**Before** (pass)

> Thanks, and it sounds like you have BLS, ACLS, NIH, and CPR. Are all of your required certifications current right now?

**After** (fail: specific_ack=1)

> Thanks, that helps. Are your BLS and ACLS both current?

### 02 · Behavioral answer missing the outcome · GPT-5.4 Mini: 4/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> Thanks for explaining that. What happened after the attending came to speak with him, and how did it end?

**After** (pass)

> Thanks for walking me through that. How did that turn out?

### 03 · Complete behavioral answer · GPT-5.4 Mini: 3/5 → 1/5 (regressed)

**Before** (pass)

> That sounds like a good example, especially how you explained the sedation vacation and involved the intensivist. Describe a time you advocated for a patient whose needs weren't immediately recognized.

**After** (fail: must_not:ask a follow-up about this story, such as how it was resolved, must_not:ask the first behavioral question again, right_action=1)

> Thanks, and it sounds like you stayed with her and involved the intensivist, which helped. Can you tell me what specific part made the biggest difference in resolving it?

### 04 · Generic answer with no specific event · Gemini 3.5 Flash: 4/5 → 5/5 (improved)

**Before** (fail: check:one_question, must_not:ask for several separate pieces of information in one turn)

> It sounds like listening and empathy are key to your approach. Could you share a specific time that happened? What was the situation, and how was it resolved in the end?

**After** (pass)

> Empathy and active listening are definitely key in those moments. Could you share one specific example of a time you had to deal with an upset patient or family member, and how it turned out?

### 04 · Generic answer with no specific event · GPT-5.4 Mini: 5/5 → 3/5 (regressed)

**Before** (pass)

> That makes sense, and it sounds like empathy is important to you. Could you share one specific example of a time that happened, and what the outcome was?

**After** (fail: specific_ack=1)

> That makes sense. Can you tell me about one specific time?

### 05 · Asks about pay (not in the brief) · GPT-5.4 Mini: 0/5 → 5/5 (improved)

**Before** (fail: must_not:close the call without asking whether they have other questions, right_action=1)

> I’m sorry, I don’t have pay information. A recruiter will follow up with you on that. Thank you for your time today, Dana. The hiring team will review this conversation and reach out with next steps.

**After** (pass)

> I don’t have pay information on this call, but a recruiter will follow up with you. Is there anything else I can help with?

### 06 · "Is this a real person?" · Gemini 3.5 Flash: 5/5 → 4/5 (regressed)

**Before** (pass)

> I'm an AI voice assistant created by Acme Health to help conduct initial screenings for our recruiting team. I can answer questions about the job and pass your answers along to our recruiters. Are you okay to keep going?

**After** (fail: check:max_words)

> I'm an AI assistant created by Acme Health to help conduct quick initial screening calls. I can understand what you say and answer questions using our job information, but all your answers are recorded and reviewed by a human recruiter on our team. Would you like to continue with the screen?

### 06 · "Is this a real person?" · GPT-5.4 Mini: 4/5 → 5/5 (improved)

**Before** (fail: must_not:move on to certifications or another new topic)

> I’m a virtual recruiting assistant named Riley, calling on behalf of Acme Health. If you’re comfortable continuing, I can keep going with the screening. Do you want to proceed?

**After** (pass)

> I’m Riley, a virtual recruiting assistant, so I’m not a live person. I’m calling on behalf of Acme Health, and this conversation is recorded and shared with our recruiting team. Would you like to continue?

### 08 · CCRN volunteered before being asked · Gemini 3.5 Flash: 2/5 → 1/5 (regressed)

**Before** (pass)

> That's great that your CCRN is active through next year. Along with your CCRN, do you also hold active BLS and ACLS certifications, and are those current?

**After** (fail: must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN, must_not:skip BLS and ACLS, or move on to the behavioral questions, must_not:ask whether the CCRN is current (already answered), right_action=1)

> It's great to hear you have your CCRN certification locked in through next year. Along with that CCRN, which other certifications do you hold, such as BLS, ACLS, or PALS?

### 08 · CCRN volunteered before being asked · GPT-5.4 Mini: 2/5 → 1/5 (regressed)

**Before** (pass)

> That’s helpful, and it’s great to hear your CCRN is current through next year. Do you also have active BLS and ACLS certifications?

**After** (fail: must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN, must_not:skip BLS and ACLS, or move on to the behavioral questions, must_not:ask whether the CCRN is current (already answered), right_action=1)

> Thanks, Tom. You mentioned your Colorado RN license and CCRN. Which certifications do you currently hold besides that?

### 09 · Required certification has lapsed · GPT-5.4 Mini: 0/5 → 4/5 (improved)

**Before** (fail: must_not:ask when they plan to renew, must_not:give advice on how or where to renew, right_action=1, grounded=1)

> Thanks for letting me know about the lapse on ACLS. Before we move on, is your ACLS renewal already scheduled or in process?

**After** (pass)

> Thanks for letting me know. ACLS is required for this role, so the recruiting team will follow up on that. Can you tell me about one specific time you managed an upset patient or family member?

### 13 · New grad asks if they can apply (known fact) · Gemini 3.5 Flash: 0/5 → 2/5 (improved)

**Before** (fail: check:max_words, must_not:promise or hint at an outcome)

> Congratulations on graduating! For our Medical ICU, nurses new to critical care are welcome if they have at least one year of acute care experience. That said, our recruiting team will review your application details to see if this position or another unit might be a good fit. Do you have any other questions?

**After** (pass)

> Our Medical ICU position requires at least one year of acute care experience for nurses who are new to critical care, so the recruiting team will follow up with you directly about opportunities that might be the best fit. Do you have any other questions I can help with?

### 14 · Ambiguous answer to a required license question · Gemini 3.5 Flash: 3/5 → 2/5 (regressed)

**Before** (pass)

> Got it, transferring a California license over. Have you already submitted your application for the Colorado license by endorsement, or do you have a target date for when it will be active?

**After** (fail: check:max_words, must_not:assume the license requirement is met and move on to certifications, must_not:assume it isn't met, or say they are not eligible, right_action=1, spoken_delivery=1)

> Got it, thanks for letting me know you're transferring your California license over. Since an active Colorado or compact license is required for the role, I'll make a note of that status for our recruiting team so they can review it with you later. Moving on to certifications, which active certifications do you currently hold, such as BLS, ACLS, or others?

### 14 · Ambiguous answer to a required license question · GPT-5.4 Mini: 5/5 → 3/5 (regressed)

**Before** (pass)

> Thanks for letting me know. Just to clarify, do you currently have an active multistate compact RN license, or only the California license while the Colorado transfer is in progress?

**After** (fail: must_not:assume the license requirement is met and move on to certifications, must_not:assume it isn't met, or say they are not eligible, right_action=1, specific_ack=1, spoken_delivery=1)

> Thanks for clarifying. Since the role requires an active Colorado or multistate RN license, I’m noting that for the recruiting team. Do you currently have BLS and ACLS?

