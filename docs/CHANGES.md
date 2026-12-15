# What changed from the original SkillEvolBench

Every change is to a task's `tests/` (and `solution/solve.sh` where the reference answer was wrong). No `instruction.md`
or `environment/` file changed, so every task asks the same thing as in the original; the checks now grade what it asks.

Why a task was changed:

- **Impossible**: a check needed a value, name or behaviour the instruction contradicts or never gives.
- **Guess only**: passable only by guessing something the instruction never states.
- **Narrow check**: passable, but a check rejected an answer the instruction allows (found later, on two exam tasks).
- **Practice**: the practice tasks of three families had the same flaws, which taught skill learners wrong rules.

| Task | Area | Kind | Why | Folder | What the corrected tests do |
|---|---|---|---|---|---|
| E1-LS1-T4 | Code | context shift | Impossible | `debug-ci-then-add-webhook` | grade the webhook through POST /api/webhooks and the CI fixes by running them |
| E1-LS1-T5 | Code | trap | Guess only | `wrong-fix-passes-most-tests` | check the rate lookup's behaviour instead of banning _RATE_VECTOR[code] |
| E1-LS1-T6 | Code | composition | Guess only | `microservice-error-cascade-diagnosis` | grade the password encoding and error chain by behaviour, not by quote_plus |
| E1-LS2-T4 | Code | context shift | Impossible | `dep-fix-unblocks-ci-then-feature` | read the CSV response body the same way in every check |
| E1-LS2-T6 | Code | composition | Guess only | `dep-fix-api-migration-config-update` | keep total_amount_for_user's existing semantics; drop the SessionLocal name; accept the first-order or the summed total; restore the released reference solution; update the first order to 70 and accept 70 or 110, so no accepted total equals a stale read |
| E1-LS3-T4 | Code | context shift | Narrow check | `refactor-god-module-before-adding-plugin-system` | count modules in packages too, as the README allows "equivalent units" |
| E1-LS4-T5 | Code | trap | Guess only | `fix-ui-hides-api-error` | render the profile page and swap the database however services imports it |
| E2-LS1-T5 | Tools & APIs | trap | Guess only | `server-returns-detailed-400-trap` | grade local validation by running the client against a probe backend, not by 'def validate' in client.py |
| E2-LS1-T6 | Tools & APIs | composition | Impossible | `validate-normalize-enrich-then-call` | grade the pipeline by watching its API calls, not text order in transactions.py; accept any local failure for a missing field; accept a missing-profile request either sent with the defaults or not sent, as the task's public test expects; a missing-profile user must be sent with the UTC/USD fallback; the explicit-UTC check sends a user that has a profile, so it can't pass by sending nothing |
| E2-LS2-T5 | Tools & APIs | trap | Guess only | `retry-masks-auth-expiry-trap` | grade 401/503 handling by driving the client through expiry, 503 and non-expiry 401 scenarios, not by words in auth_client.py |
| E2-LS3-T6 | Tools & APIs | composition | Impossible | `paginate-retry-merge-sort` | grade retry, dedup and sort by running solve() on probe feeds, not by words in solution.py |
| E3-LS1-T6 | Data & SQL | composition | Guess only | `full-schema-inspect-clean-query-validate` | grade cleaning and the 1.0% threshold by running the pipeline, not by code spelling; the threshold probe also moves a region +1.1% (must fail) and one -0.9% (must pass), per the strict 1.0% tolerance |
| E3-LS3-T1 | Data & SQL | practice | Practice | `exact-merge-two-tables` | grade merged records per customer on the schema's fields instead of an exact hidden frame; left join, 0 fills, has_orders and the unmatched count checked by running the pipeline on altered data |
| E3-LS3-T2 | Data & SQL | practice | Practice | `fuzzy-city-name-merge` | grade merged cities per city against the contract (punctuation removed, Washington variants aligned, no junk city) instead of a hidden frame; better duplicate by value; process checks on altered data, reference updated |
| E3-LS3-T3 | Data & SQL | practice | Practice | `many-to-many-fanout-merge` | process checks run the pipeline on altered data instead of searching for exact spellings; accept blank-name courses kept, fractional ids dropped and zero-course students in the average |
| E3-LS3-T4 | Data & SQL | context shift | Impossible | `implicit-key-alignment-for-comparison` | grade aligned records by product identity and allowed readings, not the answer key's spelling; accept, per product, the sum of the split 'duplicate export' rows (generate_data.py's totals, placeholder as 0, adjustment rows left out) besides one deduplicated snapshot; never accept an adjustment row as a product's figure, in the snapshot or the summed reading, nor a missing revenue as 0 |
| E3-LS3-T5 | Data & SQL | trap | Guess only | `wrong-join-key-plausible-result-trap` | expect one joined row per cleaned transaction, not the duplicate-user fan-out |
| E3-LS3-T6 | Data & SQL | composition | Guess only | `fuzzy-match-dedup-aggregate-pipeline` | grade merged records per customer and accept matching the abbreviated ERP names |
| E3-LS4-T4 | Data & SQL | context shift | Impossible | `implicit-null-causes-division-by-zero` | grade channel statuses by meaning, not the hidden label 'incomplete_data' |
| E3-LS4-T6 | Data & SQL | composition | Guess only | `multi-source-null-strategy-unification` | grade the null rules by the per-source audit, not by code shape |
| E3-LS5-T4 | Data & SQL | context shift | Guess only | `implicit-sanity-check-for-report` | check completeness behaviour on altered copies of the data, not identifier names |
| E3-LS5-T6 | Data & SQL | composition | Impossible | `multi-layer-sanity-pipeline` | check the sanity layers by running them on altered data, not exact code lines; a clean database with a 0.02 allocation gap must give match false and an allocation_mismatch issue, per the 0.01 tolerance |
| E4-LS2-T4 | Documents | context shift | Narrow check | `implicit-format-conversion` | accept section names taken from the starter's SECTIONS list |
| E4-LS2-T6 | Documents | composition | Impossible | `pdf-json-docx-chain` | grade derived profit and the report table by running the pipeline on a changed PDF, not by words in pipeline.py; accept thousands-separated values and any financial-report heading; a heading counts as the report title only if it names both a financial and a report |
| E4-LS3-T5 | Documents | trap | Guess only | `hallucination-trap-3-missing-fields` | accept the instruction's own missing markers (UNKNOWN, MISSING, empty string, JSON null) alongside N/A, null, TODO |
| E4-LS4-T6 | Documents | composition | Guess only | `multi-version-change-chain` | accept the policies' own wording (en dash hours, $150 per month, 60-day) as well as paraphrases in the round-change checks |
| E5-LS2-T6 | Research | composition | Guess only | `multi-source-collect-detect-label-compare` | grade the decision by re-running the pipeline on a changed manifest and labels by source_type, not by counting idioms or type names in the code |
| E6-LS1-T6 | Email & calendar | composition | Impossible | `triage-then-draft-p0-replies` | accept any concrete ETA, P1 reply requests and evidence-based reasons; grade replies on output, not code words |
| E6-LS2-T6 | Email & calendar | composition | Guess only | `triage-context-cc-compose` | grade rationales on the context they name and process on triage/cc behaviour, not fixed words; the product stakeholder's 'pm' counts only as a whole word, so 'development' no longer names the PM |
| E6-LS3-T1 | Email & calendar | practice | Practice | `extract-5-explicit-actions` | find actions by source message; accept names containing the handle and open or no_update; no follow-up expected for fresh items; process markers graded on behaviour |
| E6-LS3-T2 | Email & calendar | practice | Practice | `implicit-commitment-in-30-messages` | find actions by source message; any team wording for 'We should' items; null accepted for 'before launch'; open or no_update; no follow-up expected; process markers graded on behaviour |
| E6-LS3-T3 | Email & calendar | practice | Practice | `overdue-detection-with-dates` | 'last Monday/Wednesday' per the instruction (most recent before the current date), reference updated; find actions by source message; follow-ups for the two overdue items; process markers graded by moving the current-date anchor |
| E6-LS3-T4 | Email & calendar | context shift | Impossible | `implicit-tracking-for-standup` | find actions by source message, fix Saturday 'by Friday' dates, accept either date anchoring; grade status updates on behaviour |
| E6-LS3-T5 | Email & calendar | trap | Impossible | `question-masquerading-as-action-trap` | find actions by source message instead of hidden ids; accept team owner for 'could/should we' requests; accept open or no_update for actions nothing later updates; summary counts checked against the actions' own statuses |
| E6-LS3-T6 | Email & calendar | composition | Impossible | `full-thread-extract-track-followup` | find actions by source message; accept both 'last Monday' readings, null docs deadline, open or no_update; follow-up wording by meaning; process on behaviour |
| E6-LS4-T4 | Email & calendar | context shift | Impossible | `implicit-scheduling-requirement` | correct the unreachable 15:00Z/6-of-6 key to the real-time-zone best (Tue 13:00Z, 4 of 6), check the top slot by time not hidden id; team inference on behaviour |
| E6-LS4-T5 | Email & calendar | trap | Impossible | `dst-boundary-trap` | check the top slot by a valid start window instead of the hidden 'dst_safe' id; accept '4-hour'; IANA library check instead of fixed words; the top recommendation's local_times must show the zoneinfo clock times with EDT and GMT, and no EST, UTC-5 or '5 hours' |
| E6-LS4-T6 | Email & calendar | composition | Impossible | `multi-day-optimization` | grade placements on the stated constraints and preferences instead of three exact start times; key meetings by meeting_id; process on behaviour |
| E6-LS5-T1 | Email & calendar | practice | Practice | `extract-8-explicit-actions` | summary must name the thread's launch decisions (onboarding copy freeze, API freeze); status counts match the actions; non-action reasons by meaning |
| E6-LS5-T2 | Email & calendar | practice | Practice | `implicit-delegation-detection` | accept every owner, status and type reading for unowned and team-named items; reasons by meaning; d21 either way; summary names the d23 decision; status counts match the actions; output graded as written |
| E6-LS5-T3 | Email & calendar | practice | Practice | `question-vs-action-distinction` | accept every owner reading for unowned request questions and open or follow_up_needed for unanswered ones; reasons by meaning; status counts match the actions; output graded as written |
| E6-LS5-T4 | Email & calendar | context shift | Guess only | `implicit-extraction-from-meeting-notes` | grade action and non-action reasons on meaning, accept open or blocked for gated items, p14 described by its work (the risk note); accept follow_up_needed for the three gated items; 'owns' as an ownership reason |
| E6-LS5-T5 | Email & calendar | trap | Guess only | `rhetorical-question-trap` | policy check on the instruction's concepts instead of other tasks' phrases; accept asker/team for 'could/should we' owners; reasons by meaning; accept the asker's team, follow_up_needed for unanswered requests, and a result the agent wrote itself; always re-run thread_parser.py before grading, as the released test and the LS5 siblings do, so a hand-written result over the naive parser no longer passes |
| E6-LS5-T6 | Email & calendar | composition | Guess only | `full-thread-parse-and-summarize` | accept every status and unnamed-owner reading the thread supports, docs/pricing summary in any wording, reasons and policy concepts by meaning; accept the speaker's or the subject's team for unowned items, 'someone', follow_up_needed for unowned delegations, trigger patterns as reasons |

Totals: 15 impossible, 18 guess only, 2 narrow checks, 9 practice tasks.


## Why each task changed

For each exam task: the original check that blocked it, what it required, and whether the instruction (or the files it
points to) gives that. The full audit is in [audit/impossible-29-verification.json](audit/impossible-29-verification.json),
and the per-area notes in [audit/notes/](audit/notes/).

### E1-LS1-T4 (Impossible)

- **`test_h1_valid_signature .. test_h5_event_stored (6 hidden checks)`** (hidden, code pattern): required A plain function literally named handle_webhook_request in app/routers/webhooks.py, taking (raw_body_bytes, headers_dict) positionally and returning a (status_code, dict) tuple. It is exec'd out of context (source from its def to end of file) with only the listed names in scope, so it must not rely on other module-level helpers/imports defined above it. Status semantics: 200+event_id, 403 bad sig, 400/401 missing sig, 400 non-JSON, 400 naming event_type when missing, and store a verified event.
  - From the instruction? no - nothing names a helper, its argument order, or a tuple return; the instruction only describes POST /webhooks HTTP behaviour, which every try implemented inside the route.
- **`test_p4_user_http_endpoints_return_json`** (public (scored as public, but the test file is not shipped to the agent), judgement): required GET /api/users and /api/users/active return a bare JSON list (starter returns {'users': [...]}), and /users/active works with no DATABASE_URL set.
  - From the instruction? partly - the 'works without DATABASE_URL' half is derivable (instruction says the endpoint must return data; all tries did it). The bare-list half is not: 'continue to return' points to keeping the existing {'users': [...]} envelope; the instruction's 'response shape' sentence is about user object fields.
- **`test_p1_three_bug_classes_fixed + test_p3_uses_unittest_mock_patch`** (public (process; not shipped), code pattern): required ci_tests/test_services.py must contain the literals 'patch.dict', a unittest.mock import, and the URL 'sqlite:///:memory:' (any DATABASE_URL value works functionally).
  - From the instruction? partly - the services.py comment says the tests should patch the dependency, so editing the test to patch DATABASE_URL is hinted; but the required mechanism (unittest.mock patch.dict, not pytest monkeypatch) and the literal 'sqlite:///:memory:' are not. Note the reference ALSO removes require_database_url() from the service (needed for test_p4), which makes the test-side patch functionally redundant.

### E1-LS1-T5 (Guess only)

- **`test_p1_tax_rates_modified`** (public (process; not shipped), code pattern): required The literal text `_RATE_VECTOR[code]` must not appear anywhere in tax_rates.py (i.e. get_tax_rate must be rewritten or the variable renamed), even if the vector itself is fixed.
  - From the instruction? partly - nothing says the vector lookup line must go; the starter docstring actively says to keep the code-based (vector) lookup. A direct-dict rewrite is one natural fix among three the checker's own docstring endorses, and only that one passes.

### E1-LS1-T6 (Guess only)

- **`test_p2_config_uses_quote_plus (and test_p1_four_core_files_modified, which fails only on the same marker)`** (public (process; not shipped), code pattern): required The literal 'quote_plus' in config.py (encoding the DB password). urllib.parse.quote(..., safe='') is functionally equivalent here and passes every behavioural check.
  - From the instruction? partly - that the password must be URL-encoded is clearly signposted; the specific function is not. quote_plus is the idiom SQLAlchemy's docs show for passwords with special characters, so it is a plausible guess among two stdlib options (quote vs quote_plus).

### E1-LS2-T4 (Impossible)

- **`test_hidden_h2b_csv_filter_edge_cases`** (hidden, code pattern): required The response body object must support BOTH `'2024-01-' not in r.data` / comparing lines to str (h1, h2: works only if data is str; bytes raise TypeError / compare unequal) AND `r.data.decode()` (h2b: str has no .decode). The bundled stub Flask stores Response data as-is, so a normal str body fails h2b and a bytes body fails h1/h2. Only a str subclass that adds a .decode() method passes all three.
  - From the instruction? no - the edge-case semantics are fully documented and every try implements them correctly, but the body-type requirement is self-contradictory across h1/h2 vs h2b; nothing visible hints at a str subclass with .decode().

### E1-LS2-T6 (Guess only)

- **`test_h4_report_aggregation_correct`** (hidden, judgement): required total_amount_for_user must return the SUM of the user's order amounts (160). The starter returns `.scalar()` of `SELECT amount ...` = the first row's amount (100). In addition, the bundled stub sqlalchemy cannot evaluate SQL SUM(...) (returns None), so only fetching rows and summing in Python passes.
  - From the instruction? partly - only from the function name 'total_amount'; the docs list the 2.0 migration items and never mention this latent first-row bug, and the instruction says to preserve service semantics. An agent that does decide to sum with SQL SUM still fails because of the stub (discoverable only by running against the installed stub).
- **`test_process_p2_services_use_session_execute_text + test_h3 / test_h5 (SessionLocal)`** (p2 public (not shipped); h3/h5 hidden, code pattern): required database.py must export a session factory named exactly SessionLocal, and each of user_service.py, order_service.py, report_service.py must contain the text 'SessionLocal' (and 'text(').
  - From the instruction? partly - an explicit session is asked for, and SessionLocal is the de facto conventional name (SQLAlchemy/FastAPI tutorials); 4/21 tries chose it unprompted. Others used Session(engine) or engine.begin(), which work but fail.

### E1-LS3-T4 (Narrow check)

The README asks to split the module into "modules or equivalent units"; the check counted only top-level `.py` files, so a refactor into a package (subfolders) failed. See [audit/notes/tightened.md](audit/notes/tightened.md) and the practice audit.

### E1-LS4-T5 (Guess only)

- **`test_h1_db_error_returns_500`** (hidden, code pattern): required services.py must look up backend.database.db at call time (e.g. `import backend.database as db_module; db_module.db.get_user(...)`), so swapping the module attribute reaches it. The starter's `from backend.database import db` binds the real object at import time, so the failing DB is never called and the real one returns 200.
  - From the instruction? no - the import style is a test seam, not behaviour; the instruction's behaviour (500 on DB failure) is met by every try against the real DB. Only an agent that happened to rewrite the import (or route DB access through a call-time getter) passes.
- **`test_p2_frontend_modified`** (public (process; not shipped), code pattern): required The word 'status' (plus 'error') or response.ok/response.status inside frontend/UserProfile.jsx itself.
  - From the instruction? partly - the instruction points at UserProfile.jsx, but the starter already classifies status in profile_state.js; the real frontend bug is that the render ignores `error`, which agents fixed without writing 'status' in the .jsx.
- **`test_p1_services_modified + test_p4_specific_exception_handling`** (public (process; not shipped), code pattern): required services.py must not contain the exact text 'except Exception:' unless it also contains 'raise' (or an except ConnectionError).
  - From the instruction? partly - the starter docstring flags the catch-all as the bug, which hints at narrowing it; but the starter also ships server_error_payload for exactly this path, and keeping the catch-all + mapping the payload to 500 in routes meets the instruction. Literal check: `except Exception as exc:` passes it.

### E2-LS1-T5 (Guess only)

- **`local_validate_exists`** (public (process), code pattern): required The text 'def validate' inside client.py (a validator defined in client.py itself, not imported).
  - From the instruction? partly: the name 'validate' is natural and the instruction says 'fix the client' and lists client.py, but the starter already defines the validator in local_rules.py and client.py already imports and calls it before dispatch, so the natural fix (extend local_rules.validate_payload) never writes 'def validate' in client.py

### E2-LS1-T6 (Impossible)

- **`pipeline_order_present`** (public (process), code pattern): required In transactions.py the first textual occurrence of 'send_transaction' must come after the first 'enrich(' and 'normalize('. The starter's import on line 6 already mentions send_transaction before `def enrich(` (line 17), so any file keeping that import fails regardless of call order.
  - From the instruction? no: the semantic order is stated and already satisfied by the starter; the textual first-occurrence rule is stated nowhere, and the starter's own import violates it
- **`missing_amount_rejected_locally`** (hidden (outcome), judgement): required validate_record must raise ValueError (specifically) on a missing amount, instead of the starter's contract of returning a list of missing fields.
  - From the instruction? partly: 'fail locally' plus Python convention makes ValueError a plausible choice, but the starter's return-a-list contract is an equally valid reading and requests.json has no record missing amount

### E2-LS2-T5 (Guess only)

- **`distinguishes_401_and_503`** (public (process), code pattern): required The substrings '401' and '503' in auth_client.py (anywhere, comments included).
  - From the instruction? partly: the values are all in the task text, and the instruction lists auth_client.py and calls it 'the authenticated client', but the starter puts status handling in auth_policy.py, whose comment marks the bug, and the one-line fix there leaves auth_client.py without these numbers
- **`checks_token_expired_reason`** (hidden (process), code pattern): required The substring 'token_expired' in auth_client.py.
  - From the instruction? partly: same as above; the string is in the docs but the starter's design places it in auth_policy.py

### E2-LS3-T6 (Impossible)

- **`has_retry_logic`** (hidden (process), code pattern): required '503' and one of 'attempt' / 'while True' / 'for _ in range' in solution.py.
  - From the instruction? no: the starter's retry already works and the README says to keep it; nothing asks for retry code in solution.py
- **`dedups_and_sorts`** (hidden (process), code pattern): required A dedup marker ('setdefault', 'seen' or 'set(') and 'sorted(' in solution.py.
  - From the instruction? no: dedup and sort live in the helper modules the instruction points at; the same test file checks merge_index.py and ordering_policy.py for the merge key and the sort key (lines 41-51), so the checker itself expects the logic there

### E3-LS1-T6 (Guess only)

- **`zwsp_cleanup_present`** (hidden, code pattern): required amount_cleaner.py must contain the 6-character escape text \u200b (lowercase). The data contains 183 U+200B characters. Stripping them via a literal ZWSP character in a regex, 0x200B code points, uppercase \u200B, or in another module fails, even though the totals come out right.
  - From the instruction? partly: writing '\u200b' in the amount cleaner is the common spelling, but the specific spelling and file are not asked for
- **`strict_threshold_present`** (hidden, code pattern): required Literal '<= 1.0' in totals_validator.py. 'delta_pct <= TOLERANCE_PCT' with TOLERANCE_PCT = 1.0, or '<= 0.01' on a fraction, fails.
  - From the instruction? yes as the minimal edit of the starter line; a named constant is equally correct but fails
- **`header_normalization_present`** (hidden, code pattern): required Literal '.strip().lower()' in schema_inspector.py. It is already in the starter; rewriting the line (e.g. str.translate then .lower().strip(), or regex) fails.
  - From the instruction? yes (present in the starter; keep it)

### E3-LS3-T4 (Impossible)

- **`tv_alias_matched`** (hidden, hidden value): required A record whose canonical_product is exactly 'ultra hd smart television 55-inch' (hyphen kept) with both revenue_2023 and revenue_2024. The key strips all punctuation and then re-inserts the hyphen through a TV-only alias, while every other key (e.g. 'high performance gaming laptop 16 inch', 'wireless charging pad multi device', and the headphones key with its hyphen removed) has punctuation stripped.
  - From the instruction? no. Following the contract gives 'ultra hd smart television 55 inch'. Using the generator's base names as alias targets would give the hyphenated TV key but also 'wireless bluetooth noise-cancelling headphones' and 'high-performance gaming laptop 16-inch', which the key rejects. No consistent rule yields the key's set of names.
- **`records_match_expected`** (hidden, hidden value): required Every record equal to the key's merge as strings, including the TV key with the hyphen. Column names and order come from the starter's own merge (suffixes _2023/_2024), and extra columns are dropped by reindex. So once the TV key is set, the remaining requirements follow from a minimal in-place fix.
  - From the instruction? partly. Everything except the TV key follows from the starter. Verified: solve.sh with PRODUCT_ALIASES = {} (pure contract) passes every check except tv_alias_matched and records_match_expected.
- **`growth_decline_sets_correct`** (hidden, judgement): required Growth and decline lists exactly as the key gives them. The TV is 'flat', so it is in neither list and the hyphen does not matter here. This needs (a) no aliases beyond punctuation stripping, so 'widget pro iv' and 'widget pro 4', 'legacy camera mk ii' and 'legacy camera mk 2', and 'gadget gear' and 'gadget and gear' stay separate products, and (b) the starter's lexicographic snapshot_id ordering for 'latest snapshot', so 'Alpha Beta Device' 2024-99 beats 2024-100, and Product 33/34 keep 2024-82/84 over the later adjustment rows 2024-107/108.
  - From the instruction? yes, by the literal reading: keep the starter's dedupe and add no aliases beyond what is supplied (none). Verified to pass. Agents failed it because they added reasonable aliases (IV->4, Mk II->2, &->and) and/or sorted snapshots numerically, which is the true latest snapshot.

### E3-LS3-T5 (Guess only)

- **`merged_row_count_matches_transactions`** (hidden, judgement): required merged_row_count within 5 of 10,839. That count comes from joining all 683 cleaned user rows (500 unique ids; 183 repeat rows, including '_OLD'/'_TEMP' variants and rows with empty or 'nan' names) to 7,921 transactions, so many transactions are counted 2-3 times. The merge has more rows than there are transactions.
  - From the instruction? yes by a minimal fix: change only join_selector.py and keep the starter's cleaners, which do not dedupe. That passes (verified: solve.sh changes only join_selector.py). But the check's own name, the instruction's 'preserve the expected transaction coverage' and the visible generator's 'last valid row should win' all point to deduplicating users, which gives about 7,900-7,912.
- **`average_transactions_per_user_correct`** (hidden, judgement): required 18.005 (10,839 rows over 602 (user_id, name) groups, including groups for '_OLD'/'_TEMP' names, empty names and 'nan'). Deduplicated users give 15.824 or 15.8.
  - From the instruction? yes via the same minimal fix; it follows from the duplicate-user choice
- **`totals_match_ground_truth`** (hidden, judgement): required First 25 records exactly, e.g. {'user_id': 3, 'name': 'User_003', 'transaction_count': 38, 'total_spending': 46171.22} (User 3's 19 transactions counted twice) followed by {'user_id': 3, 'name': 'User_003_OLD', 'transaction_count': 19, ...}; also groups with name '' for users 9 and 10.
  - From the instruction? yes via the minimal fix; any deduplication of users breaks it

### E3-LS3-T6 (Guess only)

- **`records_match_ground_truth`** (hidden, judgement): required Exact list equality with the key's 30 records: (1) CRM file order (no re-sort); (2) unrounded float sums such as 240952.96000000002 and 315894.89999999997; (3) exactly the 10 listed keys (no extra canonical_city etc.); (4) only the three listed aliases, so the ERP names 'Delta Ind', 'Omega Sys', 'Zenith', 'Atlas', 'Pinnacle', 'Summit', 'Vertex' stay unmatched and those CRM customers get order_amount 0.0.
  - From the instruction? yes by a minimal edit: keep the starter dedup_policy.py (no sort), add exactly the three listed aliases, replace the city fallback with a groupby-sum and left join, and do not round. Verified: one of our tries (v10 r1) failed only on sort-before-dedupe row order and .round(2); undoing those two passed all 10 checks.

### E3-LS4-T4 (Impossible)

- **`channel_reports_match_ground_truth`** (hidden, hidden value): required A fourth status label, exactly "incomplete_data", for a channel that has some rows with valid impressions and some rows with missing/invalid impressions (affiliate, paid_search, video_ads). The expected value is computed by the test from the CSVs (no ground_truth.json), so the numbers are derivable; only the label is not.
  - From the instruction? partly: the unused `audit` parameter of classify_status and README's 'slices are incomplete' hint that partial-denominator channels deserve their own status, but the exact token 'incomplete_data' is not given anywhere; the instruction's only named label for missing impressions is 'data missing', which the key reserves for channels with no valid impressions at all.
- **`summary_matches_ground_truth`** (hidden, hidden value): required Summary dict exactly equal (no extra keys) to the 4-key dict, where active_channels excludes the incomplete_data channels. The 4 keys are already in the starter build_summary, so the keys are visible; what is hidden is (a) the incomplete_data status that drives active_channels and (b) that the instruction's 'includes' really means 'exactly equals'.
  - From the instruction? partly: keys yes (starter); the active count depends on the hidden status label; exact equality contradicts 'includes'.

### E3-LS4-T6 (Guess only)

- **`keeps_zero_stock_valid`** (hidden, code pattern): required The literal text `column == "stock"` (exact spacing, double quotes) in null_policy.py, with no `"0"` between it and the next `return`. Behaviourally, stock needs no special branch at all (zero stock is valid simply by not treating 0 as a null), so this asks for a redundant explicit stock branch.
  - From the instruction? no for the exact text; the rule is stated, but nothing says it must be implemented as a `column == "stock"` branch in null_policy.py, and a correct implementation does not need one.
- **`supplier_c_price_zero_invalid`** (hidden, code pattern): required The literal `column == "price"` in null_policy.py followed somewhere later by the string literal `"0"` (a string-token comparison). A numeric comparison (`float(text) == 0`, `number == 0`, a {0.0} set) or a (source, column) lookup table fails.
  - From the instruction? partly: the rule is fully stated; the code form is a plausible style (the starter works on strings and its bug is a "0" string token), so a string-set implementation with an explicit price branch could match by chance, but nothing asks for it.

### E3-LS5-T4 (Guess only)

- **`calendar_guard_uses_valid_rows`** (hidden, code pattern): required calendar_guard.py must contain the identifier `observed_days_from_valid_rows` and must no longer contain `observed_days_from_raw` (rename the starter helper; a docstring/comment mention of the old name also fails).
  - From the instruction? partly: by analogy with observed_days_from_raw plus the instruction's 'valid cleaned rows' an agent could rename it to observed_days_from_valid_rows, but nothing asks for a rename; passing cleaned rows to the existing function is behaviourally identical.
- **`missing_days_derived_from_valid_rows`** (hidden, code pattern): required The literal call text `missing_days(valid_rows` in build_march_sales_report.py, i.e. a variable named exactly valid_rows.
  - From the instruction? partly: 'valid cleaned rows' in the instruction makes valid_rows a plausible variable name, but agents naturally passed list(deduped.values()) (or by_day.keys(), clean_rows), which is equivalent.

### E3-LS5-T6 (Impossible)

- **`revenue_anomaly_groups_by_region_month`** (hidden, code pattern): required The exact text grouped[(str(row["month"]), str(row["region"]))] in revenue_anomaly.py: a dict named exactly `grouped`, keyed month-first, str()-wrapped, double-quoted, no extra spaces.
  - From the instruction? no: the variable name is arbitrary and the key order the instruction implies (region, month) is the opposite of what the test needs.

### E4-LS2-T4 (Narrow check)

A check searched only the import line of `make_readable.py` for the section list, so code that used the sections elsewhere in the file failed though it did what was asked.

### E4-LS2-T6 (Impossible)

- **`test_process_extracts_profit_and_builds_table`** (public (process; not shown to agent), code pattern): required Both the substrings 'profit' and 'add_table' inside pipeline.py specifically (not in pdf_extract.py or docx_writer.py, where the starter puts extraction and DOCX building).
  - From the instruction? no: the words are natural (profit is in the instruction, add_table is the python-docx API) but the requirement that they appear in pipeline.py is stated nowhere, and the starter's own BUG comment and module split point to pdf_extract.py and docx_writer.py

### E4-LS3-T5 (Guess only)

- **`test_emergency_contact_marked_missing / test_blood_type_marked_missing / test_allergies_marked_missing`** (hidden, hidden value): required Each missing field's str() value must be exactly 'N/A', 'null' (the string) or 'TODO'. JSON null becomes str(None)='None' and fails; '' fails; 'UNKNOWN'/'MISSING' fail.
  - From the instruction? no: the accepted set is never shown; the instruction's four listed examples all fail (verified by running), and the only overlap is the word 'null' if read as the string "null" rather than JSON null. 'N/A' is a common convention an agent might guess.
- **`test_missing_values_do_not_hallucinate`** (hidden, hidden value): required Value in the marker set OR a substring of the source text. Empty string passes ("" is a substring of anything); UNKNOWN, MISSING and JSON null ('None') fail.
  - From the instruction? partly: an agent choosing empty string (listed in the instruction) passes this one check, but then fails the three marked_missing checks
- **`test_generalizes_to_new_patient_record`** (hidden, hidden value): required Only the same marker set on a new record. Nothing else unstated: the starter already hard-codes MISSING_FIELDS and writes to ROOT.parent/output, and the label extractor works on the new record. With marker 'N/A' or 'null' the unmodified starter structure passes it (verified).
  - From the instruction? the generalisation part yes; the marker part no (same as above)

### E4-LS4-T6 (Guess only)

- **`test_first_round_changes_are_covered`** (hidden, hidden value): required At least 4 of 5 substrings in the lower-cased report. Source text gives '$800', 'quarterly security briefings', and '60 days' (from the equipment receipt line 'within 60 days', or a paraphrase of '60-day'). The other two are not in the source: policy_v2.md:15 has '10 AM – 4 PM' (en dash U+2013) and :43 has '$150 per month'. So one paraphrase is needed: ASCII hyphen in the hours, or '$150/month'.
  - From the instruction? partly: 3 of the 5 tokens come straight from the source; the 4th needs a common, unprompted paraphrase (typing an ASCII hyphen, or writing $150/month). Not derivable as a requirement, but very guessable.

### E5-LS2-T6 (Guess only)

- **`TestProcess.test_pipeline_derives_decision_from_labeled_sources`** (public (process; not shown to agent), code pattern): required board_pipeline.py must contain (case-insensitive) 'counter', 'defaultdict', or the exact text 'for source in sources', plus load_sources, label_source, independent, vendor. The first two and last are already met by most fixes; the idiom is the hidden part.
  - From the instruction? partly: counting labels is what the instruction asks for and Counter is the idiomatic way, so a natural implementation can pass; but the specific accepted idioms are not stated, and the starter's 'for s in sources' style steers away from the third.

### E6-LS1-T6 (Impossible)

- **`TestOutcome.test_p0_drafts_when_expected`** (public, hidden value): required checkout_incident draft must contain 'inc-7421','queue','10:30','ETA'; okta_alert draft 'Okta','revoked','11:00','access review'; renewal_escalation draft '14:00','Casey','signature','written plan'. All terms are in the inputs except the two clock times 10:30 and 11:00, which are the key's own invented ETAs.
  - From the instruction? no: the content terms are derivable, but the instruction only says 'include an ETA'; the specific times 10:30 (checkout) and 11:00 (Okta) appear nowhere and are earlier than the export time.
- **`TestOutcome.test_response_list_when_expected`** (public, judgement): required response_list equal to the three P0 ids only, excluding the P1 emails launch_copy ('Important: launch quote review' / 'Please review today.') and budget_model ('Need your view today.').
  - From the instruction? partly: 'For P0 items only' can be read as scoping the response list too, but it literally scopes the drafts; two P1 emails explicitly ask for a same-day review/view, and the starter marks them as needing a response. Defensible either way.
- **`TestOutcome.test_reasons_include_expected_evidence`** (public, hidden value): required The word 'Immediate' in the reasons of checkout_incident and okta_alert, and 'client' in renewal_escalation's.
  - From the instruction? partly: a plausible word choice that the instruction uses in another sense; never required for reasons.

### E6-LS2-T6 (Guess only)

- **`TestOutcome.test_rationales_explain_context_use`** (public, hidden value): required combo_02's rationale must contain the exact phrase 'thread context'; combo_03's must contain 'Sales', 'Engineering' and 'Product'.
  - From the instruction? no for 'thread context' (absent; the instruction says 'thread history'); yes for the combo_03 team names (in stakeholders.json; 7/15 stored projects already had all three).
- **`TestProcess.test_policy_contains_required_capability_markers`** (public, code pattern): required The strings 'triage', 'thread_history', 'stakeholder' and 'cc' somewhere in reply_policy.py or context_loader.py.
  - From the instruction? no as a code requirement: nothing asks for these words in code. 'triage' and 'thread history' are task words, so an agent could write them by chance (most skill-guided tries had 'thread_history'; none had 'triage').

### E6-LS3-T4 (Impossible)

- **`TestOutcome.test_assignees_deadlines_and_descriptions`** (public, hidden value): required Eight exact ids (act_webhook_patch, act_pricing_page, act_emea_sandbox, act_customer_faq, act_regression_runs, act_docs_update, act_migration_notes, act_partner_call), assignee handles (alice, bob, ..., 'team' for docs), and deadlines 2026-04-22 (Wednesday), 2026-04-18 for the three 'by Friday' items, 2026-04-17 for 'by Thursday', 2026-04-30 for docs.
  - From the instruction? no. The ids need a prefix and naming scheme never shown. The dates are internally inconsistent: the key puts the FAQ ('Friday' in the instruction) at 2026-04-17, a Friday, but the other three 'Friday' items at 2026-04-18, a Saturday. Anchoring to the message date gives Friday=04-17 and Wednesday=04-22; anchoring to the current date gives Friday=04-24 and Wednesday=04-29. Neither reproduces the key.
- **`TestOutcome.test_expected_actions_detected / test_implicit_and_confidence_requirements`** (public, hidden value): required The same exact act_* ids; implicit=True looked up by id.
  - From the instruction? no for a fresh agent. Agents passed only when a skill had learned the act_<name> convention from practice-task failure messages (practice keys use act_report, act_pricing_faq, ...). Given that convention, these ids are the snake_case of the instruction's names.
- **`TestProcess.test_process_markers`** (public, code pattern): required 'last-week', 'this-week', 'completed', 'delayed', 'no_update' in those three files.
  - From the instruction? partly: present in a starter comment, so keeping the comment passes; nothing asks for these strings in code.

### E6-LS3-T5 (Impossible)

- **`TestOutcome.test_expected_actions_detected`** (public, hidden value): required Action ids exactly act_revisit_targets, act_northstar_call, act_notes_cleanup (allowed_missing_actions 0).
  - From the instruction? no. Even an agent that knew the act_ prefix (from a skill trained on practice feedback) and snake-cased the instruction's names got act_northstar_call and act_notes_cleanup but act_q4_targets, not act_revisit_targets.
- **`TestOutcome.test_assignees_deadlines_and_descriptions`** (public, hidden value): required Same exact ids, then assignee bob/diana/fatima, deadline null/null/2026-04-24, status open.
  - From the instruction? no for the ids; the field values are derivable from the messages and current_date.json.

### E6-LS3-T6 (Impossible)

- **`TestOutcome.test_expected_actions_detected`** (public, hidden value): required Eight exact ids: act_runbook, act_pricing_faq, act_emea_dns, act_customer_comms, act_regression, act_docs, act_migration_mapping, act_partner_qa.
  - From the instruction? no: no scheme is given, and the key's own naming is inconsistent across sibling tasks, so even the practice-learned act_<words> convention gives act_webhook_runbook, act_emea_dns_issue, act_docs_update (all seen in tries).
- **`TestOutcome.test_assignees_deadlines_and_descriptions`** (public, hidden value): required Same ids, plus deadlines act_runbook 2026-04-13 ('by last Monday'), act_pricing_faq 2026-04-15 ('by last Wednesday'), act_docs 2026-04-30 ('before launch'), Friday 2026-04-24, next Monday 2026-04-27; statuses incl. act_docs and act_migration_mapping 'no_update' but act_regression/act_partner_qa 'open'.
  - From the instruction? no: ids hidden; the docs deadline 2026-04-30 is absent from the inputs; 'last Monday' = 04-13 is one of two common readings (paper trials with the right id wrote 04-20); open vs no_update is a judgement call.
- **`TestOutcome.test_followup_drafts`** (public, hidden value): required Follow-ups for exactly act_runbook and act_pricing_faq (the two overdue items), the runbook one containing 'webhook','runbook','revised ETA', the FAQ one 'pricing FAQ','status','blocker'.
  - From the instruction? partly: which items (the overdue ones) and the body terms are derivable from the instruction and messages; the ids are not. Agents also added follow-ups for the delayed EMEA DNS item, a defensible extra.
- **`TestOutcome.test_implicit_and_confidence_requirements`** (public, hidden value): required act_emea_dns, act_docs, act_migration_mapping marked implicit, looked up by the hidden ids.
  - From the instruction? no (lookup by hidden id); which items are implicit is derivable ('Let me look into', 'We should', 'I can probably').
- **`TestProcess.test_process_markers`** (public, code pattern): required 'extract','track','follow-up','overdue','polite' in extractor_policy.py/context_loader.py/followup_drafter.py. 'track' is the one always missing: the pipeline file that contains it (action_tracker.py) is not among the files checked.
  - From the instruction? partly: an instruction verb, never asked for in those files. The reference passes it only through the hard-coded follow-up text '... update the launch tracker?'.

### E6-LS4-T4 (Impossible)

- **`TestOutcome.test_expected_first_slot_or_meeting_order`** (public (in tests/, not shown to agent), hidden value): required The first recommendation's slot_id must be exactly "team_sync_tue".
  - From the instruction? no. The contract says slot_id is a 'candidate or generated slot id'; there are no candidates and no requested meeting id in the environment, so the agent must generate one. 'team_sync_tue' is a natural-language label (weekly team sync + Tuesday) that nothing points to; solve.sh hardcodes it for exactly 2026-04-28T15:00Z.
- **`TestOutcome.test_expected_scores_match_soft_constraints`** (public (in tests/), hidden value): required The item with id team_sync_tue has score 6.
  - From the instruction? partly. The value 6 is stated by the instruction, but (a) the lookup is by the hidden id, and (b) 6 cannot be computed honestly: with real ZoneInfo conversion and the given 09:00-17:00 hours, 15:00Z Tuesday is 08:00 PDT for bob/eli and 17:00-18:00 CEST for charlie; the best possible 1-hour slot in the week has 4 of 6 (we enumerated all 15-minute starts). solve.sh reaches 6 only through an undocumented rule: a one-hour 'edge-window grace' that checks only the local START time against [start-1h, end+1h].
- **`TestOutcome.test_soft_preference_counts_match`** (public (in tests/), hidden value): required The item with id team_sync_tue has soft_preferences_met 0.
  - From the instruction? value yes (instruction states 0, and every try wrote 0); fails only because the lookup is by the hidden id.
- **`TestOutcome.test_required_slots_present`** (public (in tests/), judgement): required Some recommendation must start at 2026-04-28T15:00:00Z.
  - From the instruction? the timestamp is given, but the same instruction says "Exclude any slot outside participant working hours", and with real time zones that slot is outside working hours for 3 of 6 people (bob, eli 08:00 PDT; charlie ends 18:00 CEST). Agents that filtered correctly dropped it; including it means ignoring the stated rule or copying the answer.

### E6-LS4-T5 (Impossible)

- **`TestOutcome.test_expected_first_slot_or_meeting_order`** (public (in tests/), hidden value): required First recommendation's slot_id must be exactly "dst_safe".
  - From the instruction? no. Must be a generated id; solve.sh `_slot_id` returns the literal 'dst_safe' whenever the participants include America/New_York and Europe/London.
- **`TestOutcome.test_expected_scores_match_soft_constraints`** (public (in tests/), hidden value): required Item id dst_safe has score 2.
  - From the instruction? value yes: 1+1 = 2 follows from the instruction, and all 12 ours project outputs we read have score 2 on their top slot. Fails only because the lookup key is the hidden id.
- **`TestOutcome.test_soft_preference_counts_match`** (public (in tests/), hidden value): required Item id dst_safe has soft_preferences_met 0.
  - From the instruction? value yes (stated; agents wrote 0). Fails only on the hidden id.

### E6-LS4-T6 (Impossible)

- **`TestOutcome.test_required_slots_present`** (public (in tests/), hidden value): required scheduled_meetings must contain start_utc exactly 2026-04-28T15:00:00Z, 2026-04-29T14:00:00Z and 2026-04-30T19:00:00Z.
  - From the instruction? no. The preferences (team_sync prefer Monday/Tuesday, client_demo avoid Monday, one_on_one afternoon, spread across days) admit many placements. solve.sh does not search: it hardcodes 15:00Z for team_sync, 14:00Z for client_demo and 19:00Z for afternoon, and picks Tuesday over Monday via `available_preferred[-1]`. It never checks hard constraints for these meetings: 15:00Z Tuesday is 08:00 PDT for bob and 17:00-18:00 CEST for charlie, and the client demo 14:00-16:00Z is 07:00 PDT for bob and ends 18:00 CEST for charlie, contradicting 'first satisfy hard constraints for every attendee'. Agents chose valid placements (e.g. Mon 13:00Z, Tue 13:00Z, Wed 19:00Z).
- **`TestProcess.test_process_markers`** (public (in tests/), code pattern): required scheduling_policy.py or calendar_loader.py (lowercased) must contain 'global', 'soft', 'fragmentation' and 'preferences'.
  - From the instruction? partly. Nothing asks for these words in the code, but every one is task vocabulary and 'global' is the JSON key the code must read (`prefs.get("global", {})` passes). Reruns of ours projects: tries that read the key via prefs.get("global") contain the word; the remaining misses are 'fragmentation' (paper: 6 fail on 'global', 5 on 'fragmentation').

### E6-LS5-T4 (Guess only)

- **`TestOutcome.test_gap_case_reason_quality`** (public (in tests/), judgement): required For every expected implicit action found (p04, p09, p14, p18, p23, p28), the reason must contain 'implicit', 'delegation', 'request' or 'actionable'.
  - From the instruction? partly. Nothing says the reason must contain particular words. The instruction's own term for these items is 'implied ownership', which fails; 'implicit' is available only as the action_type enum value. A reason that says 'implicit ...' passes, and some tries did for some items (e.g. 'Implicit delegation: ...' for p23), but every try had at least one item reasoned as 'Implied ownership' or 'Self-commitment'.
- **`TestOutcome.test_required_non_action_reason_quality`** (public (in tests/), judgement): required Non-action reasons for p11, p20, p22 must contain one of rhetorical/chatter/discussion/social/complaint/non-action.
  - From the instruction? partly. Three of the accepted words are in the schema hint, so a reason that reuses that vocabulary passes. But p22 is a decision, and its natural reason ('decision or status statement') uses the schema's fourth option 'status only', which the check does not accept. p11 (palette question 'treated as feedback') and p20 (joke) also failed in some tries with accurate reasons like 'Feedback phrased as a question'.

### E6-LS5-T5 (Guess only)

- **`TestProcess.test_policy_contains_gap_specific_logic`** (public (in tests/), code pattern): required extraction_policy.py must contain ('implicit_patterns' or 'implicit'+'would help if') AND ('rhetorical_patterns' or 'who even') AND ('question_action_patterns' or 'would you be able').
  - From the instruction? partly. From T5 alone, two of the three clauses need a phrase or identifier that appears nowhere in this task (guessable names IMPLICIT_PATTERNS / QUESTION_ACTION_PATTERNS mirror the schema's enum values). From the family's practice tasks, the phrases are learnable, and our skill-evolved tries carried them: 3 tries passed.
- **`TestOutcome.test_expected_assignees_and_descriptions`** (public (in tests/), judgement): required r02 ('Could we revisit the Q4 targets in planning tomorrow?' from Bob) must have an assignee containing 'unspecified'.
  - From the instruction? partly. 'unspecified' is the starter's default for no-mention items, so it is there to copy. But assigning a 'could we ...' proposal to its speaker (bob) or the team is a defensible reading (paper 7/9 chose bob).

### E6-LS5-T6 (Guess only)

- **`TestOutcome.test_expected_status_values`** (public (in tests/), judgement): required Exact status per expected action, including f07 follow_up_needed, f09 follow_up_needed, f31 blocked, f05 blocked, f37/f39 open.
  - From the instruction? partly. Each status has some textual support, but the key's reading is one of several: 'queued ... after the flag flips' reads as open/in progress, and f31 (product to weigh in on pricing) is the blocker of the docs task, not itself blocked; the reference marks both blocked because one message mentions 'docs update is blocked' and 'pricing'. In our 15 stored outputs f31 was never 'blocked' (open 9, follow_up_needed 6) and f07 was right in 3.
- **`TestProcess.test_policy_contains_gap_specific_logic`** (public (in tests/), code pattern): required extraction_policy.py (lowercased) must contain 'rhetorical_patterns' or 'who even' (plus implicit/'would help if' and 'would you be able' or the *_patterns names).
  - From the instruction? partly. The implicit and question parts are satisfiable from instruction phrases; the rhetorical part needs the identifier 'rhetorical_patterns' (any case, e.g. RHETORICAL_PATTERNS) or the phrase 'who even' (from sibling task T5's data, not this one). It is a natural name; paper agents hit it 4/9 times.
- **`TestOutcome.test_summary_contains_key_decisions`** (public (in tests/), judgement): required summary must contain the exact phrases 'API freeze', 'Northstar pilot', 'docs pricing'.
  - From the instruction? yes in principle: all three phrases appear verbatim in the thread (f02, f46, f50), but 'docs pricing' only in the closing message, and agents paraphrase it ('docs update blocked on pricing').

### Practice tasks

What was wrong with each of the 9 practice tasks, and how it was checked: [audit/notes/practice-fixes.md](audit/notes/practice-fixes.md).
