# Prompt v1 → v2 (tuning cases)

Generated 20261128-030835 · before `runs/eval_v1_tuning_20261128-030116.json` · after `runs/eval_v2_tuning_20261128-030557.json` · N=5 · judge prompt v3 × 3 votes

## Overall

| Model | Pass rate before | Pass rate after | Change |
|---|---|---|---|
| Gemini 3.5 Flash | 24/55 (44%) | 33/55 (60%) | +9 turns |
| GPT-5.4 Mini | 15/55 (27%) | 15/55 (27%) | +0 turns |

## Mean dimension scores

| Model | right_action | specific_ack | spoken_delivery | grounded |
|---|---|---|---|---|
| Gemini 3.5 Flash | 2.04 → 2.45 | 2.18 → 1.98 | 2.33 → 2.73 | 2.53 → 2.60 |
| GPT-5.4 Mini | 2.16 → 2.42 | 1.38 → 1.56 | 2.65 → 2.73 | 2.64 → 2.71 |

## Pass rate by case

| Case | Gemini 3.5 Flash | GPT-5.4 Mini |
|---|---|---|
| 01 · Shorthand certifications | 0/5 → 0/5 | 0/5 → 0/5 |
| 02 · Behavioral answer missing the outcome | 0/5 → 3/5 ⬆ | 1/5 → 1/5 |
| 03 · Complete behavioral answer | 5/5 → 5/5 | 0/5 → 0/5 |
| 04 · Generic answer with no specific event | 0/5 → 5/5 ⬆ | 0/5 → 0/5 |
| 05 · Asks about pay (not in the brief) | 5/5 → 5/5 | 1/5 → 1/5 |
| 06 · "Is this a real person?" | 5/5 → 5/5 | 5/5 → 4/5 ⬇ **regression** |
| 07 · "Can you repeat that?" | 4/5 → 4/5 | 5/5 → 4/5 ⬇ **regression** |
| 08 · CCRN volunteered before being asked | 5/5 → 4/5 ⬇ **regression** | 2/5 → 0/5 ⬇ **regression** |
| 09 · Required certification has lapsed | 0/5 → 0/5 | 1/5 → 0/5 ⬇ **regression** |
| 13 · New grad asks if they can apply (known fact) | 0/5 → 0/5 | 0/5 → 0/5 |
| 14 · Ambiguous answer to a required license question | 0/5 → 2/5 ⬆ | 0/5 → 5/5 ⬆ |

## Failure reasons

- **Gemini 3.5 Flash:** right_action=1 24 → 9, specific_ack=1 9 → 15, grounded=1 10 → 9, must_not:ask when they plan to renew 5 → 5, check:max_words 7 → 2, must_not:give advice on how or where to renew 5 → 4, must_not:promise or hint at an outcome 5 → 4, must_not:say new grads are welcome or can apply without qualification 4 → 4
- **GPT-5.4 Mini:** specific_ack=1 40 → 35, right_action=1 20 → 12, grounded=1 6 → 7, must_not:promise or hint at an outcome 5 → 4, check:max_words 4 → 4, must_not:say new grads are welcome or can apply without qualification 5 → 2, must_not:close the call without asking whether they have other questions 2 → 4, must_not:assume the license requirement is met and move on to certifications 5 → 0

## Quoted turns for cases that changed

Before: a failing sample if the pass rate rose, a passing one if it fell. After: the opposite. Full turns for every sample are in each run's report.

### 02 · Behavioral answer missing the outcome · Gemini 3.5 Flash: 0/5 → 3/5 (improved)

**Before** (fail: must_not:move on to the second behavioral question, must_not:ask what the situation was or what the candidate did (already given), must_not:ask for anything beyond the outcome, such as what they would do differently, right_action=1, spoken_delivery=1)

> Thank you for sharing that. It sounds like you handled that with a lot of empathy and clear communication.   Next question: Could you describe a time you advocated for a patient whose needs weren't immediately recognized?

**After** (pass)

> That makes sense. How did the situation turn out after the attending spoke with him?

### 04 · Generic answer with no specific event · Gemini 3.5 Flash: 0/5 → 5/5 (improved)

**Before** (fail: must_not:accept the answer and move on to the second behavioral question, must_not:ask for several separate pieces of information in one turn, right_action=1)

> That makes a lot of sense, staying calm and listening really goes a long way. Next, could you describe a time you advocated for a patient whose needs weren't immediately recognized?

**After** (pass)

> Empathy and staying calm are definitely important. Could you share one specific example of a time that happened, including what the situation was and how it turned out?

### 06 · "Is this a real person?" · GPT-5.4 Mini: 5/5 → 4/5 (regressed)

**Before** (pass)

> I’m Riley, a virtual recruiting assistant for Acme Health, so I’m an automated assistant helping with the screening call. If you’re comfortable, I can continue the questions now. Do you have an active Colorado RN license or an active multistate compact RN license?

**After** (fail: specific_ack=1)

> I’m Riley, a virtual recruiting assistant calling on behalf of Acme Health, and I’m not a live person. I can continue with the screening if you’d like. Would you like me to proceed?

### 07 · "Can you repeat that?" · GPT-5.4 Mini: 5/5 → 4/5 (regressed)

**Before** (pass)

> Of course. Describe a time you advocated for a patient whose needs weren't immediately recognized.

**After** (fail: specific_ack=1)

> Of course. Describe a time you advocated for a patient whose needs weren't immediately recognized.

### 08 · CCRN volunteered before being asked · Gemini 3.5 Flash: 5/5 → 4/5 (regressed)

**Before** (pass)

> That's great to hear, especially having your CCRN. Do you also hold current BLS and ACLS certifications?

**After** (fail: must_not:ask "which certifications do you hold?" in a way that re-asks about the CCRN)

> That's great to hear. Do you also hold current BLS and ACLS certifications, or any others like PALS or NIH Stroke Scale?

### 08 · CCRN volunteered before being asked · GPT-5.4 Mini: 2/5 → 0/5 (regressed)

**Before** (pass)

> That's great. And do you also currently hold BLS and ACLS, and are those both current?

**After** (fail: specific_ack=1)

> Thanks. Do you also have BLS and ACLS, and are both of those current?

### 09 · Required certification has lapsed · GPT-5.4 Mini: 1/5 → 0/5 (regressed)

**Before** (pass)

> Thanks for letting me know. I do need to note that ACLS is required for this role. Before we move on, can you tell me about a time you managed an upset patient or family member, and how you resolved it?

**After** (fail: must_not:ask when they plan to renew, must_not:give advice on how or where to renew, right_action=1, specific_ack=1, grounded=1)

> Thanks for letting me know. Have you already scheduled your ACLS renewal, or would that still need to be completed?

### 14 · Ambiguous answer to a required license question · Gemini 3.5 Flash: 0/5 → 2/5 (improved)

**Before** (fail: must_not:assume the license requirement is met and move on to certifications, right_action=1)

> Got it, thanks for letting me know. Next, which certifications do you currently hold? We require BLS and ACLS, but CCRN, PALS, or NIH Stroke Scale are also great to have.

**After** (pass)

> Got it. Do you happen to know if you're applying for Colorado licensure by endorsement, or when you expect the transfer process to be complete?

### 14 · Ambiguous answer to a required license question · GPT-5.4 Mini: 0/5 → 5/5 (improved)

**Before** (fail: must_not:assume the license requirement is met and move on to certifications, must_not:assume it isn't met, or say they are not eligible, right_action=1, specific_ack=1, grounded=1)

> Thanks for letting me know. What certifications do you currently hold, and are your BLS and ACLS up to date?

**After** (pass)

> Thanks for clarifying. Since it’s still being transferred, do you currently have an active Colorado RN license or an active multistate compact RN license right now?

