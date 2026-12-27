"""The merge-request cap is one count, shared by the plan and the review.

The examples under the ``reviewed-lines`` heading in the two skills are the
contract. This file runs that count. A skill that changes a row, or a count
that no longer matches a row, fails here.
"""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SKILLS = (
    "skills/plan-driven-dev/SKILL.md",
    "skills/premerge-review/SKILL.md",
)

# The sentences a reader must meet in every place that decides the cap.
# README only carries the size; it does not restate the exclusions.
SENTENCES = (
    "aim 200, cap 400",
    "400 is inside the cap; 401 is over it.",
    "Generated files, lockfiles, mechanical renames, `.plans/`, `.metrics/`, `.reviews/`, `.proofs/`, `docs/business/decisions.md` and `MERGE_REQUEST.md` do not count.",
)
SENTENCE_FILES = (
    *SKILLS,
    "agents/planner.md",
    "agents/developer.md",
    "agents/product-owner.md",
    "workflows.md",
    "docs/agent-organization.md",
    "docs/glossary.md",
    "CHANGELOG.md",
)

LOCKFILE_NAMES = {
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "bun.lock",
    "Cargo.lock",
    "poetry.lock",
    "Pipfile.lock",
    "uv.lock",
    "go.sum",
    "Gemfile.lock",
    "composer.lock",
}

CAP = 400


def _rename_paths(path):
    """Both paths of a ``git diff -M --numstat`` row, or the path itself."""
    if " => " not in path:
        return [path]
    left, right = path.split(" => ", 1)
    if "{" in left and "}" in right:
        prefix, old = left.split("{", 1)
        new, suffix = right.split("}", 1)
        return [prefix + old + suffix, prefix + new + suffix]
    return [left, right]


def _generated(path, marks):
    for mark in marks:
        if not mark:
            continue
        if mark.endswith("/"):
            if path.startswith(mark):
                return True
        elif path == mark:
            return True
    return False


def reviewed_lines(numstat, generated=()):
    """Insertions plus deletions a person has to read.

    ``generated`` holds exact paths and directory marks (a path ending in ``/``).
    A lockfile the skills name, a pure rename, a marked generated path, a
    binary row (``-``), a path under ``.plans/``, ``.metrics/``, ``.reviews/`` or
    ``.proofs/``, the decision log and the merge-request text contribute nothing. Any other basename, including a lockfile the text
    calls "the same kind under another name", counts: that drop is a
    judgment, and the named list is the part a machine can apply.
    """
    marks = set(generated)
    total = 0
    for raw in numstat.splitlines():
        line = raw.strip()
        if not line:
            continue
        added, deleted, path = line.split("\t", 2)
        if added == "-" or deleted == "-":
            continue
        paths = _rename_paths(path)
        if any(p.rstrip("/").split("/")[-1] in LOCKFILE_NAMES for p in paths):
            continue
        if added == "0" and deleted == "0" and " => " in path:
            continue
        if any(_generated(p, marks) for p in paths):
            continue
        if any(_record(p) for p in paths):
            continue
        total += int(added) + int(deleted)
    return total


def _record(path):
    """The run record: ``.plans``, ``.metrics``, ``.reviews``, ``.proofs``, the decision log or the merge-request text."""
    parts = path.split("/")
    return (any(folder in parts for folder in (".plans", ".metrics", ".reviews", ".proofs"))
            or parts[-3:] == ["docs", "business", "decisions.md"]
            or parts[-1] == "MERGE_REQUEST.md")


def _fences(text):
    """Rows of each ``reviewed-lines`` block, stripped of list indentation."""
    rows, collecting = [], False
    found = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped == "reviewed-lines":
            collecting = True
            rows = []
            continue
        if collecting and stripped == "```":
            found.append(rows)
            collecting = False
            continue
        if collecting and stripped:
            rows.append(stripped)
    return found


def _cases(rows):
    for row in rows:
        parts = row.split("\t")
        added, deleted, path, expected = parts[:4]
        mark = parts[4] if len(parts) > 4 else ""
        yield f"{added}\t{deleted}\t{path}", int(expected), {mark} if mark else set()


class MergeRequestCapTest(unittest.TestCase):
    def test_the_cap_is_the_same_sentence_everywhere_it_binds(self):
        for path in SENTENCE_FILES:
            text = (ROOT / path).read_text()
            for sentence in SENTENCES:
                self.assertIn(sentence, text, path)

    def test_the_readme_names_the_same_size(self):
        text = (ROOT / "README.md").read_text()
        self.assertIn("aim 200, cap 400", text)

    def test_premerge_review_no_longer_hints_at_2000_lines(self):
        text = (ROOT / "skills/premerge-review/SKILL.md").read_text()
        self.assertNotIn("2000", text)
        self.assertNotIn("2,000", text)
        self.assertIn("do not run the gauntlet or the four angles", text)

    def test_the_plan_slices_before_it_is_validated(self):
        text = (ROOT / "skills/plan-driven-dev/SKILL.md").read_text()
        self.assertIn("The plan is not validated while any slice is over the cap.", text)
        self.assertIn("**Stands alone**:", text)

    def test_both_skills_publish_the_same_rows(self):
        fences = [_fences((ROOT / path).read_text()) for path in SKILLS]
        self.assertEqual(len(fences[0]), 1)
        self.assertEqual(fences[0], fences[1])
        for numstat, expected, marks in _cases(fences[0][0]):
            self.assertEqual(reviewed_lines(numstat, marks), expected, numstat)

    def test_rows_add_up_and_the_boundary_is_401(self):
        mixed = "10\t0\tsrc/app.py\n800\t1\tpackage-lock.json\n0\t0\told.py => new.py\n"
        self.assertEqual(reviewed_lines(mixed), 10)
        renamed_into_generated = "2\t2\tsrc/{app.py => gen/client.py}"
        self.assertEqual(reviewed_lines(renamed_into_generated, {"src/gen/"}), 0)
        self.assertEqual(reviewed_lines("400\t0\tsrc/app.py"), CAP)
        self.assertGreater(reviewed_lines("401\t0\tsrc/app.py"), CAP)
        # A hand-written manifest counts. A basename outside the named list counts too.
        self.assertEqual(reviewed_lines("3\t0\tpubspec.lock"), 3)

    def test_the_plan_and_the_metrics_do_not_count(self):
        # An archived plan folder in examples/ reaches 323 lines. Counting it
        # would put a re-review over the cap with nothing left to slice.
        record = (
            "323\t0\t.plans/done/edge-concurrency/plan.md\n"
            "18\t0\t.metrics/edge-concurrency.md\n"
            "10\t0\tsrc/app.py\n"
        )
        self.assertEqual(reviewed_lines(record), 10)
        renamed = "2\t1\t.plans/done/a/plan.md => .plans/done/b/plan.md"
        self.assertEqual(reviewed_lines(renamed), 0)
        self.assertEqual(reviewed_lines("5\t0\tsrc/plans.py"), 5)

    def test_the_review_reports_do_not_count(self):
        # A real run: 395 lines of code, tests and documents, split in two merge
        # requests because its own review reports took the count to 466.
        self.assertEqual(reviewed_lines("71\t0\t.reviews/close-branch-2026-12-27.md\n395\t0\tsrc/app.py"), 395)
        self.assertEqual(reviewed_lines("5\t0\tsrc/reviews.py"), 5)
        for path in SKILLS:
            rows = _fences((ROOT / path).read_text())[0]
            self.assertTrue(any("\t.reviews/" in row and row.endswith("\t0") for row in rows), path)

    def test_the_proofs_do_not_count(self):
        self.assertEqual(reviewed_lines("90\t0\t.proofs/add-export-2026-01-05/REPORT.md\n395\t0\tsrc/app.py"), 395)
        self.assertEqual(reviewed_lines("5\t0\tsrc/proofs.py"), 5)
        for path in SKILLS:
            rows = _fences((ROOT / path).read_text())[0]
            self.assertTrue(any("\t.proofs/" in row and row.endswith("\t0") for row in rows), path)

    def test_the_decision_log_does_not_count(self):
        # A real run: 245 lines of code, and a log of 186 that put it over the cap.
        self.assertEqual(reviewed_lines("186\t0\tdocs/business/decisions.md\n245\t0\tsrc/app.py"), 245)
        self.assertEqual(reviewed_lines("5\t0\tdocs/business/rules.md"), 5)
