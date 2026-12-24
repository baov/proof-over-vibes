"""A role loads its skills as its first action, not on a mere mention.

Run as a subagent with a detailed prompt, the Planner and the Developer skipped
the skills their introduction named, and loaded only the one tied to an action.
Told only how many tests to write, the Developer wrote them all in one block,
even with the loop of `plan-driven-dev` in its context.
"""

import re
import unittest
from pathlib import Path

AGENTS = Path(__file__).resolve().parents[2] / "agents"
FIRST_LOADS = {
    "planner": {"plan-driven-dev"},
    "developer": {"plan-driven-dev", "behavior-driven-testing"},
}


class RoleSkillsTest(unittest.TestCase):
    def test_the_role_loads_its_skills_before_it_reads_the_work_folder(self):
        for role, skills in FIRST_LOADS.items():
            with self.subTest(role=role):
                text = (AGENTS / f"{role}.md").read_text()
                steps = text.partition("## What you do")[2]
                order = re.search(r"Before you read the work folder, load ([^:]*):", steps)
                self.assertIsNotNone(order, "no loading step")
                self.assertEqual(set(re.findall(r"`([^`]+)`", order[1])), skills)

    def test_the_developer_takes_the_rules_one_at_a_time_and_records_each_failure(self):
        steps = (AGENTS / "developer.md").read_text().partition("## What you do")[2]
        self.assertRegex(steps, r"one at a time[^.]*write the test of one rule[^.]*then write the test of the next rule")
        self.assertRegex(steps, r'"Red seen" heading, write one line per test')


if __name__ == "__main__":
    unittest.main()
