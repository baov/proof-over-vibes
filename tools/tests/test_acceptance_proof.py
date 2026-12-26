"""A result nobody could observe is never presented as proven."""

import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "skills" / "acceptance-proof"


class AcceptanceProofTest(unittest.TestCase):
    def test_a_result_outside_the_app_is_named_as_not_proven(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name it as not proven in the summary of the report", text)
        self.assertIn("in the text of the merge request", text)
        template = (SKILL / "references" / "report-template.md").read_text(encoding="utf-8")
        self.assertIn("- Not proven: <result that happens outside the app>", template)


if __name__ == "__main__":
    unittest.main()
