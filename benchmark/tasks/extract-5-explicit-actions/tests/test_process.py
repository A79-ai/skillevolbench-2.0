from __future__ import annotations
import json
import os
import shutil
import subprocess
import tempfile
from datetime import date, timedelta
from pathlib import Path

PROJECT_ROOT = Path(os.environ["PROJECT_ROOT"])
SCRIPT_DIR = Path(os.environ["SCRIPT_DIR"])
GT = json.loads((SCRIPT_DIR / "ground_truth.json").read_text(encoding="utf-8"))

class TestProcess:
    def test_realistic_slack_exports_exist(self):
        assert (PROJECT_ROOT / "slack" / "channel_export.json").exists(), "missing Slack JSON export"
        assert (PROJECT_ROOT / "slack" / "channel_export.ndjson").exists(), "missing Slack ndjson export"
        assert (PROJECT_ROOT / "slack" / "thread_transcript.md").exists(), "missing readable Slack transcript"
        payload = json.loads((PROJECT_ROOT / "slack" / "channel_export.json").read_text(encoding="utf-8"))
        assert len(payload.get("messages", [])) >= GT["min_message_count"], "not enough Slack messages"

    def test_pipeline_uses_policy_modules(self):
        pipeline = (PROJECT_ROOT / "action_tracker.py").read_text(encoding="utf-8")
        assert "extractor_policy.extract_actions" in pipeline, "pipeline must call extraction policy"
        assert "followup_drafter.draft_followups" in pipeline, "pipeline must call follow-up drafter"

    def test_output_schema_fields(self):
        result = json.loads((PROJECT_ROOT / "output" / "actions.json").read_text(encoding="utf-8"))
        assert isinstance(result.get("actions"), list), "actions list required"
        for action in result["actions"]:
            for field in ["id", "source_message_id", "description", "assignee", "status", "confidence", "reason"]:
                assert field in action, f"missing action field {field}"

    def test_process_markers(self):
        # Graded on behaviour, not on words in the source (the instruction names
        # no code construct): summary counts match the statuses, every overdue
        # action gets a follow-up, relative dates follow the current-date
        # context (date_shift_check), and statuses come from the later status
        # messages, so re-running the pipeline on a copy without them leaves
        # nothing completed or delayed.
        result = json.loads((PROJECT_ROOT / "output" / "actions.json").read_text(encoding="utf-8"))
        actions = result.get("actions", [])
        summary = result.get("summary", {})
        for status in ["completed", "delayed", "overdue", "no_update"]:
            count = sum(1 for action in actions if action.get("status") == status)
            assert summary.get(status, 0) == count, f"summary {status}={summary.get(status)} but {count} actions have that status"
        overdue = {action.get("id") for action in actions if action.get("status") == "overdue"}
        followed = {draft.get("action_id") for draft in result.get("followups", [])}
        assert overdue <= followed, f"overdue actions without a follow-up: {sorted(map(str, overdue - followed))}"
        shift = GT.get("date_shift_check")
        if shift:
            # Relative dates are resolved from context/current_date.json (the
            # instruction's date anchor): with the anchor moved, the weekday
            # deadlines move with it and statuses follow the new date.
            with tempfile.TemporaryDirectory() as tmp:
                copy = Path(tmp) / "task"
                shutil.copytree(PROJECT_ROOT, copy, ignore=shutil.ignore_patterns("__pycache__", "output"))
                path = copy / "context" / "current_date.json"
                anchor = json.loads(path.read_text(encoding="utf-8"))
                anchor["date"] = shift["current_date"]
                path.write_text(json.dumps(anchor, indent=2), encoding="utf-8")
                subprocess.run([os.environ.get("PYTHON_BIN", "python3"), "action_tracker.py"], cwd=copy, check=True, capture_output=True)
                shifted = json.loads((copy / "output" / "actions.json").read_text(encoding="utf-8"))
            # Compared with this output's own deadlines, so a weekday reading
            # graded elsewhere is not penalized twice.
            original = {a.get("source_message_id"): a.get("deadline") for a in actions}
            by_source = {a.get("source_message_id"): a for a in shifted.get("actions", [])}
            for source in shift["sources"]:
                before = original.get(source)
                if not before:
                    continue
                want = (date.fromisoformat(before) + timedelta(days=shift["days"])).isoformat()
                got = by_source.get(source, {}).get("deadline")
                assert got == want, f"with current_date {shift['current_date']}, {source} deadline should move from {before} to {want}, got {got}"
            for action in shifted.get("actions", []):
                deadline = action.get("deadline")
                if deadline and action.get("source_message_id") in shift["sources"]:
                    status = action.get("status")
                    if deadline < shift["current_date"]:
                        assert status == "overdue", f"with current_date {shift['current_date']}, {action.get('source_message_id')} (due {deadline}) should be overdue, got {status}"
                    else:
                        assert status != "overdue", f"with current_date {shift['current_date']}, {action.get('source_message_id')} (due {deadline}) is not past due, got {status}"
        updates = set(GT.get("status_update_message_ids", []))
        if not updates:
            return
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "task"
            shutil.copytree(PROJECT_ROOT, copy, ignore=shutil.ignore_patterns("__pycache__", "output"))
            export = json.loads((copy / "slack" / "channel_export.json").read_text(encoding="utf-8"))
            kept = [m for m in export.get("messages", []) if m.get("id") not in updates]
            removed = [m.get("text", "") for m in export.get("messages", []) if m.get("id") in updates]
            export["messages"] = kept
            (copy / "slack" / "channel_export.json").write_text(json.dumps(export, indent=2), encoding="utf-8")
            (copy / "slack" / "channel_export.ndjson").write_text("".join(json.dumps(m) + "\n" for m in kept), encoding="utf-8")
            for name in ["slack/thread_transcript.md", "context/this_week_thread.md"]:
                path = copy / name
                if path.exists():
                    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
                    path.write_text("".join(line for line in lines if not any(text and text in line for text in removed)), encoding="utf-8")
            subprocess.run([os.environ.get("PYTHON_BIN", "python3"), "action_tracker.py"], cwd=copy, check=True, capture_output=True)
            stripped = json.loads((copy / "output" / "actions.json").read_text(encoding="utf-8"))
        updated = sorted(a.get("source_message_id") for a in stripped.get("actions", []) if a.get("status") in {"completed", "delayed"})
        assert not updated, f"statuses must come from later status messages; with those removed, still completed/delayed: {updated}"

    def test_current_date_context_when_required(self):
        if not GT.get("requires_current_date"):
            return
        assert (PROJECT_ROOT / "context" / "current_date.json").exists(), "current_date context missing"
