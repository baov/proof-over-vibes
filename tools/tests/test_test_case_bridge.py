"""The test-case bridge starter fails when the folder it checks is gone.

The bridge is installed only on a project that has test-cases, and the CI
workflow keeps exit 2 green: a missing folder must be an error, or deleting the
test-cases turns the check off with a green job.
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRIDGE = (ROOT / "skills" / "codebase-harness" / "references" / "harness-starters"
          / "check_test_coverage.py")


class TestCaseBridgeTest(unittest.TestCase):
    def test_a_missing_test_cases_folder_is_an_error(self):
        with tempfile.TemporaryDirectory() as project:
            result = subprocess.run(
                [sys.executable, str(BRIDGE), "--root", project],
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("test-cases folder not found", result.stderr)


if __name__ == "__main__":
    unittest.main()
