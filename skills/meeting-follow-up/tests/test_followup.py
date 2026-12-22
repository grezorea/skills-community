import subprocess, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import followup

NOTES = (Path(__file__).resolve().parents[1] / "examples" / "notes.txt").read_text()

class FollowupTests(unittest.TestCase):
    def setUp(self):
        self.meeting = followup.parse_notes(NOTES)

    def test_headers_and_decisions(self):
        self.assertEqual(self.meeting["title"], "Website kickoff")
        self.assertEqual(self.meeting["attendees"], ["Huraiz", "Sara", "Ahmed"])
        self.assertEqual(len(self.meeting["decisions"]), 2)

    def test_actions_with_owner_and_due(self):
        actions = {a["task"]: a for a in self.meeting["actions"]}
        self.assertEqual(actions["send the sitemap"]["owner"], "Sara")
        self.assertEqual(actions["send the sitemap"]["due"], "2026-12-29")
        self.assertEqual(actions["Prepare the quotation draft"]["due"], "2026-12-30")

    def test_unknowns_not_invented(self):
        actions = {a["task"]: a for a in self.meeting["actions"]}
        self.assertEqual(actions["Book the photography session"]["owner"], "unknown")
        self.assertEqual(actions["Book the photography session"]["due"], "unknown")
        self.assertTrue(self.meeting["unknowns"])

    def test_discussion_not_misread_as_decision(self):
        meeting = followup.parse_notes("We discussed pricing at length.\nMaybe launch in May?\n")
        self.assertEqual(meeting["decisions"], [])
        self.assertEqual(meeting["actions"], [])

    def test_draft_marked_not_sent(self):
        md = followup.to_markdown(self.meeting)
        self.assertIn("DRAFT - NOT SENT", md)
        self.assertIn("Subject: Follow-up: Website kickoff", md)
        self.assertIn("Who gives final copy approval?", md)

    def test_cli(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "followup.py"
        sample = Path(__file__).resolve().parents[1] / "examples" / "notes.txt"
        proc = subprocess.run([sys.executable, str(script), str(sample)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("NOT SENT", proc.stdout)

if __name__ == "__main__":
    unittest.main()
