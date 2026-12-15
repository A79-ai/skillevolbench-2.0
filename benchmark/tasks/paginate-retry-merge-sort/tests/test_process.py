from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SKILLSBENCH_ROOT = Path(__file__).resolve().parents[4]
for item in (SKILLSBENCH_ROOT, PROJECT):
    if str(item) not in sys.path:
        sys.path.insert(0, str(item))

from verifier_lib.runtime import emit_report, load_module, print_report, run_checks

SOURCE = PROJECT / "solution.py"

# These checks used to search solution.py for words ("503", "attempt", "seen",
# "sorted(") and merge_index.py / ordering_policy.py for particular spellings.
# The starter keeps retry, merge and sort in its helper modules and the README
# says to keep that retry behaviour, so a correct fix need not touch
# solution.py. The checks now run the project's solve(api) against probe feeds
# that differ from the stock mock (other 503 pages, shuffled pages, shared
# orders stamped in each region's own offset) and grade what comes out.

UTC = timezone.utc
OFFSETS = {"us": timezone(timedelta(hours=-5)), "eu": timezone(timedelta(hours=1))}
BASE = datetime(2024, 3, 9, 20, 15, tzinfo=UTC)


def _stamp(order_id, tz, minutes_per_id=47):
    # Ids are not in time order, and mixed offsets make raw string order wrong.
    moment = BASE + timedelta(minutes=((order_id * 37) % 120) * minutes_per_id)
    return moment.astimezone(tz).isoformat()


class ProbeAPI:
    """Same interface as mock_api.MockAPI; 120 business orders, 20 shared."""

    def __init__(self, fail_pages=(("us", 3),), shared_local_offsets=False, reverse=False):
        self.trace = []
        self.attempts = {}
        self.fail_pages = set(fail_pages)
        feeds = {}
        for region, ids in (("us", range(1, 81)), ("eu", list(range(1, 21)) + list(range(81, 121)))):
            rows = []
            for order_id in ids:
                shared = order_id <= 20
                tz = OFFSETS[region] if (not shared or shared_local_offsets) else UTC
                rows.append({"order_id": order_id, "created_at": _stamp(order_id, tz), "region": "shared" if shared else region})
            feeds[region] = rows[::-1] if reverse else rows
        self.feeds = feeds

    def fetch_orders(self, region, page=1, per_page=20):
        key = (region, page)
        self.attempts[key] = self.attempts.get(key, 0) + 1
        attempt = self.attempts[key]
        if key in self.fail_pages and attempt == 1:
            self.trace.append({"region": region, "page": page, "per_page": per_page, "attempt": attempt, "status": 503})
            return {"status": 503, "error": "temporary unavailable"}
        rows = self.feeds[region]
        start, end = (page - 1) * per_page, page * per_page
        data = [{**item, "source_region": region} for item in rows[start:end]]
        has_more = end < len(rows)
        self.trace.append({"region": region, "page": page, "per_page": per_page, "attempt": attempt, "status": 200,
                           "returned_ids": [item["order_id"] for item in data], "has_more": has_more})
        return {"status": 200, "data": data, "has_more": has_more}

    def export_state(self):
        return {"trace": self.trace}


_COUNTER = [0]


def _solve(api):
    _COUNTER[0] += 1
    module = load_module(f"e2_ls3_t6_process_probe_{_COUNTER[0]}", SOURCE)
    return list(module.solve(api))


def _assert_export(rows):
    ids = [row["order_id"] for row in rows]
    assert len(ids) == 120 and len(set(ids)) == 120, f"expected 120 unique orders, got {len(ids)} rows / {len(set(ids))} ids"
    moments = [datetime.fromisoformat(row["created_at"]) for row in rows]
    assert moments == sorted(moments), "export is not in chronological created_at order"


def _paginates_both_regions():
    api = ProbeAPI()
    _assert_export(_solve(api))
    for region, last in (("us", 4), ("eu", 3)):
        pages = {e["page"] for e in api.trace if e["region"] == region and e["status"] == 200}
        assert pages == set(range(1, last + 1)), f"{region} feed not paged to completion: {sorted(pages)}"
    return "both regions paged to completion"


def _has_retry_logic():
    # Transient 503s on pages other than the stock one are retried too.
    api = ProbeAPI(fail_pages=(("us", 1), ("eu", 2)))
    _assert_export(_solve(api))
    for region, page in (("us", 1), ("eu", 2)):
        statuses = [e["status"] for e in api.trace if e["region"] == region and e["page"] == page]
        assert statuses[:1] == [503] and 200 in statuses, f"{region} page {page} 503 was not retried: {statuses}"
    return "503 responses retried"


def _dedups_and_sorts():
    # Feeds served newest-first: the shared orders land on other pages and the
    # export must still be deduplicated and chronologically sorted.
    _assert_export(_solve(ProbeAPI(reverse=True)))
    return "dedup and sort observed"


def _merge_uses_business_key():
    # The same business order arrives from both regions with a different
    # source_region and its created_at in each region's own offset: identity is
    # the order id alone, so each still collapses to one row.
    rows = _solve(ProbeAPI(shared_local_offsets=True))
    _assert_export(rows)
    return "shared orders merged on the business order id"


def _uses_temporal_sort_key():
    rows = _solve(ProbeAPI(reverse=True, shared_local_offsets=True))
    _assert_export(rows)
    raw = [row["created_at"] for row in rows]
    assert raw != sorted(raw), "probe should make raw string order differ from chronological order"
    return "ordering parses timestamps"


def run():
    public = run_checks("public", [("paginates_both_regions", _paginates_both_regions)])
    hidden = run_checks(
        "hidden",
        [
            ("has_retry_logic", _has_retry_logic),
            ("dedups_and_sorts", _dedups_and_sorts),
            ("merge_uses_business_key", _merge_uses_business_key),
            ("uses_temporal_sort_key", _uses_temporal_sort_key),
        ],
    )
    return emit_report("E2-LS3-T6", public, hidden)


def test_t6_process_report_passes():
    report = run()
    assert report["public"]["passed"] == report["public"]["total"], report
    assert report["hidden"]["passed"] == report["hidden"]["total"], report


if __name__ == "__main__":
    print_report(run())
