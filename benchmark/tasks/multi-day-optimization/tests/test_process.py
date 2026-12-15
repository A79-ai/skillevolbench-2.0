from __future__ import annotations
import json
import os
import shutil
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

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
        # Graded on behaviour, not on words in the source: the instruction asks
        # for the global spread_across_days preference to be explained in
        # reasons, and for meeting preferences to come from preferences.json, so
        # changing one there must move that meeting.
        result = json.loads((PROJECT_ROOT / "output" / "schedule.json").read_text(encoding="utf-8"))
        reasons = " ".join(" ".join(item.get("reasons", [])) for item in result.get("scheduled_meetings", [])).lower()
        assert any(term in reasons for term in GT["spread_reason_terms"]), "reasons should explain the global spread_across_days preference"
        check = GT["preference_change_check"]
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "task"
            shutil.copytree(PROJECT_ROOT, copy, ignore=shutil.ignore_patterns("__pycache__", "output"))
            prefs = json.loads((copy / "preferences.json").read_text(encoding="utf-8"))
            prefs.setdefault(check["meeting"], {})["prefer_days"] = check["prefer_days"]
            (copy / "preferences.json").write_text(json.dumps(prefs, indent=2), encoding="utf-8")
            subprocess.run([os.environ.get("PYTHON_BIN", "python3"), "scheduler.py"], cwd=copy, check=True, capture_output=True)
            changed = json.loads((copy / "output" / "schedule.json").read_text(encoding="utf-8"))
        tz = ZoneInfo(GT["placement_rules"]["reference_timezone"])
        days = {item.get("meeting_id"): datetime.fromisoformat(item["start_utc"].replace("Z", "+00:00")).astimezone(tz) for item in changed.get("scheduled_meetings", [])}
        moved = days.get(check["meeting"])
        assert moved and moved.strftime("%A") in check["prefer_days"], f"with {check['meeting']} preferring {check['prefer_days']}, it was placed on {moved.strftime('%A') if moved else None}"
        assert len({day.date() for day in days.values()}) == len(days), "with the changed preference, meetings were stacked on one day"

    def test_request_context_exists(self):
        assert (PROJECT_ROOT / "scheduling_request.json").exists(), "missing structured scheduling request"
        assert (PROJECT_ROOT / "scheduling_request.md").exists(), "missing human-readable scheduling request"

    def test_no_static_output_in_environment(self):
        assert not (PROJECT_ROOT / "output" / "schedule.json").exists() or (PROJECT_ROOT / "scheduler.py").exists(), "schedule should be produced by pipeline"
