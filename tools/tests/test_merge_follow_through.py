"""The Shepherd loads merge-follow-through; the pass lives in the skill."""

import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]
ROLE = REPOSITORY / "agents" / "shepherd.md"
SKILL = REPOSITORY / "skills" / "merge-follow-through" / "SKILL.md"


class MergeFollowThroughTest(unittest.TestCase):
    def setUp(self):
        self.role = ROLE.read_text()
        self.skill = SKILL.read_text()

    def test_the_role_loads_the_skill(self):
        self.assertIn("`merge-follow-through`", self.role)
        self.assertIn("name: merge-follow-through", self.skill)

    def test_the_pass_lives_in_the_skill(self):
        self.assertIn("You make one pass and you return.", self.skill)
        self.assertNotIn("You make one pass and you return.", self.role)
        for kind in ("`fix`", "`question`", "`declined`"):
            self.assertIn(kind, self.skill)
        self.assertIn("clarify-with-choices", self.skill)
        self.assertIn("verdict: GO", self.skill)
        self.assertIn("premerge-review", self.skill)

    def test_the_skill_names_no_client_and_no_tool(self):
        for token in ("Claude", "Codex", "Cursor", "Gemini", "Copilot", "mcp__"):
            self.assertNotIn(token, self.skill)

    def test_a_go_counts_only_for_the_reviewed_commit(self):
        self.assertIn("git merge-base --is-ancestor <head> HEAD", self.skill)
        self.assertIn("git diff --name-only <head> HEAD", self.skill)
        self.assertIn("review-stale", self.skill)
        orchestrator = (REPOSITORY / "agents" / "orchestrator.md").read_text()
        self.assertIn("review-stale", orchestrator)

    def test_a_diagnosis_proof_is_not_a_go_on_the_diff(self):
        self.assertIn("-proof.md` is a verdict on a diagnosis", self.skill)
