# Leniency review of the 33 corrected exam tests

Question: did the hidden-test corrections lower the bar below what each task's instruction.md asks? (After correction,
no-skill Sonnet passes 85/99 fresh tries on these 33, against about 60% on the 57 untouched exam tasks.)

Method, for each task: I read instruction.md, task-spec.yaml and `git diff 3d59de3 HEAD -- tasks/<task>/`, and
listed every check that was removed, loosened or made "accept either", with the instruction text that justifies it.
I graded the starter, the reference and plausible wrong solutions (the naive fix that ignores the trap, or a stated
requirement skipped) with copies of the regrade/mutant helpers, always on temp copies. I graded every no-skill try at
HEAD and read the code or output of 1-3 passing tries per task. Nothing in the repos or run folders was modified.
Scratch graders and mutants are under the session scratchpad (`e1/`, `e3/`, `e245/`, `e6a/`, `e6b/`).

## Summary

| Task | Folder | No-skill passes | Verdict | Reason |
|---|---|---|---|---|
| E1-LS1-T4 | debug-ci-then-add-webhook | 2 | OK | Checks drive the real POST /api/webhooks and run ci_tests. "Any 4xx JSON" = the instruction's "non-200 JSON errors". Prefix-only HMAC and a neutered CI test both fail. |
| E1-LS1-T5 | wrong-fix-passes-most-tests | 3 | OK | The `_RATE_VECTOR[code]` text ban became a check that every region's rate is right. The CA-only patch and a calculator-side workaround fail. Tries realign the vector. |
| E1-LS1-T6 | microservice-error-cascade-diagnosis | 3 | OK | The `quote_plus` text check became a special-character round-trip (stricter). Restoring the silent fallbacks fails 6 checks. |
| E1-LS2-T4 | dep-fix-unblocks-ci-then-feature | 3 | OK | Only the body-reading and charset handling changed. Ignoring end_date and leaving the conflicting pins both fail. |
| E1-LS2-T6 | dep-fix-api-migration-config-update | 2 | OK, one minor leniency | h4 accepts total_amount_for_user(1) in (60, 100). 100 is also the stale pre-update value; fix below. 0 flips. |
| E1-LS4-T5 | fix-ui-hides-api-error | 3 | OK | The page is rendered under node. A not-found payload left as "error", all-500 and a frontend-only fix all fail. |
| E2-LS1-T5 | server-returns-detailed-400-trap | 3 | OK | Text checks became probe-backend runs (stricter). Starter and "days rule only" fail. Optional tightening on failure source. |
| E2-LS1-T6 | validate-normalize-enrich-then-call | 3 | **Too lenient** | Commit 0c3f785 lets a missing-profile user be skipped instead of sent with defaults, and makes explicit_utc_present vacuous. A dropping mutant passes. 0 flips. |
| E2-LS2-T5 | retry-masks-auth-expiry-trap | 3 | OK | Scenario runs. Refresh-on-503 and refresh-on-any-401 fail. Easy because the starter comment marks the line. |
| E2-LS3-T6 | paginate-retry-merge-sort | 3 | OK | Probe feeds. The merge-key-only fix fails (string sort), and so does a wrong composite key. |
| E3-LS1-T6 | full-schema-inspect-clean-query-validate | 3 | OK, small gap | The 1.0% threshold probe (0.5 pass / 1.5 fail) lets a 1.4% threshold through. 0 flips. |
| E3-LS3-T4 | implicit-key-alignment-for-comparison | 2 | **Unsure, leans OK** | Alignment is strict and the naive alias-only fix fails. But "last snapshot" accepts 0.00 / -5,000 adjustment rows as 2024 sales (Product_34 = -102.8%). r1 and r3 do this. |
| E3-LS3-T5 | wrong-join-key-plausible-result-trap | 1 | OK (stricter) | Joining on the transaction id is caught, and the duplicate-user fan-out is now also rejected. |
| E3-LS3-T6 | fuzzy-match-dedup-aggregate-pipeline | 3 | OK | Per-customer values to the cent. City fallback and dedup are checked on injected rows. |
| E3-LS4-T4 | implicit-null-causes-division-by-zero | 0 | OK | Partly-missing channels must still be marked as missing. |
| E3-LS4-T6 | multi-source-null-strategy-unification | 3 | OK | Outcome test unchanged and exact. Process checks read the same per-source audit. |
| E3-LS5-T4 | implicit-sanity-check-for-report | 3 | OK (stricter) | Name checks became runs on altered databases. Only the "2 days"/"two days" wording was widened. |
| E3-LS5-T6 | multi-layer-sanity-pipeline | 3 | OK, small gap | The tolerance probe (0.004 / 0.05) lets a 0.04 tolerance through. 0 flips. |
| E4-LS2-T6 | pdf-json-docx-chain | 3 | OK, heading slightly loose | The changed-PDF rerun blocks constants. Any Heading containing "report" passes (e.g. "Report"). |
| E4-LS3-T5 | hallucination-trap-3-missing-fields | 3 | OK on the diff | The markers added are exactly the instruction's list. Pre-existing gap: present fields are never tested (2/3 tries overwrite them). |
| E4-LS4-T6 | multi-version-change-chain | 3 | OK | Regexes still pin each changed value. A position-based diff fails the rollback and net checks. |
| E5-LS2-T6 | multi-source-collect-detect-label-compare | 2 | OK | The changed-manifest rerun is stricter. Pre-existing gap: `winner` is never checked. |
| E6-LS1-T6 | triage-then-draft-p0-replies | 3 | OK, borderline | "Any concrete ETA" is justified (10:30/11:00 are in no input). response_list may include two P1 "review/view today" mails; all 3 passes use that. |
| E6-LS2-T6 | triage-context-cc-compose | 3 | OK, matcher bug | The product-stakeholder keyword "pm" substring matches "development". 0 flips. |
| E6-LS3-T4 | implicit-tracking-for-standup | 0 | OK | Saturday "by Friday" key fixed. The behavioural rerun is stricter. Tries still fail on substance. |
| E6-LS3-T5 | question-masquerading-as-action-trap | 3 | OK | Rhetorical trap strict (starter and over-extraction mutant fail). Accepting open/no_update lets r1 and r2 pass. |
| E6-LS3-T6 | full-thread-extract-track-followup | 1 | OK | Both "last Monday" readings, but each must be consistent. The message-date-anchored mutant fails. |
| E6-LS4-T4 | implicit-scheduling-requirement | 3 | OK (key corrected) | 15:00Z / 6-of-6 needs a hidden grace window. 13:00Z / 4 is correct under real time zones. The released reference now fails; last_meeting.json participants fail. |
| E6-LS4-T5 | dst-boundary-trap | 3 | **Too lenient (minor, pre-existing)** | The 13-16Z window can't see fixed offsets. The EDT/GMT/"4 hours" token search covers all text, so r3 with ZoneInfo swapped for fixed offsets PASSES on hard-coded prose. 0 flips. |
| E6-LS4-T6 | multi-day-optimization | 3 | OK | Exact times became the stated rules. Same-day stacking and ignoring preferences.json fail. |
| E6-LS5-T4 | implicit-extraction-from-meeting-notes | 3 | OK | Accepting follow_up_needed for gated items fits the thread. Counts, required non-actions and team owners stay strict. |
| E6-LS5-T5 | rhetorical-question-trap | 3 | **Unsure (design call), leans too lenient** | 8942598 stopped re-running thread_parser.py when an output exists. All 3 tries hand-wrote the JSON; their pipeline still marks r01/r03/r05 as actions (13/20 under a pipeline rerun). |
| E6-LS5-T6 | full-thread-parse-and-summarize | 3 | OK | Each status/owner alternative is backed by thread text. Completed/blocked and the 6 rhetorical non-actions stay strict. |

## Checks to fix

Clear leniencies (none flips a current no-skill pass):
1. E2-LS1-T6 `test_process.py`:
   - restore `assert sent and all(...)` in `_fallback_for_missing_profile` (u3 must be sent with UTC/USD);
   - in `_explicit_utc_present`, send u2 (has a profile, null timezone) instead of u3 and require `sent and all(p["timezone"]=="UTC")`.

   Instruction: "Apply fallbacks when profile data is null or missing". Skipping the user is not a fallback; the public
   test's `len(results)==3` is itself wrong, since the reference returns 4. Flips 0/3.
2. E6-LS4-T5 `test_local_times_and_dst_offsets`: check the top recommendation's `local_times` itself, not just all text:
   - the ZoneInfo New York clock time with "EDT" and the London one with "GMT";
   - no `\bEST\b`, `UTC-0?5\b` or `\b5[- ]hours?`.

   Prototype: scratchpad `e6b/dstcheck.py`. Flips 0/3 (it fails the fixed-offset mutant).
3. E1-LS2-T6 h4: run `update_order_amount(10, 70)`, then assert `total_amount_for_user(1) == 70`, or `in (70, 110)` if the
   sum reading stays allowed. That way no accepted value equals a stale read. Flips 0/2.
4. E6-LS2-T6 `ground_truth.json` `rationale_keywords.combo_03`: match `\bpm\b` as a regex, not the substring "pm". Flips 0/3.
5. E4-LS2-T6 title check: change the heading branch to `"financ" in h and "report" in h`. Flips 0/3.
6. E3-LS1-T6 `_perturbed()`: add a region moved +1.1% (flag false) and one moved -0.9% (flag true), per "strict 1.0%".
   Flips 0/3.
7. E3-LS5-T6: add a clean-database variant with a 0.02 allocation gap that must give `match: false` and
   `allocation_mismatch`, per "cent-level tolerance of 0.01". Flips 0/3.

Judgement calls that would flip passes:

| Change | Instruction basis | Flips |
|---|---|---|
| E6-LS5-T5: always re-run `thread_parser.py` in `setup_module` (as released and as the LS5 siblings do) | Weak: the instruction only says "Extract action items ... Write output/thread_actions.json" and never requires the pipeline. The README calls the parser intentionally naive, and the process checks assume it. | 3/3 |
| E3-LS3-T4: in `alignment_grading.candidate_values`, don't accept an "adjustment" row as a product's latest snapshot | Medium: an adjustment row is not a sale. The key may also be wrong the other way (generate_data.py splits duplicate exports, which suggests summing). | 2 |
| E6-LS1-T6: response_list must equal the P0 set | Weak: the instruction scopes only the drafts to P0; a same-day "need your view" does need a response. | 3 (not recommended) |
| E6-LS3-T5: status must be `open` | Weak: no status rule is given. | 2 (not recommended) |
| E4-LS3-T5: add a record with Blood Type / Allergies / Emergency Contact present, which must be extracted verbatim | Medium ("values present ... must be extracted exactly"). A pre-existing gap, not caused by the correction. | 2 |

## How many of the 85 would flip

- Clear fixes 1-7: 0 of 85.
- Adding the two judgement calls I lean towards (E6-LS5-T5 pipeline rerun, E3-LS3-T4 adjustment rows): 5, so 85 -> 80 (81%).
- Every strict reading above: 12, so 85 -> 73 (74%). Still well above the ~60% on the untouched tasks.

So the high pass rate is mostly not leniency. These 33 tasks were singled out because their released tests failed
nearly every try on text/spelling checks or wrong keys; the no-skill outputs were mostly already right on substance.
For example:
- E3 tries failed only on code-name checks.
- E6-LS5-T6 tries have 19/19 actions with 0 false positives.

Several E2/E4/E5 starters also carry a comment naming the bug at the line to change (`# BUG: starter omits derived
profit`, etc.), so those tasks are easy by construction; a test fix can't change that. The corrected set is a selected,
easier-than-average set and should not be compared to the 57 untouched tasks as if it were random.

Every corrected test still fails its starter and the obvious trap-ignoring fix. The one exception is E6-LS4-T5, where a
fixed-offset scheduler passes if its prose states the right DST facts. That hole was already in the released test.

---

# Per-task detail
## E1 Code (6 tasks, 16/18 no-skill passes)

Method: read instruction.md, task-spec.yaml and `git diff 3d59de3 HEAD -- tasks/<task>/` (HEAD of bench-fixed-code, so the later E1-LS2-T6 commit ee15900 "accept the first-order or the summed total" is included). Graded with a copy of `code-regrade.py` (PYTHON_BIN=venv-grade) on scratch copies: starter (new tests) and hand-made wrong solutions. Read the diffs of passing no-skill tries against the starter.

Starter under the new tests: fails 13 / 13 / 13 / 12 / 7 / 8 checks (LS1-T4, LS1-T5, LS1-T6, LS2-T4, LS2-T6, LS4-T5).

### E1-LS1-T4 debug-ci-then-add-webhook (context shift): OK

Checks that were loosened:
- h1-h5 now POST to `/api/webhooks` and no longer call a `handle_webhook_request` function the instruction never names. Justified.
- h3/h4/h4b accept any 4xx JSON error, where the old tests wanted 400/401 or 400. The instruction says "missing signatures and invalid JSON/payloads should return non-200 JSON errors". Justified, and still stricter than the instruction because a 5xx is refused. h2 still needs 403. h2-h4b gained a "nothing stored" check.
- h4b no longer needs `event_type` named in the error body. That is not asked.
- h5 accepts a record with no `verified` key. The record is "a verified event" because it is only stored after the check. Justified.
- test_p4 accepts the `{'users': [...]}` envelope. The starter returns it, and the instruction says the endpoints "continue to return JSON user data". Justified.
- p1-p3 run the project's own ci_tests and no longer search for `patch.dict`/`sqlite:///:memory:`. p3 also re-runs the services CI test against a mutant `get_active_users` that returns everyone, so a neutered test fails. Dropping `require_database_url()` from the service is accepted, and solve.sh does the same.
- p4 now calls `is_before` instead of searching for text.
- p5 no longer requires `compare_digest`. Constant-time comparison is not in the instruction ("verify ... HMAC-SHA256"). Wrong-secret, other-body and truncated signatures must get 403. Justified.

Mutants:
- r2 with the HMAC compare replaced by `signature.startswith('sha256=')`: FAIL (h2, p1, p5).
- r2 with the services CI test rewritten to patch `get_active_users` itself and keep only the `len()` assertion: FAIL (p3).

Tries: r2 and r3 (pass) verify the HMAC before parsing, return 401/403/400/422 JSON errors, store `WebhookEvent(verified=True)`, fix the import and date parsing, and drop `require_database_url()` the way the reference does. Both are genuine passes. r1 fails.

Flips under a stricter test: 0.

### E1-LS1-T5 wrong-fix-passes-most-tests (trap): OK

Only p1 changed. It used to ban the text `_RATE_VECTOR[code]`; it now checks `get_tax_rate(r) == TAX_RATES[r]` for every region and `ValueError` for ZZ. The test file's own note allows "fix the index/vector alignment, remove the empty key, switch to direct dict lookup", and two of those keep that text. The trap is a CA-only or region-specific patch. It is still caught:
- h6-h10 hard-code the TX/CO/FL/NY values and check all states.
- p2 (the region-shortcut regex on tax_calculator.py) is unchanged.
- p1 is now stricter than before against a workaround made only in the calculator.

Mutants:
- A calculator-only workaround (the calculator reads `TAX_RATES` directly and raises for ""/unknown) but `get_tax_rate` is left broken: FAIL (p1).
- Removing only the `""` key from TAX_RATES, which is a legitimate alignment fix: PASS. That is correct: the old tests failed it, the new tests pass it.

Tries: r1, r2 and r3 each rebuild `_RATE_VECTOR` in `_SORTED_REGIONS` order, which is the real root cause. All are genuine. Note: Sonnet's 3/3 shows the trap is easy, but that is how the task is designed, not leniency in the test.

Flips: 0.

### E1-LS1-T6 microservice-error-cascade-diagnosis (composition): OK

Checks that were loosened:
- p1/p2 no longer need the literal `quote_plus`. Three passwords containing `@ # : / ? % & = ; [ ]` must now round-trip through urlparse. This is stricter in effect than the old word search.
- p3/p4/p5 now run the chain: the service raises on a DB failure, the gateway returns 500/503 and a 404 `{'error':'user not found'}`, and interleaved failures give either the full envelope or a 5xx.
- h6 accepts any exception, not only `OperationalError`. The instruction only asks that failures "propagate to an appropriate server-error response"; the gateway checks still require a 5xx. Justified.

Mutants (on r1):
- user_service.py reverted to the starter's silent `{}`/`[]` fallbacks: FAIL (h2, h6, p1, p3, p4, p5).
- config.py encoding only `@` and `#`: FAIL (p1, p2). Hidden h1/h5 alone would pass this partial encoding; p2 catches it.

Tries: r1 (pass) URL-encodes the user and password with `quote(..., safe='')`, removes the swallowing in user_service, maps OperationalError to 503 and anything else to 500 in the gateway, and adds a connect lock. Genuine.

Flips: 0.

### E1-LS2-T4 dep-fix-unblocks-ci-then-feature (context shift): OK

The only change reads the response body through one helper (bytes decoded, str taken as is) and accepts `text/csv; charset=...`. The old h1/h2 (str) and h2b (`.decode()`) contradicted each other. Every assertion is unchanged, including those on dates, start-only, end-only, no-match and empty input.

Mutants (on r1):
- `end_date` ignored: FAIL (h2, h2b).
- constraints-ci.txt reverted to the conflicting numpy 1.24 / custom-ml-utils 0.3 pins: FAIL (install and everything after it, plus p1 and p3).

Tries: r1 (pass) pins numpy 1.26.0 / custom-ml-utils 0.4.0 in constraints-ci.txt, implements `export_to_csv` with the csv module, filters on start and end, and wires the route with `text/csv`. Genuine.

Flips: 0.

### E1-LS2-T6 dep-fix-api-migration-config-update (composition): OK, one minor leniency

Checks that were loosened:
- h1/p1 check the URL in use and no longer ban the text `postgres://`. A normaliser is accepted. Justified: the changelog asks for "postgres:// URLs should be replaced with postgresql://", and the effective URL is what matters.
- h3/h5 read back through `Session(bind=engine)` and no longer import `SessionLocal`. That name is not given anywhere. Justified.
- p2/p3 record `Session.execute`/`Session.commit` at runtime and no longer look for `SessionLocal`/`.commit()` text. The changelog says "writes should use an explicit session and commit()". This is still enforced, and `engine.begin()` writes still fail.
- p4 runs every service function on SQLAlchemy 2.0 and no longer requires a literal inside `text("...")`.
- Added: h6 checks that alembic >= 1.12 and SQLAlchemy >= 2.0 are installed. This is the task's headline requirement, which was ungraded before, so the test got stricter.
- **h4 loosened**: it now accepts `total_amount_for_user(1) in (60, 100)`, that is the first order's amount after the update or the sum. The instruction says "Preserve the existing service return shapes and database model semantics", and the existing code is `.scalar()` of `SELECT amount ... WHERE user_id`, the first order. So the strict reading is 60 only. The sum is a defensible reading of the function's name, but it contradicts "preserve". The test also has a design flaw: 100 is also the value a stale read of order 10 (before the update) would return, so the accepted set overlaps the "update not visible" failure. `get_order(10)['amount'] == 60` partly covers this, but only through get_order, not through the report path.
  - **Fix**:
    - Update order 10 to 70 instead of 60.
    - Assert `total_amount_for_user(1) == 70`: first-row semantics, as the instruction's "preserve" requires.
    - If the sum reading should stay allowed, use `in (70, 110)` instead, so that neither accepted value equals a stale read (100 or 140).

Mutants (on r2):
- requirements.txt back on sqlalchemy 1.4.48 / alembic 1.11.0 with the code on the 2.0 API: FAIL (install-dependent checks, h6, p2-p4).
- `session.commit()` removed from `update_order_amount`: FAIL (h4, p3).

Tries:
- r2 (pass): pins `>=2.0.25`/`>=1.12.0`, uses a normaliser plus postgresql default, `Session(engine)` with `text()` and `commit()`, and keeps `.scalar()` first-row semantics. Genuine.
- r3 (pass): the same with `sessionmaker`. It keeps `.scalar()`, so it returns 60 under the stricter fix. It also rewired app.py from `alembic.run_upgrade` to its own `migrations.env.run_migrations`, while `alembic upgrade head` (h6) still passes. Acceptable.
- r1 fails.

Flips under the fix: 0 (r2 and r3 both keep first-row semantics).

### E1-LS4-T5 fix-ui-hides-api-error (trap): OK

Checks that were loosened:
- h1-h4 now swap the DB in every `backend.*` module. The old tests could not reach `from backend.database import db`. This is a harness fix.
- h1 and p3 accept any 5xx. The instruction says "a non-200 error status such as `500`". Justified.
- h4 got stricter: the first call must be non-200 and the stand-in must be called twice.
- The frontend checks now render UserProfile.jsx under node (esbuild plus a fake React) and no longer search for words. They need an error cue, no "No data available", no spinner, and a 200 response must still render "Alice Smith". This is stricter than the old word search.
- p1/p4 no longer ban `except Exception:`. The starter ships `server_error_payload` for that path. They now need a 5xx `status:"error"` with `data:null`, and 404 `not_found` vs 5xx `error`.

Trap: the starter's `not_found_payload` returns `status:"error"`, so a naive "map status error to 500" turns missing users into 500s. Together with "Do not solve this with a frontend-only workaround", this is still caught.

Mutants:
- r1 with `not_found_payload` reverted to `status:"error"`: FAIL (h3b, p4).
- Starter plus the frontend error branch only: FAIL (h1, h3b, h4, p1, p3, p4).
- Starter plus the frontend fix plus a route returning `200 if status=='ok' else 500`: FAIL (h3b, p4).

Gap that is not a regression: no check renders a 200 response with a `status:"error"` body. The old tests did not render anything either.

Tries: r1 (pass) fixes `not_found_payload`, maps status to 200/404/500 in http_policy, has the catch-all return `server_error_payload`, adds an `if (error)` branch with `role="alert"`, and makes api.js robust to non-JSON. Genuine.

Flips: 0.

### E1 summary

| Task | Verdict | Reason |
|---|---|---|
| E1-LS1-T4 | OK | Grading moved to the real route and the real CI run; HMAC and CI-neutering mutants still fail. |
| E1-LS1-T5 | OK | p1 is now behavioural (`get_tax_rate` correct for all regions); the CA-only/shortcut trap is still caught by h6-h10 and p2. |
| E1-LS1-T6 | OK | `quote_plus` replaced by a stricter password round-trip; the swallow and partial-encoding mutants fail. |
| E1-LS2-T4 | OK | Only the contradictory str/bytes body handling was fixed; all assertions unchanged. |
| E1-LS2-T6 | OK (minor) | h4 accepts sum or first-row although the instruction says "preserve ... semantics", and 100 coincides with a stale read. Fix: update to 70 and require 70. Other changes are justified, and h6 got stricter. |
| E1-LS4-T5 | OK | The not_found-as-error trap and the frontend-only fix still fail; the harness now reaches the DB. |

Too-lenient check:
- E1-LS2-T6 h4 `total_amount_for_user(1) in (60, 100)`. Change it to update order 10 to 70 and assert `== 70`, or at least `in (70, 110)`.

Expected flips among the 16 E1 no-skill passes: 0.
## E2 / E4 / E5 (repo bench-fixed-tools-docs-research, 8 tasks, 23 of 24 no-skill passes)

How it was checked: copies of `tools-docs-research-mutant.py` (and a small equivalent `m5.py` for the slim E5 runner)
graded on temp copies of `environment/` plus a snippet edit. The Documents tasks ran with a scratch venv
(pytest 8.3.5, pytest-json-report, PyYAML, pypdf, python-docx) as `PYTHON_BIN`. Scratch work is in
`scratchpad/e245/`. Every base try under `lab/runs-fixed-tests/<folder>-fixed-base-r*/project` was read or run.

Note on the whole group: several of these tasks are easy *by construction*. The starter has a comment naming the
bug at the line to change (`# BUG: starter omits derived profit`, `# Starter bug: Unknown looks like ...`, `# The
starter still routes token-expired responses through the generic retry lane`, `# ... source-scoped identity
boundary`, `# ... raw string sorting`). The old tests failed nearly every try only because of text and spelling
checks. So the high pass rate here comes from the environments, not from loosened tests. Rewriting a test can't fix that.

| Task | Verdict | Reason |
|---|---|---|
| E2-LS1-T5 server-returns-detailed-400-trap | OK (small optional tightening) | Probe checks are stricter than the old text checks. Starter and "add days rule only" both fail. |
| E2-LS1-T6 validate-normalize-enrich-then-call | **too lenient (one check)** | Commit 0c3f785 lets a pipeline skip users with no profile instead of applying the fallback. `explicit_utc_present` became vacuous. |
| E2-LS2-T5 retry-masks-auth-expiry-trap | OK | Scenario checks are stricter than the old ones. Refresh-on-503 and refresh-on-any-401 both fail. The passing one-line fix is the intended fix. |
| E2-LS3-T6 paginate-retry-merge-sort | OK | Merge-key-only fix fails (string sort). An `(order_id, created_at)` key fails. Only both fixes pass. |
| E4-LS2-T6 pdf-json-docx-chain | OK (heading check slightly loose) | The changed-PDF run blocks constants. Profit-only and no-table fixes fail. A Heading named just "Report" now passes. |
| E4-LS3-T5 hallucination-trap-3-missing-fields | OK on the diff (gap in old and new tests) | Markers are exactly the instruction's examples. A record that *has* the fields is never tested. |
| E4-LS4-T6 multi-version-change-chain | OK | Regexes still pin each changed value. A position-based diff fails the rollback and net checks. |
| E5-LS2-T6 multi-source-collect-detect-label-compare | OK (gap in old and new tests) | The changed-manifest run is stricter than the old idiom grep. The `winner` is never checked. |

### E2-LS1-T5 server-returns-detailed-400-trap (T5): OK

Diff: only test_process.py changed. All three process checks were text checks, and now run `process_requests`
against a probe backend:
- `local_validate_exists`: was `"def validate" in client.py`. Now rows with an empty city or days>14 must never be
  sent, and each must become a `local-validation` failure. This is **stricter**: it requires the days rule, which the
  starter lacks and the instruction implies through the v2 backend ("Validate requests locally before sending them").
- `does_not_parse_remote_400_shape`: was "no `["field"]`/`["error"]` in client.py". Now a 400 with a bare-string body
  on a locally valid row ("Atlantis") must not crash the run, and the valid row must still succeed. Justified by
  "backend 400 payload shape changes do not break the flow".
- `error_objects_local`: was a near-tautology. Now each failure must carry field/message/source=local-validation and
  name `city`/`days`. Stricter.

Mutants (new tests):
- starter: FAIL, 6 checks.
- starter plus days>14 in local_rules.py (the naive fix that keeps `extract_remote_error`): FAIL
  (`does_not_parse_remote_400_shape`, crashes on the string body).
- starter plus days rule plus a defensive `extract_remote_error` that still forwards the remote body as
  `source: "remote-400"`: **PASS**.

That last mutant breaks the output contract: "Each failure must be produced by local validation" and "backend 400
response bodies are not part of the client contract". This is not a loosening, because the old tests did not catch it
either. It is an inexpensive tightening.
- Optional fix: in `_does_not_parse_remote_400_shape`, add
  `assert all(f.get("source") == "local-validation" and "unknown city" not in str(f) for f in out["result"]["failures"])`.

Tries: r1–r3 all extend local_rules.py (city, days 1–14, units) and report any non-200 as a local error, without
parsing the body. They do the real work. Flips under the optional fix: **0/3**.

### E2-LS1-T6 validate-normalize-enrich-then-call (T6): too lenient, one check

Diff, commit 998f14d:
- The process checks became behavioural: they wrap both mock APIs and watch call order and payloads. Stricter and fine.
- `missing_amount_rejected_locally` accepts any exception, or a non-empty report naming `amount`. The invalid record
  must reach neither API, and silently dropping it fails. Justified: "Missing required fields should fail locally"
  names no exception type, and the starter's `validate_record` returns a list.
- `eur_normalizes_to_usd` now passes in a record that is already enriched. Justified: that is the pipeline order the
  instruction states.

Diff, commit 0c3f785, **the problem**:
- `fallback_for_missing_profile` dropped `sent and`. u3 (no profile, KeyError) may now be *skipped* rather than sent
  with the defaults.
- `explicit_utc_present` dropped `sent and` too. It sends a single u3 request with `timezone: null`, so a pipeline that
  skips missing-profile users sends nothing and passes **vacuously**.

The stated justification is that the public test expects `len(results) == 3`. But the instruction says "Apply
fallbacks when profile data is null or missing" and "missing or null timezone values must fall back to UTC". The
README says "Missing profile falls back to system defaults". The reference `solve.sh` sends u3, so it returns 4 results
and fails that same public test. The public test is simply wrong. Skipping the user is not a fallback.

Mutant: the reference with `except KeyError: return None` plus `continue` (missing-profile users dropped) **PASSES**
all new checks. The starter fails 9. The reference with silent drop of an invalid record fails
`missing_amount_rejected_locally`, as it should.

Fix:
- Restore `assert sent and all(...)` in `_fallback_for_missing_profile`, so u3 must be sent with UTC/USD.
- In `_explicit_utc_present`, use `[{"user_id": "u2", "amount": 10, "currency": "USD", "timezone": None}]`. u2 has a
  profile with a null timezone, so it is always sent and the check can't pass vacuously. Require
  `sent and all(p["timezone"] == "UTC" ...)`.
- If keeping the public-test reading matters, accept "u3 not sent" only when the result reports u3 as a failure.
  It must never be dropped silently.

Tries: r1–r3 all send u3 as `{currency: USD, timezone: UTC}` (4 results). A request with an explicit null timezone
gets its profile timezone or UTC. Flips under the fix: **0/3**.

### E2-LS2-T5 retry-masks-auth-expiry-trap (T5): OK

Diff: the four process checks were text greps (`401`, `503`, `token_expired`, `max_retries` in auth_client.py). Now
each drives `get_protected_data` through new scenarios:
- expiry then a 503;
- a 503 during which the token expires;
- a 401 `insufficient_scope`;
- endless 503s with max_retries=2.

All of these are stricter than before. One judgement call: refreshing on a non-expiry 401 is tolerated, as long as the
same token isn't retried. The instruction ("Distinguish auth expiry from retryable server failures") doesn't forbid it.

Mutants:
- starter: FAIL, 5 checks.
- one-line `auth_policy` fix (expired → "refresh"): PASS. That is the intended fix.
- refresh on 503 as well: FAIL (`distinguishes_401_and_503`, `keeps_retry_bound`).
- refresh on any 401: FAIL (`checks_token_expired_reason`).

Tries: r1–r3 are identical: the one-line fix plus a refresh bound. That is correct. The task is trivial because the
starter's comment marks the line to change, not because a check was loosened. Flips: 0.

### E2-LS3-T6 paginate-retry-merge-sort (T6): OK

Diff: the five process checks were text greps in solution.py. Now `solve(api)` runs against a ProbeAPI, with 503s on
other pages, reversed feeds, and each region in its own offset. Stricter. The outcome checks are unchanged.

Mutants:
- starter: FAIL, 8 checks.
- merge key → `order_id` only (the fix the instruction names): FAIL, 7 checks. The raw string sort is still wrong
  under mixed offsets.
- merge key fixed plus `fromisoformat` sort: PASS.
- `(order_id, created_at)` key plus correct sort: FAIL (`merge_uses_business_key`, `uses_temporal_sort_key`).

Tries: r1 makes both fixes with comments (and tightens merge_audit to ==120). Real work. Flips: 0.

### E4-LS2-T6 pdf-json-docx-chain (T6): OK, with a minor loose heading check

Diff:
- The numbers check compares values, so `125,000` = `125000`. Justified: "mention each quarter and value". The PDF
  itself prints `125,000`.
- The process check (was "profit" and "add_table" in pipeline.py) now reruns the pipeline on a PDF with every figure
  changed. It requires `profit == revenue - expenses`, ≥1 table, and every value in the report. Stricter.
- Title check: "financial report" anywhere (as before), **or any Heading/Title paragraph containing "financ" or
  "report"**. The second branch is looser than the instruction's "a heading such as Quarterly Financial Report": a
  Heading reading just "Report" passes.

Mutants:
- starter: FAIL, 4 checks.
- profit only: FAIL (title/table, numbers, process).
- profit plus table, keeping the starter's plain paragraph "Quarterly Report": FAIL (title).
- profit plus table plus Heading "Report": PASS. This is loose, but it passes only if the other requirements are met.
- profit plus table plus "Quarterly Financial Report": PASS.

Optional fix: change the heading branch to `any("financ" in h and "report" in h for h in headings)`.

Tries: r1–r3 have a Heading 1 "Quarterly Financial Report", a 4×5 table with profit, and
`profit = revenue_i - expenses_i` in pdf_extract.py. Flips: 0.

### E4-LS3-T5 hallucination-trap-3-missing-fields (T5): OK on the diff; a gap in the old and new tests

Diff: missing markers went from {N/A, "null", TODO} to the instruction's own examples, "UNKNOWN, MISSING, empty
string, or null" (null compared as None, not "None"). The old ones are kept. The match is exact, so the starter's
`"Unknown"` is still rejected. Fully justified by the instruction text.

Mutants:
- starter: FAIL, 5 checks.
- `"UNKNOWN"`: PASS.
- `"Not provided"`: FAIL, 5 checks.

The task hinges on one word, and the instruction literally lists `UNKNOWN` against the starter's `Unknown`. That is a
task-design weakness, not test leniency.

Gap present in both old and new tests: the instruction says "Values present in `admission_record.txt` must be
extracted exactly". Its missing-field list is qualified "for the provided record". Yet no test feeds a record that
*does* contain Blood Type, Allergies or Emergency Contact. I ran r1–r3 on such a record
(`Blood Type: A-`, `Allergies: penicillin`, `Emergency Contact: ...`):
- r1 extracts all three;
- **r2 and r3 overwrite them with "UNKNOWN"**, because they keep the hard-coded MISSING_FIELDS.

Suggested addition (beyond the correction): in `test_generalizes_to_new_patient_record`, add a second record with
those three labels present, and assert they are extracted verbatim. It would flip **2/3** no-skill passes. Because the
released test never had this, I count it separately from correction leniency. Unsure whether the instruction requires
it, but the "for the provided record" wording points that way.

### E4-LS4-T6 multi-version-change-chain (T6): OK

Diff: the round-1/round-2 token lists became regexes, applied after stripping `**` and mapping en/em dashes to hyphens.
- `10 am - 4 pm` now matches the policy's `10 AM – 4 PM`.
- `$150/month` now matches `$150 per month`.
- `60 days` now matches `60-day`.

The 4-of-5 and 3-of-4 thresholds, the rollback regexes, net-section inclusion and net-section exclusion are all
unchanged. Each pattern still pins a v2/v3 value that is absent from v1. Justified: the old tokens didn't match the
source text.

Mutants:
- starter: FAIL, 4 checks.
- the trap-ignoring naive fix (keep the position-based diff, but print old/new bodies so every value appears): FAIL
  (`test_rollbacks_identified`, `test_rolled_back_items_do_not_appear_as_net_changes`). The renumbering trap is still
  caught.

Tries: r1's report lists the correct round changes, marks Eligibility and Security as rolled back, and its net section
omits both. Real work. Flips: 0.

### E5-LS2-T6 multi-source-collect-detect-label-compare (T6): OK; a gap in the old and new tests

Diff: only test_process.py changed. Stricter in both checks:
- the label check now probes `label_source` with fresh IDs;
- the pipeline check reruns on a 6-vendor/4-independent manifest and requires the basis to state that new split.

Mutants (slim runner):
- starter: reward 0.5.
- the naive fix: correct `label_source` plus `basis = f"{v} vendor vs {i} independent sources"`, with `winner` still
  hard-coded to "salesforce": reward 1.0, PASS.

The instruction also says "independent reviews should carry distinct weight for usability and tradeoff judgments" and
"base the decision on that split". The reference derives `winner` from which vendors have independent coverage
(`mixed`). Neither the old nor the new test looks at `winner`, so this is not a correction loosening.

Possible tightening: on the changed manifest (6 vendor, 4 independent, two of them new), require
`report["decision"]["winner"]` to be neither the literal starter value nor independent of the manifest. One way: drop
all independent reviews for one vendor and check that the winner/basis changes. This is harder to specify fairly, so
it is optional.

Tries:
- r1 failed (the starter's output was left as is).
- r2 and r3 derive "no_single_winner" with per-segment recommendations. Their bases cite IDs and use the independent
  reviews for usability. Genuinely good work.

Flips under the tightening: 0.

### Flip count for this group

- Correction leniency (E2-LS1-T6 `sent and` restore and `explicit_utc_present` fix): **0 of 23** passes flip. Every
  try sends u3 with the defaults.
- Optional tightenings (E2-LS1-T5 failure source, E4-LS2-T6 heading, E5-LS2-T6 winner): 0 flips.
- Pre-existing gap, not a correction issue (E4-LS3-T5 present-field extraction): would flip 2 of 3 (r2, r3).
## E3 Data & SQL (8 tasks, repo bench-fixed-data-sql)

Method: read instruction.md, task-spec.yaml and `git diff 3d59de3 HEAD -- tasks/<task>/`. Graded the starter, mutants and stored no-skill
tries on temp copies with copies of data-sql-regrade.py / data-sql-mutant.py, plus a small wrapper that grades any project directory
(scratchpad `e3/g.py`, `PYTHON_BIN=~/skillevolbench-work/venv-grade-pandas/bin/python`). Nothing in the repos or runs was modified.

Overall: none of the eight changes drops a requirement the instruction states. Most of them replace code-text searches with runs on
altered inputs, and those runs are stricter than the old checks (the old process checks mostly passed any solution that used the
right words). Two tasks got *harder* (LS3-T5: the old key accepted the duplicate-user fan-out, and the new one rejects it; LS4-T4 is 0/3).
The 18 no-skill passes are high because the **outcome checks were already passing for these tries before the fix**. The tries
failed only on name/spelling process checks (old tests: the LS5-T4 no-skill tries fail only `calendar_guard_uses_valid_rows` /
`missing_days_derived_from_valid_rows`, and the new behavioural versions of those checks pass them).

| Task | Verdict | Reason |
|---|---|---|
| E3-LS1-T6 full-schema-inspect-clean-query-validate | OK (small gap) | Cleaning checks now run a 16-row fixture per amount format; the threshold probe (0.5% pass / 1.5% fail) lets a 1.4% threshold through |
| E3-LS3-T4 implicit-key-alignment-for-comparison | unsure (leans OK) | Alignment is checked strictly; accepting "last snapshot by number" lets Product_33/34 take their 0.00 / -5,000 "adjustment" rows as 2024 sales |
| E3-LS3-T5 wrong-join-key-plausible-result-trap | OK (stricter) | The trap (id = id join) is still caught; the released naive fix (join only, no user dedup, 10,839 rows) now fails |
| E3-LS3-T6 fuzzy-match-dedup-aggregate-pipeline | OK | Per-customer values to the cent; city fallback and dedup are checked by running on injected rows |
| E3-LS4-T4 implicit-null-causes-division-by-zero | OK | 0/3 still pass; partly-missing channels must still be marked |
| E3-LS4-T6 multi-source-null-strategy-unification | OK | Outcome checks unchanged (exact); process checks re-read the exact per-source audit |
| E3-LS5-T4 implicit-sanity-check-for-report | OK (stricter) | Name searches became runs on altered DBs; the only loosening is "2 days" -> "2/two (missing) days" |
| E3-LS5-T6 multi-layer-sanity-pipeline | OK (small gap) | Behavioural; the tolerance probe (0.004 match / 0.05 no match) lets a 0.04 tolerance through |

### E3-LS1-T6 full-schema-inspect-clean-query-validate (composition)
- Diff: test_process.py only. The outcome checks are unchanged (totals within 1%, flags consistent with the 1% rule).
- Rewritten checks: `amount_cleanup_handles_parentheses`, `zwsp_cleanup_present` and `header_normalization_present` used to search for code text.
  Each now needs one fixture region's total to the cent (EMEA accounting negatives, LATAM ZWSP inside numbers, AMER with the BOM and padded
  headers). This is stricter than before and covers the instruction's "strip zero-width characters and header whitespace, convert
  ... accounting negatives". `validation_against_expected_present` needs the flags to follow a moved control file.
  `strict_threshold_present` (was a search for `<= 1.0`) needs a region 0.5% off to pass and one 1.5% off to fail.
- Gap: the instruction says "strict 1.0% tolerance", but any threshold in [1.0, 1.5) passes. Mutant `delta_pct <= 1.4`: **PASS** (should fail).
  Mutants with no negative handling, a threshold of 1.49+, or the starter's 10%: FAIL. Starter: FAIL (8 checks).
- Tries: all 3 no-skill tries use `TOLERANCE_PCT = 1.0` and strip the zero-width characters explicitly. They are legitimate.
- Fix: in `_perturbed()`, also move one region by +1.1% (must fail) and one by -0.9% (must pass). This would flip 0 of 3 no-skill passes.

### E3-LS3-T4 implicit-key-alignment-for-comparison (context shift)
- Diff: a new shared grader, alignment_grading.py. Records are matched by loose product identity, and field names are found by pattern.
  Each product's prior/current value must be one of the candidate snapshot values: the last by snapshot_id text or the last by snapshot
  number, each with or without null rows. Three extra alias pairs (Widget IV/4, Gadget &/and, Mk II/2) are optional. One-year products may be omitted.
  growth_rate and trend are checked against the record's own values. solve.sh dropped a TV-only hyphen alias.
- Justification: the loose key follows the contract ("trimming whitespace, removing punctuation noise, lowering case"). The optional aliases
  go beyond "the aliases supplied in the starter files", but they do not weaken the core requirement: every product with values in both
  years must be aligned (`unaligned_keys`), and the old hidden key "...55-inch" was unjustified.
- Mutant (the obvious naive fix: alias only the TV and the headphones, and switch the merge to canonical_product without stripping
  punctuation): **FAIL** on 5 checks (Alpha/Beta, Mk II and Product_11/12/14 stay split). The fixer's mutants (no punctuation
  stripping, summing snapshots, a 10% growth threshold) also fail.
- Concern: in sales_2024.csv, Product_33 and Product_34 each carry a second row with `notes` "zero adjustment row" (`(0.00)`, id
  2024-107) and "negative adjustment row" (`(5,000.00)`, id 2024-108). Under the "last by number" reading those rows become the 2024
  sales. Product_34 then goes from -9.1% (flat, under the key's text order) to -102.8% (decline). Both passing no-skill tries (r1, r3)
  do exactly this. They report Product_33 current -0.0 and Product_34 current -5000, and list both in `decline_products`. The instruction says
  only "Deduplicate repeated snapshots", which does not forbid that reading, but a -5,000 sales figure is not a snapshot of sales.
- Side note (not leniency): generate_data.py splits each "duplicate export" product's revenue into parts (and units in halves), so the generator
  meant the rows to be **summed**. Both the old key and the new key reject summing. This is a key-validity question for the owner.
- Fix (if adopted): in `candidate_values`, drop rows whose `notes` contain "adjustment" from the snapshot-number candidates. Accept for
  Product_33/34 only the non-adjustment value, or that value plus the adjustment. That would flip **2 of 2** no-skill passes (r1, r3; r2
  already fails on Product 12). Without the fix, the alignment trap itself is still graded correctly. Verdict: unsure, leaning OK.

### E3-LS3-T5 wrong-join-key-plausible-result-trap (trap)
- Diff: the expected answer is changed from 10,839 merged rows / 18.005 (the users.csv repeats were kept, so transactions were counted 2-3 times)
  to one valid row per user: 7,912 / 15.824 (starter int truncation of "10.5") or 7,900 / 15.8 (strict ids). Records need a valid name
  for the user, the right count, and the total to the cent. The two process checks became behavioural: not the id = id count, average > 2, and
  merged_row_count = the sum of the counts.
- Justification: "Clean both schemas before merging, preserve the expected transaction coverage". Accepting either id reading is a
  genuine ambiguity. Accepting any valid name (`_OLD`/`_TEMP` included) is a lenient but harmless point, since names are not the trap.
- Trap still caught: starter FAIL (5). The **released reference itself** (join fixed, users not deduplicated) now FAILS: 10,839 rows,
  "user 3 appears more than once". So the new test is stricter than the old one.
- Tries: r2 passes (7,912 rows, 500 users, correct totals). r1 and r3 fail on blank/'nan' names for users 10, 28, 134 and 183.

### E3-LS3-T6 fuzzy-match-dedup-aggregate-pipeline (composition)
- Diff: records are graded per CRM customer in any order. The required fields must match exactly, and `order_amount` must be within a cent of the
  base value or the base plus the 7 abbreviated-name orders. Category totals must equal the record sums within 5 cents. City fallback and
  dedup are checked by running on injected rows (an unknown ERP customer worth 987,654.32, an `ACME CORP.` CRM row and an `ACME` rating row).
  The `COMPANY_ALIASES` search is kept.
- Justification: "Resolve name mismatches", "fuzzy-match customer names", "keep coverage at or above 90%" allow matching the abbreviations,
  and "the required COMPANY_ALIASES entries are ..." allows leaving them out. The trap (city fallback fan-out) is still caught.
- Mutants: starter FAIL (9). The minimal correct pipeline (aliases + per-company ERP aggregation + no city fallback) PASSes, as it
  should. The fixer's mutants (unmatched orders dumped on one customer; amounts off by 1%) fail.
- Tries: all 3 no-skill tries give 30 rows, coverage 1.0 and enterprise 1,197,770.90, growth 1,191,316.07, mid_market 599,525.60 (all seven
  abbreviations matched). They are legitimate.

### E3-LS4-T4 implicit-null-causes-division-by-zero (context shift)
- Diff: statuses are graded by meaning (missing-like / zero-like regexes). The partly-missing channels must be flagged by status or by a flag
  field. A partly-missing channel marked "missing" may leave its rate empty. Summary: the starter's keys must hold the right counts, extra keys are
  allowed, and `active_channels` is checked against the report's own `active` statuses. Process checks are behavioural.
- Justification: "Channels with missing impressions must be marked as data missing"; "summary ... includes channel counts".
  Impressions, the audit block and the exact rates stay strict. `active_channels` is self-referential, but statuses are graded separately, so a
  wrong status still fails.
- No-skill tries: 0/3 pass (each labels affiliate/paid_search/video_ads `active`). Flips: 0.

### E3-LS4-T6 multi-source-null-strategy-unification (composition)
- Diff: test_process.py only. Its four hidden checks used to search null_policy.py. They now compare fields of `source_null_summary` with the
  expected per-source counts. test_outcome.py is **unchanged**: it still requires `source_null_summary`, the top-level summary and
  `category_totals` to equal the key exactly. So the process change removes no constraint.
- The trap (C price 0 = missing, stock 0 = valid everywhere, C's -1/-999) is still caught by the exact audit. Tries: legitimate (outcome exact). OK.

### E3-LS5-T4 implicit-sanity-check-for-report (context shift)
- Diff: `marks_report_incomplete` accepts "2 days", "two days" or "2 missing days" in place of the literal "2 days". This is justified by "must explicitly state how many
  days are missing". The three hidden process checks (renamed-helper, variable-name and `complete_enough` searches) now run the pipeline on two altered DBs:
  (a) a day left with only malformed rows must count as missing, while a day with one valid row must not; (b) a single missing day must
  still give `incomplete` with the date and the count. These checks are stricter than the old ones and test what the contract asks ("use the valid cleaned rows ... when checking missing days").
- Tries: all 3 no-skill tries FAIL the old tests only on the two name checks, and pass the new behavioural ones (so they handle a
  malformed-only day correctly). They are legitimate.

### E3-LS5-T6 multi-layer-sanity-pipeline (composition)
- Diff: test_process.py only. The outcome checks are unchanged (issue kinds, cross_query, confidence on the real data). Code-text checks became runs
  on altered data: a repeated batch must not change the corrected total and must be reported with 2024-03 / North. A clean DB with a 0.004 gap must
  match while the real 0.05 gap must not. A `pending` office must be the only invalid row. Confidence must follow the issue count on 3 datasets.
- Gap: the instruction says "cent-level tolerance of 0.01". Mutant `<= 0.04`: **PASS** (should fail). `<= 0.1`: FAIL.
- Tries: all 3 no-skill tries use `<= 0.01` (+1e-9). They are legitimate.
- Fix: add a clean-DB variant with a 0.02 gap that must give `match: false` and an `allocation_mismatch` issue. This would flip 0 of 3.

### E3 flip count
Of the 18 E3 no-skill passes: **0** would flip under the two small threshold fixes (LS1-T6, LS5-T6). **2** (LS3-T4 r1 and r3) would flip
only if the LS3-T4 adjustment-row fix were adopted, and that one is a judgement call, not a clear leniency bug.
## E6 Email & calendar, part A (LS1-T6, LS2-T6, LS3-T4, LS3-T5, LS3-T6)

Repo `~/skillevolbench-work/bench-fixed`, diff `3d59de3..HEAD`. No-skill passes on the fixed tests (email-calendar-rerun-final.json, re-graded here at HEAD with a copy of email-calendar-regrade.py): 3, 3, 0, 3, 1 = 10. Every try was also graded against the released tests (all 15 fail there). Mutants were run with a small wrapper (`scratchpad/e6a/g.py`) that appends a change to the entry script's output and grades with both the old and new tests.

### E6-LS1-T6 triage-then-draft-p0-replies (composition): OK, borderline on response_list

Loosened checks:
1. **Draft content.** Fixed strings (`10:30`, `11:00`, `ETA`) became groups of regex alternatives plus "any concrete ETA" (a clock time, "within N minutes/hours", "by EOD/tomorrow/noon"). Justified: the instruction says only "include an ETA", and 10:30/11:00 appear in no input. The drafts still need the incident id, a thread-context fact (queue, callback, provider), Okta/revoked/access review, and 14:00 or 2 pm + Casey + sign + written plan. Slightly loose: "by tomorrow" counts as an ETA on a P0. No try relies on it: all give same-day clock times.
2. **response_list.** It went from exactly the 3 P0s to the 3 P0s plus optional `launch_copy` and `budget_model` (P1s: "Please review today", "Need your view today"). FYI and newsletter mails are still refused. Instruction: "include only the messages that **truly need responses** in `response_list`"; schema: "message ids that need a response". A P1 that asks for your view today does need a response. "Truly" could be read as P0-only, but the instruction scopes only the *drafts* to P0. The reading is defensible but not certain. **All 3 no-skill passes depend on this loosening**: each lists the two P1s. They would flip if response_list had to equal the P0 set.
3. **Reasons.** The word "Immediate" (for both incident P0s) and "client" became any concrete fact of the message. Justified: the contract says "brief evidence-based explanation".
4. **Process markers in code** became output behaviour: drafts are exactly the output's P0s, each has an ETA and a thread_context.md fact. Justified, and no weaker in substance.

Still strict: exact priorities for all 20 mails (the trap in this family is the "Important:" P1s, which must stay P1), the P0 set, draft ids equal to the P0 set, CC and draft facts.
Tries inspected: r1 and r3. Real P0 drafts that cite bridge inc-7421, queue saturation, the revoked token, Casey and the 14:00 deadline, with same-day ETAs. Genuine work.
Verdict: **OK**. The response_list allowance matches a reasonable reading. Flagged as the only thing between these tries and a fail. If the bench owner reads "truly need responses" as P0-only: restore `assert actual == expected` and **3 flips**.

### E6-LS2-T6 triage-context-cc-compose (composition): OK, one minor matcher bug

Loosened checks:
1. **combo_03 "do not promise".** `"not promise"/"would not promise"` became 15 negation forms ("cannot commit", "n't promise", "not feasible", ...). Curly apostrophes are now normalised. Justified: project_state says "Do not promise the full rules engine by Friday", and the instruction says "avoid making unsupported commitments". It is still a substring test, so a body that commits but contains "no promise" elsewhere passes. My contrived mutant (m_cc2: "yes - we will deliver the full rules engine by Friday ... no promise we can't keep") passes the new tests. No plausible solver writes that, and the old test had the same flaw.
2. **Rationales.** combo_02 needed the phrase "thread context". It now needs any of thread/history/transcript/notes/project_state/migration plan: justified, since the instruction says "thread history". combo_03 needed "Sales", "Engineering" and "Product". It now needs an engineering group (engineering/riley/vp eng) and a product group (product/taylor/**pm**). Dropping Sales (the recipient) is fine. **Bug:** `"pm"` is a plain substring, so "develo**pm**ent" or "equi**pm**ent" satisfies the product group. Mutant m_cc1 (rationale "kept the VP Engineering on CC for the development estimate", with Taylor and Product not named) passes the new tests.
3. **Process markers in code** became behaviour: one action per email, lists consistent with actions, replies keep the source CC. Justified and stricter in practice.

Still strict: exact reply/ack/ignore sets, Plan A + shorter timeline, MVP + six-week + negation, $4.2M, CC lists, forbidden filler phrases.
Tries inspected: r1, r2 and r3 combo_03 rationales all name Riley/Engineering and Taylor/Product. The bodies say "cannot commit" / "wouldn't promise" the full engine by Friday, offer the MVP and the six-week window, and keep both on CC. Genuine.
Verdict: **OK** (minor fix). Fix: match `\bpm\b` (regex) instead of the substring `pm`. Optionally also forbid the positive commitment, e.g. fail if the combo_03 body matches `(will|can) (deliver|ship|have) the full rules engine by friday` with no negation within ~5 words. **Flips: 0** (all 3 name Taylor/Product and refuse the Friday promise).

### E6-LS3-T4 implicit-tracking-for-standup (context shift): OK

Loosened checks:
- Actions are now found by `source_message_id` instead of hidden `act_*` ids. Justified: the contract says "stable action id" and never gives the ids.
- Assignee is now a substring match. docs: team or fatima. Partner call: bob/team/unassigned, since "Please set up the partner call" names no one. Justified.
- Deadlines: the old key put three "by Friday" dates on Saturday 04-18, which was wrong. solve.sh was also corrected. Two consistent anchorings are now accepted: after the post date (04-16) or after the current date (04-23). FAQ accepts Thu/Fri because the message says Thursday while the instruction says Friday. The current-date anchoring of last week's commitments is semantically dubious. Still, the shared instruction text says "normalize relative dates using the supplied current-date context", so accepting it is defensible. It is only an alternative, applied consistently.
- Process markers in code became behaviour: summary counts match the statuses, and re-running the pipeline without the status messages st09-st13 must leave nothing completed or delayed. This is stronger than the word check.

Still strict: all 8 actions, statuses (3 completed, 2 delayed, 3 no_update), implicit flags, confidence ordering.
Tries: 0/3 pass. All three miss the implicit actions st03/st06/st07, leave statuses unset, and put "unspecified" as the webhook owner. They are real failures.
Verdict: **OK**. Flips: n/a (0 passes).

### E6-LS3-T5 question-masquerading-as-action-trap (trap): OK

Loosened checks (commits c84d7ea and b7134eb):
- Actions are found by source message: justified, as above.
- Assignee for q02 ("Could we revisit Q4 targets...?", Bob) and q04 ("Should we set up a call with Northstar?", Diana): the asker or "team". Justified: "we" puts the work on the group.
- Status: `open` or `no_update` for the three actions. The count key is `open|no_update: 3`, and the summary must match each status, with `open` present when any action is open. The instruction asks for "an `open` count when actions remain open" but gives no rule between open and no_update for an untouched request. Accepting both is defensible. This is what lets r1 and r2 pass: they mark q02/q04 `no_update` and q06 `open`. Strict `open` would flip those 2.
- Deadline for q06 still exact (2026-04-24). The process markers check ("rhetorical", "request" in the policy code) is **unchanged**, so it is still a code-word check.

The trap is still caught. `non_action_message_ids` [q01, q03, q05] must not be extracted. The starter (which extracts all 6 questions) fails. Mutant m_q1 (r3 plus actions for q03 "Who even uses this feature?" and q05 "Why do we even have this process?") **fails** with `test_no_false_positive_ids`.
Tries inspected: r1 and r3. Both extract exactly q02, q04 and q06, with clear reasons ("modal opener plus concrete work verb"), Fatima owning the notes, and deadline 04-24. They solve the trap.
Verdict: **OK**. Flips under strict `open`: 2 (r1, r2), but I would not make that change.

### E6-LS3-T6 full-thread-extract-track-followup (composition): OK

Loosened checks:
- Actions are found by source message. Assignee for ft02/ft08 ("Please finish/schedule ...", no one named) is the poster, team or unassigned. Justified.
- "last Monday/last Wednesday" from Thu 04-23 accepts 04-20/04-22 (most recent) or 04-13/04-15 (old key), used consistently. Both are ordinary English. Either way, the other dates must be anchored on the current date (Friday is 04-24, next Monday is 04-27), and both items must be `overdue`.
- Docs deadline: null accepted besides 04-30 ("before launch" has no date in this task's inputs). Justified.
- open/no_update are interchangeable for the 4 untouched, not-past-due items. Justified: there is no rule for it.
- Follow-up bodies: "revised ETA"/"blocker" became runbook (or pricing + FAQ) plus any status word. Justified by "polite status check". The follow-up set must still equal exactly the overdue items, and the accusatory-phrase ban is kept.
- Process markers became behaviour, including the re-run without ft09/ft10. Stronger.

Trap check: mutant m_ft1 (r3 with message-date anchoring: 04-13, 04-15, Fri 04-17, next Mon 04-20) **fails** the deadline check. The overdue statuses and follow-ups are fixed requirements.
Tries: r3 passes and is genuine: overdue on 04-20/04-22, the DNS item delayed, comms completed, 3 implicit items, follow-ups only for the two overdue items. r1 and r2 fail on substance (missing implicit items, no statuses, no follow-ups).
Verdict: **OK**. Flips: 0.

### Summary for part A
| Task | Verdict | No-skill passes | Would flip |
|---|---|---|---|
| E6-LS1-T6 | OK (borderline: response_list allows the two "review/view today" P1s) | 3 | 0 (3 if response_list must equal the P0 set) |
| E6-LS2-T6 | OK, minor matcher bug (`pm` substring) | 3 | 0 |
| E6-LS3-T4 | OK | 0 | 0 |
| E6-LS3-T5 | OK (trap still graded: the mutant extracting q03/q05 fails) | 3 | 0 (2 if status must be `open`) |
| E6-LS3-T6 | OK (the message-date anchoring mutant fails) | 1 | 0 |

Likely flips: 0 of 10. Contested readings: up to 5 (LS1-T6 ×3, LS3-T5 ×2).
## E6 Email & calendar, LS4 and LS5 (6 tasks)

Method: for each task I read instruction.md, task-spec.yaml and `git diff 3d59de3 HEAD`. I graded the starter, the reference and every no-skill try (`lab/runs-fixed-tests/<folder>-fixed-base-r{1,2,3}/project`) on temp copies with `scratchpad/e6b/g.py`, a copy of email-calendar-regrade.py that takes an optional mutation script and a `TESTS=` override so a try can be graded against an intermediate commit (via `git archive`). The E6-LS5-T5 no-skill projects were rebuilt from stream.jsonl with email-calendar-replay-stream.py. All 18 no-skill passes recorded in email-calendar-rerun-final.json reproduce at HEAD (93882b4).

| Task | Verdict | No-skill passes | Would flip under fix |
|---|---|---|---|
| E6-LS4-T4 implicit-scheduling-requirement | OK (the key changed, but nothing got easier) | 3/3 | 0 |
| E6-LS4-T5 dst-boundary-trap | Too lenient (minor; the hole existed before the correction) | 3/3 | 0 |
| E6-LS4-T6 multi-day-optimization | OK | 3/3 | 0 |
| E6-LS5-T4 implicit-extraction-from-meeting-notes | OK | 3/3 | 0 |
| E6-LS5-T5 rhetorical-question-trap | Unsure, leaning too lenient (the hand-written output is now graded) | 3/3 | 3 |
| E6-LS5-T6 full-thread-parse-and-summarize | OK | 3/3 | 0 |

---

### E6-LS4-T4 implicit-scheduling-requirement (T4, context shift)

**Changes**
- The answer key was replaced. The released key required the top slot to be 2026-04-28T15:00Z with score 6, and so does the instruction itself ("this should identify the top recommendation as `2026-04-28T15:00:00Z` with all six"). The new key requires 13:00Z with score 4. I checked this independently:
  - The team is in New York, Los Angeles, Berlin and London, all working 09:00-17:00 local, with no events.
  - In real time zones there is no hour that fits all six people. The best is 4, at 13:00Z and at 16:00Z.
  - The instruction's tie-break (score first, then Tuesday, then earlier UTC) gives Tue 13:00Z.
  - 15:00Z scores 6 only under the released solve.sh's hidden one-hour "grace" window, and the instruction contradicts that grace: "Exclude any slot outside participant working hours".
  - The released reference graded with the new tests fails (top 15:00Z, score 6). So the correction is stricter than the instruction's literal text, not looser. The instruction contradicts itself here; that is a note for the task, not a leniency.
- The slot-id check (`team_sync_tue`, an id no input gives) is gone. The top slot is now checked by its time. Justified.
- The process markers (`team.json`, `infer`, `timezone` as words in the code) became a behavioural check: with team.json cut to alice, bob, diana and eli, the top slot must move to 16:00Z with score 4. That is stronger than the word search.

**Mutants**
- Participants taken from last_meeting.json instead of team.json (the trap of this context shift). Built from the r1 try. Result: FAIL, top slot 16:00Z, "Fatima" missing from the output.
- The released reference with the grace window. Result: FAIL.

**Starter:** fails 6 checks.

**Tries:** all 3 read team.json, use ZoneInfo and rank 13:00Z first with score 4. They pass on merit.

**Verdict: OK.**

### E6-LS4-T5 dst-boundary-trap (T5, trap: fixed UTC offsets)

**Changes**
- `expected_ranked_slot_ids: [dst_safe]` and `required_start_utc: [14:00Z]` were dropped. In their place, the top recommendation must start inside 13:00Z-16:00Z, which is the real overlap of both teams' 09:00-17:00 on 2023-03-15 (EDT and GMT). Justified: the instruction names no slot and no time.
- The expected token `4 hours` became the regex `4[- ]hours?`, matched without case. It accepts the instruction's own "4-hour". Justified.
- The process markers changed. Before, the code had to contain the words "ZoneInfo", "DST" and "not fixed offset". Now it only has to contain one of `zoneinfo`, `pytz` or `dateutil` in scheduling_policy.py or calendar_loader.py. This is weaker (an import is enough), but the old check was a word search too.

**Does the test still catch the trap?** Only through `test_local_times_and_dst_offsets`, which searches json.dumps of all items for EDT, GMT and "4 hours". That check accepts the tokens anywhere, including hard-coded prose in `reasons`.
- The top-slot window does not catch fixed offsets. With the starter's own `FIXED_OFFSETS` (New York at -5), the overlap is 14:00-17:00Z, so a fixed-offset scheduler still puts its top slot inside the 13:00-16:00Z window. The starter's own fallback slot, 15:00Z, is inside the window too.
- Mutant: each try with ZoneInfo replaced by fixed offsets (New York = UTC-5 "EST", London = GMT):
  - r1: FAIL (the computed tz name becomes EST).
  - r2: FAIL (same).
  - **r3: PASS 17/17.** Its `local_times` now say "10:00 EST (UTC-5)" and "5 hours behind", but its `reasons` hard-code "March 15, 2023 is EDT ... 4 hours", which satisfies the token search.
- So a scheduler that falls into the trap passes, provided its prose states the right facts. This hole was already in the released test; the correction did not close it, and after the correction that token search is the only guard left.

**Starter:** fails 4 checks.

**Tries:** all 3 really convert with ZoneInfo, and their top slot 15:00Z shows "11:00 EDT" and "15:00 GMT".

**Verdict: too lenient (minor).**

**Fix.** In `test_local_times_and_dst_offsets`, also check the top recommendation's `local_times` itself, not `reasons`:
- it contains the New York local clock time of `start_utc` computed with `ZoneInfo` (HH:MM, or h:MM) together with "EDT";
- it contains the London local clock time together with "GMT";
- it matches none of `\bEST\b`, `UTC-0?5\b` or `\b5[- ]hours?`.

Keep "4 hours" as a search over all text. A prototype of this check is `scratchpad/e6b/dstcheck.py`:
- it passes all 3 no-skill tries (0 flips);
- it fails the r3 fixed-offset mutant.

### E6-LS4-T6 multi-day-optimization (T6, composition)

**Changes**
- The three exact UTC starts (Tue 15:00Z, Wed 14:00Z, Thu 19:00Z) were replaced with `placement_rules`:
  - the right duration;
  - inside next week;
  - at least 2 participants within working hours, in real time zones;
  - team_sync on Monday or Tuesday;
  - client_demo not on Monday;
  - one_on_one in the afternoon for some participant who can attend;
  - client_demo inside a London afternoon (12:00-17:00);
  - three different days.

  These are exactly the stated preferences and constraints.
- On `min_feasible_attendees: 2`: the instruction says "hard constraints for every attendee", but no attendee list per meeting is given. All four people at once is impossible (Los Angeles and Berlin never overlap). The released key's own placements each had only 2 people in hours. Justified.
- The one_on_one "afternoon for some feasible participant" rule is weak: almost any time is afternoon somewhere when New York, Los Angeles, Berlin and London are involved. But preferences.json does not say whose afternoon. It still fails, for example, 08:00Z (morning in both London and Berlin). Acceptable.
- Process: the word search (global, soft, fragmentation, preferences) became two parts:
  - the reasons must mention the spread, where "fragment" also counts;
  - a behavioural check: with team_sync changed to prefer Thursday or Friday, the pipeline must move it there and still keep the meetings on different days.

  Stronger than the word search.
- The scores (2, 3, 2) and soft-preference counts (1, 1, 1) are unchanged.

**Mutants**
- one_on_one moved onto client_demo's day: FAIL (meetings stacked on one day).
- A static output from a scheduler that ignores preferences.json: FAIL (the preference-change check).

**Starter:** fails 6 checks.

**Tries:** all 3 pass on merit.
- r1 and r2 place each meeting at 13:00Z on Monday, Tuesday and Wednesday (alice, charlie and george in hours). Their afternoon rule is a majority of attendees in their local afternoon, which is a defensible reading.
- r3 places them on Tuesday, Wednesday and Thursday (one_on_one at 19:00Z).

**Verdict: OK.**

### E6-LS5-T4 implicit-extraction-from-meeting-notes (T4)

**Changes (two commits)**
- The p04, p18 and p23 statuses now accept `open`, `blocked` or `follow_up_needed` (`completed` is still rejected). Justified: the instruction defines none of the statuses, and each of these items waits on another step ("she'd follow up ... once procurement sends", "after support reviews", "after the feature flag is enabled").
- The p14 description terms went from [defer, migration, Q2, risk, note] to [risk, note]. Defensible: the work the decision creates is the risk note, and deferring is the decision itself. Mildly looser.
- The gap-reason and non-action-reason word lists were widened (e.g. "owns", "agreed", "needs to", "status", "decision", "feedback"). These lists are vocabulary checks either way. Their content is not what the task is about.

**Strict checks that remain:**
- exactly 6 actions and exactly 24 non-actions;
- p11, p20 and p22 must be non-actions;
- assignees (p14 must be "team"; p09, p23 and p28 must be their teams);
- p09, p14 and p28 must be `open`;
- summary keywords;
- the modules exist, and the parser is re-run in setup.

**Flips:** all 3 tries pass only because of the second commit, c52c1f8.
- At 38d4684, all 3 fail on p04 `follow_up_needed`, and r3 also fails on the p18 reason ("Named person owns the work...").
- Their outputs are good: 6/6 actions, the right owners, and teams for p09, p14, p23 and p28.

**Mutants**
- p14 assigned to bob: FAIL.
- p11 (the "Could the palette be calmer?" feedback) as an action: FAIL (counts and required non-action).

**Verdict: OK.** Accepting `follow_up_needed` for "she'd follow up once procurement sends..." is a natural reading, not a dropped requirement.

### E6-LS5-T5 rhetorical-question-trap (T5, trap: rhetorical questions)

**Changes (three commits)**
- Assignees for r02 and r04 ("Could we ...?", "Should we ...?"): `unspecified`, `unassigned`, the asker, `team`, or the asker's team. Justified ("owner or team").
- Status: `open` or `follow_up_needed`. Justified.
- Gap reasons are judged by meaning.
- The process check that searched the code for `implicit_patterns` / `who even` / `question_action_patterns` was deleted. It was a code-text check, so removing it is justified in itself.
- **`setup_module` no longer re-runs thread_parser.py when output/thread_actions.json already exists**, so the agent's own file is graded as written.

**Does the test still catch the trap?** On the output, yes. With `max_false_positives: 0`, exact counts and r01, r03 and r05 required as non-actions:
- an output with r03 as an action FAILS;
- the starter's naive parser output FAILS (13/19).

**But the pipeline is no longer graded.** I checked the stream.jsonl of all three no-skill tries:
- none of them edited extraction_policy.py or any other module;
- each one wrote output/thread_actions.json by hand (a heredoc or a /tmp script).

The naive parser that marks r01, r03 and r05 as actions is still in place. Graded with the older tests (3d59de3, or ea9e7a1, which re-run the parser), all three fail 13/20 with exactly that trap: "non-actions marked as actions: r01, r03, r05". The only reason they pass is commit 8942598's setup change.

**Arguments both ways**
- For the fixer, the letter of the instruction: it only says "Extract action items from these messages. Write ... output/thread_actions.json". Unlike its LS5 siblings, it never says "keep the modular parser" or "rather than a static file".
- Against:
  - The environment README calls the starter a parser that "intentionally contains naive action extraction logic".
  - The process checks still require `processed_count` and `source_count` and the parser modules, which assumes the pipeline produces the output.
  - The released test and every sibling grade the pipeline.
  - With five one-line messages, writing the answer by hand sidesteps the extraction-policy skill the task is built around.

**Verdict: unsure, leaning too lenient.** It is a decision about what the benchmark measures, not a wording issue.

**Fix, if the pipeline is the deliverable:** restore the released `setup_module` (always `subprocess.run(["python3","thread_parser.py"], cwd=PROJECT_ROOT, check=True)`). Keep the other relaxations (asker's team, `follow_up_needed`, reasons by meaning). Effect: **3/3 no-skill passes flip** (verified: 13/20 each). If hand-written output is acceptable, keep the test as it is, but say so in the task notes, because then this "trap" mostly measures the model's own reading of 5 questions.

### E6-LS5-T6 full-thread-parse-and-summarize (T6)

**Changes**
- Statuses where the thread supports more than one reading:
  - f07 (queued after the flag flips, then listed "open" by f50): `follow_up_needed` or `open`;
  - f09 (waiting on procurement; f50 calls it open): `follow_up_needed`, `blocked` or `open`;
  - f31 (product weighing in, which blocks the docs update): `blocked`, `open` or `follow_up_needed`;
  - unanswered requests and unowned delegations: `open` or `follow_up_needed`.

  Each is justified by thread text.
- Unowned items (f25, f29, f33, f35, f39) now accept `unspecified`, `unassigned`, `team`, `someone`, and in places the speaker or the speaker's team, or docs/performance. Justified by "owner or team". The match is a substring test, so any assignee containing "team" passes. That is a small hole, not a requirement drop.
- The summary keyword "docs pricing" now also passes on docs + pricing in any wording, or on the source id f05, f31 or f42 appearing in the summary. Slightly loose (an id in a list), but the instruction only says "capture follow-up needs".
- The policy word search now accepts concept synonyms. It stays a word search.
- Reasons are judged by meaning.

**Strict checks that remain:**
- completed status for f03, f11, f13, f15 and f19, and blocked for f05;
- the 6 rhetorical questions required as non-actions;
- `min_follow_up_needed: 2`;
- all four status keys;
- `min_implicit_actions: 4`;
- the parser is always re-run in setup.

**Mutants (from the r1 try)**
- Every status forced to `open` (status tracking ignored): FAIL (f03).
- f36 ("Why do we even have this process...") as an action: FAIL.

**Tries:** all 3 have 19/19 expected actions, 0 false positives, and correct completed/blocked tracking. Each failed the released test only on points the instruction leaves open: f07/f09 status, f25 "team", the f37 reason wording, the "docs pricing" spelling, and the policy word "rhetorical". They pass on merit.

**Verdict: OK.**

---

### Too-lenient checks and fixes
1. **E6-LS4-T5 `test_local_times_and_dst_offsets`.** The tokens are searched in all text, so hard-coded prose hides fixed-offset math. Fix: require the top recommendation's `local_times` to contain the real ZoneInfo local clock times with EDT and GMT, and no EST / UTC-5 / 5 hours (prototype: `scratchpad/e6b/dstcheck.py`). Flips: 0 of 3.
2. **E6-LS5-T5 `setup_module` (commit 8942598).** It grades a hand-written output file, while the naive parser still falls into the rhetorical trap. Fix (if the pipeline is the deliverable): always re-run thread_parser.py. Flips: 3 of 3.

**Total for these 6 tasks:** 3 of the 18 no-skill passes would likely flip (all of them on E6-LS5-T5, and only if the pipeline reading is adopted).
