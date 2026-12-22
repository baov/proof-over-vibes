# Pre-merge review — cursor/isolated-worktree-e068
**Verdict: GO**
**Date**: 2026-12-22 · **Base**: 219bc8e6859b19c08042be32f76f63a702230e9e..aaebf7d67e8636c97d6ed38f631ef273a6a9fed8 · **Scope**: 16 files, +1030/−18
**Criticality**: standard — a skill, its script, and the docs and roles that load it. No authentication, payment, or data path.

## Summary

`isolated-worktree` prepares a dedicated branch in a worktree after a clean tree and a green start. This pass answers the review of 2026-12-22: the same branch is reused, each branch has its own record, a squash is cleaned up when merging it would change nothing, and QA, the Reviewer and the Shepherd are pointed at the worktree. The work folder stays in the starting checkout and is copied into the worktree only when it must ship. One gap remains: the package-manager and compiled-language test commands are not exercised. It does not block.

## Gauntlet
| Check | Result |
|-------|----------|
| Test suite | OK — `python3 -m unittest discover -s tools/tests -t tools/tests` (48 tests) |
| Lint / format | not available (no project linter). `bash -n` on `install.sh` and `scripts/baseline.sh` OK |
| Harness invariants | not available (`tools/harness/run_all.sh` does not exist). `python3 tools/validate-skills.py --root .` OK |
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
- **[m1] Package, Cargo, Go, Maven and Gradle test commands are not run by the suite** — `skills/isolated-worktree/scripts/baseline.sh:101` · angle: bugs. The tests lock Makefile versus `unittest`, reuse, squash cleanup, and the dirty-tree refusals. A wrong argv for `npm test`, `cargo test`, `go test`, `mvn` or `gradle` would still exit 0 here. The commands are fixed argv, not a string the agent supplies.

## Checks not performed

No ADRs and no business test-cases apply to this repository. Office tests were not run: `tools/office/` is untouched. `skills/session-start/SKILL.md` is still absent; the note in the merge request still says where `isolated-worktree` belongs after #25 merges.

Exit 3, when no test command is found, still stops the work. That is the baseline: a start with no suite the script can see was not verified. The script does not take a command from the agent.

## Positive notes

- Reuse of the same branch re-runs the tests and keeps the worktree, including an untracked file left by the previous pass.
- A multi-commit squash, with the start branch moved on afterwards, is cleaned up. A partial squash still refuses, and the next story can prepare once cleanup has run.
- The suite locks two open worktrees: a second branch prepares, and cleanup without `--branch` refuses until the branch is named.
