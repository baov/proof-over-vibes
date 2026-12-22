"""Locks the review-queue contract across the organization doc and the two roles.

The install test parses skill names out of backtick spans in the role table.
These checks keep that table parseable and keep the queue rules from drifting
between the Orchestrator, the Shepherd and the metrics section.
"""

import sys
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
if str(TESTS) not in sys.path:
    sys.path.insert(0, str(TESTS))

from test_install import REPOSITORY, ROLES, documented_roles  # noqa: E402


class ReviewQueueTest(unittest.TestCase):
    def setUp(self):
        self.org = (REPOSITORY / "docs" / "agent-organization.md").read_text()
        self.orchestrator = (REPOSITORY / "agents" / "orchestrator.md").read_text()
        self.shepherd = (REPOSITORY / "agents" / "shepherd.md").read_text()

    def test_role_table_keeps_backtick_skill_lists(self):
        table = documented_roles()
        self.assertEqual(sorted(table), ROLES)
        skills = {p.name for p in (REPOSITORY / "skills").iterdir() if p.is_dir()}
        text = self.org
        for line in text.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 4:
                continue
            role = cells[0].lower().replace(" ", "-")
            if role not in ROLES:
                continue
            if cells[1].startswith("none"):
                self.assertEqual(table[role][0], [], role)
                continue
            named = table[role][0]
            self.assertTrue(named, f"{role}: skill names must stay in backticks")
            self.assertTrue(set(named) <= skills, f"{role}: {named}")

    def test_metrics_record_the_review_bottleneck(self):
        metrics = self.org.split("## Metrics", 1)[1].split("\n## ", 1)[0]
        for line in (
            "open-merge-requests:",
            "oldest-open-merge-request:",
            "go-to-merge:",
        ):
            self.assertIn(line, metrics)
        self.assertIn("or 2 when the line is absent", self.org)
        self.assertIn("review-wip:", self.org)

    def test_both_roles_hold_a_new_merge_request_at_the_limit(self):
        self.assertIn("do not open", self.shepherd)
        self.assertIn("`merge_request: waiting`", self.shepherd)
        self.assertIn("no merge request was opened", self.shepherd)
        self.assertIn("Resume a held change", self.orchestrator)
        self.assertIn("Before the first run of `developer`", self.orchestrator)
        self.assertIn("review-queue: held", self.orchestrator)
        for text in (self.orchestrator, self.shepherd, self.org):
            self.assertIn("review-wip:", text)
            self.assertIn("review-wip-override: yes", text)
            self.assertIn("review-queue", text)
            self.assertIn("or 2 when the line is absent", text)

    def test_changelog_records_the_review_queue(self):
        changelog = (REPOSITORY / "CHANGELOG.md").read_text()
        self.assertIn("review-wip:", changelog)
        self.assertIn("open-merge-requests:", changelog)
        self.assertIn("go-to-merge:", changelog)
