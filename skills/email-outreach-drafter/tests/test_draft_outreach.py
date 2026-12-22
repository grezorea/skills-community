import json, subprocess, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import draft_outreach as od

BRIEF = {"sender_name": "Huraiz", "sender_company": "Grezorea",
         "subject": "Pilot for {company}",
         "body": "Hi {first_name}, an idea for {company}.",
         "opt_out": "Reply 'unsubscribe' to opt out."}
RECIPIENTS = [{"first_name": "Sara", "company": "Retail Co", "email": "sara@retail.example"},
              {"first_name": "Ahmed", "company": "Logistics Co", "email": "ahmed@logi.example"},
              {"first_name": "", "company": "No Name", "email": "hi@noname.example"}]

class OutreachTests(unittest.TestCase):
    def test_optout_excluded_before_drafting(self):
        result = od.draft_all(BRIEF, RECIPIENTS, {"ahmed@logi.example"})
        self.assertEqual(result["excluded"], ["ahmed@logi.example"])
        self.assertEqual(result["counts"]["drafted"], 2)

    def test_domain_exclusion(self):
        self.assertTrue(od.is_excluded("anyone@blocked.example", {"blocked.example"}))
        self.assertFalse(od.is_excluded("a@ok.example", {"blocked.example"}))

    def test_missing_field_flagged_not_invented(self):
        result = od.draft_all(BRIEF, RECIPIENTS, set())
        draft = [d for d in result["drafts"] if d["company"] == "No Name"][0]
        self.assertEqual(draft["status"], "needs-review")
        self.assertIn("first_name", draft["missing_fields"])
        self.assertIn("MISSING", draft["body"])

    def test_optout_line_required_and_appended(self):
        with self.assertRaises(ValueError):
            od.draft_all({**BRIEF, "opt_out": ""}, RECIPIENTS, set())
        result = od.draft_all(BRIEF, RECIPIENTS[:1], set())
        self.assertIn("unsubscribe", result["drafts"][0]["body"])
        self.assertEqual(result["drafts"][0]["send_status"], "DRAFT - NOT SENT")

    def test_spam_and_deceptive_subject_warnings(self):
        warnings = od.spam_warnings("Re: ACT NOW!!!", "free money, guaranteed winner")
        joined = " ".join(warnings)
        self.assertIn("Re:", joined); self.assertIn("free money", joined)

    def test_cli_on_examples(self):
        base = Path(__file__).resolve().parents[1]
        proc = subprocess.run([sys.executable, str(base / "scripts" / "draft_outreach.py"),
                               str(base / "examples" / "brief.json"),
                               str(base / "examples" / "recipients.csv"),
                               "--exclude", str(base / "examples" / "optouts.txt")],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Excluded (opt-out): 1", proc.stdout)
        self.assertIn("Nothing has been sent", proc.stdout)

if __name__ == "__main__":
    unittest.main()
