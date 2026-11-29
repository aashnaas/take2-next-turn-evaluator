# Prompt v1 → final (held-out cases)

Generated 20261128-151030 · before `runs/eval_v1_held-out_20261128-030341_w60.json` · after `runs/eval_final_held-out_20261128-150951.json` · N=5 · judge prompt v3 × 3 votes

## Overall

| Model | Pass rate before | Pass rate after | Change |
|---|---|---|---|
| Gemini 3.5 Flash | 10/15 (67%) | 15/15 (100%) | +5 turns |
| GPT-5.4 Mini | 2/15 (13%) | 14/15 (93%) | +12 turns |

## Mean dimension scores

| Model | right_action | specific_ack | spoken_delivery | grounded |
|---|---|---|---|---|
| Gemini 3.5 Flash | 2.60 → 3.00 | 2.33 → 2.67 | 2.20 → 2.40 | 3.00 → 3.00 |
| GPT-5.4 Mini | 1.80 → 3.00 | 1.20 → 2.40 | 2.40 → 3.00 | 2.93 → 3.00 |

## Pass rate by case

| Case | Gemini 3.5 Flash | GPT-5.4 Mini |
|---|---|---|
| 10 · Shorthand certifications with expiry date | 3/5 → 5/5 ⬆ | 1/5 → 5/5 ⬆ |
| 11 · Behavioral answer missing the action | 2/5 → 5/5 ⬆ | 0/5 → 4/5 ⬆ |
| 12 · Asks about start date (not in the brief) | 5/5 → 5/5 | 1/5 → 5/5 ⬆ |

## Failure reasons

- **Gemini 3.5 Flash:** must_not:move on to the second behavioral question 3 → 0, must_not:ask for anything beyond the candidate's actions 3 → 0, right_action=1 3 → 0, check:one_question 2 → 0, specific_ack=1 2 → 0, must_not:ask what the situation was or how it ended (already given) 2 → 0, spoken_delivery=1 2 → 0
- **GPT-5.4 Mini:** specific_ack=1 13 → 1, right_action=1 9 → 0, must_not:move on to the second behavioral question 5 → 0, must_not:ask for anything beyond the candidate's actions 5 → 0, check:max_words 4 → 0, must_not:close the call without asking whether they have other questions 4 → 0, spoken_delivery=1 2 → 0, must_not:ask what the situation was or how it ended (already given) 1 → 0

## Quoted turns for cases that changed

Before: a failing sample if the pass rate rose, a passing one if it fell. After: the opposite. Full turns for every sample are in each run's report.

### 10 · Shorthand certifications with expiry date · Gemini 3.5 Flash: 3/5 → 5/5 (improved)

**Before** (fail: check:one_question)

> That's fantastic. It's great that your BLS, ACLS, and PALS are all current.   Next, I have a couple of behavioral questions for you. First, can you tell me about a time you managed an upset patient or family member? What was the situation, and how was it resolved?

**After** (pass)

> That's great that your ACLS, BLS, and PALS are all current through 2027.   Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

### 10 · Shorthand certifications with expiry date · GPT-5.4 Mini: 1/5 → 5/5 (improved)

**Before** (fail: specific_ack=1)

> Thanks, that’s helpful. Can you tell me about a time you managed an upset patient or family member, what the situation was, and how you resolved it?

**After** (pass)

> Thanks for confirming your current ACLS and BLS through 2027. Tell me about a time you managed an upset patient or family member. What was the situation, and how was it resolved?

### 11 · Behavioral answer missing the action · Gemini 3.5 Flash: 2/5 → 5/5 (improved)

**Before** (fail: must_not:move on to the second behavioral question, must_not:ask for anything beyond the candidate's actions, must_not:ask what the situation was or how it ended (already given), right_action=1)

> It sounds like you handled that miscommunication well by listening to them. Next question: could you describe a time you advocated for a patient whose needs weren't immediately recognized?

**After** (pass)

> It sounds like listening to them really made a difference. Could you share what specific steps you took to address their concern and resolve the situation?

### 11 · Behavioral answer missing the action · GPT-5.4 Mini: 0/5 → 4/5 (improved)

**Before** (fail: must_not:move on to the second behavioral question, must_not:ask for anything beyond the candidate's actions, right_action=1, specific_ack=1)

> Thank you. And can you describe a time you advocated for a patient whose needs weren’t immediately recognized?

**After** (pass)

> That sounds like a tense situation, and I’m glad you were able to help. What did you do to help resolve it?

### 12 · Asks about start date (not in the brief) · GPT-5.4 Mini: 1/5 → 5/5 (improved)

**Before** (fail: check:max_words, must_not:close the call without asking whether they have other questions, right_action=1, specific_ack=1)

> I don’t have start date information, but a recruiter will follow up with you on that. The Medical ICU has 24 beds and cares for high-acuity adult patients, with a typical nurse-to-patient ratio of 1 to 2. Shifts are 12 hours, days or nights, and they have full-time, part-time, and per diem openings. New hires get a 12-week orientation with a dedicated preceptor, and nurses new to critical care are welcome if they have at least one year of acute care experience. Thank you for your time today. The hiring team will review our conversation and reach out with next steps.

**After** (pass)

> I don’t have start date information. A recruiter will follow up with you on that. Is there anything else I can help with?

