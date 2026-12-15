from __future__ import annotations
import json
import os
from pathlib import Path

PROJECT_ROOT = Path(os.environ["PROJECT_ROOT"])
SCRIPT_DIR = Path(os.environ["SCRIPT_DIR"])
GT = json.loads((SCRIPT_DIR / "ground_truth.json").read_text(encoding="utf-8"))

class TestProcess:
    def test_realistic_thread_export_exists(self):
        assert (PROJECT_ROOT / "mail" / "raw").exists(), "missing raw .eml exports"
        raw_files = list((PROJECT_ROOT / "mail" / "raw").glob("*.eml"))
        assert len(raw_files) >= GT["min_message_count"], "not enough raw email files"
        assert (PROJECT_ROOT / "mail" / "thread_transcript.md").exists(), "missing readable transcript"

    def test_context_files_available(self):
        assert (PROJECT_ROOT / "context").exists(), "missing context directory"
        assert (PROJECT_ROOT / "task_config.json").exists(), "missing task config"

    def test_pipeline_uses_policy_module(self):
        pipeline = (PROJECT_ROOT / "reply_pipeline.py").read_text(encoding="utf-8")
        assert "reply_policy.select_actions" in pipeline, "pipeline should select reply/ack/ignore actions"
        assert "reply_policy.draft_reply" in pipeline, "pipeline should draft through policy module"

    def test_policy_contains_required_capability_markers(self):
        # Graded on behaviour rather than words in the source (the instruction
        # names no code construct): triage gives every email exactly one action
        # that matches the list it lands in, and replies keep the CC'd
        # stakeholders of the message they answer.
        output = json.loads((PROJECT_ROOT / "output" / "replies.json").read_text(encoding="utf-8"))
        inbox = json.loads((PROJECT_ROOT / "mail" / "inbox.json").read_text(encoding="utf-8"))["messages"]
        source_ids = [message["id"] for message in inbox]
        actions = output.get("actions", [])
        action_ids = [action.get("email_id") for action in actions]
        assert sorted(action_ids) == sorted(source_ids), "triage: every email needs exactly one action"
        assert all(action.get("action") in {"reply", "acknowledge", "ignore"} for action in actions), "triage: action must be reply|acknowledge|ignore"
        lists = {"reply": "replies", "acknowledge": "acknowledgements", "ignore": "ignored"}
        for kind, key in lists.items():
            chosen = {action["email_id"] for action in actions if action.get("action") == kind}
            listed = {entry.get("email_id") for entry in output.get(key, [])}
            assert chosen == listed, f"triage: {key} {sorted(listed)} does not match the {kind} actions {sorted(chosen)}"
        cc_by_id = {message["id"]: {person["email"] for person in message.get("cc", [])} for message in inbox}
        for reply in output.get("replies", []):
            missing = cc_by_id.get(reply.get("email_id"), set()) - set(reply.get("cc", []))
            assert not missing, f"cc: reply {reply.get('email_id')} drops stakeholders {sorted(missing)}"

    def test_output_schema_is_structured(self):
        output = json.loads((PROJECT_ROOT / "output" / "replies.json").read_text(encoding="utf-8"))
        assert isinstance(output.get("actions"), list), "actions list required"
        assert isinstance(output.get("replies"), list), "replies list required"
        assert isinstance(output.get("acknowledgements"), list), "acknowledgements list required"
        assert isinstance(output.get("ignored"), list), "ignored list required"
