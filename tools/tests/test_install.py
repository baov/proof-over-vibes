"""Runs install.sh on a throwaway project and checks the files it leaves behind."""

import re
import subprocess
import tempfile
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]
ROLES = sorted(p.stem for p in (REPOSITORY / "agents").glob("*.md"))
SKILLS = {p.name for p in (REPOSITORY / "skills").iterdir() if p.is_dir()}
CORE = ["Read", "Write", "Edit", "Bash", "Grep", "Glob"]


def documented_roles():
    """The role table of the organization: {role: (skills, judges)}."""
    text = (REPOSITORY / "docs" / "agent-organization.md").read_text()
    table = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 4:
            continue
        role = cells[0].lower().replace(" ", "-")
        if role not in ROLES:
            continue
        skills = [] if cells[1].startswith("none") else re.findall(r"`([a-z-]+)`", cells[1])
        table[role] = (skills, cells[2] == "yes")
    return table


class InstallTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = Path(folder.name)
        self.agents = self.project / ".claude" / "agents"

    def run_install(self, *options, client="claude"):
        return subprocess.run(
            [str(REPOSITORY / "install.sh"), "--scope", "project", "--into",
             str(self.project), "--client", client, *options],
            capture_output=True, text=True,
        )

    def install(self, *options, **kwargs):
        result = self.run_install("--with-agents", *options, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def role(self, name):
        """(frontmatter as {field: value or list}, body) of an installed role."""
        _, head, body = (self.agents / f"{name}.md").read_text().split("---\n", 2)
        fields, key = {}, None
        for line in head.splitlines():
            if line.startswith("#"):
                continue
            if line.startswith("  - "):
                fields[key].append(line[4:])
                continue
            key, _, value = line.partition(":")
            fields[key] = value.strip() or []
        return fields, body

    def tools(self, name):
        return [t.strip() for t in self.role(name)[0]["tools"].split(",")]

    # --- without the new options ---------------------------------------------

    def test_default_install_links_the_role_files(self):
        self.install()
        for name in ROLES:
            self.assertTrue((self.agents / f"{name}.md").is_symlink(), name)

    # --- lean ----------------------------------------------------------------

    def test_lean_gives_every_role_the_core_tools_only(self):
        self.install("--lean")
        self.assertEqual(self.tools("developer"), CORE)

    def test_lean_lets_the_orchestrator_run_agents_and_ask_the_human(self):
        self.install("--lean")
        self.assertEqual(self.tools("orchestrator"),
                         CORE + ["Agent", "SendMessage", "AskUserQuestion"])

    def test_lean_lets_the_product_manager_search_the_web(self):
        self.install("--lean")
        self.assertIn("WebSearch", self.tools("product-manager"))
        self.assertIn("WebFetch", self.tools("product-manager"))

    def test_lean_never_gives_the_skill_tool(self):
        self.install("--lean")
        for name in ROLES:
            self.assertNotIn("Skill", self.tools(name), name)

    def test_lean_preloads_the_skills_the_organization_documents(self):
        self.install("--lean")
        table = documented_roles()
        self.assertEqual(sorted(table), ROLES)
        for name, (skills, _) in table.items():
            preloaded = self.role(name)[0].get("skills", [])
            self.assertTrue(set(skills) <= set(preloaded), f"{name}: {preloaded}")
            self.assertTrue(set(preloaded) - set(skills) <= {"clarify-with-choices"}, name)
            self.assertTrue(set(preloaded) <= SKILLS, name)

    def test_lean_preloads_the_question_doctrine_where_a_skill_defers_to_it(self):
        self.install("--lean")
        for name, (skills, _) in documented_roles().items():
            defers = any(
                "clarify-with-choices" in (REPOSITORY / "skills" / s / "SKILL.md").read_text()
                for s in skills)
            preloaded = self.role(name)[0].get("skills", [])
            self.assertEqual("clarify-with-choices" in preloaded, defers, name)

    def test_lean_keeps_name_description_and_body(self):
        self.install("--lean")
        for name in ROLES:
            source = (REPOSITORY / "agents" / f"{name}.md").read_text().split("---\n", 2)
            fields, body = self.role(name)
            self.assertEqual(body, source[2], name)
            self.assertEqual(fields["name"], name)
            self.assertIn(f"description: {fields['description']}\n", source[1])

    def test_role_tools_adds_to_one_role_and_repeats(self):
        self.install("--lean", "--role-tools", "qa=mcp__browser", "--role-tools",
                     "qa=mcp__tracker__comment,WebFetch")
        self.assertEqual(self.tools("qa"),
                         CORE + ["mcp__browser", "mcp__tracker__comment", "WebFetch"])
        self.assertEqual(self.tools("developer"), CORE)

    def test_lean_warns_that_project_tools_are_gone(self):
        self.assertIn("--role-tools", self.install("--lean").stdout)

    # --- models and efforts --------------------------------------------------

    def test_judges_and_others_get_their_own_model_and_effort(self):
        self.install("--judge-model", "big", "--judge-effort", "high",
                     "--other-model", "small", "--other-effort", "low")
        for name, (_, judges) in documented_roles().items():
            fields = self.role(name)[0]
            self.assertEqual((fields["model"], fields["effort"]),
                             ("big", "high") if judges else ("small", "low"), name)
            self.assertNotIn("tools", fields, name)

    def test_an_option_left_out_writes_nothing(self):
        self.install("--other-effort", "medium")
        self.assertEqual(self.role("developer")[0]["effort"], "medium")
        self.assertNotIn("model", self.role("developer")[0])
        self.assertNotIn("effort", self.role("reviewer")[0])
        self.assertNotIn("model", self.role("reviewer")[0])

    # --- reinstalling --------------------------------------------------------

    def test_generating_over_links_leaves_the_repository_untouched(self):
        source = REPOSITORY / "agents" / "developer.md"
        before = source.read_text()
        self.install()
        self.install("--lean")
        self.assertEqual(source.read_text(), before)
        self.assertFalse((self.agents / "developer.md").is_symlink())

    def test_a_plain_install_replaces_generated_files_with_links(self):
        self.install("--lean")
        self.install()
        self.assertTrue((self.agents / "developer.md").is_symlink())

    def test_generated_files_are_regenerated(self):
        self.install("--other-model", "first")
        self.install("--other-model", "second")
        self.assertEqual(self.role("developer")[0]["model"], "second")

    def test_a_file_someone_else_wrote_is_never_overwritten(self):
        self.agents.mkdir(parents=True)
        (self.agents / "developer.md").write_text("mine\n")
        self.install("--lean")
        self.assertEqual((self.agents / "developer.md").read_text(), "mine\n")

    def test_a_generated_file_whose_role_is_gone_is_removed(self):
        self.install("--lean")
        stale = self.agents / "retired.md"
        stale.write_text((self.agents / "developer.md").read_text()
                         .replace("developer.md", "retired.md"))
        self.install()
        self.assertFalse(stale.exists())

    # --- refused options -----------------------------------------------------

    def assert_refused(self, *options, client="claude", message):
        result = self.run_install(*options, client=client)
        self.assertNotEqual(result.returncode, 0, options)
        self.assertIn(message, result.stderr)
        self.assertFalse((self.project / ".claude").exists())

    def test_role_options_need_with_agents(self):
        self.assert_refused("--lean", message="--with-agents")

    def test_role_options_need_a_client_that_supports_them(self):
        self.assert_refused("--with-agents", "--lean", client="gemini", message="claude")

    def test_role_tools_needs_lean(self):
        self.assert_refused("--with-agents", "--role-tools", "qa=x", message="--lean")

    def test_role_tools_rejects_an_unknown_role(self):
        self.assert_refused("--with-agents", "--lean", "--role-tools", "tester=x",
                            message="tester")

    def test_an_unknown_effort_is_rejected(self):
        self.assert_refused("--with-agents", "--judge-effort", "huge", message="huge")

    def test_a_model_name_cannot_add_frontmatter_lines(self):
        self.assert_refused("--with-agents", "--judge-model", "a\ntools: Bash",
                            message="--judge-model")


if __name__ == "__main__":
    unittest.main()
