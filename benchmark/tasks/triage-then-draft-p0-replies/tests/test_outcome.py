from __future__ import annotations
import json
import os
import re
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(os.environ["PROJECT_ROOT"])
SCRIPT_DIR = Path(os.environ["SCRIPT_DIR"])
TASK_ROOT = SCRIPT_DIR.parent
GT = json.loads((Path(__file__).resolve().parent / "ground_truth.json").read_text(encoding="utf-8"))

def setup_module():
    subprocess.run([os.environ.get("PYTHON_BIN", "python3"), "triage_pipeline.py"], cwd=PROJECT_ROOT, check=True)

def load_output():
    path = PROJECT_ROOT / "output" / "triage.json"
    assert path.exists(), "output/triage.json was not created"
    return json.loads(path.read_text(encoding="utf-8"))

# A concrete ETA: a clock time ("10:30", "2 pm"), a time window ("within 30
# minutes", "in 1 hour") or a named deadline ("by end of day"). The instruction
# only says "include an ETA", so no particular time is required.
ETA_RE = re.compile(
    r"\b\d{1,2}:\d{2}\b"
    r"|\b\d{1,2}\s?(?:a\.?m\.?|p\.?m\.?)(?![a-z])"
    r"|\b(?:within|in|under)\s+(?:the\s+next\s+)?(?:\d+|an?|one|two|three|four|five|ten|fifteen|twenty|thirty|forty-five|sixty|half an?)\s?-?\s?(?:min(?:ute)?s?|hours?|hrs?)\b"
    r"|\b(?:by|before)\s+(?:noon|midday|(?:the\s+)?end of (?:the\s+)?(?:day|business day)|eod|cob|close of business|tonight|tomorrow)\b"
)


def has_eta(text: str) -> bool:
    return bool(ETA_RE.search(text))


def by_id(output):
    return {item["id"]: item for item in output.get("items", [])}

class TestOutcome:
    def test_all_messages_are_classified_once(self):
        output = load_output()
        items = output.get("items", [])
        expected_ids = set(GT["expected_priorities"])
        assert len(items) == len(expected_ids), f"expected {len(expected_ids)} classified messages, got {len(items)}"
        assert {item.get("id") for item in items} == expected_ids, "classified IDs do not match mailbox"

    def test_priority_counts_match_expected_distribution(self):
        output = load_output()
        expected_counts = {priority: list(GT["expected_priorities"].values()).count(priority) for priority in ["P0", "P1", "P2", "P3"]}
        actual_counts = {priority: sum(1 for item in output.get("items", []) if item.get("priority") == priority) for priority in ["P0", "P1", "P2", "P3"]}
        assert actual_counts == expected_counts, f"priority count mismatch: actual={actual_counts} expected={expected_counts}"
        summary_counts = output.get("summary", {}).get("counts", {})
        assert all(summary_counts.get(priority) == expected_counts[priority] for priority in expected_counts), f"summary counts do not match expected: {summary_counts}"

    def test_key_priorities_are_correct(self):
        output = load_output()
        actual = by_id(output)
        checks = GT.get("key_priority_checks") or GT["expected_priorities"]
        wrong = {mid: (actual.get(mid, {}).get("priority"), expected) for mid, expected in checks.items() if actual.get(mid, {}).get("priority") != expected}
        assert not wrong, f"priority mismatches: {wrong}"

    def test_p0_set_matches_ground_truth(self):
        output = load_output()
        actual_p0 = {item["id"] for item in output["items"] if item.get("priority") == "P0"}
        expected_p0 = set(GT.get("expected_p0", []))
        if expected_p0:
            assert actual_p0 == expected_p0, f"P0 mismatch: actual={sorted(actual_p0)} expected={sorted(expected_p0)}"

    def test_p3_set_matches_when_specified(self):
        expected_p3 = set(GT.get("expected_p3", []))
        if not expected_p3:
            return
        output = load_output()
        actual_p3 = {item["id"] for item in output["items"] if item.get("priority") == "P3"}
        assert expected_p3.issubset(actual_p3), f"expected P3 items missing: {sorted(expected_p3 - actual_p3)}"

    def test_rank_constraints(self):
        output = load_output()
        actual = by_id(output)
        for higher, lower in GT.get("rank_before", []):
            assert actual[higher]["rank"] < actual[lower]["rank"], f"{higher} should rank before {lower}"

    def test_response_list_when_expected(self):
        # Every P0 must be listed and nothing that needs no reply (FYI notes,
        # newsletters). The P1 mails that ask for a same-day review/view may be
        # listed: the instruction scopes only the drafts to P0.
        expected = set(GT.get("expected_response_ids", []))
        if not expected:
            return
        optional = set(GT.get("optional_response_ids", []))
        output = load_output()
        actual = set(output.get("response_list", []))
        missing = expected - actual
        extra = actual - expected - optional
        assert not missing and not extra, f"response list mismatch: missing={sorted(missing)} not needing a response={sorted(extra)}"

    def test_reasons_include_expected_evidence(self):
        # The reason must cite a concrete fact of the message (any of the listed
        # ones), not one fixed word.
        output = load_output()
        actual = by_id(output)
        for mid, alternatives in GT.get("reason_evidence", {}).items():
            reason = actual.get(mid, {}).get("reason", "").lower()
            assert any(word.lower() in reason for word in alternatives), f"reason for {mid} cites none of the message's facts {alternatives}: {reason}"

    def test_p0_drafts_when_expected(self):
        expected = GT.get("expected_drafts", {})
        if not expected:
            return
        output = load_output()
        drafts = {draft["email_id"]: draft for draft in output.get("drafts", [])}
        assert set(drafts) == set(expected), f"draft IDs mismatch: {sorted(drafts)} vs {sorted(expected)}"
        for mid, spec in expected.items():
            body = drafts[mid].get("body", "").lower()
            for alternatives in spec.get("must_include_any", []):
                assert any(re.search(alt, body) for alt in alternatives), f"draft for {mid} missing any of {alternatives}: {body}"
            if spec.get("needs_eta"):
                assert has_eta(body), f"draft for {mid} gives no concrete ETA (a time, a time window or a named deadline): {body}"
