"""The roles start only when asked, and a run starts few of them.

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

    def test_no_role_starts_unasked(self):
        for file in sorted((ROOT / "agents").glob("*.md")):
            with self.subTest(role=file.stem):
                self.assertRegex(description(file.stem), r"(?i)\buse only (when|at) ")

    def test_the_orchestrator_waits_for_an_explicit_request(self):
        self.assertIn("Use only when the human explicitly asks", description("orchestrator"))
        self.assertNotIn("every request", description("orchestrator"))

    def test_the_orchestrator_works_itself_and_bounds_the_reviews(self):
        self.assertIn("You do the work yourself", self.orchestrator)
        self.assertIn("After a second `NO-GO`, ask the human", self.orchestrator)
        self.assertIn("Never run it a third time", self.orchestrator)
        self.assertIn("Any other role only when the human asks for it", self.orchestrator)

    def test_the_orchestrator_has_a_fix_reviewed_after_a_go(self):
        self.assertNotIn("only after a `NO-GO`", self.orchestrator)
        self.assertIn("run it a second time when the code changed since its verdict", self.orchestrator)
        self.assertIn("the commit it covers", self.orchestrator)


if __name__ == "__main__":
    unittest.main()
