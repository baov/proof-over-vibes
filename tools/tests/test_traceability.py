"""The traceability record: three lines a script can check, and the examples the docs show."""

import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]
SCRIPT = REPOSITORY / "tools" / "check-traceability.py"
DOCUMENTED = (
    "agents/developer.md",
    "agents/shepherd.md",
    "agents/orchestrator.md",
    "skills/plan-driven-dev/SKILL.md",
)


def load_checker():
    spec = importlib.util.spec_from_file_location("check_traceability", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _is_record(block):
    if block.startswith(("## Traceability", "Role:")):
        return True
    return "\nRole:" in block and "\nPlan:" in block and "\nOwner:" in block


def fenced_blocks(text):
    """The bodies of fenced blocks, info string ignored. Closing fences pair with openings."""
    blocks = []
    collecting = None
    for line in text.splitlines():
        if collecting is None:
            if line.startswith("```"):
                collecting = []
            continue
        if line.startswith("```"):
            blocks.append("\n".join(collecting).strip("\n"))
            collecting = None
            continue
        collecting.append(line)
    return blocks


def commit(subject, trailers, body=None):
    parts = [subject, ""]
    if body:
        parts.extend([body, ""])
    parts.append("\n".join(trailers))
    return "\n".join(parts) + "\n"


VALID = [
    "Role: developer",
    "Plan: add-user-export",
    "Owner: Ada Lovelace <ada@example.com>",
]


class TraceabilityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.checker = load_checker()

    def test_a_commit_with_a_body_and_a_further_trailer(self):
        message = commit(
            "Add the export",
            VALID + ["Signed-off-by: Ada Lovelace <ada@example.com>"],
            body="The list omits accounts closed this week.",
        )
        self.assertEqual(self.checker.check_commit(message), [])

    def test_a_missing_plan_and_an_unnamed_person(self):
        message = commit("Record the fix", ["Role: developer", "Plan: none", "Owner: unset"])
        self.assertEqual(self.checker.check_commit(message), [])

    def test_the_orchestrator_names_itself_on_its_own_commit(self):
        message = commit(
            "Archive the work folder",
            ["Role: orchestrator", "Plan: add-user-export", "Owner: Ada Lovelace <ada@example.com>"],
        )
        self.assertEqual(self.checker.check_commit(message), [])

    def test_the_skill_on_its_own_names_itself(self):
        message = commit(
            "Record the change",
            ["Role: plan-driven-dev", "Plan: add-user-export", "Owner: ada@example.com"],
        )
        self.assertEqual(self.checker.check_commit(message), [])

    def test_a_name_outside_ascii_is_a_person(self):
        owner = "Ada " + chr(0x00EB) + " Martin"
        message = commit("Record the change", ["Role: developer", "Plan: none", f"Owner: {owner}"])
        self.assertEqual(self.checker.check_commit(message), [])

    def test_crlf_and_a_trailing_blank_line_still_parse(self):
        message = commit("Record the change", VALID).replace("\n", "\r\n") + "\r\n"
        self.assertEqual(self.checker.check_commit(message), [])

    def test_trailers_without_a_subject_fail(self):
        errors = self.checker.check_commit("\n".join(VALID) + "\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("TRACE-001", errors[0])

    def test_trailers_stuck_to_the_subject_fail(self):
        errors = self.checker.check_commit("Record the change\n" + "\n".join(VALID) + "\n")
        self.assertIn("TRACE-001", errors[0])

    def test_a_subject_that_is_a_trailer_fails(self):
        errors = self.checker.check_commit(commit("Role: developer", VALID[1:]))
        self.assertIn("TRACE-001", errors[0])

    def test_a_subject_with_a_colon_is_still_a_subject(self):
        message = commit("Fix: the export of inactive users", VALID)
        self.assertEqual(self.checker.check_commit(message), [])

    def test_the_three_trailers_come_first_and_once(self):
        wrong_order = commit("Record the change", ["Plan: none", "Role: developer", "Owner: unset"])
        self.assertIn("TRACE-002", self.checker.check_commit(wrong_order)[0])

        prose_after = commit("Record the change", VALID + ["Done."])
        self.assertIn("TRACE-002", self.checker.check_commit(prose_after)[0])

        repeated = commit("Record the change", VALID + ["Role: orchestrator"])
        self.assertIn("TRACE-002", self.checker.check_commit(repeated)[0])

        another_first = commit(
            "Record the change",
            ["Signed-off-by: Ada Lovelace <ada@example.com>"] + VALID,
        )
        self.assertIn("TRACE-002", self.checker.check_commit(another_first)[0])

    def test_a_slug_is_kebab_case(self):
        for trailers in (
            ["Role: Developer", "Plan: none", "Owner: unset"],
            ["Role: developer", "Plan: Add Export", "Owner: unset"],
            ["Role: developer", "Plan: none-", "Owner: unset"],
        ):
            errors = self.checker.check_commit(commit("Record the change", trailers))
            self.assertIn("TRACE-003", errors[0], trailers)

    def test_the_owner_is_a_person_or_unset(self):
        for owner in ("none", "", "???", "x" * 201):
            trailers = ["Role: developer", "Plan: none", f"Owner: {owner}"]
            errors = self.checker.check_commit(commit("Record the change", trailers))
            self.assertTrue(errors and "TRACE-004" in errors[0], owner)

    def test_a_merge_request_section(self):
        description = (
            "The export omits accounts closed this week.\n\n"
            "## Traceability\n\n"
            "- Role: developer\n"
            "- Plan: add-user-export\n"
            "- Owner: Ada Lovelace <ada@example.com>\n"
        )
        self.assertEqual(self.checker.check_merge_request(description), [])

    def test_the_section_may_omit_the_blank_line_and_end_the_description(self):
        description = (
            "## Traceability\n"
            "- Role: developer\n"
            "- Plan: none\n"
            "- Owner: unset\n"
        )
        self.assertEqual(self.checker.check_merge_request(description), [])

    def test_a_missing_or_doubled_section_fails(self):
        self.assertIn("TRACE-005", self.checker.check_merge_request("No section here.\n")[0])
        doubled = (
            "## Traceability\n\n- Role: developer\n- Plan: none\n- Owner: unset\n\n"
            "## Traceability\n\n- Role: developer\n- Plan: none\n- Owner: unset\n"
        )
        self.assertIn("TRACE-005", self.checker.check_merge_request(doubled)[0])

    def test_a_section_with_the_wrong_shape_fails(self):
        swapped = "## Traceability\n\n- Plan: none\n- Role: developer\n- Owner: unset\n"
        self.assertIn("TRACE-005", self.checker.check_merge_request(swapped)[0])
        extra = (
            "## Traceability\n\n- Role: developer\n- Plan: none\n- Owner: unset\n"
            "- Note: later\n"
        )
        self.assertIn("TRACE-005", self.checker.check_merge_request(extra)[0])
        bad_owner = "## Traceability\n\n- Role: developer\n- Plan: none\n- Owner: none\n"
        self.assertIn("TRACE-004", self.checker.check_merge_request(bad_owner)[0])

    def test_the_documented_examples_pass(self):
        for relative in DOCUMENTED:
            text = (REPOSITORY / relative).read_text(encoding="utf-8")
            records = [block for block in fenced_blocks(text) if _is_record(block)]
            self.assertTrue(records, relative)
            for block in records:
                self._assert_example(relative, block)

    def test_the_glossary_names_the_record_and_the_human_owner(self):
        glossary = (REPOSITORY / "docs" / "glossary.md").read_text(encoding="utf-8")
        self.assertIn("| human owner |", glossary)
        self.assertIn("| traceability record |", glossary)

    def _assert_example(self, relative, block):
        if block.startswith("## Traceability"):
            errors = self.checker.check_merge_request(block)
        elif re.search(r"\n[ \t]*\n", block):
            errors = self.checker.check_commit(block)
        else:
            errors = self.checker.check_commit("Record the change\n\n" + block)
        self.assertEqual(errors, [], f"{relative}\n{block}")

    def test_explain_lists_every_rule(self):
        result = self._run("--explain")
        self.assertEqual(result.returncode, 0, result.stderr)
        for code, _ in self.checker.RULES:
            self.assertIn(code, result.stdout)

    def test_a_violation_on_stdin_exits_one(self):
        result = self._run("commit", stdin="Record the change\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("TRACE-001", result.stdout)

    def test_a_file_that_conforms_exits_zero(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "message.txt"
            path.write_text(commit("Record the change", VALID), encoding="utf-8")
            result = self._run("commit", "--file", str(path))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("conformant", result.stdout)

    def test_a_missing_kind_exits_two(self):
        result = self._run()
        self.assertEqual(result.returncode, 2)

    def _run(self, *arguments, stdin=""):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *arguments],
            input=stdin, capture_output=True, text=True,
        )


if __name__ == "__main__":
    unittest.main()
