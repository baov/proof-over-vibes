"""What a later session needs from the plan and from the brief, and what follows the plan."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LINE = ("A feature or a bug fix in this project goes through the `plan-driven-dev` skill, then through the skills it names. "
        "A role that is running follows its own instructions instead.")
SKILL = ROOT / "skills" / "plan-driven-dev" / "SKILL.md"


class PlanDrivenDevTest(unittest.TestCase):
    def setUp(self):
        self.text = SKILL.read_text(encoding="utf-8")

    def part(self, start, end):
        return self.text.split(start, 1)[1].split(end, 1)[0]

    def test_the_plan_copies_the_parts_left_for_later(self):
        section = self.part("## 7. Out of scope\n", "## 8.")
        self.assertIn("parts left for later: copy them here word for word", section)

    def test_the_brief_copies_the_parts_left_for_later(self):
        role = (ROOT / "agents" / "orchestrator.md").read_text(encoding="utf-8")
        self.assertIn("`Later parts` section that copies them word for word", role)

    def test_the_readme_and_the_installer_give_the_same_line(self):
        for name in ("README.md", "install.sh"):
            with self.subTest(name=name):
                self.assertIn(LINE, (ROOT / name).read_text(encoding="utf-8"))

    def test_the_closing_names_the_skills_that_follow_in_order(self):
        closing = self.part("## Step 6 — Closing\n", "1. **Check")
        places = [closing.index(f"`{name}`") for name in
                  ("acceptance-proof", "premerge-review", "merge-follow-through")]
        self.assertEqual(places, sorted(places))


if __name__ == "__main__":
    unittest.main()
