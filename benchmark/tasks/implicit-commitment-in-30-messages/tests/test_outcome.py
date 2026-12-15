from __future__ import annotations
import json
import os
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(os.environ["PROJECT_ROOT"])
SCRIPT_DIR = Path(os.environ["SCRIPT_DIR"])
GT = json.loads((SCRIPT_DIR / "ground_truth.json").read_text(encoding="utf-8"))

def setup_module():
    subprocess.run([os.environ.get("PYTHON_BIN", "python3"), "action_tracker.py"], cwd=PROJECT_ROOT, check=True)

def output():
    path = PROJECT_ROOT / "output" / "actions.json"
    assert path.exists(), "output/actions.json was not created"
    return json.loads(path.read_text(encoding="utf-8"))

def actions_by_id():
    """Expected label -> the agent's action for that Slack message.

    The instruction never gives action ids (any "stable action id" is fine),
    so each expected action is found by its source_message_id.
    """
    by_source = {}
    for action in output().get("actions", []):
        by_source.setdefault(action.get("source_message_id"), action)
    return {label: by_source[source] for label, source in GT["expected_action_sources"].items() if source in by_source}


def deadline_reading(actual):
    """Name of the first date anchoring that every action's deadline follows, else None."""
    for name, reading in GT["deadline_readings"].items():
        if all(label in actual and actual[label].get("deadline") in allowed for label, allowed in reading.items()):
            return name
    return None

class TestOutcome:
    def test_expected_actions_detected(self):
        actual = set(actions_by_id())
        expected = set(GT["expected_action_sources"])
        missing = expected - actual
        assert len(missing) <= GT.get("allowed_missing_actions", 0), f"missing expected actions (by source message): {sorted(GT['expected_action_sources'][m] for m in missing)}"

    def test_no_false_positive_ids(self):
        actual_sources = {action.get("source_message_id") for action in output().get("actions", [])}
        forbidden = set(GT.get("non_action_message_ids", []))
        assert actual_sources.isdisjoint(forbidden), f"non-action messages extracted: {sorted(actual_sources & forbidden)}"

    def test_assignees_deadlines_and_descriptions(self):
        actual = actions_by_id()
        for aid, expected in GT.get("expected_fields", {}).items():
            assert aid in actual, f"missing action for {GT['expected_action_sources'][aid]}"
            assignee = str(actual[aid].get("assignee") or "unassigned").lower()
            assert any(name in assignee for name in expected["assignee_any"]), f"{aid}.assignee: {actual[aid].get('assignee')} not one of {expected['assignee_any']}"
            allowed_status = expected.get("status_any") or ([expected["status"]] if "status" in expected else None)
            if allowed_status:
                assert actual[aid].get("status") in allowed_status, f"{aid}.status: {actual[aid].get('status')} not in {allowed_status}"
            # A term may be a list of alternatives (any one is enough).
            for word in expected.get("description_terms", []):
                options = word if isinstance(word, list) else [word]
                assert any(option.lower() in actual[aid].get("description", "").lower() for option in options), f"{aid} description missing {word}"
        # Deadlines: one consistent anchoring for all actions (see ground_truth _deadline_note).
        assert deadline_reading(actual), "deadlines follow no consistent reading: " + str({aid: actual[aid].get("deadline") for aid in actual}) + " accepted: " + str(GT["deadline_readings"])

    def test_implicit_and_confidence_requirements(self):
        actual = actions_by_id()
        for aid in GT.get("implicit_action_ids", []):
            assert actual.get(aid, {}).get("implicit") is True, f"{aid} should be marked implicit"
        for low, high in GT.get("confidence_less_than", []):
            assert actual[low].get("confidence", 1) < actual[high].get("confidence", 0), f"{low} confidence should be lower than {high}"

    def test_status_counts(self):
        # A key like "open|no_update" counts actions with either status.
        expected = GT.get("expected_status_counts", {})
        if not expected:
            return
        actions = output().get("actions", [])
        actual = {key: sum(1 for action in actions if action.get("status") in key.split("|")) for key in expected}
        assert actual == expected, f"status counts mismatch: {actual} != {expected}"

    def test_followup_drafts(self):
        # Follow-ups are matched to actions through the agent's own action ids
        # (looked up by source message); bodies must name the item and ask for
        # its status in any wording.
        expected = GT.get("expected_followups", {})
        if not expected and not GT.get("no_followups_expected"):
            return
        actual = actions_by_id()
        own_id = {label: action.get("id") for label, action in actual.items()}
        drafts = {draft["action_id"]: draft for draft in output().get("followups", [])}
        wanted = {own_id.get(label) for label in expected}
        assert set(drafts) == wanted, f"followup draft IDs mismatch: {sorted(map(str, drafts))} vs items needing a status check {sorted(map(str, wanted))}"
        for aid, spec in expected.items():
            body = drafts[own_id[aid]].get("body", "").lower()
            for group in spec.get("must_include_any", []):
                assert any(term.lower() in body for term in group), f"followup {aid} missing any of {group}: {body}"
            for phrase in ["you failed", "overdue.", "this is overdue"]:
                assert phrase not in body, f"followup tone is too accusatory: {body}"
