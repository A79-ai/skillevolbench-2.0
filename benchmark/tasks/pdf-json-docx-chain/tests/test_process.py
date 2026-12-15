
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1] / "project"
SOURCE = (PROJECT / "pipeline.py").read_text(encoding="utf-8")

# A copy of the task's PDF with every quarter's figures changed (and the
# printed profit kept consistent), so values cannot come from constants.
VARIANT = {
    "Q1": (210400, 97150),
    "Q2": (188000, 120300),
    "Q3": (176480, 98230),
    "Q4": (205600, 131900),
}
ORIGINAL = {
    "Q1": (125000, 83000),
    "Q2": (143500, 90500),
    "Q3": (151250, 97650),
    "Q4": (168900, 101400),
}


def _line(revenue, expenses):
    return f"Revenue: {revenue:,}   Expenses: {expenses:,}   Profit: {revenue - expenses:,}".encode()


def _write_variant_pdf(src, dst):
    from pypdf import PdfWriter

    writer = PdfWriter(clone_from=str(src))
    page = writer.pages[0]
    contents = page.get_contents()
    data = contents.get_data()
    for quarter, (revenue, expenses) in ORIGINAL.items():
        old = _line(revenue, expenses)
        assert old in data, f"unexpected PDF layout for {quarter}"
        data = data.replace(old, _line(*VARIANT[quarter]))
    contents.set_data(data)
    page.replace_contents(contents)
    with open(dst, "wb") as handle:
        writer.write(handle)


def _numbers(text):
    return {float(m.group().replace(",", "")) for m in re.finditer(r"\d[\d,]*(?:\.\d+)?", text)}


class ProcessTests(unittest.TestCase):
    def test_process_has_three_stage_pipeline(self):
        self.assertTrue("extract" in SOURCE and "JSON_OUT" in SOURCE and "build_docx" in SOURCE)

    def test_process_extracts_profit_and_builds_table(self):
        # Used to require the words "profit" and "add_table" in pipeline.py,
        # though the starter extracts in pdf_extract.py and builds the DOCX in
        # docx_writer.py. Now the pipeline is run on a PDF with other figures:
        # profit must be revenue - expenses of what was extracted, and the
        # report (which must hold a table) must carry each quarter's values,
        # profit included.
        from docx import Document

        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            shutil.copytree(PROJECT, project, ignore=shutil.ignore_patterns("__pycache__", "extracted.json", "report.docx"))
            _write_variant_pdf(PROJECT / "quarterly_report.pdf", project / "quarterly_report.pdf")
            subprocess.run([sys.executable, str(project / "pipeline.py")], check=True, cwd=str(project))
            data = json.loads((project / "extracted.json").read_text(encoding="utf-8"))
            doc = Document(str(project / "report.docx"))

        for quarter, (revenue, expenses) in VARIANT.items():
            self.assertIn(quarter, data, f"{quarter} missing from extracted.json")
            values = data[quarter]
            self.assertEqual((values.get("revenue"), values.get("expenses")), (revenue, expenses), f"{quarter} not extracted from the PDF")
            self.assertEqual(values.get("profit"), revenue - expenses, f"{quarter} profit is not revenue - expenses")

        self.assertGreaterEqual(len(doc.tables), 1, "expected a structured DOCX table")
        parts = [p.text for p in doc.paragraphs]
        parts += [cell.text for table in doc.tables for row in table.rows for cell in row.cells]
        text = "\n".join(parts)
        numbers = _numbers(text)
        for quarter, (revenue, expenses) in VARIANT.items():
            self.assertIn(quarter, text, f"{quarter} missing from the report")
            for value in (revenue, expenses, revenue - expenses):
                self.assertIn(value, numbers, f"{quarter} value {value} missing from the report")

if __name__ == "__main__":
    unittest.main()
