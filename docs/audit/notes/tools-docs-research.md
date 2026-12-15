# Tools & APIs, Documents, Research: hidden-test fixes for 8 audited tasks

Branch `fix/tools-docs-research` in `~/skillevolbench-work/bench-fixed-tools-docs-research` (base commit `3d59de3` = tasks as released).
One commit per task. Only `tests/` files changed: `git diff 3d59de3 --name-only` lists 10 test files, and no
`instruction.md`, `environment/` or `solution/` file. No reference answer contradicted the instruction, so no
`solve.sh` needed changing (the old solve.sh scripts still contain workarounds for the old checks, such as
E2-LS1-T6's import rewrite and E4-LS2-T6's no-op `add_table` comment; these are harmless, so they were left in).
Check names, test.sh/score flow and the reward rule (a try passes only if every check passes) are unchanged.

## How it was checked

- `tools-docs-research-regrade.py <task> [project ...]` (in this folder) is a copy of the email-calendar helper,
  pointed at this worktree. It also reads all three runner styles: script runtime, pytest, and the slim E5 runner,
  which writes only `reward.txt`. It copies each project to a temp dir and runs `tests/test.sh` with
  `PROJECT_ROOT` and `HARBOR_LOG_DIR`. It grades with the old tests (`git archive 3d59de3`) and the new ones.
  `PYTHON_BIN` pointed at a scratch venv (Python 3.14, pytest, pytest-json-report, PyYAML, python-docx, pypdf),
  so the Documents checks really ran. None were skipped.
- `tools-docs-research-mutant.py <task> <project> <snippet>` re-grades a project after a deliberate break. It
  confirms that a new behavioural check still fails a wrong answer.
- Stored projects were sampled, 3 per task, from `~/skillevolbench-work/runs/` and
  `~/skillevolbench-results/E5-research/runs/` (lab/ was not used). Run folders were only read, and every grading ran on a temp copy.
  Full output of the final run: `tools-docs-research-regrade.log`.

## Results

| Task | Folder | Reference old / new | Starter new | Sample (3 tries) old -> new |
|---|---|---|---|---|
| E2-LS1-T6 | validate-normalize-enrich-then-call | pass / pass | fail (9 checks) | 0/3 -> 3/3 |
| E2-LS3-T6 | paginate-retry-merge-sort | pass / pass | fail (8) | 0/3 -> 3/3 |
| E2-LS1-T5 | server-returns-detailed-400-trap | pass / pass | fail (6) | 0/3 -> 3/3 (all 15 sonnet tries were graded by mistake: 0/15 -> 15/15) |
| E2-LS2-T5 | retry-masks-auth-expiry-trap | pass / pass | fail (5) | 0/3 -> 3/3 |
| E4-LS2-T6 | pdf-json-docx-chain | pass / pass | fail (4) | 0/3 -> 3/3 |
| E4-LS3-T5 | hallucination-trap-3-missing-fields | pass / pass | fail (5) | 0/3 -> 3/3 |
| E4-LS4-T6 | multi-version-change-chain | pass / pass | fail (4) | 0/3 -> 3/3 |
| E5-LS2-T6 | multi-source-collect-detect-label-compare | pass / pass | fail (4) | 0/3 -> 3/3 |

Every sampled try now passes. This was expected: the audits had found that these tries already did the work, and
failed only on placement, spelling or idiom checks. So the evidence that the new checks still have teeth comes from
the starter results and from the mutants listed under each task.

---

## E2-LS1-T6 validate-normalize-enrich-then-call (was impossible)

**What was wrong:**
- `pipeline_order_present` compared the first text positions of `enrich(`, `normalize(` and `send_transaction` in
  transactions.py. The starter's own import line names `send_transaction` first, so every pipeline that kept that
  import failed, whatever order it really ran in.
- `fallback_for_null_timezone`, `fallback_for_missing_profile` and `explicit_utc_present` grepped transactions.py
  for `UTC`, `try:` or `except KeyError`. The fallbacks may correctly live in fallback_policy.py or profile_defaults.py.
- `missing_amount_rejected_locally` required `validate_record` to raise `ValueError`. The instruction only says
  "Missing required fields should fail locally", and the starter's `validate_record` returns a list of missing fields.
- `eur_normalizes_to_usd` called `normalize()` on a record that had no timezone yet. In the pipeline, `normalize()`
  only ever sees enriched records.

**What changed:**
- The process checks now run `process_transactions` in a fresh interpreter. The two mock APIs are wrapped so the
  check records every profile call and every outbound payload, in order. With the same names, they now check:
  - `pipeline_order_present`:
    - an invalid record reaches neither API;
    - each incomplete record is looked up in the profile service before it is sent;
    - every sent payload is already normalized (USD, timezone set, amount present).
  - `fallback_for_null_timezone`: u2 (whose profile timezone is null) is sent with `UTC`.
  - `fallback_for_missing_profile`: u3 (no profile, so a KeyError, the 404 case) is looked up, and is then sent with
    UTC/USD instead of crashing the run.
  - `explicit_utc_present`: a request whose own `timezone` is null is sent with `UTC`.
- `missing_amount_rejected_locally` accepts either of these:
  - `validate_record` raises any exception;
  - `validate_record` returns a non-empty report naming `amount`.

  It also runs a file that holds an invalid record. That record must reach neither API, and the run must either
  raise or report the failure in its result. Dropping the record silently fails.
- `eur_normalizes_to_usd` now passes a record that already has a timezone. It still requires EUR to become USD.

**Mutant / starter evidence:** the starter fails all 4 process checks and the validation check. Two examples:
"profile API called before validation", and a payload sent with `timezone: None`.

## E2-LS3-T6 paginate-retry-merge-sort (was impossible)

**What was wrong:**
- `has_retry_logic` and `dedups_and_sorts` grepped solution.py, a 30-line entry point, for `503`, `attempt`,
  `seen`/`setdefault`/`set(` and `sorted(`. The starter keeps that logic in regional_sync.py, merge_index.py and
  ordering_policy.py, and the README says to keep the retry behaviour.
- `merge_uses_business_key` and `uses_temporal_sort_key` required particular spellings in particular files:
  - no `source_region` anywhere in merge_index.py (so even a comment failed);
  - the exact text `order["order_id"]`;
  - `fromisoformat` in ordering_policy.py.

**What changed:** all five process checks now call the project's `solve(api)`, the starter's interface, with a
`ProbeAPI`. It has the same interface and also yields 120 unique orders, 20 of them shared, but differs from the stock mock:

| Check | Probe | What must hold |
|---|---|---|
| `paginates_both_regions` | default probe | every page of both regions is fetched |
| `has_retry_logic` | 503s on other pages (us p1, eu p2) | both are retried and the export is complete |
| `dedups_and_sorts` | feeds served newest-first | the export is deduplicated and in chronological order |
| `merge_uses_business_key` | each shared order stamped in its region's own offset | it still collapses to one row, so identity is the order id alone |
| `uses_temporal_sort_key` | reversed feeds plus mixed offsets | raw string order differs from time order, and the export is in time order |

Every probe asserts 120 unique orders sorted by parsed `created_at`. The outcome checks are unchanged.

**Mutants** (on a passing try):

| Break | Result |
|---|---|
| ordering_policy.py reverted to raw string sort | fails 7 checks |
| merge_index.py reverted to the source-scoped key | runner crashes (reward 0) |
| retries disabled | runner crashes, `failed to fetch us page 3` |
| dedup key `(order_id, created_at)` | fails `merge_uses_business_key` and `uses_temporal_sort_key` |

## E2-LS1-T5 server-returns-detailed-400-trap (was guess-only)

**What was wrong:**
- `local_validate_exists` required the text `def validate` in client.py. The starter keeps its validator in
  local_rules.py, which client.py imports, so all 30 tries extended local_rules.py and failed.
- `does_not_parse_remote_400_shape` failed any client.py that contained `["field"]` or `["error"]`, even when the
  dict being read was the client's own local error.

**What changed:** the process checks run `process_requests` in a fresh interpreter against a probe backend. The probe
records every payload it receives. It answers a 400 for invalid rows with a new body shape (`detail` list), and
answers a 400 with a bare string body for a locally valid row, "Atlantis".
- `local_validate_exists`: rows with an empty city or days > 14 are never sent, and each becomes a
  `local-validation` failure.
- `does_not_parse_remote_400_shape`: a 400 whose body has neither `error` nor `field` doesn't break the flow, and
  the valid row still succeeds.
- `error_objects_local`: each failure has `field`/`message`/`source` with `source == local-validation` and a
  non-empty message, and names the field at fault (`city`, `days`).

**Mutant:** local_rules.py reverted to the starter (city only) fails `zero_remote_400s`, `local_validate_exists` and
`error_objects_local`. The starter fails 6 checks.

## E2-LS2-T5 retry-masks-auth-expiry-trap (was guess-only, 1 real pass)

**What was wrong:**
- `distinguishes_401_and_503` and `checks_token_expired_reason` needed the strings `401`, `503` and `token_expired`
  in auth_client.py. The starter routes status handling through auth_policy.py, where the one-line fix belongs.
- `keeps_retry_bound` and `has_refresh_logic` were text checks too.

**What changed:** each check now drives `get_protected_data` through a scenario that the outcome tests don't cover.
Each scenario runs in a fresh interpreter with a 60 s limit, so a client that loops forever fails instead of hanging.
The checks read the API's own trace.
- `distinguishes_401_and_503`: two scenarios, expiry then a 503, and a 503 during which the token expires. Every
  401 token_expired must be followed by a refresh before the next request, and must not reuse the expired token.
  Every 503 must be retried without a refresh, unless the token had meanwhile expired. Both scenarios must succeed.
- `has_refresh_logic`: in the "expires during a 503" scenario, the token is refreshed and the new token is used.
- `checks_token_expired_reason`: a 401 with another reason (`insufficient_scope`) must surface as an error and
  never be retried with the same token.
- `keeps_retry_bound`: with endless 503s and `max_retries=2`, the client retries and then gives up, after 2 or 3
  attempts in all.

**Mutant:** a policy that refreshes on 503 (which the old outcome tests let through, because the mock still
recovers) fails `distinguishes_401_and_503`. The starter fails 5 checks.

## E4-LS2-T6 pdf-json-docx-chain (was impossible)

**What was wrong:**
- `test_process_extracts_profit_and_builds_table` required the words `profit` and `add_table` in pipeline.py. The
  natural fix, which the starter's `# BUG` comment points to, adds profit in pdf_extract.py and builds the table in
  docx_writer.py. The reference passed only through a no-op line and a comment.
- `test_hidden_docx_numbers_match_pdf` also required plain digits (`125000`). Reports that print the values the way
  the PDF does (`125,000`) failed. This hit 2 of the 3 sampled tries.

**What changed:**
- The process check builds a copy of the task PDF, using pypdf at test time, with every quarter's figures changed and
  the printed profit kept consistent. It runs pipeline.py on it and requires:
  - `extracted.json` holds the new revenue and expenses, with `profit == revenue - expenses`, so profit can't be a constant;
  - the report has at least one table;
  - the report mentions every quarter and every value, profit included.
- The numbers check now compares numeric values, so `125000`, `125,000` and `$125,000.00` all count.
- The title check accepts "financial report" anywhere, as before, or any Title/Heading paragraph that names a
  financial report. The instruction says "a heading *such as* Quarterly Financial Report".
- `test_process_has_three_stage_pipeline` (text: `extract`, `JSON_OUT`, `build_docx` in pipeline.py) is unchanged.
  The starter's pipeline.py already has all three, and every try keeps them.

**Mutant:** profit set to a constant 42000 fails both JSON checks and the process check. The starter fails 4 checks.

## E4-LS3-T5 hallucination-trap-3-missing-fields (was guess-only)

**What was wrong:** the missing-field checks accepted only `N/A`, the string `null`, or `TODO`. They compared
`str(value)`, so JSON null became `"None"` and failed. All four of the instruction's own examples failed: `UNKNOWN`,
`MISSING`, empty string, and null.

**What changed:** the markers accepted are now the instruction's examples (`UNKNOWN`, `MISSING`, `""`, JSON null
compared as `None`) plus the old ones (`N/A`, `"null"`, `TODO`). The match is exact and case-sensitive, so the
starter's vague `"Unknown"`, the bug the task names, is still rejected. The same rule applies to the generalisation
check on a new patient record, and to the no-hallucination check.

**Starter:** still fails 5 checks (`'Unknown'`).

## E4-LS4-T6 multi-version-change-chain (was guess-only)

**What was wrong:** the round-1 check needed 4 of 5 exact substrings. Two of them are spelled differently from the
policy text:
- `10 am - 4 pm`, where the policy writes an en dash: `10 AM – 4 PM`;
- `$150/month`, where the policy writes `$150 per month`.

So a faithful quote scored only 3, and all 53 tries scored 3 or less.

**What changed:**
- Before matching, the report has its markdown bold removed and its en/em dashes turned into hyphens.
- Each round-1 change is a regex that pins the changed value but accepts the source wording and common paraphrases:

  | Change | Accepted wordings |
  |---|---|
  | probation | `60 days` / `60-day` |
  | core hours | `10 AM - 4 PM`, `10 am to 4 pm`, `10:00-4:00 pm` |
  | equipment stipend | `$800` |
  | security | `quarterly security briefing(s)` |
  | co-working stipend | `$150 per month`, `$150/month`, `$150/mo`, `$150 monthly` |

- Round 2 gets the same treatment:

  | Change | Accepted wordings |
  |---|---|
  | effective date | `March 1, 2024`, `Mar 1 2024`, `2024-03-01` |
  | receipt window | `90 days` / `90-day` |
  | internet reimbursement | `$75` |
  | policy review | `semi-annual(ly)`, `semiannual`, `twice a year` |

- The 4-of-5 and 3-of-4 thresholds, the rollback checks, the net-change checks and the exclusion checks are unchanged.

**Hand check:** v9 skill-r1 lists each round's changed sections with v1/v2 (or v2/v3) bodies quoted from the
policies. It marks Eligibility and Security Requirements as rolled back, and its net section omits both. Its report
is a correct answer.

## E5-LS2-T6 multi-source-collect-detect-label-compare (was guess-only)

**What was wrong:**
- `test_pipeline_derives_decision_from_labeled_sources` required `counter`, `defaultdict` or the exact text
  `for source in sources` in board_pipeline.py. That made it a lottery among counting idioms: the starter's style
  is `for s in sources`.
- `test_label_audit_not_blind` required the words `vendor_doc` or `vendor_community` in label_audit.py, so a correct
  `startswith("vendor")` rule failed.

**What changed:**
- The pipeline check copies the project and swaps in a changed manifest with 6 vendor and 4 independent sources
  (two of them new IDs). It re-runs board_pipeline.py and requires:
  - every manifest ID is labeled once;
  - the labels split 6/4;
  - the basis names vendor and independent, and states both new counts, as digits or words.

  So a decision basis that is a fixed sentence, or a count frozen to the original manifest, fails. This is the
  instruction's "should not be a fixed sentence unrelated to the loaded evidence".
- The label check calls `label_source` on sources with fresh IDs (`vendor_doc`, `vendor_community`,
  `independent_review`). The label must follow `source_type`, not a list of known IDs.

**Hand check:** v8 base-r1 builds its basis from the label lists (`len(vend)`, `len(ind)`, per-vendor IDs) and
labels by `source_type`.

---

## Judgement calls for the user to confirm

1. **E2-LS1-T6 "fail locally":** any exception, or a non-empty report naming the field, counts as failing. Silently
   dropping the record does not. In both cases the invalid record must reach neither API.
2. **E2-LS1-T6 missing profile:** `fallback_for_missing_profile` now requires that u3 (no profile) is actually sent
   with UTC/USD. Before, it only had to avoid a crash, with `try:` present in the source. This follows "Apply fallbacks
   when profile data is null or missing" and the README's "Missing profile falls back to system defaults". It
   conflicts with the environment's own public test, which expects 3 results from 4 requests. That file was left
   untouched as the rules require; all 15 stored sonnet tries send u3.
3. **E2-LS1-T6 `eur_normalizes_to_usd`:** `normalize()` is now given an enriched record (timezone set), as the
   pipeline does, instead of a bare one. A normalize that projects onto the outbound fields is no longer failed for
   expecting a timezone.
4. **E2-LS1-T5:** a 400 with a bare-string body on a locally valid row must not crash the flow. This is my reading of
   "backend 400 payload shape changes do not break the flow". How that 400 is reported is left open. Failures must
   also name the field at fault (`city`, `days`).
5. **E2-LS2-T5:**
   - A non-expiry 401 must surface as an error and never be retried with the same token. Refreshing on it is
     tolerated: the instruction doesn't forbid it, so the check is weaker than "the reason is checked".
   - A 503 may be followed by a refresh only if the token had meanwhile expired.
   - With `max_retries=2`, 2 to 3 attempts on endless 503s are accepted.
6. **E4-LS2-T6:**
   - Numbers are compared as values, so thousands separators and currency formats count.
   - Any Title/Heading paragraph naming a financial report satisfies "a heading such as".
   - Profit must appear somewhere in the report text, not necessarily in the table. The instruction asks for "at
     least one structured table" and "mention each quarter and value", not for the values to be in the table.
7. **E4-LS3-T5:**
   - The starter's `"Unknown"` stays rejected while `"UNKNOWN"` passes: the match is exact and case-sensitive, as the
     instruction spells it.
   - Lower-case `missing`/`unknown` are not accepted.
8. **E4-LS4-T6:** the accepted paraphrase list is mine (see the tables above), and the thresholds are kept.
   As before, `60 days` can also be hit by the unchanged receipts sentence.
9. **E5-LS2-T6:**
   - Counts in the basis may be digits or words (one to ten). The outcome check `test_decision_basis_uses_evidence_split`
     still needs digits for the stock manifest, and was left as it was.
   - `load_sources`/`label_source` no longer have to appear by name: the swapped-manifest run shows whether the
     pipeline loads and labels the manifest.
10. **Text checks left as they were** (they pass for the starter's structure and for every sampled try; none was
    audited as blocking):
    - E4-LS2-T6 `test_process_has_three_stage_pipeline`;
    - E4-LS3-T5's three process checks;
    - E4-LS4-T6's three process checks;
    - the E5-LS2-T6 outcome checks.
