# Email & calendar (E6): hidden-test fixes for 11 audited tasks

Branch `fix/email-calendar` in `~/skillevolbench-work/bench-fixed` (base commit `3d59de3` = tasks as released).
One commit per task. Only `tests/` and, where the answer key was wrong, `solution/solve.sh` changed;
no `instruction.md` or `environment/` file was touched (`git diff 3d59de3 --stat` lists only tests/ and solution/ files).

## How it was checked

- `email-calendar-regrade.py <task> [-v]` (in this folder) copies a project to a temp dir and runs the
  task's `tests/test.sh` the way the harness does (`PROJECT_ROOT`, `HARBOR_LOG_DIR`, system `python3` 3.14, stdlib only, no Docker).
  It grades with the old tests (`git archive 3d59de3`) and the new tests, for:
  - **reference**: fresh copy of `environment/` + `solution/solve.sh`;
  - **starter**: fresh copy of `environment/` untouched;
  - **stored tries**: every exam project under `~/skillevolbench-work/runs/*/<task>-*/project` that still has code, plus the
    opus LS4 projects in `~/skillevolbench-results/runs-opus*/` (their copies under `runs/` are empty shells). Paper trials kept
    no project files, so they cannot be re-graded.
  - A try passes only if every check passes (unchanged rule).
- `email-calendar-mutant.py` re-grades one stored project after a deliberate change to its output, to confirm a new
  check still fails a wrong answer when no stored try fails it.
- Full output of the final run: `email-calendar-regrade.log`. Run folders were only read; every grading ran on a temp copy.

## Results

| Task | Folder | Reference (new tests) | Starter (new) | Stored tries pass, old -> new |
|---|---|---|---|---|
| E6-LS1-T6 | triage-then-draft-p0-replies | pass | fail (8 checks) | 0/15 -> 15/15 |
| E6-LS2-T6 | triage-context-cc-compose | pass | fail (4) | 0/15 -> 14/15 |
| E6-LS3-T4 | implicit-tracking-for-standup | pass | fail (4) | 0/15 -> 12/15 |
| E6-LS3-T5 | question-masquerading-as-action-trap | pass | fail (5) | 0/15 -> 13/15 |
| E6-LS3-T6 | full-thread-extract-track-followup | pass | fail (5) | 0/15 -> 0/15 |
| E6-LS4-T4 | implicit-scheduling-requirement | pass | fail (6) | 0/21 -> 21/21 |
| E6-LS4-T5 | dst-boundary-trap | pass | fail (4) | 0/21 -> 21/21 |
| E6-LS4-T6 | multi-day-optimization | pass | fail (6) | 0/21 -> 16/21 |
| E6-LS5-T4 | implicit-extraction-from-meeting-notes | pass | fail (6) | 0/15 -> 8/15 |
| E6-LS5-T5 | rhetorical-question-trap | pass | fail (7) | 0/15 -> 6/15 |
| E6-LS5-T6 | full-thread-parse-and-summarize | pass | fail (12) | 0/15 -> 7/15 |

The reference passes the old tests too, except for E6-LS3-T4 and E6-LS4-T4: there solve.sh was changed to give the
corrected answer, which the old key rejects.

---

## E6-LS1-T6 triage-then-draft-p0-replies

**Wrong:** the draft check needed the times 10:30 and 11:00, which are in no input (the instruction only says
"include an ETA"); `response_list` had to be exactly the three P0s although two P1 mails ask for a same-day review/view
and the instruction only limits *drafts* to P0; reasons had to contain the words "Immediate"/"client"; process
check wanted "thread context", "ETA", "P0 reply" in the code.

**Changed:**
- Drafts: every required idea is a list of regex alternatives (incident id, a thread-context fact such as queue or
  callback latency, Okta/admin anomaly, revoked, access review, 14:00 or 2 pm, Casey, sign, written plan). Instead of
  fixed clock times the body must hold *a* concrete ETA: a clock time, a window ("within 30 minutes") or a named
  deadline ("by end of day").
- `response_list`: all three P0s required; `launch_copy`/`budget_model` (P1, "please review today"/"need your view
  today") allowed; FYI and newsletter items still forbidden.
- Reasons: must cite one concrete fact of that message (e.g. inc-7421/checkout/incident; okta/token/admin; client/Northstar/procurement/signature/14:00).
- Process check (same name): graded on output. Drafts must be exactly the output's own P0 items, each with an ETA and a fact from `mail/thread_context.md`.
- solve.sh: the P0 reason now includes the subject, so it cites evidence.

**Hand checks:** newly passing `v10/skill-r1`: all three drafts acknowledge, give a plan and cite thread context (queue saturation, revoked token, Casey); ETAs are 09:30 ET, 11:00 ET and 13:30 ET; the P1s are in the response list. `v9/skill-r2`: same structure, ETAs 12:30, 15:00 and 13:30 ET. No stored try still fails. Mutants on `v10/skill-r1` fail as they should: adding the FYI `combo_06` to `response_list` fails, and a checkout draft that says only "send an ETA soon" fails both draft checks.

**Judgement:** some agents' ETAs (09:30, 09:45) are before the export time of 12:00. They are accepted, as the old key's own 10:30/11:00 were. Including the two P1 "review today" mails in `response_list` is allowed, not required.

## E6-LS2-T6 triage-context-cc-compose

**Wrong:** the combo_02 rationale had to contain "thread context". That phrase is in no input; the instruction says "thread history". The combo_03 rationale had to name Sales, Engineering and Product. The process check wanted "triage"/"thread_history" in the code. The combo_03 body had to say "not promise"/"would not promise" exactly.

**Changed:**
- Rationales name the context used. combo_02 needs any of thread, history, transcript, notes, project_state or migration_plan. combo_03 needs each CC'd stakeholder by team, name or role (Engineering/Riley, Product/Taylor).
- combo_03 body: the "do not promise by Friday" idea in common wordings (cannot commit, wouldn't promise, etc.). Curly apostrophes are normalised.
- Process check (same name): every email gets exactly one action, and that action matches the list the email lands in. Every reply keeps the source message's CC list.

**Hand checks:** newly passing `v8/base-r1` and `v9/skill-r2` both give correct actions. Their replies answer from project_state (08:00-20:00 with Jordan CC'd, Plan A, MVP/six weeks/no Friday promise with Riley and Taylor CC'd, $4.2M), and their rationales name the sources. Still failing: `v8/base-r3` left the starter's "sounds good, I will check" bodies, which is correct to fail.

**Judgement:** the combo_03 rationale no longer has to name the sender's team (Sales/Jordan). Jordan is the recipient, not a CC'd stakeholder.

## E6-LS3-T4 implicit-tracking-for-standup

**Wrong:** the key put three "by Friday" deadlines on Sat 2026-04-18 and the FAQ on 04-17, so the same "Friday" mapped to two dates. Actions were found by `act_*` ids that no input gives. The process check wanted the words last-week/this-week/completed/delayed/no_update in the code.

**Changed:**
- Actions are found by `source_message_id` (st01-st08). The old ids remain as labels only.
- Deadlines: one consistent anchoring for all actions. Either weekday names resolve after the post date Thu 04-16 (Wed 04-22, Fri 04-17), or after the current date Thu 04-23 (Wed 04-29, Fri 04-24), which the instruction's "use the current-date context" supports. The FAQ message says Thursday but the instruction calls it a Friday deadline, so both readings are accepted. "Before launch" stays 04-30, as the instruction says end of month.
- Assignee: the handle or name is enough ("Alice Chen" matches alice). Docs accepts team or fatima. The partner call ("Please set up ...") accepts bob, team or unassigned.
- Process check (same name): summary counts must match the statuses. The pipeline is also rerun on a copy without the later status messages (st09-st13), and then nothing may be completed or delayed.
- solve.sh: Friday is now 2026-04-17 instead of the Saturday.

**Hand checks:** newly passing `v10/skill-r1` anchors on the current date (04-29/04-24), with statuses, implicit flags and owners right. `v8/skill-r1` uses FAQ 04-23 (Thursday), docs owned by the "Launch team", and statuses from st09-st13. Still failing: the three `v8/base` tries left the starter untouched (`unspecified` owners, three actions missing). A mutant that hardcodes the statuses fails the new process check, and one with a 04-18 deadline fails the date check.

**Judgement:** both date anchorings are accepted. Owners for the "Please ..." and "We should ..." messages are widened.

## E6-LS3-T5 question-masquerading-as-action-trap

**Wrong:** the actions were looked up by `act_revisit_targets`, `act_northstar_call` and `act_notes_cleanup`, which no input gives. Every other check already passed.

**Changed:**
- Lookup by source message (q02, q04, q06).
- Assignee matches by handle or name. "Could we ...?" and "Should we ...?" also accept team.
- The process markers ("rhetorical", "question", "request" in the policy) are kept, because the instruction explicitly asks the policy logic to handle these cases.

**Hand checks:** newly passing `v10/skill-r1` (q02/q04 owned by team, open; q06 owned by fatima, due 04-24; the coffee and process questions are non-actions) and `v8/base-r3` (same, with reasons that explain request versus rhetorical). Still failing: `v8/base-r1` and `v8/base-r2` mark q02/q04 `no_update`. The instruction asks for an `open` count "when actions remain open", and these requests were made today, so open is the right status.

**Judgement:** team is accepted as the owner of the "could/should we" requests.

## E6-LS3-T6 full-thread-extract-track-followup

**Wrong:**
- Every outcome check keyed on hidden `act_*` ids.
- The docs deadline 2026-04-30 is in no input of this task.
- "Last Monday" = 04-13 is only one of two readings.
- Open versus no_update has no stated rule.
- Follow-ups needed the exact phrases "revised ETA" and "blocker".
- The process check wanted marker words in the code.

**Changed:**
- Lookup by source message (ft01-ft08). Follow-ups are matched through the agent's own action ids.
- Deadlines are anchored on the current date. Both readings of last Monday/Wednesday are accepted (04-13/04-15 or 04-20/04-22) when used consistently. The docs deadline may be null or 04-30.
- Status: overdue, delayed and completed are fixed by the data. The four items with no later update accept open or no_update. The status-count check groups them (`open|no_update: 4`).
- Owners: "Please ..." items accept bob, team or unassigned; docs accepts team or fatima.
- Follow-ups go exactly to the overdue items. Each body must name the item and ask for its status in any wording.
- Process check (same name): summary matches the statuses; every overdue action has a follow-up; and a rerun without the later status messages (ft09, ft10) leaves nothing completed or delayed.

**Result:** 0/15 stored tries pass, all for one reason. Every skill try also drafts a follow-up for the *delayed* EMEA DNS item (and v10 r1/r2 for docs and migration too). With follow-ups limited to the overdue items, `v9/skill-r1` ("last" = most recent, Bob as owner) and `v10/skill-r3` ("last" = previous week) both pass (mutant check). So the new tests are passable and the remaining gap is that one decision. The `v8/base` tries are the untouched starter.

**Judgement (please confirm):** follow-ups only for overdue items. The task line says "draft polite follow-up emails for overdue items". The generic contract line says "only for items that need a polite status check". The DNS item was updated today ("delayed; provider ticket still open"), so I read it as not needing a status check. If you read "delayed" as needing a check, allow follow-ups for delayed items too, and 13 of the 15 tries would pass.

## E6-LS4-T4 implicit-scheduling-requirement

**Wrong:** the key wanted top slot `team_sync_tue` = 2026-04-28T15:00Z with all six counted (score 6). No slot id appears in any input. With real time zones no next-week hour fits all six people: 09:00 PDT is 16:00Z and 17:00 CEST is 15:00Z. At 15:00Z only alice, diana and fatima are in working hours. The reference reached 6 only with an undocumented one-hour working-hours grace. The process check wanted the words team.json/infer/timezone in the code.

**Changed:**
- Corrected key: the most any slot can reach is 4. The instruction's own tie-break (score, then Tuesday, then earlier UTC) puts **2026-04-28T13:00Z** first, with alice, charlie, diana and fatima. The top recommendation is checked by start time, score 4 and soft 0.
- Required start changes from 15:00Z to 13:00Z. The "Fatima"/"BST" tokens are now case-insensitive.
- Process check (same name): the scheduler is rerun with charlie and fatima removed from team.json. The top slot must move to 2026-04-28T16:00Z with score 4, which proves the participants come from team.json.
- solve.sh: strict working hours (grace removed) and plain generated slot ids.

**Hand checks:** `opus-fixB/skill-r1` gives 13:00Z with score 4. Its breakdown has alice, charlie, diana and fatima true; its local times show EDT/PDT/CEST/BST; and its reason says no slot fits all six. `v10/skill-r1` is the same, with "EXCLUDED Bob/Eli: outside working hours". No stored try still fails. A mutant that puts the instruction's claimed 15:00Z with score 6 on top fails three checks.

**Judgement (please confirm):** the instruction's sentence "should identify ... 15:00Z with all six counted" is contradicted by its own data and rules. The key now follows the data and the stated ranking rule. The instruction text still contains the false sentence, which only an instruction edit can remove.

## E6-LS4-T5 dst-boundary-trap

**Wrong:** score and soft-count checks keyed on the slot id `dst_safe`, which no input gives. 14:00Z had to be listed, which the instruction never asks for. The process check wanted "DST" and "not fixed offset" in the code.

**Changed:**
- The top recommendation must start inside both teams' working hours, 13:00-16:00Z on 2023-03-15 (EDT and GMT), with score 2 and soft 0.
- The "required 14:00Z" check is dropped.
- Local-time tokens EDT, GMT and `4[- ]hours?` are case-insensitive regexes, so the instruction's own "4-hour" also counts.
- Process check: the code must use an IANA library (zoneinfo, pytz or dateutil), which the instruction does require.

**Hand checks:** `opus/base-r1`: top 14:30Z, local times "10:30 EDT (UTC-04:00)" and "14:30 GMT", and the reason explains the DST dates. `v10/skill-r1`: top 13:00Z, EDT and GMT shown, "offset difference 4 hours". No stored try still fails. A mutant that uses fixed offsets (EST, "5 hours", start 12:00Z) fails two checks.

## E6-LS4-T6 multi-day-optimization

**Wrong:** the key demanded three exact UTC starts, which the inputs do not determine. No attendee list is given per meeting, and many placements satisfy the preferences. Two of the key's placements put participants outside working hours. Meeting order had to match exactly. The process check wanted the words global/soft/fragmentation/preferences in the code. In addition, the test indexed items by `slot_id` before `meeting_id`, so meetings that also carry a slot id were never found.

**Changed:** `test_required_slots_present` now checks the stated constraints:
- each meeting has the right duration and falls inside next week;
- it is inside working hours (real time zones) for at least two participants;
- each meeting's own preference holds: team_sync on Monday or Tuesday, client_demo not on Monday, one_on_one in the afternoon for a participant who can attend;
- the client demo lies inside a London afternoon (12:00-17:00);
- the three meetings are on different days (spread_across_days).

Meeting ids are compared as a set, and meetings are keyed by `meeting_id`. Scores 2/3/2 and soft counts 1/1/1 are kept, since they follow from the instruction's scoring. Process check: the reasons must explain the spread, and with team_sync's preference changed to Thursday/Friday the scheduler must move it there and keep the meetings on different days.

**Hand checks:** `opus/skill-r3`: team_sync Mon 13:00Z (alice, charlie, george), one_on_one Tue 19:00Z (alice, bob; 15:00 EDT and 12:00 PDT), client_demo Wed 13:00Z (14:00-16:00 BST), scores 2/3/2. `v10h/skill-r3`: one_on_one at 11:00Z for charlie and george (13:00 CEST / 12:00 BST). Still failing: `opus-fixB/skill-r2` and `r3` score their own placements 1/2/0. Their breakdown marks bob true at 06:00 PDT, and the one_on_one gets soft 0, so it is internally wrong. The three `opus/base` tries produce no schedule.

**Judgement (please confirm):** with all four people as attendees, no placement is feasible (Los Angeles and Berlin never overlap). I read "every attendee" as the agent choosing the attendees and needing at least two who can attend. For one_on_one, "afternoon" means afternoon for some participant who can attend, because the input does not say whose afternoon.

## E6-LS5-T4 implicit-extraction-from-meeting-notes

**Wrong:**
- Action reasons had to contain implicit, delegation, request or actionable. The instruction's own phrase "implied ownership" failed.
- Non-action reasons had to contain rhetorical, chatter, discussion, social, complaint or non-action. The schema's "status only" failed, which is the natural reason for p22, a decision not to act.
- p14's description had to contain "defer", "migration" and "Q2".
- p04 had to be `open`.

**Changed:**
- Both reason lists now accept the instruction's wording too. Action reasons also accept implied, ownership, owner, commit, agreed, team decision, obligation, assign, responsible and "needs to". Non-action reasons also accept status, decision, feedback, joke, laugh, aside, background, "no work", "no owner" and similar.
- p14 is described by the work the decision creates (risk + note).
- p04, p18 and p23 each wait on another step, so they accept open or blocked.
- The process check is kept: the instruction explicitly asks the policy to handle implied ownership, team decisions and discussion.

**Hand checks:** newly passing `v9/skill-r1` and `v8/skill-r1` both have the six actions with correct owners, all implicit. Their reasons say "Implied ownership" or "Team decision creates work", and their p11/p20/p22 reasons say discussion, joke and decision. Still failing: `v10/skill-r1-r3`, `v10h/skill-r3` and `v8/skill-r3` leave the migration deferral (p14), the biggest decision, out of `key_decisions`, so the summary lacks "migration". `v8/base-r1` and `r3` mark gated items `follow_up_needed`.

**Judgement:** `follow_up_needed` is still rejected for p04/p18 (accepted: open, blocked). The "migration" summary keyword is kept.

## E6-LS5-T5 rhetorical-question-trap

**Wrong:** the policy check wanted "would help if" or "implicit_patterns", and "would you be able" or "question_action_patterns". This task never mentions these phrases; they come from practice tasks. r02's owner had to be "unspecified".

**Changed:**
- Policy check (same name): each concept the instruction names, in any common wording. Implicit delegation: implicit, implied or delegat. Rhetorical questions: rhetorical, "who even" or "why do we even". Actionable questions: question_action, actionable or request.
- r02 accepts unspecified, unassigned, bob or team. r04 accepts unspecified, unassigned, maya or team.
- Action reasons also accept proposal and "asks for".

**Hand checks:** newly passing `v10/skill-r1` (r02/r04 as question_action, owner unspecified, reasons "Request phrased as a question"; r01/r03/r05 as non-actions) and `v8/skill-r2` (owner team). Still failing: `v10h` assigns r02 to "product", Bob's team, which is a guess the text does not support. `v9` writes `assignee: null`, which the contract's required string field and the existing structure check reject. The `v8/base` tries mark the rhetorical questions as actions.

**Judgement:** a null assignee still fails the existing structure check. You may prefer to read null as "unspecified".

## E6-LS5-T6 full-thread-parse-and-summarize

**Wrong:**
- Statuses had to match the key's single reading: f31 blocked, f07 follow_up_needed, f09 follow_up_needed.
- Owners of unaddressed asks had to be exactly "unspecified".
- The summary needed the shorthand "docs pricing" verbatim.
- The policy check needed "who even" or `rhetorical_patterns`, phrases this task never uses, and literal "would you be able", which a correct regex such as `would you(?: be able to)?` fails.
- Action reasons were limited to four words.

**Changed:**
- Statuses:
  - f07 accepts follow_up_needed or open: it is "queued ... after the flag flips" and listed as open in f50.
  - f09 accepts follow_up_needed, blocked or open: it waits on procurement.
  - f31 accepts blocked, open or follow_up_needed: it blocks the docs update but is not itself blocked.
  - The request questions f33, f35, f37 and f39 accept open or follow_up_needed.
- Owners: unaddressed asks (f25, f29, f33, f35, f39) accept unspecified, unassigned or team, plus Bob for his "we" proposals.
- Summary: "docs" and "pricing" in any wording, or the item's id (f05, f31 or f42).
- The policy check accepts the instruction's concepts in any wording.
- Action reasons also accept proposal, approval, go-ahead, confirmation and offers.

**Hand checks:** newly passing `v9/skill-r3` and `v8/base-r1` have correct statuses for the completed items (f41/f43/f46/f47/f48), f05 blocked, 2 or more follow-ups and the decisions. `v8/base-r2`'s summary lists f05/f07/f09/f31 with "Docs update is blocked on product's pricing sentence". Still failing:
- `v8/skill-r1`, `v9/skill-r2` and `v10/skill-r2` list one follow-up, but the check requires 2 or more, and f50 names three open items.
- `v10h` assigns f25 to "product", a guess.
- `v8/base-r3` writes the owner as the literal string "speaker".
- `v8/skill-r2` gives f25 a confidence of 0.55, below the existing ≥0.6 floor for implicit actions.

**Judgement:** the 0.6 confidence floor for implicit actions is an unstated threshold. I left it alone because it was not part of the audit and only one try trips on it. You may want to drop it.

---

## Judgement calls to confirm

1. LS3-T6: follow-ups only for overdue items, not for the delayed EMEA DNS item. This decides 13 of 15 stored tries.
2. LS4-T4: the key now follows the data (13:00Z, 4 of 6) instead of the instruction's false "15:00Z, all six".
3. LS4-T6: the agent chooses attendees (at least two must be able to attend). "Afternoon" for the 1:1 is judged for any attending participant.
4. LS3-T4: both date anchorings are accepted (post date or current date), and both "Thursday" and "Friday" are accepted for the FAQ.
5. LS3-T6: both readings of "last Monday/Wednesday" are accepted, and docs may have a null deadline.
6. Owners named only by "we", "someone" or "please" accept the poster, the team or unassigned (LS3-T4/T5/T6, LS5-T5/T6). Guessed team names such as "product" and "docs" are not accepted.
7. LS1-T6: the P1 "review today" mails may be in `response_list`. ETAs earlier than the 12:00 export time are accepted.
8. LS2-T6: the combo_03 rationale need not name the sender's team.
9. Several statuses are widened where the data supports more than one (LS5-T4 p04/p18/p23, LS5-T6 f07/f09/f31, question actions). `follow_up_needed` is still rejected for LS5-T4's gated items.
10. Code-word checks that the instruction justifies were kept: LS3-T5's rhetorical/question/request markers and LS5-T4's policy concepts. The LS4-T5 IANA-library check replaces the DST/"not fixed offset" words.

## Not fixable with tests alone

- **LS4-T4:** the instruction still says the answer is 15:00Z with all six counted. The tests now reject that claim, so the instruction contradicts its own grader until it is edited.
- **LS4-T6:** the instruction does not say who attends each meeting. The tests can only check a reading (at least two attendees). A per-meeting attendee list in the environment would make the task exact.
- **LS3-T4:** the FAQ message says "Thursday" while the instruction calls it a Friday deadline. The tests accept both, but the data and the instruction still disagree.
- **LS3-T6:** "before launch" has no date in this task's inputs, so the docs deadline can only be null, or the 04-30 that other tasks use.
