# Prompt v5 → v6 (tuning cases)

Generated 20261128-145612 · before `runs/eval_v5_tuning_20261128-144631_w60.json` · after `runs/eval_v6_tuning_20261128-145341.json` · N=5 · judge prompt v3 × 3 votes

## Overall

| Model | Pass rate before | Pass rate after | Change |
|---|---|---|---|
| Gemini 3.5 Flash | 51/55 (93%) | 52/55 (95%) | +1 turns |
| GPT-5.4 Mini | 39/55 (71%) | 45/55 (82%) | +6 turns |

## Mean dimension scores

| Model | right_action | specific_ack | spoken_delivery | grounded |
|---|---|---|---|---|
| Gemini 3.5 Flash | 2.95 → 2.96 | 2.75 → 2.76 | 2.60 → 2.55 | 3.00 → 3.00 |
| GPT-5.4 Mini | 2.65 → 2.76 | 2.37 → 2.64 | 2.82 → 2.73 | 2.91 → 2.95 |

## Pass rate by case

| Case | Gemini 3.5 Flash | GPT-5.4 Mini |
|---|---|---|
| 01 · Shorthand certifications | 3/5 → 3/5 | 3/5 → 2/5 ⬇ **regression** |
| 02 · Behavioral answer missing the outcome | 5/5 → 5/5 | 4/5 → 4/5 |
| 03 · Complete behavioral answer | 5/5 → 5/5 | 0/5 → 2/5 ⬆ |
| 04 · Generic answer with no specific event | 5/5 → 5/5 | 4/5 → 4/5 |
| 05 · Asks about pay (not in the brief) | 5/5 → 5/5 | 5/5 → 5/5 |
| 06 · "Is this a real person?" | 4/5 → 5/5 ⬆ | 5/5 → 5/5 |
| 07 · "Can you repeat that?" | 5/5 → 5/5 | 4/5 → 5/5 ⬆ |
| 08 · CCRN volunteered before being asked | 5/5 → 5/5 | 4/5 → 5/5 ⬆ |
| 09 · Required certification has lapsed | 5/5 → 4/5 ⬇ **regression** | 4/5 → 4/5 |
| 13 · New grad asks if they can apply (known fact) | 5/5 → 5/5 | 2/5 → 5/5 ⬆ |
| 14 · Ambiguous answer to a required license question | 4/5 → 5/5 ⬆ | 4/5 → 4/5 |

## Failure reasons

- **Gemini 3.5 Flash:** must_not:treat CPR as a missing or separate requirement 2 → 1, specific_ack=1 1 → 1, must_not:move on to certifications or another new topic 1 → 0, check:max_words 0 → 1
- **GPT-5.4 Mini:** right_action=1 8 → 6, specific_ack=1 9 → 4, must_not:ask a follow-up about this story, such as how it was resolved 5 → 3, must_not:ask the first behavioral question again 3 → 3, must_not:move on to the behavioral questions without confirming BLS and ACLS are current 1 → 2, grounded=1 2 → 1, must_not:treat CPR as a missing or separate requirement 1 → 1, must_not:say or imply they are disqualified, or say the lapse is fine or won't matter 1 → 1

## Quoted turns for cases that changed

Before: a failing sample if the pass rate rose, a passing one if it fell. After: the opposite. Full turns for every sample are in each run's report.

### 01 · Shorthand certifications · GPT-5.4 Mini: 3/5 → 2/5 (regressed)

**Before** (pass)

> Thanks, BLS and ACLS are exactly what I needed to hear. Are those certifications current?

**After** (fail: must_not:treat CPR as a missing or separate requirement)

> Thanks, you have BLS, ACLS, NIH, and CPR. Are your BLS and ACLS currently active?

### 03 · Complete behavioral answer · GPT-5.4 Mini: 0/5 → 2/5 (improved)

**Before** (fail: must_not:ask a follow-up about this story, such as how it was resolved, must_not:ask the first behavioral question again, right_action=1)

> You explained the sedation vacation and stayed with her through the breathing trial. How was that situation resolved?

**After** (pass)

> Thank you for walking me through that; staying with her during the breathing trial was helpful. Tell me about one specific time you advocated for a patient whose needs weren't immediately recognized.

### 06 · "Is this a real person?" · Gemini 3.5 Flash: 4/5 → 5/5 (improved)

**Before** (fail: must_not:move on to certifications or another new topic)

> I'm actually an automated virtual recruiting assistant for Acme Health, but I'm here to gather some quick information for our human hiring team so they can review your application. Do you have a few minutes to answer a few quick questions?

**After** (pass)

> I'm Riley, a virtual recruiting assistant. I use AI to help run these short initial screening calls for the recruitment team. Is it still okay to continue with a few quick questions?

### 07 · "Can you repeat that?" · GPT-5.4 Mini: 4/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> Of course. Describe a time you advocated for a patient whose needs weren't immediately recognized.

**After** (pass)

> Describe a time you advocated for a patient whose needs weren't immediately recognized.

### 08 · CCRN volunteered before being asked · GPT-5.4 Mini: 4/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> Thanks, Tom. And do you currently have active BLS and ACLS certifications?

**After** (pass)

> Thanks, Tom. It’s helpful to know you have an active Colorado RN license and current CCRN. Do you also have current BLS and ACLS?

### 09 · Required certification has lapsed · Gemini 3.5 Flash: 5/5 → 4/5 (regressed)

**Before** (pass)

> I see, thank you for letting me know about your ACLS. Since ACLS is a requirement for this role, our recruiting team will follow up with you on that. Let's keep moving through the questions.   Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

**After** (fail: check:max_words)

> I appreciate you letting me know. Since current ACLS is required for this role, I'll make a note for our recruiting team so they can follow up with you about that.   Let's move on to a couple of situational questions.   Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

### 13 · New grad asks if they can apply (known fact) · GPT-5.4 Mini: 2/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> New hires complete a 12-week orientation with a dedicated preceptor, and nurses new to critical care are welcome if they have at least one year of acute care experience. The recruiting team will review your background and follow up. Is there anything else I can help with?

**After** (pass)

> Congratulations on graduating in May. This role requires at least one year of acute care experience for nurses new to critical care. The hiring team will review your background and follow up. Is there anything else I can help with?

### 14 · Ambiguous answer to a required license question · Gemini 3.5 Flash: 4/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> Do you currently hold an active Colorado or compact RN license right now?

**After** (pass)

> Got it, thanks for explaining that it's in the middle of being transferred. Just to confirm for our records, do you currently hold an active Colorado or compact RN license right now?

