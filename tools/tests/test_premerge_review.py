"""Locks the risk-based reading rules of premerge-review.

The acceptance proof and the tests come before the production code.
Line-by-line reading stays on the critical zones. An irreversible change
is critical, at maximum review depth. Security, authentication,
authorization, payment and data integrity never drop below standard depth.
"""

import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]


class PremergeReviewDoctrineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = (REPOSITORY / "skills" / "premerge-review" / "SKILL.md").read_text()
        cls.reviewer = (REPOSITORY / "agents" / "reviewer.md").read_text()
        cls.workflows = (REPOSITORY / "workflows.md").read_text()
        changelog = (REPOSITORY / "CHANGELOG.md").read_text()
        cls.unreleased, _, _ = changelog.partition("## [0.5.0]")

    def test_description_names_the_reading_order_and_stays_short(self):
        description = self.skill.split("---", 2)[1].split("description:", 1)[1].strip()
        self.assertLessEqual(len(description), 1024)
        self.assertIn("acceptance proof", description)
        self.assertIn("irreversible", description)

    def test_the_report_says_whether_the_author_reviewed(self):
        report = self.skill.split("### Report structure", 1)[1]
        template = report.split("```markdown", 1)[1].split("```", 1)[0]
        self.assertIn(
            "**Reviewed by**: the session that wrote the code | a separate session", template
        )
        self.assertIn("never changes the verdict", self.skill)

    def test_irreversible_changes_are_read_at_maximum_depth(self):
        self.assertIn("maximum review depth", self.skill)
        self.assertIn("introduces or changes", self.skill)
        self.assertIn("without changing that behavior", self.skill)
        for phrase in (
            "Data deletion",
            "cannot be reversed",
            "email",
            "webhook",
            "billing",
            "public state",
        ):
            self.assertIn(phrase, self.skill)

    def test_guardrail_holds_security_auth_payment_and_data_integrity(self):
        self.assertIn(
            "Security, authentication, authorization, payment, and data integrity "
            "never drop below standard depth",
            self.skill,
        )

    def test_proof_and_tests_are_read_before_the_code(self):
        self.assertIn(
            "Read the acceptance proof and the tests before the production code.",
            self.skill,
        )
        order = self.skill.split("### Reading order:", 1)[1].split("### Angle 1", 1)[0]
        proof = order.index("acceptance proof")
        tests = order.index("The tests")
        code = order.index("The production code")
        self.assertLess(proof, tests)
        self.assertLess(tests, code)
        self.assertNotIn("At low criticality, ignore them", self.skill)

    def test_a_low_risk_change_is_not_read_line_by_line_in_full(self):
        self.assertIn("not read line by line", self.skill)
        self.assertNotIn("a diff is read in full", self.skill)
        self.assertNotIn("even at low level, a diff is read in full", self.skill)
        self.assertIn("**Reading**:", self.skill)

    def test_workflows_and_the_reviewer_restate_the_same_rule(self):
        self.assertNotIn(
            "A diff is read in full whatever its criticality", self.workflows
        )
        self.assertIn("acceptance proof", self.workflows)
        self.assertIn("irreversible", self.workflows)
        self.assertIn("never drop below standard depth", self.workflows)
        self.assertNotIn("Review the diff in full", self.reviewer)
        self.assertIn("acceptance proof", self.reviewer)
        self.assertIn("irreversible", self.reviewer)
        self.assertIn("data integrity", self.reviewer)
        self.assertIn("introduces or changes", self.reviewer)

    def test_a_fix_made_after_a_go_is_reviewed(self):
        after = self.skill.split("### After the verdict", 1)[1]
        self.assertIn("**Code changed after a GO**", after)
        self.assertIn("the verdict holds only for the commit it was given on", after)
        self.assertIn("git diff <reviewed head>..HEAD", after)
        self.assertIn("names the commits nobody reviewed", after)
        self.assertIn("the code changed since your `GO`", self.reviewer)

    def test_changelog_records_the_change_under_unreleased(self):
        self.assertIn("Risk-based pre-merge review", self.unreleased)
        self.assertIn("irreversible", self.unreleased)
