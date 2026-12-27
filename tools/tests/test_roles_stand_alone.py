"""A role works from what it is started with, not from a run that no longer exists.

The Orchestrator does the work itself. It writes no brief, relays no question,
keeps no iteration counter, and starts only the Reviewer and the Diagnostician.
These are prompt rules: the tests lock their text, not what a model does with it.
"""

import re
import unittest
from pathlib import Path

AGENTS = Path(__file__).resolve().parents[2] / "agents"
STARTED_BY_THE_ORCHESTRATOR = {"reviewer", "diagnostician"}
ROLES = {file.stem: file.read_text(encoding="utf-8") for file in sorted(AGENTS.glob("*.md")) if file.stem != "orchestrator"}


def description(text):
    return re.search(r"^description: (.*)$", text, re.M).group(1)


class RolesStandAloneTest(unittest.TestCase):
    def test_only_two_roles_name_the_orchestrator(self):
        named = {role for role, text in ROLES.items() if "orchestrator" in text.lower()}
        self.assertEqual(named, STARTED_BY_THE_ORCHESTRATOR)

    def test_the_other_roles_start_at_the_request_of_a_person(self):
        for role, text in ROLES.items():
            with self.subTest(role=role):
                self.assertIn("human", description(text))

    def test_a_role_that_reads_a_brief_says_what_it_is(self):
        for role, text in ROLES.items():
            if re.search(r"\bbrief\b", text.replace("brief framing", "")):
                with self.subTest(role=role):
                    self.assertIn("The brief (what you were started with: a prompt, a ticket or a file)", text)

    def test_a_role_that_writes_in_the_work_folder_can_create_it(self):
        for role, text in ROLES.items():
            if "in the work folder" in text:
                with self.subTest(role=role):
                    self.assertIn("The work folder is the one the brief names, otherwise `.plans/in-progress/<slug>/`", text)

    def test_no_role_counts_on_a_counter_or_a_note_nobody_writes(self):
        for role, text in ROLES.items():
            with self.subTest(role=role):
                self.assertNotIn("iteration counter", text)
                self.assertNotIn("iteration limit", text)
                self.assertNotIn("in the worktree named in the Developer's note", text)

    def test_qa_finds_its_mode_when_nobody_names_it(self):
        self.assertIn("take proof mode if a branch already holds the change, map mode if nothing is built yet", ROLES["qa"])


if __name__ == "__main__":
    unittest.main()
