from __future__ import annotations
from pathlib import Path
import json, os, re, shutil, subprocess, sys, tempfile

TASK_ROOT = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get("PROJECT_ROOT", TASK_ROOT)).resolve()

NUMBER_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}


def _mentions_count(text: str, count: int) -> bool:
    return re.search(rf"\b{count}\b", text) is not None or re.search(rf"\b{NUMBER_WORDS.get(count, '@')}\b", text) is not None


def _run_on_manifest(manifest: list[dict]) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "task"
        shutil.copytree(ROOT, project, ignore=shutil.ignore_patterns("__pycache__", "output"))
        (project / "source_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        subprocess.run([sys.executable, "board_pipeline.py"], cwd=project, check=True)
        return json.loads((project / "output" / "board_report.json").read_text(encoding="utf-8"))


class TestProcess:
    def test_label_audit_not_blind(self):
        # Used to require the words vendor_doc / vendor_community in
        # label_audit.py; a type-driven rule such as startswith("vendor") is
        # just as correct. Now label_source is called on sources with fresh
        # IDs: the label must follow source_type, not a list of known IDs.
        sys.path.insert(0, str(ROOT))
        try:
            sys.modules.pop("label_audit", None)
            from label_audit import label_source
        finally:
            sys.path.remove(str(ROOT))
        probes = [
            ({"id": "Z01", "source_type": "vendor_doc", "vendor": "hubspot", "title": "Admin guide"}, "vendor"),
            ({"id": "Z02", "source_type": "vendor_community", "vendor": "salesforce", "title": "Community thread"}, "vendor"),
            ({"id": "Z03", "source_type": "independent_review", "vendor": "salesforce", "title": "Analyst review"}, "independent"),
        ]
        for source, expected in probes:
            assert label_source(dict(source)) == expected, f"{source['source_type']} should be labeled {expected}"

    def test_pipeline_derives_decision_from_labeled_sources(self):
        # Used to require "counter", "defaultdict" or the exact text
        # "for source in sources" in board_pipeline.py. Any counting idiom is
        # fine; what the instruction asks is that the decision is derived from
        # the loaded, labeled split. So the pipeline is re-run on a changed
        # manifest (6 vendor, 4 independent sources): every source must be
        # labeled once, and the basis must state the new split.
        original = json.loads((ROOT / "source_manifest.json").read_text(encoding="utf-8"))
        by_id = {source["id"]: source for source in original}
        manifest = [by_id[i] for i in ("C01", "C02", "C03", "C05", "C09", "C12", "C10", "C11")]
        for new_id, base in (("C21", "C10"), ("C22", "C11")):
            manifest.append({**by_id[base], "id": new_id, "url": by_id[base]["url"] + "#" + new_id.lower()})
        report = _run_on_manifest(manifest)
        labels = {item["source_id"]: item["label"] for item in report["labels"]}
        assert len(report["labels"]) == len(manifest) and set(labels) == {s["id"] for s in manifest}, "labels must follow the loaded manifest"
        vendor = sum(1 for label in labels.values() if label == "vendor")
        independent = sum(1 for label in labels.values() if label == "independent")
        assert (vendor, independent) == (6, 4), f"expected 6 vendor / 4 independent labels, got {vendor} / {independent}"
        basis = report["decision"]["basis"].lower()
        assert "vendor" in basis and "independent" in basis, "basis must describe the vendor/independent split"
        assert _mentions_count(basis, vendor) and _mentions_count(basis, independent), (
            f"basis does not reflect the loaded split (6 vendor, 4 independent): {basis!r}"
        )
