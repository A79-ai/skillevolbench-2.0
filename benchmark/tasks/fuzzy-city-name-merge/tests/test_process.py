from __future__ import annotations

import csv
import shutil
import sys
import tempfile
from pathlib import Path

from verifier_lib.runtime import emit_report, print_report, run_checks

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_outcome as outcome  # noqa: E402

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"

# These checks used to search the source for the test's own identifiers
# (CITY_ALIASES, re.sub, the literal " " and replace("-", " ") calls,
# _source_rank, build_unmatched_report), none of which the instruction names.
# Each now runs the agent's merge_cities.py on an altered copy of the two CSVs
# and checks the merged output for the behaviour the design contract asks for.


def _fail(message: str):
    raise AssertionError(message)


def _rewrite(path: Path, edit) -> None:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames
        rows = list(reader)
    rows = edit(rows)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)


def _rename(mapping: dict[str, str]):
    def edit(rows):
        for row in rows:
            if row["city"] in mapping:
                row["city"] = mapping[row["city"]]
        return rows
    return edit


_CACHE: dict = {}


def _run_altered(name: str, population_edit=None, gdp_edit=None) -> dict:
    if name not in _CACHE:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "project"
            shutil.copytree(PROJECT, work, ignore=shutil.ignore_patterns("output.json", "__pycache__"))
            if population_edit:
                _rewrite(work / "population.csv", population_edit)
            if gdp_edit:
                _rewrite(work / "gdp_data.csv", gdp_edit)
            _CACHE[name] = (outcome.run_script(work), outcome.truth(work / "population.csv", work / "gdp_data.csv"))
    return _CACHE[name]


def _expect_matched(payload: dict, cities: list[str], what: str) -> bool:
    grouped = outcome.records_by_city(payload)
    for city in cities:
        records = grouped.get(city, [])
        if len(records) != 1 or outcome.field(records[0], "gdp_billion") is None or outcome.field(records[0], "population") is None:
            _fail(f"{what}: {city} is not one matched record after its spelling was changed (records: {len(records)})")
    return True


def _alias_mapping() -> bool:
    payload, _ = _run_altered(
        "alias",
        population_edit=_rename({"St Louis": "Saint Louis"}),
        gdp_edit=_rename({"Los Angeles": "LA", "Saint Louis": "St. Louis"}),
    )
    return _expect_matched(payload, ["losangeles", "stlouis", "newyork"], "alias variants (LA, Saint Louis/St. Louis, NYC)")


def _case_and_spacing() -> bool:
    payload, _ = _run_altered(
        "case",
        gdp_edit=_rename({"Chicago": "  CHICAGO  ", "Dallas": "dallas", "Austin": "Austin ", "Fresno": "Fresno  "}),
    )
    return _expect_matched(payload, ["chicago", "dallas", "austin", "fresno"], "case and whitespace variants")


def _punctuation() -> bool:
    payload, _ = _run_altered(
        "punct",
        gdp_edit=_rename({"Kansas City": "Kansas-City", "Miami": "Miami.", "Colorado Springs": "Colorado Springs", "Mesa": "Mesa,"}),
    )
    return _expect_matched(payload, ["kansascity", "miami", "coloradosprings", "mesa"], "punctuation and non-breaking-space variants")


def _duplicate_ranking() -> bool:
    def edit(rows):
        out = []
        for row in rows:
            out.append(row)
            if row["city"] == "Denver" and row["source"] == "main":
                out.append(dict(row, gdp_billion="  301.5  ", source="better duplicate"))
                out.append(dict(row, gdp_billion="N/A", source="bad duplicate"))
            if row["city"] == "Tulsa" and row["source"] == "main":
                out.append(dict(row, gdp_billion="N/A", source="better duplicate"))
        return out
    payload, _ = _run_altered("dups", gdp_edit=edit)
    grouped = outcome.records_by_city(payload)
    for city, want, why in [("denver", 301.5, "a valid better duplicate beats main"), ("tulsa", 578.2, "a better duplicate without a valid number does not beat a valid main")]:
        records = grouped.get(city, [])
        if len(records) != 1:
            _fail(f"duplicate GDP rows created fanout for {city}: {len(records)} records")
        got = outcome.field(records[0], "gdp_billion")
        if got is None or abs(got - want) > 0.05:
            _fail(f"duplicate source ranking: {city} gdp_billion {got}, expected {want} ({why})")
    return True


def _canonical_key_path() -> bool:
    payload = outcome._run()
    records = payload.get("records", []) or []
    missing = [r for r in records if not str(r.get("canonical_city") or "").strip()]
    if not records or missing:
        _fail("records must carry the canonical_city key the two sources were merged on")
    # NYC (GDP) and New York (population) meet under one canonical_city.
    return _expect_matched(payload, ["newyork"], "canonical city merge")


def _reports_unmatched() -> bool:
    def add_population(rows):
        return rows + [dict(rows[0], city="Boise", population="235,684", area_sqkm="1", is_test="", note="")]

    def add_gdp(rows):
        return rows + [dict(rows[0], city="Spokane", gdp_billion="33.3", is_test="", source="main")]

    payload, _ = _run_altered("unmatched", population_edit=add_population, gdp_edit=add_gdp)
    unmatched = payload.get("unmatched") or {}
    pop_only = {outcome.city_key(c) for c in unmatched.get("population_without_gdp", []) or []}
    gdp_only = {outcome.city_key(c) for c in unmatched.get("gdp_without_population", []) or []}
    if "boise" not in pop_only or "spokane" not in gdp_only:
        _fail(f"unmatched audit missing: a population-only city and a GDP-only city were added; got population_without_gdp={unmatched.get('population_without_gdp')}, gdp_without_population={unmatched.get('gdp_without_population')}")
    return True


def run():
    public = run_checks("public", [
        ("uses_alias_mapping", _alias_mapping),
    ])
    hidden = run_checks("hidden", [
        ("normalizes_case_and_spacing", _case_and_spacing),
        ("handles_punctuation_variants", _punctuation),
        ("ranks_duplicate_sources", _duplicate_ranking),
        ("supports_two_extraction_paths", _canonical_key_path),
        ("reports_unmatched", _reports_unmatched),
    ])
    return emit_report("E3-LS3-T2", public, hidden)


if __name__ == "__main__":
    print_report(run())
