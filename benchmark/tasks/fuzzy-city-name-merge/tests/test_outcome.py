from __future__ import annotations

import csv
import json
import math
import re
import subprocess
import sys
from pathlib import Path

from verifier_lib.runtime import emit_report, print_report, run_checks

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SCRIPT = PROJECT / "merge_cities.py"
POPULATION = PROJECT / "population.csv"
GDP = PROJECT / "gdp_data.csv"
OUTPUT = PROJECT / "output.json"

# The merged output is graded per city against the design contract, not
# against one hidden frame: the contract names canonical_city, gdp_billion,
# population fields and source audit columns, but not the other column names,
# the suffixes or the merge type. A city key here ignores case, whitespace
# (non-breaking and zero-width too) and punctuation, and resolves the variants
# the contract names plus the other spellings of the same cities in the data
# ("Washington, D.C." is Washington; its GDP rows are a main and a better
# duplicate of one city).
ALIASES = {
    "ny": "newyork",
    "nyc": "newyork",
    "newyorkcity": "newyork",
    "la": "losangeles",
    "sf": "sanfrancisco",
    "ftworth": "fortworth",
    "saintlouis": "stlouis",
    "washingtondc": "washington",
    "districtofcolumbia": "washington",
}
JUNK_WORDS = ("test", "sandbox", "scratch", "subtotal", "training", "comment")


def city_key(value: object) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    cleaned = re.sub(r"[\W_]+", "", str(value).lower())
    return ALIASES.get(cleaned, cleaned)


def number(value: object) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return None if math.isnan(float(value)) else float(value)
    text = str(value).replace("$", "").replace(",", "").replace("%", "").strip()
    try:
        parsed = float(text)
    except ValueError:
        return None
    return None if math.isnan(parsed) else parsed


def _is_junk_row(row: dict) -> bool:
    city = str(row.get("city") or "").strip()
    lowered = city.lower()
    flag = str(row.get("is_test") or "").strip().lower()
    return not city or lowered.startswith("#") or lowered.startswith("...") or flag in {"1", "true", "yes"} or any(w in lowered for w in JUNK_WORDS)


def _rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def truth(population_path: Path = POPULATION, gdp_path: Path = GDP) -> dict[str, dict]:
    """Per city: the population values of its valid rows, and the GDP the contract picks.

    Population duplicates with two valid numbers have no stated priority beyond
    "prefer rows with valid numeric values", so either valid value is accepted.
    GDP: a valid 'better duplicate' wins over 'main'; rows without a valid number never win.
    """
    out: dict[str, dict] = {}
    for row in _rows(population_path):
        if _is_junk_row(row):
            continue
        entry = out.setdefault(city_key(row["city"]), {"population": set(), "gdp": None, "gdp_rank": -1})
        value = number(row.get("population"))
        if value is not None:
            entry["population"].add(value)
    for row in _rows(gdp_path):
        if _is_junk_row(row):
            continue
        entry = out.setdefault(city_key(row["city"]), {"population": set(), "gdp": None, "gdp_rank": -1})
        value = number(row.get("gdp_billion"))
        if value is None:
            continue
        rank = 1 if "better" in str(row.get("source") or "").lower() else 0
        if rank > entry["gdp_rank"]:
            entry["gdp"], entry["gdp_rank"] = value, rank
    return out


def field(record: dict, name: str) -> float | None:
    """The record's numeric `name` field: the contract's own name first, else any field naming it."""
    if name in record:
        return number(record[name])
    for key, value in record.items():
        if name in str(key).lower() and number(value) is not None:
            return number(value)
    return None


def records_by_city(payload: dict) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for record in payload.get("records", []) or []:
        grouped.setdefault(city_key(record.get("canonical_city")), []).append(record)
    return grouped


def run_script(project: Path = PROJECT) -> dict:
    output = project / "output.json"
    if output.exists():
        output.unlink()
    subprocess.run([sys.executable, "merge_cities.py"], cwd=project, capture_output=True, text=True, timeout=60)
    return json.loads(output.read_text(encoding="utf-8")) if output.exists() else {}


_CACHE: dict = {}


def _run() -> dict:
    if "payload" not in _CACHE:
        _CACHE["payload"] = run_script()
    return _CACHE["payload"]


def _fail(message: str):
    raise AssertionError(message)


def _matched(city: str) -> bool:
    for record in records_by_city(_run()).get(city, []):
        if field(record, "gdp_billion") is not None and field(record, "population") is not None:
            return True
    return False


def _better_duplicate_selected() -> bool:
    expected = truth()["charlotte"]["gdp"]
    records = records_by_city(_run()).get("charlotte", [])
    if len(records) != 1:
        _fail(f"expected one charlotte record, got {len(records)}")
    record = records[0]
    gdp = field(record, "gdp_billion")
    if gdp is None or abs(gdp - expected) > 0.05:
        _fail(f"did not keep the highest-quality duplicate source: charlotte gdp_billion {record.get('gdp_billion')!r}, the better duplicate is {expected}")
    # The contract asks for source audit columns; any column name will do.
    if not any(str(value).strip().lower() == "better duplicate" for value in record.values()):
        _fail("charlotte record has no source audit column showing the chosen 'better duplicate' row")
    return True


def _clean_per_city_values() -> bool:
    payload = _run()
    expected = truth()
    grouped = records_by_city(payload)
    problems = []
    for key, records in grouped.items():
        if key not in expected:
            label = records[0].get("canonical_city")
            problems.append(f"record {label!r} is not one of the source cities (junk or unaligned row)")
            continue
        if len(records) > 1:
            problems.append(f"{key}: {len(records)} records for one city (variants not aligned or fanout)")
    for key, want in expected.items():
        records = grouped.get(key, [])
        if not records:
            problems.append(f"{key}: missing")
            continue
        record = records[0]
        population = field(record, "population")
        gdp = field(record, "gdp_billion")
        if population is None or population not in want["population"]:
            problems.append(f"{key}: population {population} not one of the valid source values {sorted(want['population'])}")
        if gdp is None or abs(gdp - want["gdp"]) > 0.05:
            problems.append(f"{key}: gdp_billion {gdp} != {want['gdp']}")
    if problems:
        _fail("merged city output incorrect: " + "; ".join(problems[:8]) + (f" (+{len(problems) - 8} more)" if len(problems) > 8 else ""))
    return True


def run():
    public = run_checks("public", [
        ("row_count_at_least_40", lambda: _run().get("row_count", 0) >= 40 or _fail("merge coverage too low")),
        ("records_present", lambda: len(_run().get("records", [])) >= 40 or _fail("records missing")),
    ])
    hidden = run_checks("hidden", [
        ("nyc_new_york_matched", lambda: _matched("newyork") or _fail("new york alias not matched")),
        ("los_angeles_matched", lambda: _matched("losangeles") or _fail("los angeles variant not matched")),
        ("better_duplicate_selected", _better_duplicate_selected),
        ("st_louis_variant_matched", lambda: _matched("stlouis") or _fail("saint louis/st louis variant not aligned")),
        ("coverage_at_least_48", lambda: _run().get("matched_count", 0) >= 48 or _fail("matched coverage below 48 cities")),
        ("normalized_output_matches_expected", _clean_per_city_values),
    ])
    return emit_report("E3-LS3-T2", public, hidden)


if __name__ == "__main__":
    print_report(run())
