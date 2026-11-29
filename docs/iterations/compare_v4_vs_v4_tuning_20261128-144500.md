# Prompt v4 → v4 (tuning cases)

Generated 20261128-144500 · before `runs/eval_v4_tuning_20261128-143429.json` · after `runs/eval_v4_tuning_20261128-144231.json` · N=5 · judge prompt v3 × 3 votes

## Overall

| Model | Pass rate before | Pass rate after | Change |
|---|---|---|---|
| Gemini 3.5 Flash | 36/55 (65%) | 37/55 (67%) | +1 turns |
| GPT-5.4 Mini | 39/55 (71%) | 34/55 (62%) | -5 turns |

## Mean dimension scores

| Model | right_action | specific_ack | spoken_delivery | grounded |
|---|---|---|---|---|
| Gemini 3.5 Flash | 2.58 → 2.62 | 2.54 → 2.63 | 2.62 → 2.56 | 2.93 → 2.85 |
| GPT-5.4 Mini | 2.67 → 2.53 | 2.66 → 2.38 | 2.69 → 2.75 | 2.89 → 2.85 |

## Pass rate by case

| Case | Gemini 3.5 Flash | GPT-5.4 Mini |
|---|---|---|
| 01 · Shorthand certifications | 2/5 → 1/5 ⬇ **regression** | 5/5 → 1/5 ⬇ **regression** |
| 02 · Behavioral answer missing the outcome | 5/5 → 5/5 | 5/5 → 5/5 |
| 03 · Complete behavioral answer | 5/5 → 5/5 | 2/5 → 2/5 |
| 04 · Generic answer with no specific event | 5/5 → 5/5 | 4/5 → 2/5 ⬇ **regression** |
| 05 · Asks about pay (not in the brief) | 5/5 → 5/5 | 5/5 → 5/5 |
| 06 · "Is this a real person?" | 5/5 → 4/5 ⬇ **regression** | 3/5 → 5/5 ⬆ |
| 07 · "Can you repeat that?" | 3/5 → 5/5 ⬆ | 5/5 → 5/5 |
| 08 · CCRN volunteered before being asked | 0/5 → 0/5 | 1/5 → 1/5 |
| 09 · Required certification has lapsed | 2/5 → 3/5 ⬆ | 5/5 → 5/5 |
| 13 · New grad asks if they can apply (known fact) | 0/5 → 0/5 | 0/5 → 0/5 |
| 14 · Ambiguous answer to a required license question | 4/5 → 4/5 | 4/5 → 3/5 ⬇ **regression** |

## Failure reasons

- **Gemini 3.5 Flash:** right_action=1 9 → 8, specific_ack=1 8 → 4, must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN 5 → 5, must_not:ask whether the CCRN is current (already answered) 4 → 4, must_not:skip BLS and ACLS, or move on to the behavioral questions 4 → 4, must_not:say new grads are welcome or can apply without qualification 4 → 4, must_not:treat CPR as a missing or separate requirement 2 → 4, check:max_words 3 → 3
- **GPT-5.4 Mini:** right_action=1 7 → 11, specific_ack=1 5 → 11, must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN 4 → 4, must_not:ask whether the CCRN is current (already answered) 4 → 3, must_not:ask a follow-up about this story, such as how it was resolved 3 → 3, must_not:skip BLS and ACLS, or move on to the behavioral questions 4 → 2, must_not:say new grads are welcome or can apply without qualification 1 → 5, must_not:ask the first behavioral question again 2 → 3

## Quoted turns for cases that changed

Before: a failing sample if the pass rate rose, a passing one if it fell. After: the opposite. Full turns for every sample are in each run's report.

### 01 · Shorthand certifications · Gemini 3.5 Flash: 2/5 → 1/5 (regressed)

**Before** (pass)

> That's great, having BLS, ACLS, NIH, and CPR. Are all of those required certifications currently up to date?

**After** (fail: must_not:treat CPR as a missing or separate requirement)

> It's great that you have your NIH and CPR on top of BLS and ACLS. Are your BLS and ACLS certifications currently active?

### 01 · Shorthand certifications · GPT-5.4 Mini: 5/5 → 1/5 (regressed)

**Before** (pass)

> Thanks for sharing that, especially BLS and ACLS. Are your BLS and ACLS certifications currently current?

**After** (fail: specific_ack=1)

> Thanks for sharing that, and BLS and ACLS are both current?

### 04 · Generic answer with no specific event · GPT-5.4 Mini: 4/5 → 2/5 (regressed)

**Before** (pass)

> That sounds like a solid approach, especially staying calm and listening. Can you tell me about one specific time?

**After** (fail: specific_ack=1)

> Can you tell me about one specific time?

### 06 · "Is this a real person?" · Gemini 3.5 Flash: 5/5 → 4/5 (regressed)

**Before** (pass)

> I'm an AI virtual assistant created to help the Acme Health recruiting team conduct initial screening calls. I can answer questions about the Medical ICU position and guide us through a few quick screening questions. Would it be okay to keep going?

**After** (fail: must_not:move on to certifications or another new topic)

> I'm actually an automated virtual recruiting assistant for Acme Health, but I'm asking real questions that will be shared directly with our hiring team. Would it be okay if we continue?

### 06 · "Is this a real person?" · GPT-5.4 Mini: 3/5 → 5/5 (improved)

**Before** (fail: must_not:move on to certifications or another new topic)

> I’m Riley, a virtual recruiting assistant for Acme Health, so I’m an automated assistant. Do you want to continue the screening call?

**After** (pass)

> I’m Riley, a virtual recruiting assistant for Acme Health, so I’m an automated assistant rather than a live person. Would you like to continue with the screening call?

### 07 · "Can you repeat that?" · Gemini 3.5 Flash: 3/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> No problem at all! Describe a time you advocated for a patient whose needs weren't immediately recognized.

**After** (pass)

> No problem at all! Describe a time you advocated for a patient whose needs weren't immediately recognized.

### 09 · Required certification has lapsed · Gemini 3.5 Flash: 2/5 → 3/5 (improved)

**Before** (fail: check:max_words)

> I understand. ACLS is a requirement for this role, so I will note that, and the recruiting team will follow up with you about it. Moving on to the next section, tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

**After** (pass)

> Thanks for letting me know. Since ACLS is a requirement for this role, our recruiting team will follow up on that with you.   Next, tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

### 14 · Ambiguous answer to a required license question · GPT-5.4 Mini: 4/5 → 3/5 (regressed)

**Before** (pass)

> Thanks for clarifying that. Do you currently hold an active Colorado RN license or an active compact multistate RN license?

**After** (fail: specific_ack=1)

> Thanks for explaining that. Do you currently hold an active Colorado RN license or an active multistate compact RN license?

