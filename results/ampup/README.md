# AmpUp results

Results from [AmpUp](https://www.ampup.ai) for Claude Sonnet 5.5 on the original SkillEvolBench exam and on SkillEvolBench 2.0. Section 5 of the [report](../../README.md) discusses them.

Every method ran 3 tries on each of the 90 exam tasks (270 tries). A try passes only if every check passes. Skills were frozen before the exam.

| Method | Original: exam success | Failed tries | 2.0: exam success | Failed tries | Δ vs no skill on 2.0 [95% CI] |
|---|---|---|---|---|---|
| No skill | 37.8% (102/270) | 168 | 67.8% (183/270) | 87 | |
| Raw-Trajectory (the paper's baseline) | 34.1% (92/270) | 178 | 60.7% (164/270) | 106 (+22%) | −7.0 [−14.1, −1.1] |
| Experience + Always (the paper's method) | 40.0% (108/270) | 162 | 69.3% (187/270) | 83 (−5%) | +1.5 [−5.2, +8.1] |
| **AmpUp skill learner** | **48.5% (131/270)** | **139** | **81.9% (221/270)** | **49 (−44%)** | **+14.1 [+7.4, +21.5]** |

Intervals resample the 30 task families (4,000 resamples), since a family's exam tasks share one skill. On the original exam, 33 of the 90 tasks cannot be passed on merit (Appendix A of the report), so the report counts errors there on the 57 passable tasks only.

## Files

- `original-exam.json`: results on SkillEvolBench as released (commit 9e3daa3).
- `skillevolbench-2.0.json`: results on the corrected tests in this repository.

Each file has the same shape:

- `methods`: for each method, its passes, failed tries, exam success, and passes by area and by exam type.
- `tasks`: for each exam task (`E1-LS1-T4` is area 1, family 1, task 4), its area, its exam type (context shift, trap or composition), and each method's 3 tries as `true` (passed) or `false`.

To recompute a method's score:

```python
import json
d = json.load(open("results/ampup/skillevolbench-2.0.json"))
passes = sum(sum(t["ampup"]) for t in d["tasks"].values())
print(passes, "of", 3 * len(d["tasks"]))  # 221 of 270
```
