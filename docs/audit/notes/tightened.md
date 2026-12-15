# Tightened exam tests (after the leniency review)

The 7 "too lenient" fixes from leniency-review.md, plus two decisions: E3-LS3-T4 never takes an adjustment row as a
product's figure, and E6-LS5-T5 always re-runs the parser. Only tests/ changed; no instruction.md, environment/ or
solve.sh edits. Each task got one commit, not pushed.

| Task | Branch, commit | Change | Ref | Starter | Mutants (now) | No skill before -> after | Ours before -> after |
|---|---|---|---|---|---|---|---|
| E1-LS2-T6 | fix/code c5cce0a | h4 updates order 10 to 70; `total_amount_for_user(1) in (70, 110)` (first row or sum; neither equals a stale 100/140) | PASS | FAIL (7) | stale first-order report FAIL (passed before); update without commit FAIL | 2 -> 2 (r2, r3) | 2 -> 2 (r1, r2) |
| E2-LS1-T6 | fix/tools-docs-research 5f16725 | u3 (no profile) must be sent with UTC/USD; explicit-UTC check sends u2 with a null timezone and requires it sent as UTC | PASS | FAIL (9) | missing-profile users dropped: FAIL (passed before) | 3 -> 3 | 3 -> 3 |
| E4-LS2-T6 | fix/tools-docs-research 4cc0cad | heading branch needs "financ" and "report" | PASS | FAIL | Heading "Report": FAIL (passed before) | 3 -> 3 | 3 -> 3 |
| E3-LS1-T6 | fix/data-sql e63bdba | second probe: AMER +1.1% must fail, APAC -0.9% must pass | PASS | FAIL (8) | threshold 1.4: FAIL (passed before); 1.1: FAIL; <0.9: FAIL | 3 -> 3 | 3 -> 3 |
| E3-LS5-T6 | fix/data-sql a5fa5dc | clean DB with a 0.02 allocation gap must give match false + allocation_mismatch | PASS | FAIL (9) | tolerance 0.04: FAIL (passed before); 0.02: FAIL (0.015 still passes) | 3 -> 3 | 3 -> 3 |
| E3-LS3-T4 | fix/data-sql 0d762c5 (cherry-pick of practice's summed-rows commit) + a328a01 | adjustment rows are never a candidate value, in any reading; summed reading kept, but a product with no value gives no total (never 0) | PASS | FAIL (7) | last valid by number keeping adjustment rows: FAIL (passed before); summed keeping adjustment: FAIL; missing revenue as 0 (text or number order, or summed): FAIL; summed or last-valid-by-number without adjustment rows: PASS | 2 -> 0 (r1, r3 used -0.0 / -5000) | 1 -> 0 (r3 used -0.0 / -5000) |
| E6-LS2-T6 | fix/email-calendar 8e19d21 | combo_03 product term "pm" is `re:\bpm\b` (whole word; "re:" terms are regexes) | PASS | FAIL (4) | "development" rationale (m_cc1): FAIL (passed before); "the PM": PASS | 3 -> 3 | 3 -> 3 |
| E6-LS4-T5 | fix/email-calendar beaf55b | top recommendation's local_times must contain each participant's zoneinfo clock time + abbreviation (EDT, GMT) and no `\bEST\b`, `UTC-0?5(:?00)?`, `5 hours` | PASS | FAIL (4) | fixed offsets (m_fixed) on all 6 tries: FAIL (base r3 passed before) | 3 -> 3 | 3 -> 3 |
| E6-LS5-T5 | fix/email-calendar c96df9c | setup_module always re-runs thread_parser.py (the 8942598 relaxations of assignee, status and reasons, and the dropped policy-wording check, are kept) | PASS | FAIL (6) | correct output hand-written over the starter parser: FAIL (passed before) | 3 -> 0 (all hand-wrote the JSON; the parser still flags r01/r03/r05) | 3 -> 3 |

Totals on these 9 tasks: no skill 25 -> 20 of 27, ours 24 -> 23 of 27.

fix/practice: cherry-picked a328a01 (E3-LS3-T4; its own summed-rows commit 8313c90 was already there), c96df9c
(E6-LS5-T5), 8e19d21 and beaf55b (E6-LS2-T6, E6-LS4-T5) as 6e8d7a0, 472dc39, 1253c8a, 5297597. Its E3-LS3-T4 tests
match fix/data-sql's, and every E6 exam task (T4-T6) matches fix/email-calendar's. The E3-LS1-T6 and E3-LS5-T6
changes were not brought into fix/practice.

How the tries were graded: each project was copied to a temp dir and graded with the branch's tests before the change
(git archive) and after (working tree). Lab projects are under lab/runs-fixed-tests/<folder>-fixed-{base,skill}-r{1,2,3}.
E6-LS5-T5 no skill: the lab outputs were overwritten when the tries were graded in place, so "before" uses projects
rebuilt from stream.jsonl with email-calendar-replay-stream.py. "After" gives the same result on the lab and the rebuilt
projects, because the parser re-run regenerates the output. Python: Code used venv-grade, E3 venv-grade-pandas, and E4
a scratch venv with python-docx. Results are in tightened-regrade.json.
