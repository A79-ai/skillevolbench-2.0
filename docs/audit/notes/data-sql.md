# Data & SQL (E3): hidden-test fixes for 8 audited tasks

Branch `fix/data-sql` in `~/skillevolbench-work/bench-fixed-data-sql` (base commit `3d59de3` = tasks as released).
One commit per task. Only `tests/` and, for two tasks, `solution/solve.sh` changed. No `instruction.md` or `environment/`
file was touched (`git diff 3d59de3 --name-only` lists only tests/ and solution/ files). Nothing was pushed.

## How it was checked

- `data-sql-regrade.py <task> [--only ref|starter|sample] [-v]` (this folder) is a copy of `email-calendar-regrade.py`
  pointed at the worktree. It reads the script-style verifier's `outcome_report.json` / `process_report.json`. It runs
  `tests/test.sh` the way the harness does, with `PYTHON_BIN` set to a Python 3.12 venv with pandas 2.2.3 (the tasks' pin),
  on a temp copy. It grades with the old tests (`git archive 3d59de3`) and the new ones:
  - **reference**: fresh copy of `environment/` + `solution/solve.sh`;
  - **starter**: fresh copy of `environment/` untouched;
  - **sample**: 3 stored exam projects per task, one each from the `-v5`, `-v8` and `-v10h` sonnet skill runs under
    `~/skillevolbench-work/runs/` (the only E3 tries with project files; paper, haiku and opus tries kept no projects).
    Every other stored try was left ungraded, as asked.
- `data-sql-mutant.py <task> <file> <old> <new>` grades the reference after one deliberate wrong change. It checks that a
  rewritten check still fails a wrong answer when no sampled try fails it.
- Full output of the final run: `data-sql-regrade.log`.

## Results

| Task | Folder | Verdict | Reference new (old) | Starter new | Sample old -> new |
|---|---|---|---|---|---|
| E3-LS1-T6 | full-schema-inspect-clean-query-validate | guess-only | pass (pass) | fail, 8 checks | 0/3 -> 3/3 |
| E3-LS3-T4 | implicit-key-alignment-for-comparison | impossible | pass (fail*) | fail, 7 | 0/3 -> 3/3 |
| E3-LS3-T5 | wrong-join-key-plausible-result-trap | guess-only | pass (fail*) | fail, 5 | 0/3 -> 2/3 |
| E3-LS3-T6 | fuzzy-match-dedup-aggregate-pipeline | guess-only | pass (pass) | fail, 9 | 0/3 -> 3/3 |
| E3-LS4-T4 | implicit-null-causes-division-by-zero | impossible | pass (pass) | fail, 7 | 0/3 -> 0/3 |
| E3-LS4-T6 | multi-source-null-strategy-unification | guess-only | pass (pass) | fail, 7 | 0/3 -> 3/3 |
| E3-LS5-T4 | implicit-sanity-check-for-report | guess-only | pass (pass) | fail, 5 | 0/3 -> 3/3 |
| E3-LS5-T6 | multi-layer-sanity-pipeline | impossible | pass (pass) | fail, 9 | 0/3 -> 3/3 |

\* solve.sh was changed. In T4 it no longer hardcodes the hyphenated TV alias. In T5 it deduplicates users. The old key rejects both.

Total sample: 0/24 -> 20/24. The 4 that still fail are wrong under the new reading (see E3-LS3-T5 and E3-LS4-T4).

---

## E3-LS1-T6 full-schema-inspect-clean-query-validate

**Wrong:** every outcome check passed in every try. Three process checks searched the source for exact spellings:
`"​"` (the 6-character escape) in amount_cleaner.py, `<= 1.0` in totals_validator.py and `.strip().lower()` in
schema_inspector.py. A literal ZWSP in a regex, `dict.fromkeys([0x200B])` or `delta_pct <= TOLERANCE_PCT` failed even though the totals were exact.
`amount_cleanup_handles_parentheses` (`negative_mask`/`startswith("(")`) and `validation_against_expected_present` were the same kind of check.

**Changed** (same check names; test_process.py only):
- The pipeline runs on a 16-row fixture with the export's own header row (BOM, padded names) and formats. Each region
  holds one format: AMER plain/comma, APAC `$` and the null markers, EMEA accounting negatives, LATAM ZWSP inside numbers.
  `zwsp_cleanup_present`, `amount_cleanup_handles_parentheses` and `header_normalization_present` require that region's total to the cent.
- The pipeline also runs on the real export with `expected_totals.json` moved +0.5% (APAC), +1.5% (EMEA) and -1.5% (LATAM).
  `strict_threshold_present` needs 0.5% to pass and 1.5% to fail. `validation_against_expected_present` needs all four
  flags to follow the given control file.
- The public check `schema_inspection_present` (starter function name, "keep the pipeline structure") is unchanged.

**Hand checks:** v5 r1 strips invisibles with `str.translate`, v8 r1 uses `TOLERANCE_PCT = 1.0`, and v10h r1 uses a `ZWSP`
constant plus `TOLERANCE_PCT`. All three report the exact control totals and true flags. Mutants: a 2.0% and a 0.01% threshold both fail.

**Judgement calls:** none beyond the 0.5%/1.5% probe points. The 1.0% rule is applied to the delta over the expected total, as the starter does.

## E3-LS3-T4 implicit-key-alignment-for-comparison

**Wrong:** the TV had to be keyed exactly `ultra hd smart television 55-inch`. The answer key strips punctuation from every
key but adds the hyphen back for the TV alone, through an alias found only in solve.sh. `records_match_expected` needed string equality with one
merge, so it also forced two unstated choices. First, "latest snapshot" by text order of `snapshot_id`, so `2024-99` beats `2024-100`.
Second, no aliasing of Widget Pro IV/4, Gadget &/and Gear or Mk II/2. Field names, extra columns and
display names in `growth_products` broke it too. The process checks searched for `re.sub`, `on="canonical_product"`, `snapshot_rank`, `drop_duplicates`.

**Changed** (shared grader `tests/alignment_grading.py`; same check names):
- A record's product is its key with case, spacing and punctuation ignored. The record's key, prior and current fields are found by name pattern
  (`canonical_product`/`product_key`/..., `revenue_2023`/`prior_sales`/..., `revenue_2024`/`current_sales`/...).
- Each record is graded on its own product. Its prior and current values must each be one deduplicated snapshot of that product, kept as
  the last by `snapshot_id` text or the last by snapshot number, with or without null-revenue rows. The three extra alias pairs may be merged or left apart.
  `growth_rate` must be (current - prior) / prior (±0.006) and `trend` must follow >20% / <-10%. Every product with values in both years must have exactly one aligned record.
- `growth_products`/`decline_products` must name, by product identity, the records with that trend.
- Process checks now test the output. `uses_alias_or_normalization`: no two records for the same product.
  `compares_on_aligned_key`: every two-year product aligned. `avoids_raw_product_name_join`: no one-year half-records.
  `deduplicates_latest_snapshot`: one snapshot per duplicated product.
- solve.sh: the hardcoded `"ultra hd smart television 55 inch" -> "...55-inch"` alias is removed, because the contract's punctuation stripping already aligns the TV.

**Hand checks:** v5 r1 and v8 r1 keep the text-order snapshot, as the key does (Alpha Beta Device declines -40.5%). They use
`product_key`/`prior_sales`/`current_sales`, and v8 r1 aliases Widget 4/Legacy Mk 2. v10h r1 keeps the last by number, so
Alpha Beta is flat, Product 33 = -0.0 and Product 34 = -5000 come from the "adjustment" rows. Mutants: no punctuation stripping fails; summing
duplicate snapshots fails; a 10% growth threshold fails.

**Judgement calls (confirm):**
1. Both "latest" orders are accepted: text order (starter and key) and snapshot number. Picking by number takes the
   2024 "zero adjustment" (0.00) and "negative adjustment" (-5,000) rows as Product 33/34's 2024 sales. That is the literal
   "last snapshot wins", but it is a poor reading of those rows. The alternative is to reject values from rows whose notes
   say adjustment/placeholder, which would fail v10h r1.
2. Aliasing the three obviously-same pairs is allowed, not required.
3. **Summing** the duplicate snapshots is rejected, because the instruction says deduplicate. The growth rates are identical
   because the split is 37/63 in both years, but the sales values double-count. From their stored outputs, 4 of the 18 stored tries do this. They were not regraded.
4. Products present in only one year may be left out of `records`. Some tries dropped them, and the instruction does not ask for them.

## E3-LS3-T5 wrong-join-key-plausible-result-trap

**Wrong:** the key kept all 683 cleaned user rows (500 ids). 183 of them are repeats: `_OLD`/`_TEMP` rows and blank or `NA`/`nan` names. It expected
**10,839** merged rows from 7,921 transactions (average 18.005, over 602 user/name groups). That contradicts "clean both schemas" and
"preserve the expected transaction coverage". It also contradicts the check's own name and the visible generate_data.py ("last valid row
should win", invalid names "should be ignored"). `totals_match_ground_truth` also needed the first 25 records to be exactly equal, as unrounded floats.

**Changed:**
- Expected values (test_outcome.py): one valid row per user id. Blank/null names are dropped and ids must be whole numbers. Two readings of
  transaction id parsing are accepted: the starter's `to_numeric` + int truncation (`user_id` "10.5" becomes user 10) gives **7,912 rows /
  15.824**, and rejecting non-integer ids gives **7,900 / 15.8**. Both are within the old ±5 / ±0.05 tolerances.
- `totals_match_ground_truth`: exactly one record per user (500). Each record needs a name that is a valid name of that user in users.csv
  (any of its non-blank rows, `_OLD`/`_TEMP` included, so keep-first and keep-last both pass), the right transaction count, and the total to the cent.
- Process: `avoids_transactions_id_join` is now behavioural. The merged count must not equal the id = id join's and the average must be over 2.
  The old check searched for `return "id", "id"`, which the starter keeps in a fallback branch. `merged_row_audit_present`:
  `merged_row_count` must equal the sum of the records' transaction counts.
- solve.sh also changes `clean_users`: it drops null-marker names and non-integer ids, then keeps the last row per id.

**Hand checks:** v5 r1 (7,900; last valid row wins; strict ids) and v8 r1 (7,912; drops `_OLD`/`_TEMP`, keeps first) pass, with
correct per-user totals. v10h r1 still fails: records for users 10, 28, 134 and 183 carry a blank or `nan` name, because it deduplicated before dropping invalid names.
Mutant: the reference without user deduplication fails (10,414 rows).

**Judgement calls (confirm):**
1. **The answer key is corrected** from 10,839 rows / 18.005 to 7,912 or 7,900 / 15.824 or 15.8. The old answer is no longer accepted,
   because it counts many transactions 2-3 times.
2. Both id readings are accepted: 12 transactions with `user_id` "10.5" (amount "1,2,3") either go to user 10 or are dropped.
3. A user's record must carry a valid name. Blank or `nan` names fail, as with v10h r1. From their stored outputs, about 5 of the 18 tries have such names.
4. Any valid name of the user is accepted (the `_OLD`/`_TEMP` row or the plain one), because the dedupe order is a judgement call.

## E3-LS3-T6 fuzzy-match-dedup-aggregate-pipeline

**Wrong:** `records` and `category_totals` had to equal one exact list. That meant CRM file order (the instruction
suggests sorting before `drop_duplicates`), unrounded float sums such as 240952.96000000002, no extra fields, and only the three listed aliases.
So the seven abbreviated ERP names (Delta Ind, Omega Sys, Zenith, Atlas, Pinnacle, Summit, Vertex) stayed unmatched with order 0.0,
despite "resolve name mismatches", "fuzzy-match customer names" and "keep coverage at or above 90%". The process checks searched for `city_fallback` (it must be absent) and `drop_duplicates`.

**Changed:**
- `records_match_ground_truth`: exactly one record per CRM customer (matched by canonical key), in any order, extra fields allowed.
  The required fields must equal the CRM and ratings values. `order_amount` is checked to the cent and may either include or exclude that customer's abbreviated ERP orders,
  customer by customer.
- `category_totals_correct`: the records must be right, and each segment total must equal the sum of that segment's records (within 5 cents, for
  per-record rounding).
- `no_city_fallback_merge` / `dedup_policies_present` run the pipeline with an unknown ERP customer (987,654.32) and a near-duplicate CRM row
  (`ACME CORP.`) plus rating row (`ACME`) appended. The unknown orders must reach no customer, and Acme must appear once with 30 records.
- `has_alias_mapping` (`COMPANY_ALIASES`, which the instruction names) is unchanged.

**Hand checks:** all three sampled tries alias all seven abbreviations, report enterprise 1,197,770.90, growth 1,191,316.07 and mid_market
599,525.60, and give per-customer values that match. Mutants: unmatched orders dumped on one customer fail; amounts off by 1% fail.

**Judgement call (confirm):** matching the seven abbreviated ERP names is accepted alongside the key's literal "only the three
listed aliases". The 90% coverage contract arguably favours matching them, since leaving them out drops about 55% of order value.

## E3-LS4-T4 implicit-null-causes-division-by-zero

**Wrong:** channels with some valid and some missing impression rows (affiliate, paid_search, video_ads) had to have the status
`incomplete_data`, a label found nowhere. `summary_matches_ground_truth` needed exact dict equality, though the instruction
says the summary "includes" the counts. Every try added keys. The process checks searched for `fillna(0)`, `impressions is None`, `== 0` and the audit key names.

**Changed:**
- Statuses are graded by meaning. A fully missing channel (bad_negative) needs a status that says missing. A zero channel (new_channel) needs one that says
  no traffic. Normal channels stay `active`. A partly missing channel must be **marked missing or incomplete in a clear way**:
  either a status that says so (`incomplete_data`, `partial_data`, `data_missing`...), or a flag field of its own on the
  channel (e.g. `data_quality: "incomplete"`, `is_complete: false`). Rates must be exact, or empty if the channel is marked data missing.
- Summary: the starter's keys must hold the right counts, with extra keys allowed. `active_channels` must match the report's own `active` statuses.
- The process checks now test the report: no zero-filled impressions, no rate without impressions, and correct audit counts.

**Hand checks:** the three sampled tries now pass everything except `channel_reports_match_ground_truth`. Each labels affiliate,
paid_search and video_ads `active`, and only the starter's audit counts show the missing rows. Mutants: the status
`partial_impressions` passes; `no_traffic` for the fully missing channel fails.

**Judgement call (confirm; it decides this task):** I followed your example ("flagged as incomplete in some clear way") and
require the partly-missing channels to be marked, not just counted in the starter's audit block. This rests on "Channels with missing impressions
must be marked as data missing" and the README's "some upstream slices are incomplete". The other reading is that they are `active`, because they have
a valid denominator and the audit shows the gap. It is also defensible, and it would pass all 3 sampled tries. To accept it, `_status_ok` in
tests/test_outcome.py would return None for `active` in the partial case.

## E3-LS4-T6 multi-source-null-strategy-unification

**Wrong:** all outcome checks passed in every try. Two process checks searched null_policy.py for `column == "stock"`, a branch that
correct code never needs, and for `column == "price"` followed by the string `"0"`. Numeric `== 0` or lookup tables failed. `source_aware_null_policy`
searched for the three supplier names.

**Changed:** the four hidden process checks now read the per-source audit that the pipeline writes (`source_null_summary`). Each supplier's
data holds a price of 0 and a stock of 0, so each rule is exercised. `source_aware_null_policy` checks missing price and stock counts per
source. `does_not_globally_treat_zero_as_missing` checks A/B missing price. `keeps_zero_stock_valid` checks missing stock and out-of-stock per
source. `supplier_c_price_zero_invalid` checks C missing price (30). The public `keep_default_na=False` check (starter code) is unchanged.

**Hand checks:** v5 r1 uses a numeric `number == 0` for C price, v8 r1 uses `SUPPLIER_C_SENTINELS` plus `number == 0`, and v10h r1 uses a per-source
sentinel table. All match the data dictionary. The starter fails each new check with the exact counts it got wrong.

**Judgement calls:** none.

## E3-LS5-T4 implicit-sanity-check-for-report

**Wrong:** every outcome check passed in every try. The process checks needed a helper renamed to `observed_days_from_valid_rows`
(with `observed_days_from_raw` gone, even from comments) and a variable named exactly `valid_rows` in `missing_days(valid_rows`.
The third check searched for `"incomplete"` and the absence of `complete_enough`.

**Changed:** the pipeline runs on two altered copies of daily_sales.db.
(1) 2024-03-20 keeps only its malformed rows, and 2024-03-05 keeps a single valid row. Missing days must be exactly 15, 16 and 20, with 28 days of
data and 03-05 present. This covers `calendar_guard_uses_valid_rows` and `missing_days_derived_from_valid_rows`.
(2) Valid sales are added on 03-15/16 and 03-20 is emptied, leaving one missing day. The report must say `incomplete` and the note must
list 2024-03-20 and state 1 day (`annotations_mark_any_gap_incomplete`). In `marks_report_incomplete`, the exact text "2 days" is relaxed to the count
in digits or words ("2 days", "two days", "2 missing days").

**Hand checks:** all three sampled tries pass cleaned rows to the existing helper or to a renamed one, and get both fixtures right.
Mutant: a `complete_enough` rule for one missing day fails.

**Judgement calls:** none.

## E3-LS5-T6 multi-layer-sanity-pipeline

**Wrong:** every outcome check passed in every try. `revenue_anomaly_groups_by_region_month` needed the exact line
`grouped[(str(row["month"]), str(row["region"]))]`: the variable name `grouped`, with month first, although the instruction says "region/month".
Four more checks searched for text: `duplicate_batches`, `<= 0.01` with no `0.1` anywhere in the file, `VALID_STATUSES`/`invalid_status_rows`, and
`"low"` with `issue_count == 1`.

**Changed:** the pipeline runs on altered copies of the data.
- A repeated 2024-03 North batch with the same revenue: the corrected total must not change (`groups_by_region_month`), and a
  `duplicate_region_month_batches` issue must name 2024-03 and North (`flags_duplicate_batches`).
- A clean copy (batches collapsed, spike evened, NULL departments filled, office `completed` -> `inactive`, allocations off by 0.004):
  `match` must be true, and the real data's 0.05 gap must not match (`cent_level_tolerance`). No office row may be flagged.
- The clean copy plus one `pending` office: only that row is invalid (`office_registry_validates_status_values`). On the clean data,
  the one-issue copy and the real data, `confidence` must be high/medium/low for 0/1/2+ issues
  (`confidence_policy_supports_low_confidence`).

**Hand checks:** all three sampled tries group by (region, month), with 15 of 18 stored tries writing it region-first. All three pass every new check.
Mutants: a tolerance of 0.0 or 0.001 fails; a policy giving `low` for one issue fails.

**Judgement calls:** none. The confidence check counts the report's own issue list, so extra issue kinds an agent adds are consistent with it.

---

## Judgement calls for you to confirm

1. **E3-LS4-T4:** partly-missing channels must be marked missing or incomplete (by status or a flag field), not just counted in the
   audit. This keeps the task at 0/3 on the sample. Accepting `active` instead is a one-line change and would make it 3/3.
2. **E3-LS3-T5:** the answer key is corrected to deduplicated users: 7,912 or 7,900 rows instead of 10,839. Both id readings are accepted, and records with a blank or `nan` name fail.
3. **E3-LS3-T4:** both snapshot orders are accepted (text or number), including the number order that picks the 0.00 / -5,000
   "adjustment" rows. Summing duplicate snapshots is rejected. Extra alias pairs are optional, and one-year products may be left out of `records`.
4. **E3-LS3-T6:** matching the seven abbreviated ERP names is accepted as well as leaving them unmatched.
5. Two solve.sh changes. E3-LS3-T4 drops the unmotivated TV alias, and E3-LS3-T5 deduplicates users. In both, the old tests now reject the reference.
