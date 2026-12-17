"""The harness skill proposes one CI workflow that runs the gauntlet.

The workflow text is what an agent will copy into a repository, so the test
runs that text under the forge's `set -e` and checks the exit codes: 2 is
warnings and stays green, anything else except 0 fails.
"""

import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HARNESS = ROOT / "skills" / "codebase-harness"


def read(path):
    return path.read_text(encoding="utf-8")


def section(text, heading):
    start = text.index(heading)
    lines = text[start:].splitlines()
    kept = [lines[0]]
    for line in lines[1:]:
        if line.startswith("## "):
            break
        kept.append(line)
    return "\n".join(kept)


def shell_of(yaml_block):
    """The gauntlet step, without its YAML indent or its comment."""
    lines = []
    started = False
    for line in yaml_block.splitlines():
        if "bash tools/harness/run_all.sh && status=0 || status=$?" in line:
            started = True
        if not started:
            continue
        stripped = line.strip()
        if stripped == "" or stripped.startswith("#"):
            continue
        lines.append(stripped)
        if stripped == 'exit "$status"':
            break
    return "\n".join(lines) + "\n"


class HarnessCiWorkflowTest(unittest.TestCase):
    def test_step_proposes_one_workflow_and_only_recommends_the_check(self):
        step = section(read(HARNESS / "SKILL.md"), "## Step 7 — CI workflow for the gauntlet")
        self.assertIn("bash tools/harness/run_all.sh", step)
        self.assertIn("GitHub Actions: `.github/workflows/harness.yml`", step)
        self.assertIn("GitLab CI: a `harness` job in `.gitlab-ci.yml`", step)
        self.assertIn("Do not invent a GitHub or GitLab file", step)
        self.assertIn("multiple-choice question", step)
        self.assertIn("this skill does not take that right", step)
        self.assertIn("required status check named `harness`", step)
        self.assertIn("Pipelines must succeed", step)
        self.assertNotIn("pull request", step.lower())

    def test_description_names_the_workflow_and_stays_short(self):
        text = read(HARNESS / "SKILL.md")
        description = re.search(r"^description: (.*)$", text, re.M).group(1)
        self.assertIn("CI workflow that runs the gauntlet", description)
        self.assertLessEqual(len(description), 1024)
        body = text.split("---", 2)[2]
        self.assertLessEqual(len(body.splitlines()), 500)

    def test_templates_carry_both_forges_and_the_same_command(self):
        templates = section(read(HARNESS / "references" / "templates.md"), "## 7. CI workflow")
        blocks = re.findall(r"```yaml\n(.*?)```", templates, re.S)
        self.assertEqual(len(blocks), 2)
        shells = [shell_of(block) for block in blocks]
        self.assertEqual(shells[0], shells[1])
        self.assertIn("bash tools/harness/run_all.sh && status=0 || status=$?", shells[0])
        self.assertIn("name: harness", blocks[0])
        self.assertIn("pull_request:", blocks[0])
        self.assertIn("\nharness:\n", "\n" + blocks[1])
        self.assertIn("merge_request_event", blocks[1])
        self.assertIn("Do not set branch protection", templates)
        self.assertIn("required status check named `harness`", templates)
        self.assertNotIn("pull request", templates.lower())

    def test_exit_2_stays_green_and_any_other_failure_fails(self):
        templates = section(read(HARNESS / "references" / "templates.md"), "## 7. CI workflow")
        script = shell_of(re.findall(r"```yaml\n(.*?)```", templates, re.S)[0])
        for code, expected in ((0, 0), (1, 1), (2, 0), (3, 3), (None, 127)):
            with self.subTest(code=code):
                self.assertEqual(self.run_script(script, code), expected)

    def test_blocks_do_not_grow_a_second_ci_job(self):
        block_a = read(HARNESS / "references" / "block-a-invariants.md")
        self.assertNotIn("check_layer_isolation.py", block_a)
        self.assertIn("SKILL.md, step 7", block_a)
        block_b = read(HARNESS / "references" / "block-b-test-case-bridge.md")
        self.assertIn("Do not add a CI job for the bridge alone", block_b)
        block_d = read(HARNESS / "references" / "block-d-mutation.md")
        self.assertIn("Do not mark them required", block_d)
        block_c = read(HARNESS / "references" / "block-c-doc-gardening.md")
        self.assertIn("This schedule is not the gauntlet workflow", block_c)

    def test_catalogs_name_the_workflow(self):
        self.assertIn("a CI workflow running the gauntlet", read(ROOT / "README.md"))
        workflows = read(ROOT / "workflows.md")
        self.assertIn("a CI workflow running the gauntlet", workflows)
        self.assertIn("recommends requiring that check on the default branch", workflows)
        changelog = section(read(ROOT / "CHANGELOG.md"), "## [Unreleased]")
        self.assertIn("Harness CI workflow (`codebase-harness`)", changelog)
        self.assertIn("bash tools/harness/run_all.sh", changelog)

    def run_script(self, script, code):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            if code is not None:
                harness = root / "tools" / "harness"
                harness.mkdir(parents=True)
                runner = harness / "run_all.sh"
                runner.write_text(f"#!/bin/sh\nexit {code}\n")
                runner.chmod(0o755)
            result = subprocess.run(
                ["bash", "-eo", "pipefail", "-c", script],
                cwd=root,
                capture_output=True,
                text=True,
            )
            return result.returncode


if __name__ == "__main__":
    unittest.main()
