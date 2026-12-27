"""The Shepherd loads merge-follow-through; the pass lives in the skill."""

import re
import subprocess
import tempfile
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]
ROLE = REPOSITORY / "agents" / "shepherd.md"
SKILL = REPOSITORY / "skills" / "merge-follow-through" / "SKILL.md"
BASELINE = REPOSITORY / "skills" / "isolated-worktree" / "scripts" / "baseline.sh"


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, check=True,
    ).stdout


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

    def test_the_description_points_only_to_committed_files(self):
        self.assertIn("git cat-file -e HEAD:<path>", self.skill)
        self.assertIn("give no path to it", self.skill)

    def test_the_skill_names_no_client_and_no_tool(self):
        for token in ("Claude", "Codex", "Cursor", "Gemini", "Copilot", "mcp__"):
            self.assertNotIn(token, self.skill)

    def test_a_go_counts_only_for_the_reviewed_commit(self):
        self.assertIn("git merge-base --is-ancestor <head> HEAD", self.skill)
        self.assertIn("git diff --name-only <head> HEAD", self.skill)
        self.assertIn("review-stale", self.skill)

    def test_the_record_of_the_run_added_after_a_go_keeps_it(self):
        # What the cap leaves out as the record of the run is committed after the
        # review: the text of the merge request holds the verdict itself.
        line = next(l for l in self.skill.splitlines() if "git diff --name-only <head> HEAD" in l)
        for path in (".plans/", ".metrics/", ".reviews/", ".proofs/", "docs/business/decisions.md", "MERGE_REQUEST.md"):
            with self.subTest(path=path):
                self.assertIn(f"`{path}`", line)

    def test_the_decision_log_added_after_a_go_keeps_it(self):
        self.assertIn("git diff --numstat <head> HEAD -- docs/business/decisions.md", self.skill)
        self.assertIn("removes no line", self.skill)

    def test_a_diagnosis_proof_is_not_a_go_on_the_diff(self):
        self.assertIn("-proof.md` is a verdict on a diagnosis", self.skill)

    def test_the_note_leaves_the_checkout_ready_for_the_next_request(self):
        blocks = re.findall(r"```bash\n(.*?)```", self.skill, re.DOTALL)
        commands = [block for block in blocks if ".shepherd/" in block]
        self.assertEqual(len(commands), 1, "one command hides the note from git")
        for ignored in ("*.log\n", None):
            with self.subTest(gitignore=ignored), tempfile.TemporaryDirectory() as folder:
                root = Path(folder) / "repo"
                root.mkdir()
                git(root, "init", "-q", "-b", "main")
                git(root, "config", "user.email", "dev@example.com")
                git(root, "config", "user.name", "Dev")
                (root / "README.md").write_text("start\n")
                if ignored is not None:
                    (root / ".gitignore").write_text(ignored)
                git(root, "add", "-A")
                git(root, "commit", "-qm", "start")
                (root / ".shepherd").mkdir()
                (root / ".shepherd" / "change-1a.md").write_text("note\n")

                for _ in range(2):
                    subprocess.run(["bash", "-c", commands[0]], cwd=root, check=True)

                self.assertEqual(git(root, "status", "--porcelain"), "")
                exclude = (root / ".git" / "info" / "exclude").read_text()
                self.assertEqual(exclude.count(".shepherd/"), 1)
                prepared = subprocess.run(
                    ["bash", str(BASELINE), "prepare", "--branch", "next-request"],
                    cwd=root, capture_output=True, text=True,
                )
                self.assertEqual(prepared.returncode, 0, prepared.stdout + prepared.stderr)
