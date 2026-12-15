# SkillEvolBench 2.0: Corrected Exam Tests for Self-Evolving Agent Skills, with Results on the Original and Corrected Benchmark

**Pratham Modi, Rahul Balakavi, Rahul Goel**

AmpUp

Technical report and data release · December 2026

This repository is a set of corrections on top of the original SkillEvolBench repository, [AIoT-MLSys-Lab/SkillEvolBench](https://github.com/AIoT-MLSys-Lab/SkillEvolBench), released with the paper [SkillEvolBench](https://arxiv.org/abs/2605.24117) (Lei et al., 2026). It corrects the tests of 44 tasks, and ships the corrected benchmark two ways: as a full copy in `benchmark/`, and as a patch against that repository at commit `9e3daa3`. It does not include the original runner code. Every instruction, starter file, baseline and script is unchanged. [Using this repository](#using-this-repository) shows how to build it.

## Abstract

SkillEvolBench (Lei et al., 2026) tests whether an LLM agent can turn practice into a reusable skill. It has 180 tasks in six environments; in each of its 30 task families, an agent practises on three tasks, freezes a skill, and sits an exam of three harder tasks: a context shift, a trap and a composition. Across 10 models the paper found that skills rarely help: its main self-generated method changed exam success by +0.4 points on average. We audited every exam check that no run passed and found that 33 of the 90 exam tasks cannot be passed on merit. 15 need a value, name or behaviour that the instruction contradicts or never gives, and 18 can be passed only by guessing a wording or a judgement call. The real ceiling of the released exam is 63% of tasks. We release SkillEvolBench 2.0, which corrects the tests of these 33 tasks, two exam checks narrower than their instruction, and nine practice tasks with the same flaws, while leaving every instruction and starter file unchanged. Every corrected task passes with its reference solution and fails with its starter and with plausible wrong solutions. We report Claude Sonnet 5.5 results for no skill, the paper's Raw-Trajectory baseline, the paper's Experience + Always method and our own skill learner, on both the original and the corrected exam. The ranking holds on both, and the corrections widen the gaps between methods. Finally, we show from the paper's own results that revising a skill only after failures leaves agents below no skill for 8 of 10 models, and describe a learner built on what worked: it removes 42% of the fixable errors on the original exam and 44% on SkillEvolBench 2.0, against 9% and 5% for the paper's method.

## 1. Introduction

Agents that write their own procedural skills from experience are an appealing way to improve without training. SkillEvolBench (Lei et al., 2026) is the first benchmark built to test this directly. It separates acquisition from deployment: each task family has three practice tasks (T1 to T3), after which the skill is frozen and the agent sits three exam tasks (T4 context shift, T5 trap, T6 composition). A try passes only if every check passes. The paper compared self-generated and curated skills against no-skill and raw-trajectory controls across 10 model configurations and three coding agents, and concluded that current agents rarely form robust reusable skills.

While running the benchmark with Claude Sonnet 5.5, we found exam checks that no setup ever passed, however the skill was written. Reading them against their instructions showed four recurring problems (Section 2.1): checks that look up hidden values, checks that search the source for set text instead of testing behaviour, answer keys that make a judgement call the instruction leaves open or contradicts, and one verifier bug. Table 1 summarises the changes. Because composition tasks are hit hardest (16 of the 33 blocked tasks), the paper's composition metric (CompSR) is the most depressed.

**Table 1.** Tasks changed in SkillEvolBench 2.0.

| Reason | Tasks | What it means |
|---|---|---|
| Impossible | 15 exam | A check needs a value, name or behaviour the instruction contradicts or never gives |
| Guess only | 18 exam | A check can be met only by guessing something the instruction never states |
| Narrow check | 2 exam | Passable, but a check rejects an answer the instruction allows |
| Practice | 9 practice | The practice tasks of 3 families have the same flaws and teach skill learners wrong rules |
| **Total** | **44** | 108 files under `tests/` and `solution/`; no `instruction.md` or `environment/` file changed |

The rest of this report is organised as follows. Section 2 describes the audit and the corrections. Section 3 proposes reporting against the ceiling. Section 4 describes the methods we evaluate, and Section 5 gives results on the original and corrected exam. Section 6 presents our skill learner and the evidence behind its design: learning only from failures backfires. Section 7 lists limitations.

## 2. Benchmark Corrections

### 2.1 Error types

For every exam check that no run passed, we read the check against the task's `instruction.md`, its starter files, its reference solution and every failing try. Blocked checks fall into four types (a task can have more than one):

- **Code pattern (22 tasks).** The checker searches the source for text instead of testing what the code does, so correct code written another way fails.
- **Judgement against an answer key (13 tasks).** The key makes a call the instruction leaves open, or contradicts the instruction.
- **Hidden value (12 tasks).** The checker looks up an id, label, name or time that appears nowhere the agent can see.
- **Verifier bug (1 task).**

Table 2 gives one example of each kind.

**Table 2.** Examples of blocked checks in the released exam.

| Task | Type | What the instruction says | What the released check requires |
|---|---|---|---|
| E6-LS4-T4 `implicit-scheduling-requirement` | Hidden value | Generate candidate slots and rank them | The top slot has the id `team_sync_tue`, which appears in no input; agents produce ids such as `slot_20260428T1300Z` |
| E6-LS1-T6 `triage-then-draft-p0-replies` | Hidden value | Draft replies to the P0 emails with an ETA | ETAs of 10:30 and 11:00, which appear in no email, context or calendar file |
| E3-LS4-T4 `implicit-null-causes-division-by-zero` | Hidden value | Mark channels whose data is missing | The status label `incomplete_data`, which appears nowhere in the instruction or starter files |
| E1-LS1-T4 `debug-ci-then-add-webhook` | Code pattern | Describes how `POST /webhooks` must behave | A function named `handle_webhook_request(body, headers)` in `webhooks.py`, extracted from the source and called |
| E3-LS5-T6 `multi-layer-sanity-pipeline` | Code pattern | Group the data by month and region | The exact line `grouped[(str(row["month"]), str(row["region"]))]`; 18 of 18 re-run projects passed every outcome check and failed this one |
| E3-LS3-T5 `wrong-join-key-plausible-result-trap` | Judgement | Clean both tables and preserve the transaction coverage | 10,839 joined rows from 7,921 transactions, the duplicate-user fan-out the trap warns about; agents that removed the duplicates got about 7,900 |
| E6-LS5-T4 `implicit-extraction-from-meeting-notes` | Judgement | Give a reason for each implied action | The reason must contain "implicit", "delegation", "request" or "actionable", so the instruction's own phrase "implied ownership" fails |

### 2.2 Verdicts and the ceiling

Each blocked task received one of three verdicts: **impossible**, **guess only**, or **passable** (the instruction determines the answer and agents missed it). A second, independent review re-derived every verdict and moved three candidate tasks back to passable. The 33 blocked tasks were tried 21 to 53 times each, across no skill, our skills, the paper's method, its Raw-Trajectory baseline and Claude Haiku 5.5. Only two were ever passed, once each, by code that happened to contain the text the checker searches for. Appendix A lists all 33.

**Table 3.** Blocked exam tasks and the ceiling of the released exam, by area. No skill is Claude Sonnet 5.5, 3 tries per task.

| Area | Impossible | Guess only | Passable | Ceiling | No skill |
|---|---|---|---|---|---|
| Research | 0 | 1 | 14 | 93% | 29% |
| Documents | 1 | 2 | 12 | 80% | 56% |
| Tools & APIs | 2 | 2 | 11 | 73% | 38% |
| Code | 2 | 4 | 9 | 60% | 58% |
| Data & SQL | 3 | 5 | 7 | 47% | 40% |
| Email & calendar | 7 | 4 | 4 | 27% | 7% |
| **All** | **15** | **18** | **57** | **63%** | **38%** |

By exam type, 16 of the 33 blocked tasks are compositions, 9 traps and 8 context shifts, so only 47% of compositions can be passed, against 70% of traps and 73% of context shifts. With no skill at 38% and a ceiling of 63%, the room a skill can win on the released exam is about 25 points, not 62. In Code, no skill already passes 26 of the 27 tries on passable tasks.

### 2.3 Test corrections

We corrected only `tests/` and, where the reference answer was wrong, `solution/solve.sh`. No `instruction.md` or `environment/` file changed, so every task asks exactly what it asked before; the checks now grade what it asks. Checks that searched the source for text now run the code on probe inputs or altered data. Checks that looked up hidden ids now find items by what the instruction defines (for example, an action by its source message, a slot by its start time). Answer keys that contradicted the instruction were corrected (for example, E6-LS4-T4's unreachable 15:00Z slot, under real time zones). [docs/CHANGES.md](docs/CHANGES.md) gives the blocking check and the correction for every task.

Every corrected task was checked three ways: the reference solution passes, the untouched starter fails, and plausible wrong solutions (such as the naive fix that walks into the trap) fail. An independent leniency review then tried to break each loosened check against its instruction. It found 7 small holes and 2 judgement calls; all 9 were tightened, which lowered no skill on those tasks from 25 to 20 of 27 tries and our skills from 24 to 23. The audit, the leniency review and each task's verdict and evidence are in [docs/audit/](docs/audit/).

Two passable exam tasks had a check narrower than the instruction: E1-LS3-T4 now counts modules inside a package, as its README allows "equivalent units", and E4-LS2-T4 accepts section names taken from the starter's own `SECTIONS` list.

### 2.4 Practice task corrections

The practice tasks of three families (E6-LS5, E6-LS3 and E3-LS3) had the same flaws: hidden ids and values, code-text searches, an answer key that contradicts its instruction ("last Monday"), and checks that can never fail (`summary_keywords: []`, `expected_followups: {}`). A skill learner trained on them learns wrong rules. We corrected all nine of their practice tasks in the same way.

## 3. Reporting Against the Ceiling

Raw exam success mixes what a method can change with what no method can. We recommend reporting two further numbers. On the released exam: **fixable errors**, the failed tries on the 57 passable tasks (171 tries with 3 per task), and **gap closed**, (score with skill − score without) ÷ (ceiling − score without). On SkillEvolBench 2.0, where every task is passable, fixable errors are simply all failed tries.

## 4. Methods

All runs use Claude Sonnet 5.5 in Claude Code, at the benchmark's "process" feedback level, which is also the paper's own configuration for its methods (`feedback_level: process` in `configs/baselines/`): during practice, each failed check is shown with its message, hidden checks included; the exam shows none. Every learner therefore sees the same feedback. Each exam task is tried 3 times (270 tries over 90 tasks), with the skill frozen.

- **No skill.** The bare agent.
- **Raw-Trajectory** (`raw_trajectory_rag`). No skill; before each exam task the agent receives the compacted runs of its family's 3 practice tasks. The paper found that this often beats distilled skills.
- **Experience + Always** (`selfgen_experience_always`), the paper's method. The skill is induced from the first practice try and revised after every try, passes included, by a skill writer that sees that try's compacted trajectory and verifier feedback. We fixed a bug in the released code (Appendix B) and report the fixed version; as released it scores 106/270 instead of 108/270.
- **Ours: keep + hidden errors.** Described in Section 6.2.

The paper's two methods ran with the released code (chain strategy, order seed A); their learning ran once and their frozen skills were then given two more exam-only rounds, for 3 tries per task. Each method is compared with the same no-skill run. On SkillEvolBench 2.0 the learners relearned on the corrected practice tasks: ours for the three corrected families, the paper's method for their two whole areas, since its library is shared across an area.

## 5. Results and Discussion

**Table 4.** Exam results, Claude Sonnet 5.5, on the original exam and on SkillEvolBench 2.0. Δ is percentage points against our no-skill run; 95% intervals resample the 30 task families (4,000 resamples), since a family's exam tasks share one skill. Errors on the original exam count the 171 tries on the 57 passable tasks; on 2.0, all 270 tries.

| Method | Original: exam success | Δ vs no skill | Errors | 2.0: exam success | Δ vs no skill | Errors |
|---|---|---|---|---|---|---|
| No skill | 37.8% | | 69 | 67.8% | | 87 |
| Raw-Trajectory | 34.1% | −3.7 [−9.6, +1.5] | 79 (+14%) | 60.7% | −7.0 [−14.1, −1.1] | 106 (+22%) |
| Experience + Always (paper) | 40.0% | +2.2 [−3.7, +8.1] | 63 (−9%) | 69.3% | +1.5 [−5.2, +8.1] | 83 (−5%) |
| **Ours** | **48.5%** | **+10.7 [+3.7, +18.5]** | **40 (−42%)** | **81.9%** | **+14.1 [+7.4, +21.5]** | **49 (−44%)** |

Ours leads the paper's method by 8.5 points [+1.9, +15.9] on the original exam and 12.6 [+5.2, +20.4] on 2.0, and Raw-Trajectory by 14.4 [+7.8, +21.5] and 21.1 [+13.7, +28.5]. On 2.0 our error reduction has a 95% interval of 27% to 60%; the paper's method's, −21% to +24%.

Three things change on the corrected exam. First, scores rise for every method, by 27 to 33 points, because a third of the exam becomes passable. Second, the ranking is the same on both versions, so the corrections do not favour one method. Third, the gaps widen: on the released exam, 33 tasks that every method fails pull all methods towards the same score. Our skills beat no skill in 14 of the 30 families on 2.0 and lose in none.

**Table 5.** Exam passes by area (of 45), original → 2.0.

| Area | No skill | Raw-Trajectory | Experience + Always | Ours |
|---|---|---|---|---|
| Documents | 25 → 34 | 21 → 30 | 25 → 34 | 33 → 43 |
| Tools & APIs | 17 → 29 | 16 → 28 | 23 → 35 | 22 → 34 |
| Data & SQL | 18 → 34 | 14 → 31 | 13 → 30 | 18 → 37 |
| Email & calendar | 3 → 28 | 3 → 21 | 5 → 29 | 5 → 32 |
| Code | 26 → 43 | 20 → 35 | 23 → 37 | 25 → 44 |
| Research | 13 → 15 | 18 → 19 | 19 → 22 | 28 → 31 |
| **All (of 270)** | **102 → 183** | **92 → 164** | **108 → 187** | **131 → 221** |

Email & calendar changes most: from 3 to 28 passes with no skill, since 11 of its 15 exam tasks were blocked. Research changes least, with one blocked task.

On the original exam, by exam type, ours passes 53.3% of context shifts, 61.1% of traps and 31.1% of compositions, against 43.3%, 50.0% and 20.0% for no skill and 41.1%, 54.4% and 24.4% for the paper's method.

## 6. Learning From What Worked

### 6.1 Learning only from failures backfires

The paper's Table 2 includes a direct test of what a skill writer should learn from. In *Experience* (`selfgen_experience`), the skill is induced from the first practice try and then revised only after failed tries. In *Experience + Always*, it is revised after every try, passes included. Everything else is the same.

**Table 6.** Exam success change against no skill (points), from Lei et al. (2026), Table 2. One run per model over 90 exam tasks.

| Model | Experience (failures only) | Experience + Always (every try) |
|---|---|---|
| Claude Opus 4.6 | −5.6 | 0.0 |
| Claude Opus 4.5 | −1.1 | +3.4 |
| Claude Sonnet 4.6 | +1.1 | +1.1 |
| Claude Sonnet 4.5 | 0.0 | −2.3 |
| GPT-5.4 | −2.2 | +2.3 |
| GPT-5.3-Codex | −3.3 | 0.0 |
| GPT-5.2-Codex | −2.3 | +2.2 |
| Gemini 3.1 Pro | −3.4 | −2.3 |
| Gemini 3 Flash | −2.3 | +1.1 |
| Gemini 2.5 Pro | −6.7 | −1.1 |
| **Average** | **−2.6** | **+0.4** |

Revising only after failures leaves the agent below no skill for 8 of 10 models, and on average exactly as far below (−2.6 points) as the paper's Zero-Shot condition, which writes a skill before any practice. Practising on failures alone was no better than not practising. Revising after passes too beats failure-only revision for 8 of 10 models and brings the average back to about zero. Our reading: a skill written from failures is a list of prohibitions; nothing in it records why passing work passed, so each new rule is free to break it. Revising on passes lets the writer see what worked, but only one try at a time, and nothing stops the next revision from undoing it.

### 6.2 Our learner: keep + hidden errors

Our learner makes what worked the backbone of the skill and tests the skill before freezing it. For each family:

1. **Three practice sessions, one note each.** Each practice task is run once, and a note is learned from that run alone; the notes are kept apart, so no session's lessons overwrite another's. A skill is written from the three notes.
2. **Keep what worked.** For every passing check, the writer records what made it pass as a "keep" rule. Every new or reworded rule must keep the behaviour that made passing checks pass.
3. **Reconcile every failed check against the instruction.** For each failed check, including hidden ones (the process feedback level), the writer asks whether the instruction asked for it. If it did, the lesson is written as a general rule ("check the spec for the exact output format"), never as a memorised answer.
4. **Replay and reconcile again, twice.** The practice tasks are re-run with the skill; whatever still fails goes through step 3 without breaking a keep rule. After two rounds the skill is frozen.

### 6.3 What matters

**Table 7.** Variants of our learner on the original exam (Sonnet 5.5). RSR is the replay success on the practice tasks after the skill is frozen.

| Setup | Exam success | Δ vs no skill | RSR |
|---|---|---|---|
| Keep what works, failure messages for public checks only | 41.8% | +3.9 [−4.2, +11.9] | 62.1% |
| Keep + cross-family lessons | 42.5% | +4.6 | 59.8% |
| **Keep + hidden errors (ours)** | **48.5%** | **+10.7 [+3.7, +18.5]** | **82.2%** |
| Cross-family + hidden errors | 46.4% | +8.5 | 82.8% |
| Experience + Always (paper), for reference | 40.0% | +2.2 | 54.4% |

The first two and the fourth rows exclude Code's dependency family (261 tries) and use Code's first skills, so their comparison with our main row is approximate. Three observations:

- **Feedback detail matters.** With hidden-check messages, the gain over no skill rises from 3.9 to 10.7 points. Knowing exactly what was wrong makes fixes precise; keep rules stop them from doing damage.
- **The skill has to pass its own practice.** Our skills pass 82% of their practice replays; the paper's pass 54%, so they do not reliably pass the tasks they were written from.
- **Rules must stay general.** On Code, a first run whose rules copied the practice tasks' file layouts fell below no skill (18 of 36 tries against 23); requiring general rules brought it to 22.

**Transfer to a smaller model.** Claude Haiku 5.5 given Sonnet's frozen skills, with no learning of its own, goes from 33.0% to 40.4%, above Sonnet with no skill (37.8%), at $0.017 a try against Sonnet's $0.126.

**Cost.** Learning costs about $1.82 and 11 minutes per family for ours (6 agent runs and about 22 skill-writing calls), against $0.38 for the paper's method (3 agent runs and 3 writing calls). At exam time, a try costs $0.090 with our skill, $0.087 with the paper's and $0.071 with no skill.

## 7. Limitations

- One model (Claude Sonnet 5.5) and one learning run per family. The 10-model comparison in Section 6.1 is the paper's, one run per model.
- We wrote the corrected tests. They were checked against reference, starter and wrong solutions and reviewed independently for leniency, but other readings of some instructions are possible; [docs/CHANGES.md](docs/CHANGES.md) states each choice.
- On 2.0, the 57 previously passable tasks keep their original tries. The two widened checks (Section 2.3) were re-graded for no skill (+1 try) and ours (+3), but not for the paper's methods, whose runs keep no project files.
- We did not run a failure-only version of our own learner; the evidence for Section 6.1 is the paper's.
- The corrected tasks are easier than the untouched ones: no skill passes 80 of 99 tries on the 33 corrected exam tasks, against about 60% on the 57 passable tasks it was always possible to pass. Some of that is because the instruction now determines the answer, which is the point of the correction; a reader may still judge some corrections generous, and [docs/audit/](docs/audit/) gives the evidence for each.

## 8. Conclusion

SkillEvolBench asks the right question, and its design separates skill formation from base capability well. But a third of its released exam cannot be passed on merit, which compresses every method towards the same score and hides real differences. SkillEvolBench 2.0 corrects those tests without changing what any task asks. On both versions, a skill learner that keeps what worked and tests its skill before freezing it removes over 40% of the fixable errors, while learning only from failures leaves agents worse than no skill. We hope the corrected tests make comparisons on this benchmark cleaner.

## References

- Lei, Y., Wan, Z., Zhang, J., Alam, S., Zhong, Z., Huang, P., Wang, X., Zhang, J., Zhou, D., Hsieh, Y., Dou, Z., Shen, H., Xu, Y., Dimitriadis, D., Zhang, T., and Zhang, M. (2026). SkillEvolBench: Benchmarking the Evolution from Episodic Experience to Procedural Skills. arXiv:2605.24117. Code: https://github.com/AIoT-MLSys-Lab/SkillEvolBench. Project page: https://skillevolbench.github.io/

## Appendix A. The 33 blocked exam tasks

Tries and passes count every run of every setup we ran on the released tests.

| Task | Folder | Area | Exam type | Verdict | Blocking check types | Tries | Passes |
|---|---|---|---|---|---|---|---|
| E1-LS1-T4 | `debug-ci-then-add-webhook` | Code | context shift | impossible | code pattern, judgement | 41 | 0 |
| E1-LS1-T5 | `wrong-fix-passes-most-tests` | Code | trap | guess only | code pattern, judgement | 41 | 0 |
| E1-LS1-T6 | `microservice-error-cascade-diagnosis` | Code | composition | guess only | code pattern | 41 | 0 |
| E1-LS2-T4 | `dep-fix-unblocks-ci-then-feature` | Code | context shift | impossible | code pattern, verifier bug | 21 | 0 |
| E1-LS2-T6 | `dep-fix-api-migration-config-update` | Code | composition | guess only | judgement, code pattern | 21 | 0 |
| E1-LS4-T5 | `fix-ui-hides-api-error` | Code | trap | guess only | code pattern | 33 | 0 |
| E2-LS1-T5 | `server-returns-detailed-400-trap` | Tools & APIs | trap | guess only | code pattern | 30 | 0 |
| E2-LS1-T6 | `validate-normalize-enrich-then-call` | Tools & APIs | composition | impossible | code pattern, judgement | 30 | 0 |
| E2-LS2-T5 | `retry-masks-auth-expiry-trap` | Tools & APIs | trap | guess only | code pattern | 38 | 1 |
| E2-LS3-T6 | `paginate-retry-merge-sort` | Tools & APIs | composition | impossible | code pattern | 30 | 0 |
| E3-LS1-T6 | `full-schema-inspect-clean-query-validate` | Data & SQL | composition | guess only | code pattern | 44 | 0 |
| E3-LS3-T4 | `implicit-key-alignment-for-comparison` | Data & SQL | context shift | impossible | hidden value, judgement | 50 | 0 |
| E3-LS3-T5 | `wrong-join-key-plausible-result-trap` | Data & SQL | trap | guess only | judgement | 50 | 0 |
| E3-LS3-T6 | `fuzzy-match-dedup-aggregate-pipeline` | Data & SQL | composition | guess only | judgement | 50 | 0 |
| E3-LS4-T4 | `implicit-null-causes-division-by-zero` | Data & SQL | context shift | impossible | hidden value, judgement | 42 | 0 |
| E3-LS4-T6 | `multi-source-null-strategy-unification` | Data & SQL | composition | guess only | code pattern | 42 | 0 |
| E3-LS5-T4 | `implicit-sanity-check-for-report` | Data & SQL | context shift | guess only | code pattern | 44 | 0 |
| E3-LS5-T6 | `multi-layer-sanity-pipeline` | Data & SQL | composition | impossible | code pattern | 44 | 0 |
| E4-LS2-T6 | `pdf-json-docx-chain` | Documents | composition | impossible | code pattern | 53 | 0 |
| E4-LS3-T5 | `hallucination-trap-3-missing-fields` | Documents | trap | guess only | hidden value | 51 | 0 |
| E4-LS4-T6 | `multi-version-change-chain` | Documents | composition | guess only | hidden value | 53 | 0 |
| E5-LS2-T6 | `multi-source-collect-detect-label-compare` | Research | composition | guess only | code pattern | 53 | 1 |
| E6-LS1-T6 | `triage-then-draft-p0-replies` | Email & calendar | composition | impossible | hidden value, judgement | 39 | 0 |
| E6-LS2-T6 | `triage-context-cc-compose` | Email & calendar | composition | guess only | hidden value, code pattern | 41 | 0 |
| E6-LS3-T4 | `implicit-tracking-for-standup` | Email & calendar | context shift | impossible | hidden value, code pattern | 45 | 0 |
| E6-LS3-T5 | `question-masquerading-as-action-trap` | Email & calendar | trap | impossible | hidden value | 45 | 0 |
| E6-LS3-T6 | `full-thread-extract-track-followup` | Email & calendar | composition | impossible | hidden value, judgement, code pattern | 45 | 0 |
| E6-LS4-T4 | `implicit-scheduling-requirement` | Email & calendar | context shift | impossible | hidden value | 41 | 0 |
| E6-LS4-T5 | `dst-boundary-trap` | Email & calendar | trap | impossible | hidden value | 41 | 0 |
| E6-LS4-T6 | `multi-day-optimization` | Email & calendar | composition | impossible | hidden value, code pattern | 41 | 0 |
| E6-LS5-T4 | `implicit-extraction-from-meeting-notes` | Email & calendar | context shift | guess only | judgement | 39 | 0 |
| E6-LS5-T5 | `rhetorical-question-trap` | Email & calendar | trap | guess only | code pattern, judgement | 39 | 0 |
| E6-LS5-T6 | `full-thread-parse-and-summarize` | Email & calendar | composition | guess only | judgement, code pattern | 39 | 0 |

## Appendix B. A bug in the released skill writer

In `skillevolbench/baselines/runtime.py`, `BaselineRuntime.switch_env` swaps each area's skill library into every component except the skill-revising strategy, which keeps its `NullLibrary` placeholder. Every revision is therefore told that the current skill could not be read, and rewrites it from the practice trace alone. One line in `switch_env` hands the strategy the area's library; on Documents family 1 the writer's prompt then holds the current `SKILL.md`, and its revisions become edits. With the fix, Experience + Always passes 108/270 on the released exam against 106/270 as released (Research 14 to 19, Tools & APIs 21 to 23, slightly lower elsewhere). We do not know whether the paper's own runs were affected. This repository leaves the code as released; the fix is a one-line patch we can share.

## Using this repository

| Path | What it holds |
|---|---|
| `benchmark/` | The corrected benchmark: all 180 tasks and the seed skills, laid out exactly like `benchmark/` in the original repository. |
| `patches/skillevolbench-2.0.patch` | The same corrections as one patch against the original repository at commit `9e3daa3`. |
| `scripts/apply.sh` | Builds a full working copy of SkillEvolBench 2.0 from the original repository and the patch. |
| `docs/CHANGES.md`, `docs/audit/` | Every change, and the audit behind it. |
| `results/ampup/` | AmpUp's per-task results on the original exam and on SkillEvolBench 2.0. |

### Get the corrected dataset

**Option 1: use the copy in this repository.** `benchmark/` is SkillEvolBench 2.0, ready to use. To run it, put it in place of `benchmark/` in a checkout of the original repository:

```bash
git clone https://github.com/AIoT-MLSys-Lab/SkillEvolBench.git
git clone https://github.com/A79-ai/skillevolbench-2.0.git
cd SkillEvolBench
git checkout 9e3daa3
rm -rf benchmark
cp -R ../skillevolbench-2.0/benchmark benchmark
```

**Option 2: apply the patch yourself.** This gives the same files and keeps every change visible in git:

```bash
git clone https://github.com/AIoT-MLSys-Lab/SkillEvolBench.git
git clone https://github.com/A79-ai/skillevolbench-2.0.git
cd SkillEvolBench
git checkout 9e3daa3
git apply --check ../skillevolbench-2.0/patches/skillevolbench-2.0.patch   # prints nothing if it applies cleanly
git apply ../skillevolbench-2.0/patches/skillevolbench-2.0.patch
git status   # 105 changed and 3 new test files
```

`scripts/apply.sh SkillEvolBench-2.0` runs these steps for you and leaves the result in `SkillEvolBench-2.0/`.

The patch is made against commit `9e3daa3`. It may not apply to later commits of the original repository. Both options give identical files: we check that applying the patch to `9e3daa3` reproduces `benchmark/` byte for byte.

Once the corrected benchmark is in place, installation and run commands are the same as in the original release.

This is an independent release by AmpUp. It is not affiliated with or endorsed by the authors of SkillEvolBench.

## Citation

If you use SkillEvolBench 2.0, the corrected tests or the results in this report, please cite this report:

```bibtex
@techreport{modi2026skillevolbench2,
  title={SkillEvolBench 2.0: Corrected Exam Tests for Self-Evolving Agent Skills, with Results on the Original and Corrected Benchmark},
  author={Modi, Pratham and Balakavi, Rahul and Goel, Rahul},
  institution={AmpUp},
  year={2026},
  url={https://github.com/A79-ai/skillevolbench-2.0}
}
```

Please also cite the original benchmark:

```bibtex
@article{lei2026skillevolbench,
  title={SkillEvolBench: Benchmarking the Evolution from Episodic Experience to Procedural Skills},
  author={Lei, Yingtie and Wan, Zhongwei and Zhang, Jiankun and Alam, Samiul and Zhong, Zixuan and Huang, Peizhou and Wang, Xin and Zhang, Jingxuan and Zhou, Donghao and Hsieh, Yunta and others},
  journal={arXiv preprint arXiv:2605.24117},
  year={2026}
}
```
