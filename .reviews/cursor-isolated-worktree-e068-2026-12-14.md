# Pre-merge review — cursor/isolated-worktree-e068
**Verdict: GO**
**Date**: 2026-12-14 · **Base**: 219bc8e6859b19c08042be32f76f63a702230e9e..3e8e7f20e05c518499a0f3c916ae8f29498e4681 · **Scope**: 11 files, +825/−6
**Criticality**: standard — a skill, its script, and the docs that load it. No authentication, payment, or data path.

## Summary

`isolated-worktree` is a supporting skill. `plan-driven-dev` runs its baseline script before the first test. The script creates a dedicated branch in a sibling worktree only when no tracked file is modified and the tests exit 0, and it removes that worktree only after the branch is contained in the branch the session started from. The suite locks those refusals. One gap remains: the package-manager and compiled-language test commands are not exercised. It does not block.

A squash merge is a stated limit, not a defect: the script cannot see those commits inside the start branch, so it refuses and says so.

## Gauntlet
| Check | Result |
|-------|----------|
| Test suite | OK — `python3 -m unittest discover -s tools/tests -t tools/tests` (44 tests) |
| Lint / format | not available (no project linter). `bash -n` on `install.sh` and `scripts/baseline.sh` OK |
| Harness invariants | not available (`tools/harness/run_all.sh` does not exist). `python3 tools/validate-skills.py --root .` OK (14 skills, 16 roles, no violation) |
| Test-case bridge | not available |
| Mutation (diff) | not applicable: criticality standard |
| Glossary | OK — `tools/check-glossary.sh` |
| Test-cases touched | not applicable |

## Findings
### Blocking
None.
### Major
None.
### Minor
- **[m1] Package, Cargo, Go, Maven and Gradle test commands are not run by the suite** — `skills/isolated-worktree/scripts/baseline.sh:101` · angle: bugs. The tests lock Makefile versus `unittest`, the gauntlet, and the dirty-tree refusals. A wrong argv for `npm test`, `cargo test`, `go test`, `mvn` or `gradle` would still exit 0 here. The commands are fixed argv, not a string the agent supplies. Add a fixture per runner only if one of them starts to mis-detect; do not add a flag that skips the suite.

## Checks not performed

No ADRs and no business test-cases apply to this repository. `codebase-harness` would give a later change a `tools/harness/run_all.sh` to run; this review used the validator and the unit suite instead. Office tests were not run: `tools/office/` is untouched. `examples/` has no per-skill slot; the four examples are full role runs, so none was added.

`skills/session-start/SKILL.md` is not on this branch. After #25 merges, the drift test there will require the name `isolated-worktree` in that file. The merge request description has the one line to add.

## Positive notes

- Tracked modifications (unstaged, staged, deleted) exit 1 before the suite runs. Untracked files do not. A suite that rewrites a tracked file still refuses, after the suite has run.
- Cleanup refuses an empty branch, an unmerged branch, a dirty worktree and a stray untracked file. There is no force flag. The delete of the branch is the one git itself refuses when the branch is not merged.
- The Developer escalates on a non-zero baseline instead of returning `blocked`, so the Orchestrator does not relay a dirty tree to the product owner as a product question.
