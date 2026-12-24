import importlib.util
import json
import pathlib
import re
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("record_run_cost", ROOT / "tools/record-run-cost.py")
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)


class RunCosts(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.log = pathlib.Path(folder.name) / "run.jsonl"
        self.page = pathlib.Path(folder.name) / "run-costs.md"
        self.page.write_text(tool.PAGE.read_text(encoding="utf-8"), encoding="utf-8")

    def record(self, *lines, extra=()):
        self.log.write_text("\n".join(lines), encoding="utf-8")
        return tool.main([str(self.log), "--request", "a | b", "--setup", "trial",
                          "--outcome", "finished", "--page", str(self.page), *extra])

    def result(self, cost):
        return json.dumps({"type": "result", "total_cost_usd": cost,
                           "modelUsage": {"m": {"inputTokens": 400000, "outputTokens": 600000}}})

    def test_a_run_adds_a_row_and_updates_the_summary(self):
        self.assertEqual(self.record("noise", self.result(1.0), self.result(2.5)), 0)
        text = self.page.read_text(encoding="utf-8")
        self.assertIn("| a / b | trial | finished | $2.50 | 1.0M | m |", text)
        self.assertIn("- a / b, `trial`: 1 finished, median $2.50, from $2.50 to $2.50", text)

    def test_a_log_without_a_cost_changes_nothing(self):
        before = self.page.read_text(encoding="utf-8")
        self.assertEqual(self.record('{"type": "assistant"}'), 1)
        self.assertEqual(self.page.read_text(encoding="utf-8"), before)

    def test_dry_run_changes_nothing(self):
        before = self.page.read_text(encoding="utf-8")
        self.assertEqual(self.record(self.result(1.0), extra=["--dry-run"]), 0)
        self.assertEqual(self.page.read_text(encoding="utf-8"), before)

    def test_the_committed_summary_matches_its_rows(self):
        page = tool.PAGE.read_text(encoding="utf-8")
        self.assertEqual(tool.update(page), page)

    def test_the_figures_live_in_one_place(self):
        for name in ("README.md", "docs/agent-organization.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"\$\d", text), name)
            self.assertIn("run-costs.md", text)


if __name__ == "__main__":
    unittest.main()
