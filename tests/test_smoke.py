import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from docx import Document
from openpyxl import Workbook


ROOT = Path(__file__).resolve().parents[1]


class GradeSmokeTests(unittest.TestCase):
    def run_report(self, source, output, first, second):
        return subprocess.run(
            [
                sys.executable, str(ROOT / "main.py"), str(source),
                "--columns", first, second, "--year", "2026",
                "--output-dir", str(output),
            ],
            text=True, capture_output=True, check=True,
        )

    def test_bundled_workbook(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "new-output"
            self.run_report(ROOT / "dummy.xlsx", output, "Grunnleggende", "Avansert")
            self.assertTrue((output / "karakterer.png").read_bytes().startswith(b"\x89PNG"))
            report = Document(output / "karakterrapport.docx")
            self.assertEqual(len(report.inline_shapes), 1)

    def test_arbitrary_headers_failing_grade_and_incomplete_pair(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            workbook = Workbook()
            for row in [(" Før ", "Etter"), (1, 3), (3, 4), (5, 4), (None, 6)]:
                workbook.active.append(row)
            workbook.save(root / "fictional.xlsx")
            self.run_report(root / "fictional.xlsx", root, "Før", "Etter")
            report = Document(root / "karakterrapport.docx")
            text = "\n".join(para.text for para in report.paragraphs)
            self.assertIn("Antall stryk (1): 1", text)
            self.assertIn("Antall toppkarakterer (6): 1", text)
            self.assertIn("3 komplette par, df = 2", text)
