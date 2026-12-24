---
name: isolated-worktree
description: >
  Prepares a dedicated Git branch in its own worktree before implementation,
  and removes that worktree only after the branch is merged. Use when
  plan-driven-dev starts the TDD loop, when a fix or a feature must not be
  written in the checkout you started from, or when someone says "worktree",
  "isolate the branch", "green baseline", "dirty tree", or "clean up the
  worktree". The baseline script refuses tracked modifications and a red start.
---

# isolated-worktree

Implementation happens on a dedicated branch, in a separate checkout. The baseline script checks the starting state and creates that checkout. The same script removes it after the merge. The agent does not promise either one.

This skill does not need the roles. `plan-driven-dev` loads it before the first test. With the roles installed and `--lean`, the Developer has it preloaded because the organization table names it.

When `plan-driven-dev` loaded this skill, its announcement covers this one. When someone invokes it directly, announce it in the language of the project, then run the script.

## Prepare, before the first test

From the project root, run `scripts/baseline.sh` of this skill. Resolve that path from the skill you loaded. Do not assume a directory that belongs to one client.

```bash
bash /path/to/isolated-worktree/scripts/baseline.sh prepare --branch <slug>
```

`<slug>` is the plan's slug, or the brief's slug when there is no plan. A plan that ships in several merge requests needs one branch for each: `<slug>` for the first, then `<slug>-2`, `<slug>-3`. The same name would reuse the branch that is already merged. If you have no slug, ask for the branch name and stop. Do not invent one.

The script then does this, and stops at the first failure:

```mermaid
flowchart TD
  start[Checkout you started from] --> known{Branch already prepared?}
  known -->|yes| reuse[Print its worktree. Check nothing]
  known -->|no| dirty{Tracked files modified?}
  dirty -->|yes| stop1[Exit 1. No worktree]
  dirty -->|no| tests[Run the tests]
  tests -->|not exit 0| stop2[Exit 2. No worktree]
  tests -->|exit 0, or no test command| gauntlet{tools/harness/run_all.sh present?}
  gauntlet -->|no| create[Create the branch and the worktree]
  gauntlet -->|exit 0 or 2| create
  gauntlet -->|any other exit| stop2
  reuse --> work
  create --> work[Implement in the worktree]
  work --> gate[Merge, outside this skill]
  gate --> clean{Branch merged into the start branch, and not still at the start commit?}
  clean -->|no| stay[Exit 5. Worktree stays]
  clean -->|yes| remove[Remove the worktree and the branch]
```

Untracked files do not block prepare. A tracked modification does, including a staged one and a deletion. One exception: an unstaged change to the decision log, `docs/business/decisions.md`, alone. Its entries are written during the run, before the worktree exists. The script does not stash and does not discard.

Tests must exit 0. The gauntlet is `bash tools/harness/run_all.sh` when that file exists. Exit 0 passes. Exit 2 is the harness warn convention: the script says so and still creates the worktree. Any other gauntlet exit refuses. When the file is absent, the script says `no gauntlet` and continues. That is the degraded mode for a project with no harness, and it is stated, not implied.

The worktree is a sibling of the repository: `<parent>/<repository name>.worktrees/<branch>`. It sits outside the checkout, so the script does not edit `.gitignore`. The starting checkout stays on its branch. Do the TDD loop in the printed path.

The script records the path, the branch, the start branch and the start commit in the git directory, one record per branch. Cleanup reads that record. A second `prepare` for the same branch reuses the worktree and prints its path again, with no check: the work in it may be unfinished, and the green start was checked when it was created. Another branch gets its own worktree.

The work folder (`.plans/in-progress/<slug>/`) stays in the checkout the session started from. It is git-ignored, so the worktree does not contain it. Read the plan from that folder. Write code, run tests, and commit in the worktree. Do not edit `.gitignore` in the starting checkout before `prepare`: that edit is a tracked modification, and the script refuses it. Add the ignore lines in the worktree after it exists. `.reviews/` and `.shepherd/` stay in the starting checkout too: removing a worktree deletes its ignored files. The archived plan ships with the change, so it moves into the worktree and is committed there. Do not leave a copy in the starting checkout: git refuses to bring the merge in over it. The new entries of the decision log move the same way. The metrics are written in the worktree.

| Exit | Meaning | What you do |
|---|---|---|
| 0 | Worktree created, reused, or removed | Continue in the printed path, or stop if this was cleanup |
| 1 | Tracked files are modified | Stop. Do not create a worktree. Do not clean the tree yourself |
| 2 | Tests or the gauntlet failed | Stop. The start is red. Do not implement on it |
| 4 | Not a git repository, detached HEAD, bad branch, a branch that exists without a record, or a recorded worktree that is gone | Stop and quote the line. Degraded mode when there is no git repository: do not pretend the checkout is isolated |
| 5 | Cleanup refused | Leave the worktree. Quote the line |

A non-zero exit stops `plan-driven-dev` step 5. Do not write the first test in the checkout you started from, and do not create the worktree by hand.

## Where the test command comes from

The script picks the first match. It does not take a command from you, so a passing stand-in cannot replace the suite.

1. `package.json` script `test` (`pnpm`, `yarn`, `bun`, or `npm`, from the lockfile)
2. `Cargo.toml`, then `go.mod`, then `pom.xml`, then `gradlew` or `build.gradle`
3. The makefile `make` would read (`GNUmakefile`, then `makefile`, then `Makefile`). If that file has a `test` target, run `make test`. If it exists without one, keep looking.
4. pytest configuration, then `tests/test_*.py` or `test/test_*.py` via `python3 -m unittest discover`

Anything else is degraded mode: the script says that the start is not verified and still creates the worktree. Repeat that line to the user, and do not call the start green. To have it verified, add a `test` target the script can see before you prepare. Do not pass a command of your own.

## Cleanup, after the merge

This step is not step 6 of `plan-driven-dev`, and it is not the Developer's hand-off. The branch is not merged yet at either of those moments. Run cleanup once the start branch contains the dedicated branch:

```bash
bash /path/to/isolated-worktree/scripts/baseline.sh cleanup --branch <slug>
```

`--branch` can be left out when only one worktree is recorded. With two or more, the script refuses until the branch is named. You can run it from either checkout. Update the start branch first: the script compares with the local copy, and a merge made on the platform is not in it yet. The script removes the worktree only when all of these hold:

- the worktree has no tracked modification and no untracked file
- the branch has commits of its own (it is not still at the start commit)
- the branch is merged into the branch the session started from: its commits are contained there, or merging it into that branch would change nothing

The last case is a squash merge. The branch tip is not an ancestor, and the content is already in the start branch. A partial squash still refuses. After that check, the script deletes the branch. A second cleanup exits 5 because the record is gone.

Ignored files do not count as untracked. A scratch file that is not ignored blocks cleanup until someone moves it.

## Without the roles

Nothing here reads `agents/`. A session that only has the skills runs the same script. When a hand-off note is part of the work, repeat the printed path under a Worktree heading. The script's record is what cleanup reads.

## Do not

- Create the branch or the worktree with git yourself. The script does it, or it does not happen.
- Implement in the checkout you started from after a non-zero exit.
- Treat a previous green run as the starting state. The script runs the tests now.
- Remove the worktree before the branch is merged, or because the tree looks easy to delete.
- Add a flag the script does not have. There is no skip and no force.
- Pass a test command of your own when the script finds none. Add a test target it can see, or say that the start is not verified.
