import subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import clean_csv

ROWS = [{"First Name": " Sara ", "Email Address": "SARA@Example.com", "Notes": "a   b"},
        {"First Name": "Ahmed", "Email Address": "ahmed@example.com", "Notes": ""},
        {"First Name": "Sara", "Email Address": "sara@example.com", "Notes": "a b"},
        {"First Name": "", "Email Address": "", "Notes": ""}]

class CleanTests(unittest.TestCase):
    def test_headers_trim_and_email_case(self):
        cleaned, report = clean_csv.clean(ROWS)
        self.assertEqual(list(cleaned[0].keys()), ["first_name", "email_address", "notes"])
        self.assertEqual(cleaned[0]["first_name"], "Sara")
        self.assertEqual(cleaned[0]["email_address"], "sara@example.com")
        self.assertEqual(cleaned[0]["notes"], "a b")
        self.assertGreater(report["cells_trimmed"], 0)

    def test_empty_and_exact_duplicates_removed(self):
        cleaned, report = clean_csv.clean(ROWS)
        self.assertEqual(report["empty_rows_dropped"], 1)
        self.assertEqual(report["duplicate_rows_removed"], 1)
        self.assertEqual(report["rows_out"], 2)

    def test_key_dedupe_keeps_first_and_reports(self):
        rows = [{"Email": "a@x.com", "Name": "First"},
                {"Email": "A@x.com", "Name": "Second"},
                {"Email": "b@x.com", "Name": "Third"}]
        cleaned, report = clean_csv.clean(rows, key_columns=["email"])
        self.assertEqual([r["name"] for r in cleaned], ["First", "Third"])
        self.assertEqual(report["key_duplicates_removed"], 1)

    def test_missing_reported_not_filled(self):
        cleaned, report = clean_csv.clean(ROWS)
        self.assertEqual(report["missing_by_column"]["notes"], 1)
        self.assertEqual(cleaned[1]["notes"], "")

    def test_numbers_and_dates_untouched(self):
        rows = [{"Amount": "1,250.50", "Date": "22/12/2026"}]
        cleaned, _ = clean_csv.clean(rows)
        self.assertEqual(cleaned[0]["amount"], "1,250.50")
        self.assertEqual(cleaned[0]["date"], "22/12/2026")

    def test_cli_and_refuses_overwrite(self):
        base = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "cleaned.csv"
            proc = subprocess.run([sys.executable, str(base / "scripts" / "clean_csv.py"),
                                   str(base / "examples" / "messy.csv"), "--out", str(out),
                                   "--key", "email_address"],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("sara@example.com", out.read_text())
            proc = subprocess.run([sys.executable, str(base / "scripts" / "clean_csv.py"),
                                   str(base / "examples" / "messy.csv"),
                                   "--out", str(base / "examples" / "messy.csv")],
                                  capture_output=True, text=True)
            self.assertNotEqual(proc.returncode, 0)

if __name__ == "__main__":
    unittest.main()
