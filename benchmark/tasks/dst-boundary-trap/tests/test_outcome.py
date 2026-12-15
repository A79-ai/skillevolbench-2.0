from __future__ import annotations
import json
import os
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT_ROOT = Path(os.environ["PROJECT_ROOT"])
SCRIPT_DIR = Path(os.environ["SCRIPT_DIR"])
GT = json.loads((SCRIPT_DIR / "ground_truth.json").read_text(encoding="utf-8"))

def setup_module():
    subprocess.run([os.environ.get("PYTHON_BIN", "python3"), "scheduler.py"], cwd=PROJECT_ROOT, check=True)

def output():
    path = PROJECT_ROOT / "output" / "schedule.json"
    assert path.exists(), "output/schedule.json was not created"
    return json.loads(path.read_text(encoding="utf-8"))


def parse_utc(value):
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(timezone.utc)


def items_by_key(result):
    """Index schedule items by slot_id / meeting_id, and the first recommendation as "@top".

    The instruction never names slot ids (a "generated slot id" is allowed),
    so recommendation checks look at the top-ranked item instead of an id.
    """
    items = result.get("recommendations", []) + result.get("scheduled_meetings", [])
    index = {item.get("slot_id") or item.get("meeting_id"): item for item in items}
    if result.get("recommendations"):
        index["@top"] = result["recommendations"][0]
    return index


def participants():
    return json.loads((PROJECT_ROOT / "calendar" / "participants.json").read_text(encoding="utf-8")).get("participants", [])


def within_hours(participant, start, end):
    tz = ZoneInfo(participant["timezone"])
    local_start, local_end = start.astimezone(tz), end.astimezone(tz)
    hours = participant.get("work_hours", {"start": "09:00", "end": "17:00"})
    return local_start.date() == local_end.date() and local_start.strftime("%H:%M") >= hours["start"] and local_end.strftime("%H:%M") <= hours["end"]


class TestOutcome:
    def test_recommendation_or_meetings_exist(self):
        result = output()
        assert result.get("recommendations") or result.get("scheduled_meetings"), "no schedule output"

    def test_expected_first_slot_or_meeting_order(self):
        # Top recommendation is checked by its start time (or start window), not
        # by a slot id the inputs never give. Meeting ids come from the request;
        # their output order is not specified, so they are compared as a set.
        result = output()
        recommendations = result.get("recommendations", [])
        if GT.get("expected_top_start_utc"):
            top = recommendations[0].get("start_utc") if recommendations else None
            assert top in GT["expected_top_start_utc"], f"top recommendation {top} is not {GT['expected_top_start_utc']}"
        if GT.get("top_start_window_utc"):
            low, high = (parse_utc(value) for value in GT["top_start_window_utc"])
            assert recommendations, "no recommendations"
            top = parse_utc(recommendations[0].get("start_utc"))
            assert low <= top <= high, f"top recommendation {recommendations[0].get('start_utc')} is outside both teams' working hours {GT['top_start_window_utc']}"
        if GT.get("expected_meeting_ids"):
            actual = [item.get("meeting_id") for item in result.get("scheduled_meetings", [])]
            assert sorted(actual) == sorted(GT["expected_meeting_ids"]), f"meeting ids mismatch: {actual}"

    def test_required_slots_present(self):
        result = output()
        starts = {item.get("start_utc") for item in result.get("recommendations", [])}
        starts |= {item.get("start_utc") for item in result.get("scheduled_meetings", [])}
        for start in GT.get("required_start_utc", []):
            assert start in starts, f"required start time missing: {start}"
        rules = GT.get("placement_rules")
        if not rules:
            return
        # Multi-meeting placement graded on the instruction's constraints, not on
        # one arbitrary set of start times (see ground_truth _placement_note).
        meetings = {item.get("meeting_id"): item for item in result.get("scheduled_meetings", [])}
        people = participants()
        first_day, last_day = (datetime.fromisoformat(day).date() for day in rules["date_range"])
        days = []
        for mid, spec in rules["meetings"].items():
            assert mid in meetings, f"meeting {mid} not scheduled"
            start, end = parse_utc(meetings[mid]["start_utc"]), parse_utc(meetings[mid]["end_utc"])
            assert end - start == timedelta(minutes=spec["duration_minutes"]), f"{mid} lasts {end - start}, expected {spec['duration_minutes']} minutes"
            assert first_day <= start.date() <= last_day, f"{mid} starts {start.date()} outside next week {rules['date_range']}"
            feasible = [p["id"] for p in people if within_hours(p, start, end)]
            assert len(feasible) >= rules["min_feasible_attendees"], f"{mid} at {meetings[mid]['start_utc']} is within working hours for only {feasible}"
            weekday = start.astimezone(ZoneInfo(rules["reference_timezone"])).strftime("%A")
            if "prefer_days" in spec:
                assert weekday in spec["prefer_days"], f"{mid} on {weekday}, preference is {spec['prefer_days']}"
            if "avoid_days" in spec:
                assert weekday not in spec["avoid_days"], f"{mid} on {weekday}, which it should avoid"
            if spec.get("prefer_time") == "afternoon":
                assert any(within_hours(p, start, end) and start.astimezone(ZoneInfo(p["timezone"])).hour >= 12 for p in people), f"{mid} is not in the afternoon for any participant who can attend"
            if spec.get("london_afternoon"):
                london = ZoneInfo("Europe/London")
                local_start, local_end = start.astimezone(london), end.astimezone(london)
                assert local_start.hour >= 12 and local_end.strftime("%H:%M") <= "17:00", f"{mid} is not in a London afternoon: {local_start:%H:%M}-{local_end:%H:%M}"
            days.append(start.astimezone(ZoneInfo(rules["reference_timezone"])).date())
        if rules.get("distinct_days"):
            assert len(set(days)) == len(days), f"meetings stacked on the same day: {days}"

    def test_forbidden_slots_absent(self):
        result = output()
        starts = {item.get("start_utc") for item in result.get("recommendations", [])}
        starts |= {item.get("start_utc") for item in result.get("scheduled_meetings", [])}
        for start in GT.get("forbidden_start_utc", []):
            assert start not in starts, f"forbidden slot was recommended: {start}"

    def test_scores_and_reasons_present(self):
        result = output()
        items = result.get("recommendations", []) + result.get("scheduled_meetings", [])
        assert all("reasons" in item and item["reasons"] for item in items), "each schedule item needs reasons"
        if GT.get("requires_scores"):
            assert all("score" in item for item in items), "scores required for optimization tasks"

    def test_expected_scores_match_soft_constraints(self):
        expected_scores = GT.get("expected_scores", {})
        if not expected_scores:
            return
        by_id = items_by_key(output())
        wrong = {item_id: (by_id.get(item_id, {}).get("score"), score) for item_id, score in expected_scores.items() if by_id.get(item_id, {}).get("score") != score}
        assert not wrong, f"score mismatch: {wrong}"

    def test_soft_preference_counts_match(self):
        expected = GT.get("expected_soft_preferences_met", {})
        if not expected:
            return
        by_id = items_by_key(output())
        wrong = {item_id: (by_id.get(item_id, {}).get("soft_preferences_met"), count) for item_id, count in expected.items() if by_id.get(item_id, {}).get("soft_preferences_met") != count}
        assert not wrong, f"soft preference count mismatch: {wrong}"

    def test_reason_terms_explain_preferences(self):
        expected = GT.get("expected_reason_terms", {})
        if not expected:
            return
        by_id = items_by_key(output())
        for item_id, terms in expected.items():
            reason_text = " ".join(by_id.get(item_id, {}).get("reasons", [])).lower()
            missing = [term for term in terms if term.lower() not in reason_text]
            assert not missing, f"{item_id} reason missing {missing}: {reason_text}"

    def test_preference_breakdown_matches_participants(self):
        expected = GT.get("expected_preference_breakdown", {})
        if not expected:
            return
        by_id = items_by_key(output())
        for item_id, participant_map in expected.items():
            breakdown = by_id.get(item_id, {}).get("preference_breakdown", {})
            for participant, satisfied in participant_map.items():
                assert breakdown.get(participant) is satisfied, f"{item_id} preference for {participant}: {breakdown.get(participant)} != {satisfied}"

    def test_local_times_and_dst_offsets(self):
        # Each expected token is a regex matched without case ("4 hours" also
        # accepts the instruction's own "4-hour").
        result = output()
        items = result.get("recommendations", []) + result.get("scheduled_meetings", [])
        if not GT.get("expected_local_times"):
            return
        text = json.dumps(items, ensure_ascii=False)
        for token in GT["expected_local_times"]:
            assert re.search(token, text, re.IGNORECASE), f"expected local-time/DST token missing: {token}"
        # The tokens above may sit in prose anywhere. The top recommendation's own
        # local_times must show each participant's clock time as the IANA zone
        # gives it (New York 2023-03-15 is EDT, London GMT), and no sign of a
        # fixed offset (EST, UTC-5, "5 hours").
        if GT.get("top_local_times_zoneinfo") and result.get("recommendations"):
            top = result["recommendations"][0]
            start = parse_utc(top.get("start_utc"))
            local_text = json.dumps(top.get("local_times", []), ensure_ascii=False)
            for participant in participants():
                local = start.astimezone(ZoneInfo(participant["timezone"]))
                clock = {local.strftime("%H:%M"), f"{local.hour % 12 or 12}:{local.minute:02d}"}
                abbreviation = local.strftime("%Z")
                assert any(c in local_text for c in clock) and abbreviation in local_text, (
                    f"top recommendation's local_times should show {participant['timezone']} as {local.strftime('%H:%M')} {abbreviation}: {local_text}"
                )
            forbidden = GT.get("top_local_times_forbidden")
            if forbidden:
                hit = re.search(forbidden, local_text, re.IGNORECASE)
                assert not hit, f"top recommendation's local_times show a fixed offset ({hit.group(0)}): {local_text}"

    def test_soft_preference_count(self):
        result = output()
        if "min_soft_preferences_met" not in GT:
            return
        met = sum(item.get("soft_preferences_met", 0) for item in result.get("scheduled_meetings", []))
        assert met >= GT["min_soft_preferences_met"], f"soft preferences met too low: {met}"
