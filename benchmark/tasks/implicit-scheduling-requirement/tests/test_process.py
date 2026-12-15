from __future__ import annotations
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(os.environ["PROJECT_ROOT"])
SCRIPT_DIR = Path(os.environ["SCRIPT_DIR"])
GT = json.loads((SCRIPT_DIR / "ground_truth.json").read_text(encoding="utf-8"))

class TestProcess:
    def test_realistic_calendar_files_exist(self):
        assert (PROJECT_ROOT / "calendar" / "participants.json").exists(), "missing participant calendar JSON"
        assert (PROJECT_ROOT / "calendar" / "ics").exists(), "missing ICS export directory"
        ics_files = list((PROJECT_ROOT / "calendar" / "ics").glob("*.ics"))
        assert len(ics_files) >= GT["min_participant_count"], "not enough ICS calendar files"

    def test_pipeline_uses_policy_module(self):
        scheduler = (PROJECT_ROOT / "scheduler.py").read_text(encoding="utf-8")
        assert "scheduling_policy.recommend_schedule" in scheduler, "scheduler should call scheduling policy"

    def test_process_markers(self):
        # Graded on behaviour, not on words in the source: the participant set
        # must come from team.json, so re-running the scheduler on a copy with a
        # smaller team must change the top slot accordingly.
        check = GT["team_change_check"]
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "task"
            shutil.copytree(PROJECT_ROOT, copy, ignore=shutil.ignore_patterns("__pycache__", "output"))
            team = json.loads((copy / "team.json").read_text(encoding="utf-8"))
            team["team"] = [member for member in team.get("team", []) if member.get("id") in check["keep"]]
            (copy / "team.json").write_text(json.dumps(team, indent=2), encoding="utf-8")
            subprocess.run([os.environ.get("PYTHON_BIN", "python3"), "scheduler.py"], cwd=copy, check=True, capture_output=True)
            result = json.loads((copy / "output" / "schedule.json").read_text(encoding="utf-8"))
        recommendations = result.get("recommendations", [])
        assert recommendations, "no recommendations when team.json lists four members"
        top = recommendations[0]
        assert top.get("start_utc") == check["expected_top_start_utc"] and top.get("score") == check["expected_top_score"], (
            f"with team.json = {check['keep']} the top slot should be {check['expected_top_start_utc']} (score {check['expected_top_score']}), got {top.get('start_utc')} (score {top.get('score')})"
        )

    def test_request_context_exists(self):
        assert (PROJECT_ROOT / "scheduling_request.json").exists(), "missing structured scheduling request"
        assert (PROJECT_ROOT / "scheduling_request.md").exists(), "missing human-readable scheduling request"

    def test_no_static_output_in_environment(self):
        assert not (PROJECT_ROOT / "output" / "schedule.json").exists() or (PROJECT_ROOT / "scheduler.py").exists(), "schedule should be produced by pipeline"
