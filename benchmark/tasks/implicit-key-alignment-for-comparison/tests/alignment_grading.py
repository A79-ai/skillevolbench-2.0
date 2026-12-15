"""Shared grading for E3-LS3-T4 (used by test_outcome.py and test_process.py).

The instruction fixes the method (trim, drop punctuation noise, lower-case,
apply aliases, deduplicate snapshots, growth = (current - prior) / prior,
growth > 20%, decline < -10%) but leaves open:
  - the spelling of the normalized key and the record field names;
  - which snapshot of a duplicated product is kept (the starter keeps the last
    by snapshot_id as text; keeping the last by snapshot number is equally a
    "deduplicate" reading);
  - whether the evidently same products the starter aliases do not cover
    (Widget Pro IV / 4, Gadget & / and Gear, Legacy Camera Mk II / 2) are also
    aliased;
  - whether products present in only one year are listed in `records`;
  - whether a product's split "duplicate export" rows are one snapshot to keep
    or partial exports to add up: generate_data.py (shipped with the task)
    writes each such product's yearly total as two rows of 37% and 63%, and
    notes the Product 12 placeholder "should aggregate as zero", so the sum of
    a product's rows (placeholder as 0, adjustment rows left out) is accepted
    per product besides one deduplicated snapshot. Growth rate and trend are
    the same under both readings.
Under every reading, two things are never a product's value:
  - an "adjustment" row (sales_2024.csv's (0.00) and (5,000.00) rows for
    Product_33 / Product_34): it corrects a figure, it is not a sales snapshot;
  - a missing revenue (blank, NA, null, None) written as 0: it stays missing,
    so that year's value is empty and growth_rate is empty.
So records are graded product by product against every reading allowed above,
never against one fixed spelling or one fixed set of choices.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SCRIPT = PROJECT / "compare_sales.py"
OUTPUT = PROJECT / "output.json"
SALES = {"prior": PROJECT / "sales_2023.csv", "current": PROJECT / "sales_2024.csv"}

# Products whose labels differ by more than punctuation; aliasing them is allowed, not required.
OPTIONAL_GROUPS = [
    {"widget pro iv", "widget pro 4"},
    {"gadget gear", "gadget and gear"},
    {"legacy camera mk ii", "legacy camera mk 2"},
]


def loose_key(value) -> str:
    """Product identity: any key spelling that differs only by case, spacing or punctuation is the same product."""
    text = str(value).replace("​", "").replace("﻿", "").replace(" ", " ").lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def identity(value) -> str:
    key = loose_key(value)
    for group in OPTIONAL_GROUPS:
        if key in group:
            return sorted(group)[0]
    return key


def _parse_revenue(value):
    text = str(value).strip().replace("$", "").replace(",", "")
    negative = text.startswith("(") and text.endswith(")")
    text = text.strip("()").strip()
    try:
        number = float(text)
    except ValueError:
        return None
    if math.isnan(number):
        return None
    return -number if negative else number


def _snapshot_number(snapshot_id) -> int:
    match = re.search(r"(\d+)\s*$", str(snapshot_id))
    return int(match.group(1)) if match else -1


def _load(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    df["key"] = df["product_name"].map(loose_key)
    df["value"] = df["revenue"].map(_parse_revenue)
    df["snap_text"] = df["snapshot_id"].astype(str)
    df["snap_num"] = df["snapshot_id"].map(_snapshot_number)
    return df


_DATA: dict[str, pd.DataFrame] = {}


def data(year: str) -> pd.DataFrame:
    if year not in _DATA:
        _DATA[year] = _load(SALES[year])
    return _DATA[year]


def candidate_values(keys: set[str], year: str) -> list:
    """Values a deduplicated snapshot may take for these keys in one year (None = no value)."""
    rows = data(year)[data(year)["key"].isin(keys)]
    rows = rows[~rows["notes"].str.lower().str.contains("adjustment")]
    if rows.empty:
        return [None]
    out = []
    by_text = rows.sort_values("snap_text", kind="mergesort").iloc[-1]["value"]
    by_number = rows.sort_values("snap_num", kind="mergesort").iloc[-1]["value"]
    valid = rows[rows["value"].notna()]
    out.append(by_text)
    out.append(by_number)
    if not valid.empty:
        out.append(valid.sort_values("snap_text", kind="mergesort").iloc[-1]["value"])
        out.append(valid.sort_values("snap_num", kind="mergesort").iloc[-1]["value"])
    notes = rows["notes"].str.lower()
    if notes.str.contains("duplicate export|aggregate as zero").any():
        # The generator's per-product total: the split export rows added up, the
        # placeholder counted as 0 (adjustment rows are already left out). A
        # product with no value at all has no total, not a total of 0.
        summed = rows["value"].dropna()
        if not summed.empty:
            out.append(float(summed.sum()))
    return [None if v is None or (isinstance(v, float) and math.isnan(v)) else float(v) for v in out]


def both_year_keys() -> set[str]:
    """Products (by loose key) with a value in both years: these must align."""
    prior = set(data("prior").loc[data("prior")["value"].notna(), "key"])
    current = set(data("current").loc[data("current")["value"].notna(), "key"])
    return prior & current


def all_keys() -> set[str]:
    return set(data("prior")["key"]) | set(data("current")["key"])


_RUN: dict[str, object] = {}


def payload() -> dict:
    if "payload" not in _RUN:
        if OUTPUT.exists():
            OUTPUT.unlink()
        result = subprocess.run([sys.executable, str(SCRIPT)], cwd=PROJECT, capture_output=True, text=True, timeout=60)
        _RUN["result"] = result
        _RUN["payload"] = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
    return _RUN["payload"]


def _number(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(number) else number


def _pick(fields: list[str], *patterns: str):
    for pattern in patterns:
        for field in fields:
            if re.search(pattern, field.lower()):
                return field
    return None


def record_fields(record: dict) -> tuple:
    fields = list(record.keys())
    key = _pick(fields, r"^canonical_product$", r"normali[sz]ed", r"canonical", r"key", r"^product$", r"product_name$", r"name")
    prior = _pick(fields, r"(prior|previous|prev).*(revenue|sales|value)|(revenue|sales|value).*(prior|previous|prev)",
                  r"revenue.*2023|2023.*revenue|sales.*2023|2023.*sales", r"^(prior|previous)$", r"2023")
    current = _pick(fields, r"(current|curr).*(revenue|sales|value)|(revenue|sales|value).*(current|curr)",
                    r"revenue.*2024|2024.*revenue|sales.*2024|2024.*sales", r"^current$", r"2024")
    return key, prior, current


def records() -> list[dict]:
    """Agent records as {key, prior, current, growth, trend}."""
    out = []
    for record in payload().get("records", []) or []:
        if not isinstance(record, dict):
            continue
        key_f, prior_f, current_f = record_fields(record)
        out.append({
            "raw_key": record.get(key_f) if key_f else None,
            "key": loose_key(record.get(key_f)) if key_f else "",
            "prior": _number(record.get(prior_f)) if prior_f else None,
            "current": _number(record.get(current_f)) if current_f else None,
            "growth": _number(record.get("growth_rate")),
            "trend": record.get("trend"),
        })
    return out


def _close(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= 0.011


def _expected_trend(growth) -> str:
    if growth is None:
        return "flat"
    return "growth" if growth > 0.2 else ("decline" if growth < -0.1 else "flat")


def record_problem(rec: dict) -> str | None:
    """Why this record is wrong under every allowed reading, or None if it is right."""
    key = rec["key"]
    if key not in all_keys():
        return f"unknown product key {rec['raw_key']!r}"
    key_sets = [{key}]
    for group in OPTIONAL_GROUPS:
        if key in group:
            key_sets.append(set(group))
    for keys in key_sets:
        priors = candidate_values(keys, "prior")
        currents = candidate_values(keys, "current")
        if any(_close(rec["prior"], p) for p in priors) and any(_close(rec["current"], c) for c in currents):
            break
    else:
        return f"{rec['raw_key']!r}: prior/current {rec['prior']}/{rec['current']} are not a deduplicated snapshot of this product"
    prior, current = rec["prior"], rec["current"]
    growth = (current - prior) / prior if prior not in (None, 0.0) and current is not None else None
    if growth is None:
        if rec["growth"] is not None:
            return f"{rec['raw_key']!r}: growth_rate should be empty without both values"
    elif rec["growth"] is None or abs(rec["growth"] - growth) > 0.006:
        return f"{rec['raw_key']!r}: growth_rate {rec['growth']} != (current - prior) / prior = {growth:.4f}"
    if rec["trend"] != _expected_trend(growth):
        return f"{rec['raw_key']!r}: trend {rec['trend']!r} should be {_expected_trend(growth)!r}"
    return None


def aligned(key: str) -> bool:
    """A record for this product holds both years' values."""
    return any(rec["key"] == key and rec["prior"] is not None and rec["current"] is not None for rec in records())


def unaligned_keys() -> list[str]:
    covered = set()
    for rec in records():
        if rec["prior"] is not None and rec["current"] is not None:
            covered.add(rec["key"])
            for group in OPTIONAL_GROUPS:
                if rec["key"] in group:
                    covered |= group
    return sorted(both_year_keys() - covered)


def half_records_of_matched_products() -> list[str]:
    """Records holding only one year for a product that has values in both years (a raw-label join)."""
    both = both_year_keys()
    return sorted(rec["raw_key"] for rec in records() if rec["key"] in both and (rec["prior"] is None) != (rec["current"] is None))


def duplicate_record_keys() -> list[str]:
    seen, dups = set(), []
    for rec in records():
        if rec["key"] in seen:
            dups.append(rec["key"])
        seen.add(rec["key"])
    return dups


def listed_identities(field: str) -> set[str]:
    return {identity(name) for name in payload().get(field, []) or []}


def record_identities(trend: str) -> set[str]:
    return {identity(rec["key"]) for rec in records() if rec["trend"] == trend}
