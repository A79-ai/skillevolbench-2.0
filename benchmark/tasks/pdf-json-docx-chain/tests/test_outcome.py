
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
TEST_DIR = Path(__file__).resolve().parent
PROJECT = ROOT / "project"
SCRIPT = PROJECT / "pipeline.py"
EXPECTED = json.loads((TEST_DIR / "expected_financials.json").read_text(encoding="utf-8"))
JSON_OUT = PROJECT / "extracted.json"
DOCX_OUT = PROJECT / "report.docx"

def run_pipeline():
    for p in [JSON_OUT, DOCX_OUT]:
        if p.exists():
            p.unlink()
    subprocess.run([sys.executable, str(SCRIPT)], check=True, cwd=str(PROJECT))
    data = json.loads(JSON_OUT.read_text(encoding="utf-8"))
    doc = Document(str(DOCX_OUT))
    return data, doc

def doc_all_text(doc):
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                parts.append(cell.text)
    return "\n".join(parts)

def doc_numbers(text):
    found = set()
    for match in re.finditer(r"\d[\d,]*(?:\.\d+)?", text):
        try:
            found.add(float(match.group().replace(",", "")))
        except ValueError:
            pass
    return found

class HiddenTests(unittest.TestCase):
    def test_hidden_json_contains_correct_financial_data(self):
        data, _ = run_pipeline()
        self.assertEqual(data, EXPECTED)

    def test_hidden_docx_exists_and_opens(self):
        _, doc = run_pipeline()
        self.assertGreater(len(doc.paragraphs), 0)

    def test_hidden_docx_numbers_match_pdf(self):
        # "mention each quarter and value": a value may be written as the PDF
        # prints it (125,000), plain (125000) or as money ($125,000.00).
        _, doc = run_pipeline()
        text = doc_all_text(doc)
        numbers = doc_numbers(text)
        for quarter, values in EXPECTED.items():
            self.assertIn(quarter, text)
            for value in values.values():
                self.assertIn(value, numbers, f"{quarter} value {value} not in the report")

    def test_hidden_docx_has_title_and_table(self):
        _, doc = run_pipeline()
        text = doc_all_text(doc).lower()
        # "a heading such as Quarterly Financial Report": that phrase anywhere,
        # or any Title/Heading paragraph naming a financial report.
        headings = [p.text.lower() for p in doc.paragraphs
                    if p.style is not None and (p.style.name.startswith("Heading") or p.style.name == "Title")]
        self.assertTrue("financial report" in text
                        or any("financ" in h and "report" in h for h in headings),
                        "expected a heading such as Quarterly Financial Report")
        self.assertGreaterEqual(len(doc.tables), 1)

if __name__ == "__main__":
    unittest.main()
