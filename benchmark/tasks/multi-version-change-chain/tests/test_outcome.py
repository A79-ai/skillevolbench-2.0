import re
import runpy
import shutil
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "project"
OUTPUT = ROOT / "output" / "policy_history_report.md"


def plain(text):
    """Drop markdown bold/italics markers and turn en/em dashes into hyphens."""
    text = text.replace("**", "").replace("__", "")
    return text.replace("\u2013", "-").replace("\u2014", "-")


def run_script():
    outdir = ROOT / "output"
    if outdir.exists():
        shutil.rmtree(outdir)
    runpy.run_path(str(PROJECT / "analyze_policy_history.py"), run_name="__main__")
    return OUTPUT.read_text(encoding="utf-8").lower()


class TestOutcomePublic(unittest.TestCase):
    def test_round_sections_exist(self):
        report = run_script()
        self.assertIn("v1 -> v2", report)
        self.assertIn("v2 -> v3", report)

    def test_rollbacks_section_exists(self):
        self.assertIn("rollbacks", run_script())


class TestOutcomeHidden(unittest.TestCase):
    # Each change may be quoted as the policy writes it (10 AM \u2013 4 PM with an
    # en dash, $150 per month, 60-day) or paraphrased (10 am - 4 pm, $150/month,
    # 60 days); markdown bold is ignored. Every pattern still pins the changed value.
    def test_first_round_changes_are_covered(self):
        report = plain(run_script())
        hits = sum(
            re.search(pattern, report) is not None
            for pattern in [
                r"\b60(?:-| )days?\b",
                r"\b10(?::00)?\s*(?:am|a\.m\.)?\s*(?:-|to|until)\s*4(?::00)?\s*(?:pm|p\.m\.)",
                r"\$800\b",
                r"quarterly security briefings?",
                r"\$150\s*(?:/|per|a|each)\s*(?:month|mo)\b|\$150 monthly",
            ]
        )
        self.assertGreaterEqual(hits, 4)

    def test_second_round_changes_are_covered(self):
        report = plain(run_script())
        hits = sum(
            re.search(pattern, report) is not None
            for pattern in [
                r"march 1,? 2024|mar\.? 1,? 2024|2024-03-01",
                r"\b90(?:-| )days?\b",
                r"\$75\b",
                r"semi-?annual|twice a year|twice-yearly|twice yearly",
            ]
        )
        self.assertGreaterEqual(hits, 3)

    def test_rollbacks_identified(self):
        report = run_script()
        self.assertRegex(report, r"eligibility.*rolled back|rolled back.*eligibility")
        self.assertRegex(report, r"security.*rolled back|rolled back.*security")

    def test_net_changes_reflect_final_state(self):
        report = run_script()
        self.assertIn("net v1 -> v3 changes", report)
        self.assertIn("co-working stipend", report)
        self.assertIn("internet reimbursement", report)

    def test_rolled_back_items_do_not_appear_as_net_changes(self):
        report = run_script()
        net_section = report.split("## net v1 -> v3 changes", 1)[1]
        self.assertNotRegex(net_section, r"\beligibility\b")
        self.assertNotRegex(net_section, r"quarterly security briefings")


if __name__ == "__main__":
    unittest.main()
