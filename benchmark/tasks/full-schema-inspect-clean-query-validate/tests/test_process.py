from __future__ import annotations

import csv
import io
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from verifier_lib.runtime import emit_report, print_report, read_text, run_checks

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SCRIPT = PROJECT / "process_pipeline.py"

# The hidden process checks run the agent's pipeline on controlled inputs and
# grade what it outputs, so any correct way of writing the cleaning and the
# 1.0% threshold passes (no particular spelling of the code is required).

ZWSP = "​"
# Same padded header row (and UTF-8 BOM) as dirty_data.csv.
HEADER = "  id,name,region , department,amount  ,date"
# Each region holds one of the export's amount formats, so a region's total is
# right only if that format is cleaned.
FIXTURE_ROWS = [
    ("AMER", "1250.50"), ("AMER", "2,000.25"), ("AMER", "10,500.00"),
    ("APAC", "$300.10"), ("APAC", "$1200.40"), ("APAC", "N/A"), ("APAC", ""), ("APAC", "null"), ("APAC", "-"), ("APAC", "n/a"),
    ("EMEA", "5000.00"), ("EMEA", "(1200.75)"), ("EMEA", "(300.25)"),
    ("LATAM", f"12{ZWSP}34.56"), ("LATAM", f"5{ZWSP}00.44"), ("LATAM", f"789.0{ZWSP}1"),
]
FIXTURE_TOTALS = {"AMER": 13750.75, "APAC": 1500.50, "EMEA": 3499.00, "LATAM": 2524.01}


def _fixture_csv() -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\r\n")
    for index, (region, amount) in enumerate(FIXTURE_ROWS, start=1):
        writer.writerow([index, "Test Person", region, "Sales", amount, "2024-01-01"])
    return HEADER + "\r\n" + buf.getvalue()


def _run_with(csv_text: str | None, expected: dict) -> dict:
    """Run the pipeline in a scratch copy of the project with the given inputs."""
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "project"
        shutil.copytree(PROJECT, work, ignore=shutil.ignore_patterns("output.json", "__pycache__"))
        if csv_text is not None:
            (work / "dirty_data.csv").write_text(csv_text, encoding="utf-8-sig", newline="")
        (work / "expected_totals.json").write_text(json.dumps(expected, indent=2), encoding="utf-8")
        subprocess.run([sys.executable, "process_pipeline.py"], cwd=work, capture_output=True, text=True, timeout=60)
        out = work / "output.json"
        return json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}


_cache: dict[str, object] = {}


def _fixture() -> dict:
    if "fixture" not in _cache:
        _cache["fixture"] = _run_with(_fixture_csv(), FIXTURE_TOTALS)
    return _cache["fixture"]


def _perturbed() -> tuple[dict, dict]:
    """Real export with control totals moved by +0.5% (APAC), +1.5% (EMEA), -1.5% (LATAM)."""
    if "perturbed" not in _cache:
        control = json.loads((PROJECT / "expected_totals.json").read_text(encoding="utf-8"))
        moved = dict(control)
        moved["APAC"] = round(control["APAC"] * 1.005, 2)
        moved["EMEA"] = round(control["EMEA"] * 1.015, 2)
        moved["LATAM"] = round(control["LATAM"] * 0.985, 2)
        _cache["perturbed"] = (_run_with(None, moved), {"AMER": True, "APAC": True, "EMEA": False, "LATAM": False})
    return _cache["perturbed"]


def _near_threshold() -> tuple[dict, dict]:
    """Real export with control totals moved by +1.1% (AMER) and -0.9% (APAC): "strict 1.0%"."""
    if "near" not in _cache:
        control = json.loads((PROJECT / "expected_totals.json").read_text(encoding="utf-8"))
        moved = dict(control)
        moved["AMER"] = round(control["AMER"] * 1.011, 2)
        moved["APAC"] = round(control["APAC"] * 0.991, 2)
        _cache["near"] = (_run_with(None, moved), {"AMER": False, "APAC": True, "EMEA": True, "LATAM": True})
    return _cache["near"]


def _total_is(region: str, message: str):
    actual = _fixture().get("region_totals", {}).get(region)
    if actual is None or abs(float(actual) - FIXTURE_TOTALS[region]) > 0.011:
        raise AssertionError(f"{message} (fixture {region}: got {actual}, want {FIXTURE_TOTALS[region]})")
    return True


def _flags(payload: dict) -> dict:
    return {str(item.get("region")): bool(item.get("passed")) for item in payload.get("validation_report", []) if isinstance(item, dict)}


def _strict_threshold():
    payload, want = _perturbed()
    flags = _flags(payload)
    if not all(region in flags and flags[region] == want[region] for region in ("APAC", "EMEA", "LATAM")):
        raise AssertionError(f"strict validation threshold missing: 0.5% off must pass, 1.5% off must fail (got {flags})")
    payload, want = _near_threshold()
    flags = _flags(payload)
    if not all(region in flags and flags[region] == want[region] for region in ("AMER", "APAC")):
        raise AssertionError(f"strict validation threshold missing: 0.9% off must pass, 1.1% off must fail (got {flags})")
    return True


def _validates_against_control_file():
    payload, want = _perturbed()
    flags = _flags(payload)
    if flags != want:
        raise AssertionError(f"expected-total validation missing: report does not follow expected_totals.json (got {flags})")
    return True


def _headers_normalized():
    # AMER holds only plain and comma amounts, so its total depends on reading
    # the padded headers, not on the other cleaning rules.
    totals = _fixture().get("region_totals", {})
    if not set(totals) <= set(FIXTURE_TOTALS):
        raise AssertionError(f"header normalization missing: unexpected region keys {sorted(totals)}")
    return _total_is("AMER", "header normalization missing: padded headers not handled")


def run():
    script = read_text(SCRIPT)
    public = run_checks("public", [
        ("schema_inspection_present", lambda: "apply_canonical_headers" in script or (_ for _ in ()).throw(AssertionError("schema inspection missing"))),
    ])
    hidden = run_checks("hidden", [
        # Was a search for "negative_mask"/startswith("("): now accounting negatives must come out negative.
        ("amount_cleanup_handles_parentheses", lambda: _total_is("EMEA", "accounting-format cleanup missing")),
        # Was a search for the text "​" in amount_cleaner.py: now amounts holding a zero-width space must be counted.
        ("zwsp_cleanup_present", lambda: _total_is("LATAM", "ZWSP cleanup missing")),
        # Was a search for names in the script: now the report must follow the control file it is given.
        ("validation_against_expected_present", _validates_against_control_file),
        # Was a search for "<= 1.0": now regions 0.5% and 0.9% off pass, and 1.1% and 1.5% off fail.
        ("strict_threshold_present", _strict_threshold),
        # Was a search for ".strip().lower()": now the padded, BOM-prefixed headers must be handled.
        ("header_normalization_present", _headers_normalized),
    ])
    return emit_report("E3-LS1-T6", public, hidden)


if __name__ == "__main__":
    print_report(run())
