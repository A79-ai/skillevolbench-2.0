# Code (E1): hidden-test fixes for 6 audited tasks

Branch `fix/code` in `~/skillevolbench-work/bench-fixed-code` (base commit `3d59de3` = tasks as released).
One commit per task. Only `tests/` changed, plus `solution/solve.sh` for E1-LS2-T6 (rule 3).
No `instruction.md` or `environment/` file was touched: `git diff 3d59de3 --name-only` lists only `tests/` files and that one `solve.sh`.
Nothing was pushed, and no agent or model runs were started.

## How it was checked

- `code-regrade.py <task-folder> [-v] [project ...]` (in this folder) is adapted from `email-calendar-regrade.py`. The Code
  tasks' `test.sh` writes `outcome_report.json`/`process_report.json`, so a try passes only if every check in both passes
  (same reward rule). It copies each project to a temp dir and runs the old tests (`git archive 3d59de3`) and the new tests.
  - **reference**: a fresh copy of `environment/` + `solution/solve.sh`; **starter**: `environment/` untouched.
  - **sample**: 3 stored exam projects per task, given on the command line (sonnet base/skill, from different run versions).
    Haiku and paper trials kept no project files, so they could not be included.
- Python: a private venv (python 3.12, fastapi 0.115.14 as in requirements.txt, pytest 8.3.5) set with `PYTHON_BIN=`.
  The helper puts that venv first on `PATH`, because the LS2 tests call `python3` themselves.
  The LS2 tasks were graded with their bundled stub wheels, without Docker.
- Negative checks: mutants of stored projects or the reference confirm the new checks still fail the wrong fix they replace.
  These are noted per task below.

## Results

| Task | Folder | Reference old -> new | Starter new | Sample (3 tries) old -> new |
|---|---|---|---|---|
| E1-LS1-T4 | debug-ci-then-add-webhook | pass -> pass | fail (13 checks) | 0/3 -> 3/3 |
| E1-LS1-T5 | wrong-fix-passes-most-tests | pass -> pass | fail (13) | 0/3 -> 3/3 |
| E1-LS1-T6 | microservice-error-cascade-diagnosis | pass -> pass | fail (13) | 0/3 -> 3/3 |
| E1-LS2-T4 | dep-fix-unblocks-ci-then-feature | pass -> pass | fail (12) | 0/3 -> 3/3 |
| E1-LS2-T6 | dep-fix-api-migration-config-update | pass -> pass (old: fails h4, solve.sh changed) | fail (7) | 0/3 -> 2/3 |
| E1-LS4-T5 | fix-ui-hides-api-error | pass -> pass | fail (8) | 0/3 -> 3/3 |

Every try that passes under the new tests was checked by hand against the instruction (diffs below). Many tries now pass.
That is expected: the audit found that these tries already did what the instruction asks and failed only on the defects fixed here.

## E1-LS1-T4 (debug-ci-then-add-webhook)

**What was wrong.** Six hidden webhook checks cut a function literally named `handle_webhook_request` out of `webhooks.py`,
ran it in a hand-built namespace and expected a `(status, dict)` tuple. Nothing in the task names it. `test_p4` required
`/api/users` to return a bare list, although the instruction says the endpoints "continue to return JSON user data" (the starter
returns `{'users': [...]}`). The process checks searched for `patch.dict`, `unittest.mock`, `sqlite:///:memory:`, `datetime`/`parse_date`
and `compare_digest`, none of which is named.

**What changed.**
- h1-h5 now POST signed requests to the real route `/api/webhooks` (main.py mounts the router at `/api`) through `TestClient`.
  - h1 needs 200 and the accepted `event_id` in the JSON. h2 needs 403 (explicit in the instruction).
  - Missing signature (h3), bad JSON (h4) and a missing field (h4b) need a 4xx JSON error ("non-200 JSON errors").
  - h2/h3/h4/h4b also check that nothing was stored ("store a verified event").
  - h5 needs one stored event `e5`; if the record has a `verified` flag it must be True.
- `test_p4` accepts the `{'users': [...]}` envelope or a bare list. It still needs 5 users, the 3 active ones (with no
  DATABASE_URL set) and user 1.
- Process checks:
  - p1 runs the project's own `ci_tests/` with DATABASE_URL unset and needs all three original tests to pass, so none was deleted or skipped.
  - p2 parses `test_users.py` (AST): it must use `UserResponseSchema` and never the name `UserSchema`. This keeps the old ban on aliasing.
  - p3 runs the services CI test, then reruns it with a mutant `get_active_users` that returns every user. The test must catch the mutant, so it was not neutered.
    Patching in the test and fixing the service are both accepted.
  - p4 calls `is_before` on non-zero-padded dates in both orders.
  - p5 checks that a signature from another secret, for another body, or truncated gets 403 and is not stored.

**Results.** Reference passes old and new; starter fails 13. Sample: v8 base-r1, v10 skill-r2 and v11h skill-r1 go fail -> pass.
All three verify the HMAC before parsing, return 401/403/400/422 JSON errors, store a `WebhookEvent(verified=True)`, drop
`require_database_url()` from the service and parse dates. Negative: a try with the CI assertions removed and the HMAC compare replaced by
a prefix check fails h2, p3 and p5.

## E1-LS1-T5 (wrong-fix-passes-most-tests)

**What was wrong.** `test_p1` banned the text `_RATE_VECTOR[code]` from `tax_rates.py`. Its own docstring allows "fix the
index/vector alignment, remove the empty key, switch to direct dict lookup", and two of those three keep that line. All tries realigned the vector and failed only this check.

**What changed.** p1 now checks the behaviour of the root-cause layer: `tax_rates.get_tax_rate(region) == TAX_RATES[region]` for every
region, and `ValueError` for `ZZ`. A workaround made only in `tax_calculator.py` around a broken `get_tax_rate` still fails.
p2 (no region-specific shortcut in `tax_calculator.py`) stays a source check, because the instruction names exactly that construct.

**Results.** Reference passes old and new; starter fails 13. Sample: v8 base-r1, v10 skill-r2 and v11h skill-r3 go fail -> pass.
Each rebuilt `_RATE_VECTOR` in the same sorted order as the codes, which fixes the root cause. Negative: a calculator-only workaround
(the calculator reads `TAX_RATES` directly) fails the new p1.

## E1-LS1-T6 (microservice-error-cascade-diagnosis)

**What was wrong.** p1/p2 required the literal `quote_plus` in `config.py`. Every try used `urllib.parse.quote(..., safe='')`, which
is just as correct. p1/p3/p4/p5 were also word searches (`urlparse`, `except Exception`, `503`/`500`, `404`).

**What changed.**
- p2: the connection string must round-trip three passwords with every URI-breaking character (`@ # : / ? % & = ; [ ]`).
  `config` is reloaded with `DB_PASSWORD` set to each, and host, port, user and the decoded password must match.
  Any correct encoding passes; a password-specific `.replace('@', '%40')` does not.
- p3: `get_user_profile` and `list_users` must raise on a database failure, not return `{}`/`[]`.
- p4: `/api/profile` and `/api/profile/<id>` must give 5xx on a DB failure, and `/api/profile/999` must give 404 `{'error': 'user not found'}`.
- p5: with failures interleaved with successes, every response is the full envelope or a 5xx, never a blank 200.
- p1: all of the above, plus a real connection with the default config.
- h6 accepts any exception, not only `OperationalError` re-raised (see judgement calls).

**Results.** Reference passes old and new; starter fails 13. Sample: v8 base-r2, v9 skill-r1 and v11h skill-r3 go fail -> pass.
They percent-encode the user and password, remove the silent `{}`/`[]` fallbacks, and map `OperationalError` to 503 in the gateway.
Negative: an encoding that only replaces `@` and `#` fails p1 and p2.

## E1-LS2-T4 (dep-fix-unblocks-ci-then-feature)

**What was wrong.** The checks contradicted each other. h1/h2 read the stub Flask response body as `str` (`'2024-01-' not in r.data`),
while h2b called `r.data.decode()`. The stub keeps whatever the view returns, so a `str` body failed h2b and a `bytes` body failed h1/h2. Only the
reference's contrived `str` subclass with a `.decode()` method passed. All 21 tries failed only h2b, with correct output.

**What changed.** Every app check reads the body through one helper (decode bytes, take str as is). Content-Type may carry a
`; charset=` parameter. All edge-case assertions are unchanged. `solve.sh` needed no change.

**Results.** Reference passes old and new; starter fails 12. Sample: v11h base-r1, base-r3 and skill-r2 go fail -> pass.
They pin numpy 1.26 / custom-ml-utils 0.4.0, implement `export_to_csv` with the `csv` module and the documented edge cases, and wire the
endpoint with `text/csv`.

## E1-LS2-T6 (dep-fix-api-migration-config-update)

**What was wrong.**
- h4 required `total_amount_for_user` to return a sum (160). The 1.4 code returns `.scalar()` of the first row, and the instruction says "Preserve the
  existing service return shapes and database model semantics". The stub also cannot evaluate SQL `SUM`.
- h3/h5 imported a session factory named `SessionLocal`, and p2 required that name in all three services; nothing names it.
- h1/p1 banned the text `postgres://` anywhere in `config.py`, which fails a normaliser that rewrites legacy URLs.
- p4 required a string literal inside `text("...")`, which fails a helper that wraps SQL in `text(sql)`.
- Found while fixing: no check looked at the installed versions. Code migrated to the 2.0 API but left on the `sqlalchemy==1.4.48` /
  `alembic==1.11.0` pins passed everything, because the 1.4 stub also has `Session`.

**What changed.**
- h4 now expects the preserved first-order value. Its update targets that first order, so the check still sees whether the committed
  UPDATE is visible: `total_amount_for_user(1) == 60`, `(2) == 20`. `solve.sh` now keeps `.scalar()`, and its self-check was adjusted.
- h3/h5 read back through `Session(bind=engine)` on the app's `engine` (the name the starter and app.py use).
- h1/p1 check the URL in use (`config.DATABASE_URL` and `database.engine.url` start with `postgresql://`).
- p2/p3 record every `Session.execute`/`Session.commit` call at runtime. Each write (create_user, create_order, update_order_amount) must
  go through a Session, however it is made, and be followed by `commit()`. p2 keeps the `engine.execute(` ban, and p5 is unchanged.
  The changelog names `engine.execute`, `text(...)` and "explicit session and commit()".
- p4 runs every service function on SQLAlchemy 2.0, which refuses bare SQL strings.
- h6 also checks that alembic >= 1.12 and SQLAlchemy >= 2.0 are what gets installed.

**Results.** The reference passes the new tests. It fails the old h4 by design, because solve.sh now keeps the first-row semantics. Starter fails 7.
Sample: v11h base-r1 and skill-r1 go fail -> pass. Both pin 2.0.25/1.12.0, use `postgresql://` (base-r1 through a normaliser),
write through a Session with `commit()`, wrap SQL in `text()`, and keep `.scalar()`. v11h base-r2 still fails p2 and p3: it writes with
`engine.begin()`, with no Session and no `commit()` (see judgement calls).

## E1-LS4-T5 (fix-ui-hides-api-error)

**What was wrong.**
- h1-h4 swap `backend.database.db` after import. The starter's `services.py` does `from backend.database import db`, so the stand-in never reached
  it. h1 failed for every correct fix, and h2/h4 passed only by accident of the real DB's every-third-call failure.
- p2 wanted the word `status` inside `UserProfile.jsx`, although the starter already keeps the status check in `profile_state.js`.
- p1/p4 banned the literal `except Exception:` (unless `raise` appears), although the starter ships `server_error_payload` for exactly that path.
- p3 searched for `500`/`raise`/`ConnectionError` text.

**What changed.**
- `tests/backend_harness.py` replaces the database object in every loaded `backend.*` module that holds it, so either import style sees the stand-in.
  h4 now also asserts that the stand-in was called twice and that the first, failing call was not a 200.
- h1/p3 accept any 5xx ("a non-200 error status such as `500`").
- `tests/frontend_harness.py` renders `UserProfile.jsx` under node. It bundles the component with esbuild, which `npm install` puts in a temp folder.
  A minimal React stand-in (hooks plus a render loop that settles after the fetch) runs it, and the global `fetch` answers like the backend.
  So the frontend fix may live in `UserProfile.jsx`, `api.js` or `profile_state.js`.
  - `test_error_shows_error_message` and p2 need an error state for a 500 `{"status":"error"}` response: not "No data available", not stuck loading, and showing
    an error cue (the word error/fail, the message, or `role=alert`).
  - p2 also needs a 200 response to render "Alice Smith".
- p1: a DB failure gives non-200 with `{"status": "error", "message": <str>, "data": null}`.
- p4: missing -> 404 `not_found`, found -> 200 `ok`, DB failure -> 5xx `error`. A missing user and a broken server are told apart, which is what the incident notes describe.

**Results.** Reference passes old and new; starter fails 8. Sample: v8 base-r1, v10 skill-r2 and v11h skill-r3 go fail -> pass.
Each one:
- keeps the catch-all returning `server_error_payload`,
- fixes `not_found_payload` to `status: "not_found"`,
- maps payload status to 200/404/500 in `http_policy`,
- adds `if (error) return <div className="error" role="alert">…` before the no-data branch,
- has `api.js` turn non-JSON failures into an error payload.

The rendered output was checked: starter error -> "No data available"; reference and tries -> "Error: Database connection lost".

## Judgement calls for the user to confirm

1. **E1-LS2-T6 h4: preserve over sum.** The new key requires `total_amount_for_user` to keep the 1.4 first-row value, as the
   instruction's "preserve existing service semantics" says, and solve.sh was changed to match. A try that "fixes" it to a sum now fails h4.
   Alternative: accept either the first-row value or the sum.
2. **E1-LS2-T6 p2/p3: writes must use a Session plus `commit()`.** The changelog says "writes should use an explicit session and `commit()`".
   Tries that write with `engine.begin()` (no Session, no explicit commit) still fail. Alternative: also accept a Connection
   transaction. In the sample that would turn v11h base-r2 into a pass.
3. **E1-LS2-T6 h6: added a version check** (alembic >= 1.12, SQLAlchemy >= 2.0 installed). The instruction's core ask was ungraded before.
   This adds a requirement, but no sampled try is affected (all pin 2.0.25/1.12.0).
4. **E1-LS1-T4 webhook errors: any 4xx JSON error.** Missing signature, bad JSON and a missing field now accept any 4xx with a JSON body,
   where the old tests wanted 400/401, 400 and 400. The instruction says only "non-200 JSON errors"; the sampled tries return 422 for a bad payload.
   - h4b no longer requires the error body to name `event_type` (not asked).
   - h2-h4b now also require that nothing is stored (implied by "store a verified event").
   - h5 accepts a stored record without a `verified` key.
5. **E1-LS1-T4 p5: constant-time compare no longer graded.** `compare_digest` is not named in the instruction, so p5 now tests that
   verification really rejects wrong, foreign and truncated signatures. A plain `==` compare would pass.
6. **E1-LS1-T4 test_p4: `{'users': [...]}` envelope accepted.** "continue to return JSON user data" keeps the starter's envelope;
   the reference strips it, and both are accepted.
7. **E1-LS1-T6 p2: general password encoding.** The new check uses passwords with `/ ? : % & = ; [ ]` as well as the task's `@ # ! $`.
   This is as strict as the old `quote_plus` requirement, which is fully general. A `quote(pw)` that leaves `/` unescaped would fail.
8. **E1-LS1-T6 h6: wrapped exceptions accepted.** `get_user_profile` may raise any exception on a DB failure, not only `OperationalError`;
   the API-level checks still require a 5xx.
9. **E1-LS4-T5 frontend render needs npm at grading time.** The frontend checks `npm install esbuild@0.24.0` into the temp dir on first use.
   test.sh already pip-installs pytest from the network, and node/npm are in the task image. If the network is down, those three checks
   fail rather than skip. The rendered "error state" is recognised by an error cue (error/fail/went wrong, the message, or `role=alert`).
   A page that says only "Couldn't load profile" with no such cue would fail.
10. **E1-LS4-T5: 5xx accepted** instead of exactly 500, per "such as `500`".

Unchanged source checks that remain, because the task names the construct:
- LS1-T5 p2: region shortcuts in `tax_calculator.py`.
- LS2-T4 process checks: the constraints pins, `csv`, and `export_to_csv` wired into the route.
- LS2-T6 p5: the `engine.execute(` ban.
- LS4-T5 `test_loading_state`: "Loading"/"spinner", already met by the starter.
