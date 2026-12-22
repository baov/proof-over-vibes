"""Session-start reminder: project instructions, optional callbacks, no drift."""

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]
MARKER = "<!-- proof-over-vibes:session-start -->"
SIGNAL = "session-callback: ran"
MATCHER = "startup|resume|clear|compact"
CLIENT_NAMES = re.compile(
    r"\b(claude|codex|gemini|cursor|copilot|opencode|amp)\b", re.IGNORECASE)


def listed_skills():
    """Skill names in the README and workflows entry and supporting tables."""
    readme = (REPOSITORY / "README.md").read_text()
    start = readme.index("**Entry points**")
    end = readme.index("## How to chain them")
    names = re.findall(r"\[`([a-z0-9-]+)`\]", readme[start:end])

    workflows = (REPOSITORY / "workflows.md").read_text()
    start = workflows.index("**Entry points**")
    end = workflows.index("\n---\n", start)
    names += re.findall(r"`([a-z0-9-]+)`", workflows[start:end])
    return names


class SessionStartInstallTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.project = root / "project"
        self.home = root / "home"
        self.project.mkdir()
        self.home.mkdir()

    def run_install(self, *options, scope="project", client="claude"):
        command = [str(REPOSITORY / "install.sh"), "--scope", scope, "--client", client]
        if scope == "project":
            command += ["--into", str(self.project)]
        command += list(options)
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        return subprocess.run(command, capture_output=True, text=True, env=env)

    def install(self, *options, **kwargs):
        result = self.run_install(*options, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return result

    def test_project_install_writes_the_reminder_and_no_callback(self):
        (self.project / "AGENTS.md").write_text("# Project\n\nKeep this.\n")
        result = self.install("--with-session-start")
        text = (self.project / "AGENTS.md").read_text()
        self.assertEqual(text.count(MARKER), 1)
        self.assertTrue(text.startswith(MARKER))
        self.assertIn("Keep this.", text)
        self.assertIn("session-start", text)
        self.assertNotIn("codebase-cartographer", text)
        self.assertIn("@AGENTS.md", (self.project / "CLAUDE.md").read_text())
        self.assertFalse((self.project / ".claude" / "settings.json").exists())
        self.assertFalse((self.project / ".codex" / "hooks.json").exists())
        self.assertIn("session-start", result.stdout)

    def test_nothing_is_written_unless_asked(self):
        (self.project / "AGENTS.md").write_text("# Project\n")
        self.install(client="all")
        self.assertEqual((self.project / "AGENTS.md").read_text(), "# Project\n")
        self.assertFalse((self.project / "CLAUDE.md").exists())
        self.assertFalse((self.project / ".claude" / "settings.json").exists())

    def test_a_link_between_the_instruction_files_is_the_import(self):
        for link, target in (("CLAUDE.md", "AGENTS.md"), ("AGENTS.md", "CLAUDE.md")):
            with self.subTest(link=link):
                for name in (link, target):
                    (self.project / name).unlink(missing_ok=True)
                (self.project / target).write_text("# Project\n")
                (self.project / link).symlink_to(target)
                self.install("--with-session-start")
                text = (self.project / target).read_text()
                self.assertTrue((self.project / link).is_symlink())
                self.assertEqual(text.count(MARKER), 1)
                self.assertNotIn("@AGENTS.md", text)

    def test_linked_settings_are_written_through(self):
        shared = self.home / "shared.json"
        shared.write_text('{"note": "\u00e9t\u00e9"}\n', encoding="utf-8")
        shared.chmod(0o640)
        settings = self.project / ".claude" / "settings.json"
        settings.parent.mkdir(parents=True)
        settings.symlink_to(shared)
        self.install("--with-hooks")
        self.assertTrue(settings.is_symlink())
        text = shared.read_text(encoding="utf-8")
        self.assertIn("\u00e9t\u00e9", text)
        self.assertIn(SIGNAL, text)
        self.assertEqual(shared.stat().st_mode & 0o777, 0o640)

    def test_a_second_project_install_does_not_duplicate_the_reminder(self):
        self.install("--with-session-start")
        self.install("--with-session-start")
        text = (self.project / "AGENTS.md").read_text()
        self.assertEqual(text.count(MARKER), 1)
        self.assertEqual((self.project / "CLAUDE.md").read_text().count("@AGENTS.md"), 1)

    def test_an_existing_import_is_left_alone(self):
        original = "# Notes\n\n@AGENTS.md\n\nMore.\n"
        (self.project / "CLAUDE.md").write_text(original)
        self.install("--with-session-start")
        self.assertEqual((self.project / "CLAUDE.md").read_text(), original)

    def test_a_non_claude_client_gets_the_reminder_without_a_claude_file(self):
        self.install("--with-session-start", client="agents")
        self.assertTrue((self.project / "AGENTS.md").is_file())
        self.assertFalse((self.project / "CLAUDE.md").exists())

    def test_user_scope_does_not_write_a_project_reminder(self):
        result = self.install("--with-session-start", scope="user", client="agents")
        self.assertFalse((self.home / "AGENTS.md").exists())
        self.assertFalse((self.project / "AGENTS.md").exists())
        self.assertIn("needs --scope project", result.stdout)
        self.assertTrue((self.home / ".agents" / "skills" / "session-start").exists())

    def test_user_scope_hooks_land_in_the_home_directory(self):
        self.install("--with-hooks", scope="user", client="claude")
        settings = self.home / ".claude" / "settings.json"
        command = json.loads(settings.read_text())["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        self.assert_callback_prints_the_signal(command)
        self.assertFalse((self.project / ".claude" / "settings.json").exists())

    def test_all_clients_get_callbacks_only_where_a_callback_exists(self):
        result = self.install("--with-hooks", client="all")
        self.assertTrue((self.project / ".claude" / "settings.json").is_file())
        self.assertTrue((self.project / ".codex" / "hooks.json").is_file())
        self.assertFalse((self.project / ".gemini" / "hooks.json").exists())
        self.assertIn("no session callback", result.stdout)

    def test_help_documents_the_optional_callback_flag(self):
        result = self.run_install("--help", scope="user", client="agents")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--with-hooks", result.stdout)

    def test_hooks_add_a_session_callback_for_claude_without_dropping_others(self):
        settings = self.project / ".claude" / "settings.json"
        settings.parent.mkdir(parents=True)
        settings.write_text(json.dumps({
            "permissions": {"allow": ["Bash"]},
            "hooks": {"PreToolUse": [{
                "matcher": "Bash",
                "hooks": [{"type": "command", "command": "echo keep"}],
            }]},
        }))
        self.install("--with-hooks")
        self.install("--with-hooks")
        data = json.loads(settings.read_text())
        self.assertEqual(data["permissions"]["allow"], ["Bash"])
        self.assertEqual(data["hooks"]["PreToolUse"][0]["hooks"][0]["command"], "echo keep")
        groups = [
            group for group in data["hooks"]["SessionStart"]
            if SIGNAL in group["hooks"][0]["command"]
        ]
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["matcher"], MATCHER)
        self.assert_callback_prints_the_signal(groups[0]["hooks"][0]["command"])

    def test_hooks_add_a_session_callback_for_codex(self):
        result = self.install("--with-hooks", client="codex")
        data = json.loads((self.project / ".codex" / "hooks.json").read_text())
        group = data["hooks"]["SessionStart"][0]
        self.assertEqual(group["matcher"], MATCHER)
        self.assert_callback_prints_the_signal(group["hooks"][0]["command"])
        self.assertIn("trust", result.stdout.lower())
        self.assertFalse((self.project / "CLAUDE.md").exists())

    def test_hooks_leave_gemini_and_the_agents_client_without_a_callback_file(self):
        for client in ("gemini", "agents"):
            with self.subTest(client=client):
                result = self.install("--with-hooks", client=client)
                self.assertIn("no session callback", result.stdout)
                self.assertFalse((self.project / ".gemini" / "hooks.json").exists())
                self.assertFalse((self.project / ".codex" / "hooks.json").exists())
                self.assertFalse((self.project / ".claude" / "settings.json").exists())

    def test_hooks_refuse_to_rewrite_json_they_cannot_read(self):
        settings = self.project / ".claude" / "settings.json"
        settings.parent.mkdir(parents=True)
        settings.write_text("{")
        result = self.run_install("--with-hooks")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(settings.read_text(), "{")
        self.assertIn("JSON", result.stderr)

    def test_hooks_refuse_a_callback_list_they_do_not_understand(self):
        hooks = self.project / ".codex" / "hooks.json"
        hooks.parent.mkdir(parents=True)
        hooks.write_text(json.dumps({"hooks": [{"event": "SessionStart"}]}))
        result = self.run_install("--with-hooks", client="codex")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(
            json.loads(hooks.read_text()),
            {"hooks": [{"event": "SessionStart"}]},
        )

    def assert_callback_prints_the_signal(self, command):
        self.assertNotIn("codebase-cartographer", command)
        completed = subprocess.run(command, shell=True, capture_output=True, text=True)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn(SIGNAL, completed.stdout)
        self.assertIn("session-start", completed.stdout)
        self.assertNotIn("codebase-cartographer", completed.stdout)


class SessionStartSkillTest(unittest.TestCase):
    def test_the_skill_names_every_skill_the_readme_tables_name(self):
        text = (REPOSITORY / "skills" / "session-start" / "SKILL.md").read_text()
        names = listed_skills()
        self.assertGreaterEqual(len(names), 2)
        missing = [name for name in names if name not in text]
        self.assertEqual(missing, [])
        self.assertIsNone(CLIENT_NAMES.search(text))
        self.assertIsNone(re.search(r"\bhooks?\b", text, re.IGNORECASE))


if __name__ == "__main__":
    unittest.main()
