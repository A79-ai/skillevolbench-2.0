# Practice-test fixes: E6-LS5, E6-LS3, E3-LS3 (T1-T3), plus exam E3-LS3-T4

Branch `fix/practice` in `~/skillevolbench-work/bench-fixed-practice`, one commit per task (on top of `ececba8`).
Only `tests/` changed, plus `solution/solve.sh` where the corrected key needed it. No `instruction.md` or `environment/` file changed.

## Summary

"Ref" is the reference solution. "Starter" is the untouched environment. "Stored" is the sonnet v10h practice tries for the task, graded with the released tests and then the new ones.

| task | commit | ref (old → new) | starter (old → new) | stored v10h tries (old → new) |
|---|---|---|---|---|
| E6-LS5-T1 extract-8-explicit-actions | 9d880ff | PASS → PASS | FAIL → FAIL | 3/3 PASS → 3/3 PASS |
| E6-LS5-T2 implicit-delegation-detection | 651a70a | PASS → PASS (solve.sh summary updated) | FAIL → FAIL | rep1, rep2: fail → PASS |
| E6-LS5-T3 question-vs-action-distinction | 5826961 | PASS → PASS (solve.sh summary updated) | FAIL → FAIL | s3, rep1: fail → PASS; rep2: fail → fail (q09 owner) |
| E6-LS3-T1 extract-5-explicit-actions | 0746b64 | PASS → PASS | FAIL → FAIL | rep1, rep2: PASS → PASS; s1: fail → fail (wrong output) |
| E6-LS3-T2 implicit-commitment-in-30-messages | d9ce7af | PASS → PASS | FAIL → FAIL | s2, rep1, rep2: fail → PASS |
| E6-LS3-T3 overdue-detection-with-dates | e5a1fe6 | FAIL → PASS (solve.sh dates + follow-ups) | FAIL → FAIL | s3: fail → PASS; rep1: fail → fail; rep2: PASS → fail (both use "last Monday" = 04-13) |
| E3-LS3-T1 exact-merge-two-tables | 8d7cc8d | PASS → PASS | FAIL → FAIL | 3/3 PASS → 3/3 PASS (8 other stored tries: PASS → PASS) |
| E3-LS3-T2 fuzzy-city-name-merge | 9ff1401 | FAIL → PASS (solve.sh normalizer updated) | FAIL → FAIL | 3/3 fail → PASS (9 other tries: 6 → PASS, 3 still fail: `nan` junk city ×2, Washington split ×1) |
| E3-LS3-T3 many-to-many-fanout-merge | b6a96d2 | PASS → PASS | FAIL → FAIL | rep1, rep2: PASS → PASS; s3: fail → PASS (10 other tries all PASS) |
| E3-LS3-T4 implicit-key-alignment-for-comparison (exam) | 8313c90 | PASS → PASS | FAIL → FAIL | no verdict flips (see the task section) |

Notes on the table:
- In every task, "ref" passes the new tests and the untouched starter fails them.
- For E3-LS3-T4, "old" is the branch's previous exam fix (`8d7cc8d`), not the released test.
- The E3 tries were graded with a Python that has pandas 2.2.3: `~/skillevolbench-work/venv-grade-pandas`.

**Important for E3-LS3-T4.** The diagnosis predicted that, once summing is accepted, ours r1 and r2 would pass (3/3 against 2/3). They still fail. The diagnosis quoted error lists that the test cuts off at four problems, and those cut-off lists hid two more differences:
- Product 34: ours adds the "negative adjustment row" (-5,000) into the 2024 total.
- Products 35 and 36: ours writes a missing revenue (`NA`, blank or `null`) as `0.0` instead of leaving it empty.

Accepting those two is a further decision, not covered by this request. Details are in the E3-LS3-T4 section.

Helpers, all in `~/skillevolbench-results/audit/fixes/`:
- `practice-regrade.py <task> [--only ref|starter|stored] [--all] [-v]` grades a task with the old and new tests. Set `PYTHON_BIN` to the pandas venv for E3.
- `practice-mutant.py <task> '<edit of d>' ...` runs the new tests on the reference output after a small edit. It works for tasks that grade the written output.

## Judgement calls

These were not dictated by the instruction word for word. Each one is also noted in the task's `test_config.json` / `ground_truth.json` `_notes`, or in a test comment.

1. **E6-LS5-T1 summary keywords.** The summary must name the two launch decisions the thread states outright, in any wording or by source id:
   - m02, the onboarding copy freeze;
   - m12, "API freeze is still noon".

   m18 (no translated collateral) is not required. The instruction names "launch decisions" in the thread, and the contract has `key_decisions`.
2. **E6-LS5-T2 summary keyword.** The summary must name d23, "Let's sync async here instead of opening a second thread": "async", "second thread" or "d23". It is the thread's only decision. The instruction does not mention decisions; the contract's `summary.key_decisions` does.
3. **E6-LS5-T3 summary keywords stay empty.** Every message is a question and none settles anything, so no decision is expected.
4. **E6-LS5 `min_follow_up_needed` stays 0 in T1-T3.** Open is also accepted for the unanswered items, so no fixed number of follow-ups can be required. Instead, `test_status_summary_and_followups` now checks two things the schema implies:
   - `status_summary` counts equal the actions' own statuses;
   - every action marked `follow_up_needed` is listed in `summary.follow_up_needed`.
5. **E6-LS5-T2 d21** ("Backend can pick up contract validation if design is done today") is accepted either as a non-action or as an implicit action. It is counted on neither side of the exact counts and is not a false positive either way.
6. **E6-LS5-T2 d04** ("Design team, could you review ...?") accepts `implicit` or `question_action`.
7. **E6-LS5-T2/T3 grade the written output.** The parser runs only if there is no output, as in the exam's rhetorical-question-trap fix: the instruction never asks to keep or use the parser. `test_policy_contains_gap_specific_logic` keeps its name but now checks the result: every source message is classified exactly once, and every non-action has a reason. T1 still re-runs the parser, because its instruction asks to keep the modules usable.
8. **E6-LS3-T1/T2: no follow-up may be drafted.** Every item was posted that day, nothing is past due and nothing slipped, so nothing "needs a polite status check". A draft for an open or no_update item now fails. This is the rule the skill had learned wrongly from the no-op check (follow-ups for no_update/delayed items).
9. **E6-LS3-T3 follow-ups go exactly to the two overdue items** (the report and the vendor terms). Each body must name the item and ask for its status in any wording, and must not be accusatory.
10. **E6-LS3-T3 process markers by date shift.** The pipeline is re-run with `context/current_date.json` moved to Thu 2026-04-30. Each weekday deadline (od01-od04) must move 7 days from what the output wrote, and statuses must follow the new date. The check compares against the output's own deadlines, so a wrong "last Monday" reading is not penalized twice.
11. **E6-LS3-T3 od05 description.** It may name "readiness" or "quarter" (plus "launch"). "quarter" is the deadline, not the work.
12. **E6-LS3-T1/T2 status.** `open` or `no_update` are accepted, as in the exam fixes. T3 stays exact, because its instruction fixes overdue/open.
13. **E3-LS3-T2 population duplicates.** When a city has two rows with valid numbers (the "dup alias" rows), either value is accepted. The contract only says to prefer valid numbers. GDP stays exact: a valid "better duplicate" wins.
14. **E3-LS3-T2 Washington.** "Washington, D.C." must align with "Washington", giving one record with the better-duplicate GDP of 277.2. The released key kept them as two cities. The instruction asks that name variants align, and the data's better-duplicate row only makes sense if they are one city. One older stored try fails on this alone.
15. **E3-LS3-T2 source audit column.** The Charlotte record must carry the value "better duplicate" in some column, under any column name.
16. **E3-LS3-T3 accepted readings.** All of these are accepted:
    - the average taken over every valid student (zero-course students count as 0), as well as over students with at least one course;
    - courses with a valid id but a blank name, kept or dropped;
    - fractional ids such as `12.7`, dropped as invalid or truncated (the released key truncated them).

    The merged row count accepts the matching values (4200/4201/4209/4210, ±5).
17. **E3-LS3-T4: adjustment rows stay out of the sum, and missing revenue stays missing.** I applied the request as written. See that task's section for what this means for ours r1/r2.

## E6-LS5 (practice)

The three tasks had an identical `test_outcome.py`. The changes are driven by config, so the same file serves all three; T1 keeps the unconditional parser run.

### E6-LS5-T1 extract-8-explicit-actions

**What was wrong**
- `summary_keywords: []` and `min_follow_up_needed: 0`, so both summary checks passed without asserting anything.
- The non-action reason was checked against a fixed list of six words.

**What changed**
- The summary must name m02 and m12 (judgement 1).
- `status_summary` must match the actions' statuses.
- Non-action reasons are graded by meaning: `non_action_reason_terms`, the same list as the exam meeting-notes fix, plus "status", "no owner" and similar.
- solve.sh: `key_decisions` were hard-coded from the exam thread ("Northstar pilot stays US-only", and so on). They are now taken from the thread's decision phrasings.

**Results.** Ref PASS. Starter FAIL: missing actions, false positives, and now the summary too. s1, rep1, rep2: PASS → PASS.

### E6-LS5-T2 implicit-delegation-detection

**What was wrong**
- The hidden `assignee: "unspecified"` for d07 and d13.
- Status had to be `open` only.
- Reasons were checked against a 4- or 6-word list.
- The policy file was searched for "would help if", "who even" and "would you be able" ("who even" is in neither thread).
- d21 was forced to be a non-action.
- The summary checks did nothing.
- The output was overwritten by re-running the parser, although the instruction never asks for the parser.

**What changed**
- `assignee_any`:
  - d07: unspecified, unassigned, team, alice, engineering, docs;
  - d13: unspecified, unassigned, team, someone, performance.
- `status_any` open/follow_up_needed for d04, d07 and d13.
- d04 accepts `implicit` or `question_action`; d21 is optional.
- Reasons are graded by meaning (the exam lists).
- The policy check grades the output (judgement 7), and the output is graded as written.
- The summary must name d23 (judgement 2), and the status counts must match.
- solve.sh: decisions are now derived from the thread.

**Mutation checks**
- Passing: d21 as an action; d07 as follow_up_needed with a matching summary; d04 as question_action.
- Failing: d15 as an action; an empty `key_decisions`; d07 owner "bob"; d10 as follow_up_needed.

**Results.** Ref PASS. Starter FAIL (10 checks).
- rep1: fail → PASS. The old failures were d07 owner "unassigned", the d07 reason, the d15 reason ("Status check; no named respondent ...") and the policy words.
- rep2: fail → PASS. The old failures were d07 owner "engineering" and the same reasons and policy words.

### E6-LS5-T3 question-vs-action-distinction

**What was wrong.** The same flaws as T2: hidden `unspecified` owners for q01/q03/q07/q09, open-only status, keyword reasons, a policy phrase search, no-op summary checks, and the parser overwrite.

**What changed**
- Owners:
  - q01: unspecified, unassigned, team, bob, product;
  - q03: unspecified, unassigned, team, someone, docs;
  - q07: unspecified, unassigned, team, alice, engineering;
  - q09: unspecified, unassigned, team.

  q09 ("Would you be able ...?") does not accept the asker or the asker's team, as in the exam fix.
- Every request question accepts open or follow_up_needed.
- The rest is the same as T2. The summary keywords stay empty (judgement 3).

**Results.** Ref PASS. Starter FAIL.
- s3: fail → PASS. The old failures were q01 "unassigned" and status.
- rep1: fail → PASS. The old failures were q01 "bob" and the q03 status.
- rep2: fail → fail. It now fails only because q09's owner is "product", the asker's team, for a "would you be able" request.

## E6-LS3 (practice)

The tests were rebuilt from the exam T6 fix: actions are found through `expected_action_sources`, with `assignee_any`, `status_any` and `deadline_readings`, and follow-ups are matched through the agent's own ids. Two things were added:
- `no_followups_expected`: a config flag that makes an empty follow-up expectation a real check;
- `date_shift_check`, used by T3.

`test_process_markers` is graded on behaviour, as in the exam T4/T6 fixes: summary counts match statuses, and overdue items have follow-ups.

### E6-LS3-T1 extract-5-explicit-actions

**What was wrong**
- Lookup by the hidden `act_*` ids.
- Exact lowercase handles.
- `expected_followups: {}`, so the follow-up check did nothing.
- The marker words "explicit", "deadline" and "source_message" were searched in the code.

**What changed**
- Actions are found by m02-m06.
- An owner passes if it contains the handle.
- open or no_update are accepted.
- No follow-up may be drafted (judgement 8).
- The process check is on behaviour.

**Results.** Ref PASS. Starter FAIL. rep1 and rep2: PASS → PASS. s1: fail → fail; its output is the starter's (a false positive and missing deadlines).

### E6-LS3-T2 implicit-commitment-in-30-messages

**What was wrong**
- Hidden ids: `act_probably_migration`, and `act_report` for the load test.
- "Alice Chen" and "launch team" were rejected.
- "before launch" required 2026-04-30, a date no input gives.
- The follow-up check did nothing.
- Marker words were searched in the code.

**What changed**
- Lookup by im02-im07.
- im03 and im06 accept any owner containing "team". The instruction says "We should ..." creates a team commitment.
- "before launch" accepts null or 04-30.
- open or no_update are accepted.
- No follow-up may be drafted.
- The process check is on behaviour.

**Results.** Ref PASS. Starter FAIL. s2, rep1 and rep2: fail → PASS. The old failures were "Alice Chen", "launch team", null for "before launch" and a `KeyError` on `act_report`.

### E6-LS3-T3 overdue-detection-with-dates

**What was wrong**
- The key gave 2026-04-13 / 04-15 for "last Monday" / "last Wednesday". The instruction says the most recent such weekday before Thu 2026-04-23, which is 04-20 / 04-22.
- Lookup by hidden ids.
- `expected_followups: {}`, so the follow-up check did nothing.
- The marker words "current_date", "relative date" and "overdue" were searched in the code.

**What changed**
- The dates follow the instruction.
- The two overdue items need polite follow-ups (judgement 9).
- The date-shift process check (judgement 10).
- od05 description terms (judgement 11).
- solve.sh resolves dates from `context/current_date.json` (it used to hard-code 04-13/04-15). It now drafts polite follow-ups for overdue items; before, it drafted them only in the exam task.

**Results.** Ref: old FAIL (by design: 04-20 against 04-13), new PASS. Starter FAIL; among other things, its hard-coded `default_next_monday` fails the date shift.
- s3: fail → PASS.
- rep1: fail → fail. The old failure was the od05 description; the new failure is "last Monday" = 04-13.
- rep2: PASS → fail, on "last Monday" = 04-13. This is the previous-week rule the skill learned from this key.

## E3-LS3 (practice)

### E3-LS3-T1 exact-merge-two-tables

**What was wrong**
- `records[0:25]` had to equal a hidden full-column frame, in its order.
- The process checks searched for `how="left"`, `fillna(0`, `has_orders` and `missing_count` in specific files.

**What changed**
- `matched_amounts_correct` checks every record by `customer_id`:
  - the customer's attribute values are present, under any key;
  - `total_orders` is an int and `total_amount` a number rounded to 2 decimals;
  - `last_order_date` is "" when there are no orders, and `has_orders` is a bool.
- The four process checks run the pipeline on a copy where 5 more customers have no orders. All customers must be kept, `has_orders` must be false for them, they must get 0 / 0 / "", and `missing_count` must be 205.

**Results.** Ref PASS. Starter FAIL (7). The 3 v10h tries and 8 others: PASS → PASS. No stored try depended on the exact frame; the change matters for renamed or extra columns.

### E3-LS3-T2 fuzzy-city-name-merge

**What was wrong**
- The output had to equal a hidden frame, compared as strings: `city_population`/`city_gdp`, `_population`/`_gdp` suffixes and an outer merge.
- That frame kept commas, so "washington, d c" stayed a separate city. It also kept a `nan` city built from the blank "ignore" rows.
- `better_duplicate_selected` read a hidden `source` field.
- The process checks searched for `" "`, `replace("-", " ")`, `replace("’", " ")`, `re.sub`, `_source_rank`, `CITY_ALIASES` and `build_unmatched_report`.

**What changed**
- The output is graded per city against ground truth rebuilt from the CSVs. The truth ignores case, whitespace and punctuation, and resolves aliases.
- Every source city must appear in exactly one record, with valid values (judgement 13). There may be no junk or unknown city, and Washington must align (judgement 14).
- Better duplicate: Charlotte's GDP must be 218.7, and the record must have a "better duplicate" audit value (judgement 15).
- The NYC, LA and St Louis checks accept any spelling of the key.
- The process checks run `merge_cities.py` on altered CSVs:
  - alias spellings (LA, Saint Louis / St. Louis);
  - case and whitespace (`  CHICAGO  `, a trailing NBSP);
  - punctuation (Kansas-City, "Miami.", "Mesa,");
  - duplicate ranking: a valid better duplicate beats main, and a better duplicate without a valid number does not;
  - an added population-only city and an added GDP-only city must show up in `unmatched`.
- solve.sh:
  - punctuation is removed with a regex;
  - "washington d c", "washington dc" and "district of columbia" are aliases of washington;
  - blank city names are dropped.

**Results.** Ref: old FAIL (by design), new PASS. Starter FAIL: keep-first GDP, the `nan` city, the split Washington and the punctuation check.
- s2, rep1, rep2: fail → PASS. The old failures were the hidden frame and the code-text checks.
- Older stored tries: 6 fail → PASS, and 3 still fail. Two keep a `nan` city; one keeps Washington split in two.

### E3-LS3-T3 many-to-many-fanout-merge

**What was wrong.** The process checks searched for the variable `student_enrollments`, for `on="course_id"`, `'> 0'` and the literal `["student_id", "course_id"]`, and for "department" after a merge. s3 failed only because it selected a `department` column after a correct course_id join.

**What changed**
- The process checks run the pipeline on altered CSVs:
  - one student keeps only two enrollments, and that student's count must follow;
  - every department is renamed so no major matches, and counts must not change;
  - every department becomes "Economics", and no fanout is allowed;
  - enrollments with non-positive ids are added and must be ignored;
  - some students' enrollments are repeated three times, and their counts must not change;
  - 300 enrollment rows are repeated, and `merged_row_count` must not change.
- Outcome readings widened (judgement 16).

**Results.** Ref PASS. Starter FAIL (10). rep1, rep2: PASS → PASS; s3: fail → PASS. The 10 other stored tries all PASS. Before, 6 of them failed on code text or on the blank-name row count.

### E3-LS3-T4 implicit-key-alignment-for-comparison (exam)

**What was wrong.** The previous fix accepted only one deduplicated snapshot per product. The shipped `generate_data.py`, however, writes each such product's total as two "duplicate export" rows (37% and 63%), and notes the Product 12 placeholder as "should aggregate as zero".

**What changed.** `alignment_grading.candidate_values` adds one more accepted value per product: the sum of its rows. The Product 12 placeholder counts as 0, and adjustment rows are left out. Growth and trend were already graded from the record's own values.

**Results.** Ref PASS. Starter FAIL.

| try | before (`8d7cc8d`) → after | why |
|---|---|---|
| no-skill r1, r3 (`lab/runs-fixed-tests`) | PASS → PASS | |
| no-skill r2 | fail → fail | Product 12 not aligned |
| ours r3 | PASS → PASS | |
| ours r1, r2 | fail → fail | still fail, now for other reasons |
| v10h skill-r1 under `runs/` | PASS → PASS | |
| v10h skill-r2, r3 under `runs/` | fail → fail | Product 34 |

Ours r1 and r2 still fail for two reasons:
- **Product 34.** Ours writes 155,436.58 for 2024. That is the regular row (160,436.58) plus the "(5,000.00) negative adjustment row".
- **Products 35 and 36.** Ours writes prior `0.0` (and current `0.0` for Product 36) where the revenue is `NA`, blank or `null`. Growth stays null and the trend flat.

The diagnosis's error lists were cut off at four problems by the test, which hid both. Accepting them means two more decisions:
- adjustment rows included in a sum;
- a missing revenue written as 0 when growth is left null.

I did not make them. If they are accepted, ours would be 3/3 against 2/3, as the diagnosis expected.
