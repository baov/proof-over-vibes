"""Behaviors of skills/isolated-worktree/scripts/baseline.sh.

The script is the test boundary: each test is one rule about its exit code
and about whether a worktree appears. Examples of one rule share a test.
"""

import subprocess
import tempfile
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]
SCRIPT = REPOSITORY / "skills" / "isolated-worktree" / "scripts" / "baseline.sh"


def git(root, *args, check=True):
    result = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True,
    )
    if check and result.returncode != 0:
        raise AssertionError(f"git {args[0]} failed\n{result.stderr}")
    return result


def baseline(cwd, *args):
    return subprocess.run(
        ["bash", str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True,
    )


def worktree_dir(root, branch):
    root = Path(root).resolve()
    return root.parent / f"{root.name}.worktrees" / branch


def drop_worktrees(root):
    if not (Path(root) / ".git").exists():
        return
    listed = git(root, "worktree", "list", "--porcelain", check=False)
    paths = [
        line[len("worktree "):]
        for line in listed.stdout.splitlines()
        if line.startswith("worktree ")
    ]
    for path in paths[1:]:
        git(root, "worktree", "remove", "--force", path, check=False)


class BaselineTest(unittest.TestCase):
    def make_repo(self, *, makefile=None, harness=None, python_tests=False):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name) / "repo"
        root.mkdir()
        self.addCleanup(drop_worktrees, root)
        git(root, "init", "-b", "main")
        git(root, "config", "user.email", "dev@example.com")
        git(root, "config", "user.name", "Dev")
        (root / "README.md").write_text("start\n")
        paths = ["README.md"]
        if makefile is not None:
            (root / "Makefile").write_text(
                "test:\n"
                "\t@echo ran >> tests-ran\n"
                f"\t@exit {makefile}\n"
            )
            paths.append("Makefile")
        if harness is not None:
            script = root / "tools" / "harness" / "run_all.sh"
            script.parent.mkdir(parents=True)
            script.write_text(f"#!/bin/sh\necho ran >> gauntlet-ran\nexit {harness}\n")
            paths.append("tools/harness/run_all.sh")
        if python_tests:
            tests = root / "tests"
            tests.mkdir()
            (tests / "test_ok.py").write_text(
                "import unittest\n\n"
                "class Ok(unittest.TestCase):\n"
                "    def test_ok(self):\n"
                "        self.assertTrue(True)\n"
            )
            paths.append("tests/test_ok.py")
        git(root, "add", *paths)
        git(root, "commit", "-m", "start")
        return root

    def assert_code(self, result, code):
        self.assertEqual(
            result.returncode, code, result.stdout + "\n" + result.stderr,
        )

    def assert_no_worktree(self, root, branch):
        self.assertFalse(worktree_dir(root, branch).exists(), branch)
        branches = git(root, "branch", "--list", branch)
        self.assertEqual(branches.stdout.strip(), "")

    # --- prepare: a dirty tree never becomes a branch -----------------------

    def test_tracked_modifications_refuse_and_create_nothing(self):
        """Unstaged, staged and deleted tracked files all refuse, exit 1.

        The suite does not run: a dirty tree is refused before it.
        """
        cases = {
            "unstaged": lambda root: (root / "README.md").write_text("changed\n"),
            "staged": lambda root: (
                (root / "README.md").write_text("changed\n"),
                git(root, "add", "README.md"),
            ),
            "deleted": lambda root: (root / "README.md").unlink(),
        }
        for name, dirty in cases.items():
            with self.subTest(name=name):
                root = self.make_repo(makefile=0)
                dirty(root)
                result = baseline(root, "prepare", "--branch", "add-export")
                self.assert_code(result, 1)
                self.assertIn("tracked files are modified", result.stderr)
                self.assertIn("worktree not created", result.stderr)
                self.assert_no_worktree(root, "add-export")
                self.assertFalse((root / "tests-ran").exists())

    def test_new_entries_of_the_decision_log_do_not_block_prepare(self):
        root = self.make_repo(makefile=0)
        log = root / "docs" / "business" / "decisions.md"
        log.parent.mkdir(parents=True)
        log.write_text("### D-1\n")
        git(root, "add", "docs")
        git(root, "commit", "-m", "log")
        log.write_text("### D-1\n### D-2\n")
        result = baseline(root, "prepare", "--branch", "topic")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(log.read_text(), "### D-1\n### D-2\n")

        for change in ("staged", "deleted", "with another file"):
            with self.subTest(change=change):
                git(root, "reset", "--hard")
                log.write_text("### D-1\n### D-2\n")
                if change == "staged":
                    git(root, "add", "docs")
                elif change == "deleted":
                    log.unlink()
                else:
                    (root / "README.md").write_text("edited\n")
                refused = baseline(root, "prepare", "--branch", "other")
                self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)
                self.assertFalse(worktree_dir(root, "other").exists())

    def test_untracked_files_do_not_block_prepare(self):
        root = self.make_repo(makefile=0)
        (root / "notes.txt").write_text("local only\n")
        nested = root / "scratch"
        nested.mkdir()
        (nested / "note.txt").write_text("also local\n")
        result = baseline(root, "prepare", "--branch", "add-export")
        self.assert_code(result, 0)
        worktree = worktree_dir(root, "add-export")
        self.assertTrue(worktree.is_dir())
        self.assertTrue((root / "notes.txt").is_file())
        self.assertFalse((worktree / "notes.txt").exists())
        self.assertFalse((worktree / "scratch").exists())

    def test_a_check_that_dirties_tracked_files_refuses_afterwards(self):
        root = self.make_repo(makefile=0)
        makefile = (root / "Makefile").read_text().replace(
            "@exit 0\n", "@echo changed >> README.md\n\t@exit 0\n",
        )
        (root / "Makefile").write_text(makefile)
        git(root, "add", "Makefile")
        git(root, "commit", "-m", "tests rewrite a tracked file")
        result = baseline(root, "prepare", "--branch", "add-export")
        self.assert_code(result, 1)
        self.assertIn("tracked files are modified", result.stderr)
        self.assertTrue((root / "tests-ran").exists())
        self.assert_no_worktree(root, "add-export")

    # --- prepare: the start is green or there is no worktree ----------------

    def test_failing_tests_refuse(self):
        for code in (1, 2):
            with self.subTest(code=code):
                root = self.make_repo(makefile=code, harness=0)
                result = baseline(root, "prepare", "--branch", "add-export")
                self.assert_code(result, 2)
                self.assertIn("worktree not created", result.stderr)
                self.assertIn("make test", result.stderr)
                self.assertFalse((root / "gauntlet-ran").exists())
                self.assert_no_worktree(root, "add-export")

    def test_failing_gauntlet_refuses(self):
        root = self.make_repo(makefile=0, harness=1)
        result = baseline(root, "prepare", "--branch", "add-export")
        self.assert_code(result, 2)
        self.assertIn("gauntlet failed", result.stderr)
        self.assertIn("worktree not created", result.stderr)
        self.assertTrue((root / "tests-ran").exists())
        self.assertTrue((root / "gauntlet-ran").exists())
        self.assert_no_worktree(root, "add-export")

    def test_gauntlet_warnings_still_prepare(self):
        """Exit 2 is the harness warn convention, not a red start."""
        root = self.make_repo(makefile=0, harness=2)
        result = baseline(root, "prepare", "--branch", "add-export")
        self.assert_code(result, 0)
        self.assertIn("warnings", result.stdout)
        self.assertTrue(worktree_dir(root, "add-export").is_dir())

    def test_missing_gauntlet_is_stated_and_prepares(self):
        root = self.make_repo(makefile=0)
        sub = root / "sub"
        sub.mkdir()
        result = baseline(sub, "prepare", "--branch", "story/add-export")
        self.assert_code(result, 0)
        self.assertIn("no gauntlet", result.stdout)
        self.assertIn("make test", result.stdout)
        worktree = worktree_dir(root, "story/add-export")
        self.assertTrue(worktree.is_dir())
        self.assertEqual(
            git(worktree, "branch", "--show-current").stdout.strip(),
            "story/add-export",
        )
        self.assertEqual(git(root, "branch", "--show-current").stdout.strip(), "main")
        self.assertEqual(
            git(root, "rev-parse", "HEAD").stdout,
            git(worktree, "rev-parse", "HEAD").stdout,
        )
        self.assertIn(str(worktree), result.stdout)

    def test_no_test_command_is_stated_and_prepares(self):
        root = self.make_repo()
        result = baseline(root, "prepare", "--branch", "add-export")
        self.assert_code(result, 0)
        self.assertIn("the start is not verified", result.stdout)
        self.assertTrue(worktree_dir(root, "add-export").is_dir())

    def test_makefile_wins_over_a_passing_unittest_suite(self):
        root = self.make_repo(makefile=1, python_tests=True)
        result = baseline(root, "prepare", "--branch", "add-export")
        self.assert_code(result, 2)
        self.assertIn("make test", result.stderr)
        self.assert_no_worktree(root, "add-export")

    def test_unittest_suite_prepares_when_it_is_the_only_command(self):
        root = self.make_repo(python_tests=True)
        result = baseline(root, "prepare", "--branch", "add-export")
        self.assert_code(result, 0)
        self.assertIn("unittest discover", result.stdout)
        self.assertTrue(worktree_dir(root, "add-export").is_dir())

    # --- prepare: git refuses before a worktree exists ----------------------

    def test_prepare_reuses_the_worktree_of_the_same_branch(self):
        """A second pass of the same story continues in the worktree already there."""
        root = self.make_repo(makefile=0)
        first = baseline(root, "prepare", "--branch", "add-export")
        self.assert_code(first, 0)
        worktree = worktree_dir(root, "add-export")
        (worktree / "notes-from-the-pass.txt").write_text("keep\n")
        second = baseline(root, "prepare", "--branch", "add-export")
        self.assert_code(second, 0)
        self.assertIn("worktree reused", second.stdout)
        self.assertIn(str(worktree), second.stdout)
        self.assertTrue((worktree / "notes-from-the-pass.txt").is_file())
        self.assertEqual(
            git(worktree, "branch", "--show-current").stdout.strip(),
            "add-export",
        )

    def test_a_later_round_checks_nothing(self):
        """Unfinished work in the worktree, or an edit at the start, is no stop."""
        root = self.make_repo(makefile=0)
        self.assert_code(baseline(root, "prepare", "--branch", "add-export"), 0)
        worktree = worktree_dir(root, "add-export")
        (worktree / "README.md").write_text("in progress\n")
        (root / "README.md").write_text("edited\n")
        (root / "tests-ran").unlink()
        git(root, "checkout", "--detach")
        for cwd in (root, worktree):
            again = baseline(cwd, "prepare", "--branch", "add-export")
            self.assert_code(again, 0)
            self.assertIn(str(worktree), again.stdout)
        self.assertFalse((root / "tests-ran").exists())
        self.assertEqual((worktree / "README.md").read_text(), "in progress\n")

    def test_another_branch_gets_its_own_worktree(self):
        """One record per branch: a story that does not wait can start beside another."""
        root = self.make_repo(makefile=0)
        first = baseline(root, "prepare", "--branch", "add-export")
        self.assert_code(first, 0)
        second = baseline(root, "prepare", "--branch", "other-export")
        self.assert_code(second, 0)
        self.assertTrue(worktree_dir(root, "add-export").is_dir())
        self.assertTrue(worktree_dir(root, "other-export").is_dir())

    def test_existing_branch_name_refuses_before_tests(self):
        root = self.make_repo(makefile=0)
        result = baseline(root, "prepare", "--branch", "main")
        self.assert_code(result, 4)
        self.assertFalse((root / "tests-ran").exists())
        self.assertFalse((root.parent / f"{root.name}.worktrees").exists())

    def test_invalid_branch_name_refuses(self):
        root = self.make_repo(makefile=0)
        result = baseline(root, "prepare", "--branch", "bad name")
        self.assert_code(result, 4)
        self.assertFalse((root / "tests-ran").exists())
        self.assert_no_worktree(root, "bad name")

    def test_detached_head_refuses(self):
        root = self.make_repo(makefile=0)
        git(root, "checkout", "--detach")
        result = baseline(root, "prepare", "--branch", "add-export")
        self.assert_code(result, 4)
        self.assertIn("detached HEAD", result.stderr)
        self.assertFalse((root / "tests-ran").exists())
        self.assert_no_worktree(root, "add-export")

    def test_outside_a_repository_refuses(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        result = baseline(folder.name, "prepare", "--branch", "add-export")
        self.assert_code(result, 4)
        self.assertIn("not a git repository", result.stderr)

    def test_missing_branch_and_unknown_command_refuse(self):
        root = self.make_repo(makefile=0)
        missing = baseline(root, "prepare")
        self.assert_code(missing, 4)
        self.assertIn("branch", missing.stderr)
        unknown = baseline(root, "dance")
        self.assert_code(unknown, 4)
        self.assertFalse((root / "tests-ran").exists())

    # --- cleanup: only after the branch is merged ---------------------------

    def _prepare(self, root, branch="add-export"):
        result = baseline(root, "prepare", "--branch", branch)
        self.assert_code(result, 0)
        return worktree_dir(root, branch)

    def _commit_in_worktree(self, worktree):
        (worktree / "added.txt").write_text("added\n")
        git(worktree, "add", "added.txt")
        git(worktree, "commit", "-m", "add")

    def test_cleanup_removes_the_worktree_only_after_merge(self):
        root = self.make_repo(makefile=0)
        worktree = self._prepare(root)
        self._commit_in_worktree(worktree)
        git(root, "merge", "--ff-only", "add-export")
        result = baseline(worktree, "cleanup")
        self.assert_code(result, 0)
        self.assertIn("worktree removed", result.stdout)
        self.assertFalse(worktree.exists())
        self.assertEqual(git(root, "branch", "--list", "add-export").stdout.strip(), "")
        again = baseline(root, "cleanup")
        self.assert_code(again, 5)

    def test_cleanup_refuses_before_any_commit(self):
        root = self.make_repo(makefile=0)
        worktree = self._prepare(root)
        result = baseline(root, "cleanup")
        self.assert_code(result, 5)
        self.assertIn("worktree left in place", result.stderr)
        self.assertTrue(worktree.is_dir())

    def test_cleanup_refuses_when_the_branch_is_not_merged(self):
        root = self.make_repo(makefile=0)
        worktree = self._prepare(root)
        self._commit_in_worktree(worktree)
        result = baseline(root, "cleanup")
        self.assert_code(result, 5)
        self.assertIn("not merged", result.stderr)
        self.assertTrue(worktree.is_dir())
        self.assertIn("add-export", git(root, "branch").stdout)

    def test_cleanup_after_a_squash_merge_removes_the_worktree(self):
        """A squash does not make the branch an ancestor. The content check does."""
        root = self.make_repo(makefile=0)
        worktree = self._prepare(root)
        self._commit_in_worktree(worktree)
        (worktree / "second.txt").write_text("second\n")
        git(worktree, "add", "second.txt")
        git(worktree, "commit", "-m", "second")
        git(root, "merge", "--squash", "add-export")
        git(root, "commit", "-m", "squash add-export")
        (root / "later.txt").write_text("later\n")
        git(root, "add", "later.txt")
        git(root, "commit", "-m", "main moved on")
        self.assertNotEqual(
            git(root, "merge-base", "--is-ancestor", "add-export", "main", check=False).returncode,
            0,
        )
        result = baseline(root, "cleanup", "--branch", "add-export")
        self.assert_code(result, 0)
        self.assertFalse(worktree.exists())
        self.assertEqual(git(root, "branch", "--list", "add-export").stdout.strip(), "")
        nxt = baseline(root, "prepare", "--branch", "next-story")
        self.assert_code(nxt, 0)
        self.assertTrue(worktree_dir(root, "next-story").is_dir())

    def test_cleanup_refuses_a_partial_squash(self):
        root = self.make_repo(makefile=0)
        worktree = self._prepare(root)
        self._commit_in_worktree(worktree)
        (worktree / "second.txt").write_text("second\n")
        git(worktree, "add", "second.txt")
        git(worktree, "commit", "-m", "second")
        (root / "added.txt").write_text("added\n")
        git(root, "add", "added.txt")
        git(root, "commit", "-m", "only the first commit")
        result = baseline(root, "cleanup", "--branch", "add-export")
        self.assert_code(result, 5)
        self.assertIn("not merged", result.stderr)
        self.assertTrue(worktree.is_dir())

    def test_cleanup_without_a_branch_refuses_when_two_worktrees_are_open(self):
        root = self.make_repo(makefile=0)
        self._prepare(root, "add-export")
        self._prepare(root, "other-export")
        result = baseline(root, "cleanup")
        self.assert_code(result, 5)
        self.assertIn("--branch", result.stderr)
        self.assertTrue(worktree_dir(root, "add-export").is_dir())
        self.assertTrue(worktree_dir(root, "other-export").is_dir())

    def test_cleanup_refuses_when_the_worktree_has_tracked_changes(self):
        root = self.make_repo(makefile=0)
        worktree = self._prepare(root)
        self._commit_in_worktree(worktree)
        git(root, "merge", "--ff-only", "add-export")
        (worktree / "README.md").write_text("dirty\n")
        result = baseline(root, "cleanup")
        self.assert_code(result, 1)
        self.assertIn("tracked files are modified", result.stderr)
        self.assertIn("worktree left in place", result.stderr)
        self.assertTrue(worktree.is_dir())

    def test_cleanup_refuses_when_the_worktree_has_untracked_files(self):
        root = self.make_repo(makefile=0)
        worktree = self._prepare(root)
        self._commit_in_worktree(worktree)
        git(root, "merge", "--ff-only", "add-export")
        (worktree / "scratch.txt").write_text("keep me\n")
        result = baseline(root, "cleanup")
        self.assert_code(result, 5)
        self.assertIn("worktree left in place", result.stderr)
        self.assertTrue(worktree.is_dir())
