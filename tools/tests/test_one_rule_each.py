"""Rules that several skills and roles share, and that once said different things.

These are prompt rules: the tests lock their text, not what a model does with it.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class OneRuleEach(unittest.TestCase):
    def setUp(self):
        self.plan = read("skills/plan-driven-dev/SKILL.md")
        self.review = read("skills/premerge-review/SKILL.md")
        self.proof = read("skills/acceptance-proof/SKILL.md")
        self.reviewer = read("agents/reviewer.md")
        self.orchestrator = read("agents/orchestrator.md")

    def test_a_fix_replays_the_whole_proof_everywhere(self):
        self.assertIn("replay the whole plan", self.proof)
        self.assertIn("replay the whole proof on the new commit", self.orchestrator)
        self.assertNotIn("prove again what the fix touches", self.orchestrator)

    def test_committing_the_proof_does_not_make_it_stale(self):
        self.assertIn("or only the record of the run changed since", self.reviewer)

    def test_the_change_is_committed_before_it_is_proven_and_reviewed(self):
        closing = self.plan.split("## Step 6 — Closing\n", 1)[1]
        self.assertLess(closing.index("Commit the slice on its branch"), closing.index("Count the reviewed lines"))
        phase = self.review.split("## Phase 0", 1)[1].split("## Phase 1", 1)[0]
        self.assertIn("git status --short", phase)

    def test_the_reports_have_one_place(self):
        self.assertIn("in the checkout the session started from", self.review.split("### Report structure", 1)[1])
        self.assertIn("Commit that folder on the branch", self.proof)

    def test_a_fix_continues_on_the_branch_it_corrects(self):
        step = self.plan.split("## Step 5", 1)[1].split("## Step 6", 1)[0]
        self.assertIn("same branch and same plan", step)
        after = self.review.split("### After the verdict", 1)[1]
        self.assertEqual(after.count("on the same branch"), 2)

    def test_a_sensitive_zone_is_named_and_does_not_escalate_by_itself(self):
        self.assertNotIn("Set `escalate` when the diff touches a zone", self.reviewer)
        self.assertIn("does not change the status", self.reviewer)
        self.assertIn("a person merges it", self.orchestrator)

    def test_a_role_says_when_the_plan_stops(self):
        self.assertIn("**When a role runs this skill**", self.plan)

    def test_the_line_for_every_change_is_a_choice(self):
        for name in ("README.md", "install.sh"):
            with self.subTest(name=name):
                self.assertIn("every feature and bug fix", read(name))
        self.assertNotIn("**Then add this line", read("README.md"))


if __name__ == "__main__":
    unittest.main()
