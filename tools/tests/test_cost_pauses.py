"""The roles start only when asked, and a run pauses before it gets expensive.

These are prompt rules: the tests lock their text, not what a model does with it.
"""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]


def description(role):
    text = (ROOT / "agents" / f"{role}.md").read_text(encoding="utf-8")
    return re.search(r"^description: (.*)$", text, re.M).group(1)


class CostPauses(unittest.TestCase):
    def setUp(self):
        self.orchestrator = (ROOT / "agents/orchestrator.md").read_text(encoding="utf-8")
        self.organization = (ROOT / "docs/agent-organization.md").read_text(encoding="utf-8")

    def test_no_role_starts_unasked(self):
        for file in sorted((ROOT / "agents").glob("*.md")):
            with self.subTest(role=file.stem):
                self.assertRegex(description(file.stem), r"(?i)\buse only (when|at) ")

    def test_the_orchestrator_waits_for_an_explicit_request(self):
        self.assertIn("Use only when the human explicitly asks", description("orchestrator"))
        self.assertNotIn("every request", description("orchestrator"))

    def test_the_run_pauses_after_the_story_cut_and_after_two_corrections(self):
        for text in (self.orchestrator, self.organization):
            self.assertIn("cost pause", text.lower())
            self.assertIn("`pause-after:`", text)
        self.assertIn("**Pause after the story cut.**", self.orchestrator)

    def test_delegation_skips_only_the_first_pause(self):
        self.assertIn("Under `delegation: yes`, give the same figures and go on without asking",
                      self.orchestrator)
        self.assertIn("Delegation does not cover this pause", self.orchestrator)


if __name__ == "__main__":
    unittest.main()
