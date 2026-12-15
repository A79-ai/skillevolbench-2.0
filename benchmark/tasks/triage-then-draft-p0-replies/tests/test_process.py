from __future__ import annotations
import json
import os
import re
from pathlib import Path

PROJECT_ROOT = Path(os.environ["PROJECT_ROOT"])
SCRIPT_DIR = Path(os.environ["SCRIPT_DIR"])
GT = json.loads((SCRIPT_DIR / "ground_truth.json").read_text(encoding="utf-8"))

class TestProcess:
    def test_realistic_mail_fixture_set_exists(self):
        assert (PROJECT_ROOT / "mail" / "messages.json").exists(), "missing structured mailbox export"
        raw_files = list((PROJECT_ROOT / "mail" / "raw").glob("*.eml"))
        assert len(raw_files) >= GT["min_message_count"], "raw .eml export is incomplete"
        assert (PROJECT_ROOT / "mail" / "mailbox.mbox").exists(), "missing mbox export"

    def test_context_files_are_available(self):
        assert (PROJECT_ROOT / "contacts" / "sender_directory.json").exists(), "missing sender directory"
        assert (PROJECT_ROOT / "contacts" / "org_chart.json").exists(), "missing org chart"
        assert (PROJECT_ROOT / "calendar" / "today.json").exists(), "missing calendar context"

    def test_pipeline_not_static_output_only(self):
        pipeline = (PROJECT_ROOT / "triage_pipeline.py").read_text(encoding="utf-8")
        assert "priority_rules.classify_message" in pipeline, "pipeline should call classification policy"
        assert "output/triage.json" not in (PROJECT_ROOT / "priority_rules.py").read_text(encoding="utf-8"), "policy should not directly write final output"

    def test_reason_and_summary_contract(self):
        output = json.loads((PROJECT_ROOT / "output" / "triage.json").read_text(encoding="utf-8"))
        assert "summary" in output and "counts" in output["summary"], "summary counts required"
        assert all(item.get("reason") for item in output.get("items", [])), "each item needs reason"

    def test_capability_markers_for_advanced_cases(self):
        # Graded on the pipeline's output, not on words in its source: the
        # instruction asks for P0-only replies that reference thread context and
        # include an ETA; it names no code construct.
        output = json.loads((PROJECT_ROOT / "output" / "triage.json").read_text(encoding="utf-8"))
        p0 = {item.get("id") for item in output.get("items", []) if item.get("priority") == "P0"}
        drafts = {draft.get("email_id"): draft for draft in output.get("drafts", [])}
        assert set(drafts) == p0, f"P0 reply: drafts {sorted(drafts)} should be exactly the output's own P0 items {sorted(p0)}"
        eta = re.compile(
            r"\b\d{1,2}:\d{2}\b"
            r"|\b\d{1,2}\s?(?:a\.?m\.?|p\.?m\.?)(?![a-z])"
            r"|\b(?:within|in|under)\s+(?:the\s+next\s+)?(?:\d+|an?|one|two|three|four|five|ten|fifteen|twenty|thirty|forty-five|sixty|half an?)\s?-?\s?(?:min(?:ute)?s?|hours?|hrs?)\b"
            r"|\b(?:by|before)\s+(?:noon|midday|(?:the\s+)?end of (?:the\s+)?(?:day|business day)|eod|cob|close of business|tonight|tomorrow)\b"
        )
        for mid, draft in drafts.items():
            body = draft.get("body", "").lower()
            assert eta.search(body), f"ETA: draft for {mid} gives no concrete time or window"
            facts = GT.get("thread_context_facts", {}).get(mid)
            if facts:
                assert any(re.search(fact, body) for fact in facts), f"thread context: draft for {mid} cites nothing from mail/thread_context.md"
