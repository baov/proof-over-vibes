---
name: plan-driven-dev
description: Disciplined workflow for implementing a new feature OR fixing a bug in an existing code project. Forces a context-gathering phase before anything is written, produces a persistent plan validated step by step, applies behavior-driven TDD, and captures lessons learned. Use this skill whenever a user prompt looks like a code task in an existing project (keywords such as "implement", "add", "fix", "bug", "feature", "refactor", "change", "it should", or any multi-file code change request). The skill starts with an announcement and asks for validation before it applies — never invoke it silently. It loads the project's harness invariants at the context step and checks them inside the TDD loop, so that no violation is discovered at review time. Each behavior names the business rule it comes from; the plan states no assertion and invents no business rule. A plan whose reviewed lines exceed the merge-request cap (aim 200, cap 400) is sliced into sequential merge requests before it is validated.
---

# plan-driven-dev

A disciplined workflow that forces the agent to understand before coding, to plan before acting, and to capture lessons once it is done. The **plan** is a file persisted on disk (`.plans/in-progress/<slug>/plan.md`) that acts as a compass for the whole task.

---

## Step 0 — Announcement and validation

As soon as you identify a task that looks like a feature or a bug, **stop before acting** and offer the skill:

> *"This task looks like a feature/bug to implement in the project. I can apply the `plan-driven-dev` workflow (context gathering → validated plan → TDD → review). Do you want to follow it?"*

- If **no** → code in normal mode, do not apply what follows.
- If **yes** → move on to step 1.

Never skip this validation step, even if the user seems in a hurry.

All the questions the skill asks, and everything it writes to disk, are in the language of the target project — not necessarily the language of this file.

---

## Step 1 — Understand the context

Always in this order:

1. **Project overview**
   - Read `README.md` (and `CONTRIBUTING.md` if present)
   - Inspect the project tree (at least 2 levels deep)
   - Identify the language, the framework, the test runner, the linter/typechecker
   - Spot the visible conventions (folder layout, naming, style)

2. **Files directly involved + immediate dependencies**
   - Read the files the task obviously touches
   - Follow imports/exports to understand the coupling

3. **Usages of the symbol/function to modify**
   - Run a `grep` or a usage search before changing anything
   - Understand the potential impact of the changes

4. **Enforcement layer, if the project has one**
   - Read the "Harness" section of `AGENTS.md` and `docs/technical/invariants.md`
   - Inventory the scripts available in `tools/harness/` and know which one covers what
   - Note the invariants that apply to the files the task is going to touch — these are design constraints, not end-of-the-line checks
   - Carry those invariants into section 3 (Context) of the plan, with their ID. A plan that ignores an applicable invariant will produce code that fails the gauntlet.

   If the project has no harness, skip this — without mentioning it, it is not the subject of the task at hand.

5. **External runtime, when the code ships to one the project does not control** (a hosted judge, a device, a customer's server)
   - Record its runtime or compiler version in section 3 of the plan, and plan in section 5 a check that builds and tests with that version
   - Read the input and output format from a live sample or the target's own specification, and quote it in section 3, before any code
   - A version or a format you cannot verify is a question at step 3, never an assumption

**In parallel with all of the above**: read `.plans/FEEDBACK.md` if it exists. That file holds the lessons accumulated from previous tasks (project conventions, traps already hit, durable principles). **Apply those lessons** in everything that follows.

If `.plans/` does not exist yet, create the folder now (along with its `in-progress/`, `done/` and `aborted/` subfolders). Do not edit `.gitignore` in this checkout yet: `isolated-worktree` refuses `prepare` when a tracked file is modified. After the worktree exists, add `.plans/in-progress/` to `.gitignore` in that worktree if it is not there. Work in progress stays out of the repository, while `done/` and `FEEDBACK.md` are versioned. `aborted/` stays local until the user decides to commit it. The plan file stays in this checkout: the worktree is a clean branch and does not contain git-ignored files.

---

## Step 2 — Restate the goal → VALIDATION

Restate the goal in your own words, in 2-3 sentences. Present it to the user and **wait for explicit validation** before continuing.

Example: *"If I understand correctly: you want X because Y, and the expected outcome is Z. Does that work?"*

If the user corrects you → restate again until validated.

The restatement adds no business rule, and it picks no reading the request leaves open. That question belongs to step 3.

---

## Step 3 — Plan → VALIDATION

Create the file `.plans/in-progress/<slug>/plan.md` (slug = short kebab-case identifier derived from the task, e.g. `add-user-export`, `fix-login-timeout`). The folder `<slug>/` is the work folder of the task: when other files belong to it (a brief, hand-off notes), they sit next to the plan.

**The file must contain EXACTLY these 10 sections, in this order:**

```markdown
# <Task title>

## 1. Metadata
- **Type**: feature | bug
- **Date**: YYYY-MM-DD
- **Status**: in-progress
- **Reviewed lines**: <estimate of the largest slice>
- **Slices**: <1, or n>

## 2. Goal
<the restatement validated at step 2>

## 3. Context
<summary of what step 1 uncovered: key files, conventions, constraints>

## 4. Expected behaviors
<the behaviors the TDD loop implements, simplest case first>
<an example map exists: the confirmed business-rule ids, in loop order, and the test boundary of each. Do not copy the map>
<no example map: one behavior per business rule, numbered `AC<n>` after the brief's acceptance criteria>
- <id>: given <context>, when <action>, then <observable outcome> — **test boundary**: <use case / port / module API> — **source**: <brief, acceptance criterion, decision id, `answered`, or `answered-by-delegate`> — **enforcement**: <`ci`, or `one-shot` and why>

## 5. Steps
<the direction of the solution. Each step names the files or symbols it touches and a concrete verb. No function body, no assertion, no test>
<one slice: the steps. Over the cap: one heading per slice, `### Slice k of n — <name> (reviewed lines: <n>)`, its steps, and a **Stands alone** line>
- [ ] Step 1: ...
- [ ] Step 2: ...

## 6. Risks & edge cases
<sensitive areas, what could break, hidden dependencies>

## 7. Out of scope
<what we are NOT doing — the anti-drift section>
<the request holds parts left for later: copy them here word for word, with what applies to all parts, never a summary. The next session has only this file. A link is enough when the request lives in a ticket>

## 8. Deviations
<empty for now — a log to fill in if we depart from the plan>

## 9. Self-review
<empty for now — filled in at closing>

## 10. Follow-up actions
<empty for now — filled in at closing>
```

The section titles above are the skeleton; the plan's prose is written in the language of the target project.

Section 4 names behaviors in business language (given / when / then), each with its test boundary and its source. The tests are written later, in the loop. The plan holds no assertion, no test code, and no implementation body. A literal expected value appears only as a quote of the source that states it. The plan computes no new expected value; the test asserts the outcome at the red step, from the quoted business rule. A detail a consumer could tell apart across two readings — which item is named, a tie-break, an order, a bound — is a question, not a line of section 4.

A behavior with no source is a question. Ask it as a multiple-choice question before the plan is validated (shape, cap of three per round, degraded mode: `clarify-with-choices`). It enters section 4 only once confirmed, and the source cites that confirmation: `answered` when the user stated the reading, `answered-by-delegate` when the user delegated it. Silence is not a confirmation. Do not create an example map here; that file belongs to `acceptance-proof`. When `example-map.md` is already in the work folder, it is the list of behaviors: section 4 points at each confirmed business rule by its id, in loop order, and states the test boundary. It does not copy the examples. An example marked `proposed` stays in the map and is not implemented. Do not ask again about a question the map already asks.

A behavior whose outcome is a measure (a win rate, a latency, a score) states in section 4 the threshold to reach and the attempts allowed before the stop rule of step 5, three unless the user sets another number. Both are fixed before the first attempt. A threshold no source states is a question.

Each behavior states its **enforcement**, once for the list when they share one:
- `ci`: a check that runs on every merge request, or in the project's default test command when it has no CI. A check that an environment variable, a build tag or a short mode skips by default is `ci` only when the plan names the job that turns it on.
- `one-shot`: proved once, with evidence in the proof report and nothing to catch a later regression. It carries its reason (cost, duration, external dependency) and, when one is possible, a cheaper check that does run in CI.

A proof expected to run longer than about thirty minutes (a tournament, a load test, a soak test) is a **long proof**: say so on its behavior, with the estimated duration. It runs after the review of the code (`acceptance-proof`).

Section 5 says where the solution goes. Every step names the files or symbols it touches and uses a concrete verb; step 4.5 checks both. A step holds no function body, no assertion, and no test. The symbol to create is named. Its body is not written. The order of the steps is the order of the work. The TDD loop follows the behaviors, not the steps.

### Reviewed lines

A merge request is one sitting of reading. The size is **aim 200, cap 400**. 400 is inside the cap; 401 is over it. Reviewed lines are the insertions plus the deletions a person has to read. Generated files, lockfiles, mechanical renames, `.plans/`, `.metrics/`, `.reviews/`, `.proofs/`, `docs/business/decisions.md` and `MERGE_REQUEST.md` do not count.

Count a diff from the merge base of the branch it targets (`main` unless the project says otherwise):

```bash
BASE=$(git merge-base HEAD origin/main)
git diff --numstat -M "$BASE"..HEAD
```

Sum the two counts on each row. Drop a row when:

- It is a lockfile, a file a package manager rewrites to pin dependency versions: `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `bun.lock`, `Cargo.lock`, `poetry.lock`, `Pipfile.lock`, `uv.lock`, `go.sum`, `Gemfile.lock`, `composer.lock`, or a file of that kind under another name. A hand-written manifest counts (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`). Either path of a rename is enough to drop the row.
- It is a mechanical rename: both counts are `0` and the path contains `=>`. Lines edited in a renamed file count. A rewrite is not a rename.
- It is generated, and you can point at the mark. The mark is a line of the project's instruction file that names that path, or a directory it lies under, as generated (a directory mark is that directory's path with a trailing `/`), or a line of the file that says it is generated and names the generator. Name the mark next to the count. With no mark, the lines count. Either path of a rename is enough to drop the row.
- The counts are `-` (a binary). It has no lines to read.
- A path component is `.plans`, `.metrics`, `.reviews` or `.proofs`. Those folders are the record of the run, and ship in the merge request when the project commits them. Counting them would put a later review over the cap with nothing left to slice. Either path of a rename is enough to drop the row. A source file whose name merely contains `plans` still counts.
- It is the decision log, `docs/business/decisions.md`, or the text of the merge request, `MERGE_REQUEST.md`: both belong to the record of the run. Any other documentation counts.

The same rows, and what they count as. The last column is a generated mark for that row only; empty means no mark:

```
reviewed-lines
10	2	src/app.py	12
800	1	package-lock.json	0
0	0	src/{Old.py => New.py}	0
4	1	src/{Old.py => New.py}	5
3	0	package.json	3
1	0	src/{package.json => package-lock.json}	0
100	0	src/gen/client.py	0	src/gen/
9	0	src/gen/client.py	9
40	0	.plans/done/add-export/plan.md	0
18	0	.metrics/add-export.md	0
71	0	.reviews/add-export-2026-01-05.md	0
90	0	.proofs/add-export-2026-01-05/REPORT.md	0
12	0	examples/shop/.plans/done/cart/plan.md	0
5	0	src/plans.py	5
186	0	docs/business/decisions.md	0
44	0	MERGE_REQUEST.md	0
5	0	docs/business/rules.md	5
-	-	assets/logo.png	0
```

Before a diff exists, estimate that sum for section 5. An estimate you cannot make is over the cap: slice until each slice is one you can estimate.

Write the estimate of the largest slice in section 1 as **Reviewed lines**, and the number of slices as **Slices**. One slice at or under the cap is the whole plan. Over the cap, do not present one merge request. Split section 5 into ordered slices, each with its own estimate at or under the cap:

```markdown
### Slice k of n — <name> (reviewed lines: <n>)
- [ ] Step ...
- **Stands alone**: with no later slice present, the test suite passes and the invariants that cover the files this slice touches pass. A later slice may rely on this one being merged. This one relies on no later slice.
```

The slices are sequential merge requests, each independently verifiable. Step 5 implements one of them. Step 6 measures it. The estimate is a promise; the measured count is the check. A measured slice over the cap is split again before anyone calls it done. A behavior left failing for a later slice to fix is not a slice.

Present the sequence. The plan is not validated while any slice is over the cap.

Before presenting the plan, reread sections 4 and 5 against the rules above and remove anything they forbid.

Once the file is written, present it to the user and **wait for validation**. When questions are open, lead with them. If they ask for changes, update the file and ask for validation again.

---

## Step 4 — Risks & edge cases → VALIDATION

You have already filled in section 6 of the plan. At this step, **take a dedicated moment** to go through it with the user:

> *"Here are the risks and edge cases I identified [...]. Anything you would add or drop?"*

If the user adds items → update section 6 AND possibly section 4 (expected behaviors) of the plan. A risk that implies a behavior nobody stated is a question, not a new line of section 4.

Wait for explicit validation before moving on to writing code.

---

## Step 4.5 — "Plan ready to run" check → model decision

The plan has just been validated (steps 3 and 4). Before switching to execution mode, **assess objectively whether the plan is explicit enough to be run mechanically**.

Explicit means each step names its files or symbols and a concrete verb, and each behavior names an observable outcome and its source, in section 4 or on the example-map business rule it cites. It does not mean writing the function body or the assertion. An unsettled business rule is a question to go back to: if one is still open, or a behavior is still `proposed`, return to that question. Do not treat it as a vague step, and do not fill it with code. The options at the end of this step are only for a plan whose substance is settled and whose steps are still vague.

Run section 5 (Steps) and section 4 (Expected behaviors) through these deterministic criteria:

- [ ] Every step names the files or symbols it touches (no "adapt the relevant service" without saying which one)
- [ ] Every step has a concrete action verb ("create", "rename", "add field X"), not a vague one ("handle", "process", "depending")
- [ ] Every expected behavior has an observable acceptance criterion in business language (enough to write a test from: the words in section 4, or the example-map id it cites; not the test itself, and not "it should work fine")
- [ ] Every expected behavior states its test boundary (once for the list when they share one — use case, port, module API — not "to be decided", and not an internal class by default)
- [ ] Every expected behavior states its enforcement, and every `one-shot` its reason
- [ ] No step contains a TODO, "to be defined", "to be decided", "case by case"
- [ ] Dependencies between steps are clear (explicit ordering, no "in parallel or not, we will see")
- [ ] Every slice estimates at or under the cap of 400 reviewed lines. A plan over the cap is more than one slice, and each slice says how it stands alone

**If the cap criterion fails** → go back to the slice in step 3. Do not start step 5, and do not treat an oversized plan as a vague step.

**If every criterion is checked** → the plan can be run mechanically. Move on to step 5 without saying anything more to the user.

**If at least one of the other criteria fails** → STOP. Lay out the finding for the user:

> *"The plan is validated on substance, but rereading it for execution I spot [N] areas that would need a judgment call along the way: [list the failed criteria with the relevant excerpt].*
>
> *Two options:*
> *(a) **Refine the plan here** until it can be run mechanically (I can do it now if you are on a strong model).*
> *(b) **Switch to a strong model for execution** if you are currently on a lighter one: open a new chat on the stronger model, and I will pick up at step 5 with the existing plan in `.plans/in-progress/<slug>/plan.md`.*
>
> *Which do you prefer?"*

Important note: an agent cannot switch models by itself. It is up to the user to open a new session with the right model. The plan on disk exists precisely to make that switch seamless.

---

## Step 5 — Implementation with hybrid TDD

Implement one slice. The brief names it (`Slice: k of n`); with no such line, the plan has one slice. Do not land a later slice in the same diff. A behavior the plan assigns to a later slice waits.

A **behavior-driven TDD** approach (tests exercise what the code does, not how — they must survive a refactoring).

**Before any of that, apply `isolated-worktree`.** This announcement covers it. From the project root, run its `scripts/baseline.sh prepare --branch <slug>` (`<slug>` is the plan's, or the brief's when there is no plan). A plan that ships in several merge requests needs one branch for each: `<slug>` for the first, then `<slug>-2`, `<slug>-3`. The same name would reuse the branch that is already merged. The script creates a dedicated branch in a worktree only when no tracked file is modified, the tests exit 0 or no test command is recognized, and the gauntlet passes or is absent (a warn exit of 2 still creates the worktree). Untracked files do not block it. The same branch prepared again reuses that worktree. The TDD loop runs in the worktree it prints. Read the plan from `.plans/in-progress/<slug>/plan.md` in the checkout you started from. A non-zero exit stops this step: do not write the test in the checkout you started from, and do not create the worktree by hand. No git repository is a stop too. No test command is degraded mode: say that the start is not verified, and go on. Do not remove the worktree in this step. Cleanup runs after the merge.

**A fix sent back by a proof, a review or a merge request is not a new task: same branch and same plan.** Skip steps 1 to 4. Run `prepare` again with the name of that branch: it reuses the worktree, where a new name would start one without the feature. Each finding to fix is a behavior, and its report is the source. A finding that leaves two readings open is still a question. Then close as in step 6; an archived plan stays where it is.

**Before writing the first test, read the `behavior-driven-testing` skill and apply its doctrine** (test boundary, naming, assertions, use of mocks). The test boundaries are already fixed per behavior in section 4 of the plan — write each test at the stated boundary, not class by class.

The behaviors are the ones the current slice implements, from section 4 of the plan. When there is no plan, they are the acceptance criteria of the brief, or the diagnostician's proof for a bug. Take them from the simplest case toward the ones that generalize it, whatever order the list was written in. The order of the steps in section 5 is not the order of the tests. An example marked `proposed` is not a behavior to implement.

How it goes:

1. **Write one failing test.** One test per business rule, its examples as cases of that test (`behavior-driven-testing`). Do not open a new test per example. The test's name cites the business rule: its id in the example map when there is one, otherwise `AC<n>`, the number of the acceptance criterion in the brief (for a bug, the diagnostician's proof). Write the first example only, for the simplest behavior the current code does not already satisfy. Do not write a later behavior's test before this one is green.

2. **See it fail** for the reason the behavior states (`npm test`, `pytest`, etc.). A failure for any other reason means the test is wrong: fix the test before any implementation. A test that already passes is not the red step. Keep it when it cites a sourced behavior, once you have seen it fail: break the behavior under test for one run, then restore it. A test never seen red proves nothing; the final mutation run is the net, not this check. If another listed behavior still fails, return to 1 for it; when none does, the loop is done. When the one you take is not the one the list had next, note the reorder in section 8 if the plan has one. The note does not stop the work: which test comes next changes, and what a consumer sees does not.

3. **Make it pass** with the minimum change, then refactor with the test still green. Do not special-case the example's inputs — a constant, or a branch on the fixture — when the behavior covers more than those inputs. A constant is the right implementation when the source states that the result is that constant. Then take the other sourced examples of this same business rule. One that fails is not a new behavior: add it as a further case of this test, see it red (back to 2), and generalize the implementation. One that already passes is added as a guard case. It is not the next red step.

4. **On every move to green, run the invariants that cover the files you touched** (the scripts spotted at step 1). Then repeat from 1 for the next behavior the current code fails.

### A violated invariant is a failing test

Treat an invariant violation exactly like a failing test: you do not carry on, you fix it before moving forward. The reason is cost, not discipline — a violation caught two behaviors earlier is fixed in code you still have in mind; discovered at review time, it is fixed on a frozen diff, and forces the whole read-through to start over.

The linter's error message contains the remediation; read it before looking elsewhere. If the remediation does not apply, or if the invariant looks ill-suited to the case, **that is a deviation** in the sense of the rule below: stop, document in section 8, ask for validation. Never bypass an invariant silently, and never add an exclusion without validation.

**Mutation testing does not belong in this loop.** Its runtime cost is incompatible with a red-green-refactor cycle; its place is the gauntlet and CI, not here.

At every completed step of the plan (section 5), **tick the `[x]` box** in the file and give the user a **short summary** (1-2 sentences), then carry on without asking for validation.

### ⚠️ Deviation rule — MANDATORY STOP

**The moment you depart from the plan**, you stop immediately and ask the user for validation. The one exception is a reorder of the TDD loop, which is noted in section 8 and does not stop the work.

Concrete cases:

- An unforeseen behavior, or a test the plan does not list (e.g. "ah, we also need to handle the logged-out case"). Propose it in business language, with the source if a document states it. With no source it is a question, not a test. Do not write the test, and do not extend section 4, as part of the finding. It is not a follow-up to park in section 10.
- A business rule with two readings a consumer could tell apart. The same question as at step 3: do not choose, do not implement either reading, stop.
- A step of the plan turns out to be unworkable as written
- You have to touch a file that was not identified during the context phase
- You change the planned technical approach
- Any other visible departure from the plan

Silence is not an answer. In a run of the roles, do not take a delegation yourself: the role that asks stops, and the decision comes back with its status. When the user explicitly delegates ("your call") in a direct session, state the reading you take and cite it on the behavior as `answered-by-delegate`, never as `answered`: nobody stated it as the business rule.

For each deviation except a reorder of the loop:
1. Document it in section 8 (Deviations) of the plan: *"[date/step] — Deviation: ... Reason: ... Decision taken: ..."*. A proposal leaves the decision pending. The entry holds the behavior and its source, not the test code.
2. Present the deviation to the user and ask for validation
3. Update the plan if needed (sections 4, 5, 6, or others). A confirmed behavior enters section 4 with its source; the loop then writes its test.
4. Do not resume until validated

### ⚠️ Stop rule — a criterion that does not give way

An **attempt** is one change made to meet an acceptance criterion, followed by a check of that criterion that still fails it. The red of step 2 is not an attempt, and neither is a check that a broken environment made fail. Note each attempt in section 8 with what was measured, so that a later session reads the count.

Stop on the first of these:
- **The attempts are spent**: three, or the number section 4 states. They are counted per criterion, never per hypothesis: a new idea, a reworded one or a new session does not reset the count. Progress short of the threshold does not extend it.
- **The constraint is out of scope**: a measurement shows that what holds the criterion back is something the request forbids changing, contradicts or does not control. Do not spend the attempts left.

More attempts, a lower threshold or a wider scope is the user's decision. Once stopped:
- **Someone can answer**: ask a multiple-choice question (`clarify-with-choices`) with the report below and two or three options, for example widen the scope, revise the criterion, or split or drop it. Post nothing to the tracker.
- **No one can answer** (an unattended run, or a role): write the report in section 8, repeat it in the final answer and stop; a role returns `status: blocked`. Do not push the unproven change, do not open a merge request, and post nothing to the tracker unless the request allows it.

```
BLOCKED: <criterion id> — expected <threshold>
1. <change> -> <measured>
2. <change> -> <measured>
3. <change> -> <measured>
Bottleneck: <what holds it back and the measurement that shows it, or "not identified">
Options: <two or three>
```

---

## Step 6 — Closing

Once every step of the current slice is ticked (every step of section 5, when the plan is one slice), close it as below. Then the chain goes on: `acceptance-proof` when the feature has a behavior someone can observe, `premerge-review`, and `merge-follow-through` when the verdict is GO. A long proof runs between that GO and the merge request. A role that runs this skill stops at its own hand-off instead.

Do not remove the worktree in this closing: the branch is not merged yet. `isolated-worktree` removes it after the merge.

1. **Check that the slice is complete**
   - The boxes of this slice `[x]`? A later slice's boxes stay open. If a step of this slice was not followed properly → explain it in section 8 (Deviations).

2. **Run the full suite, then the gauntlet**
   - The whole project's tests (`npm test`, `pytest`, `cargo test`, etc.), run in the worktree
   - Linter (`eslint`, `ruff`, etc.)
   - Typecheck (`tsc --noEmit`, `mypy`, etc.)
   - If the project has a harness: **all** the invariants (`bash tools/harness/run_all.sh`), not just the ones the task touched — a change can break a rule on a file everyone thought was out of scope — then the test-case bridge (`check_test_coverage.*`)
   - Every check section 4 marks `ci` really runs: find it in the CI workflow, or in the default test command when there is no CI, and see it run rather than be skipped
   - Everything must pass. On failure → go back and fix.

   This is exactly what `premerge-review` will replay in phase 3. Passing it here means no review will be stopped by a check the task could have resolved itself.

3. **Measure the slice, then read the diff**
   - Commit the slice on its branch. The count, the proof and the review read commits, not the working tree. If the user does not want you to commit, say that the proof and the review wait for their commit.
   - Count the reviewed lines of this slice the way step 3 states, from the merge base to `HEAD`. Write the measured number in section 9. 400 is inside the cap; 401 is over it. Over the cap, stop: the slice is not done, even when the suite is green. Split it and leave the extra steps unticked.
   - At or under the cap, run a `git diff` (or equivalent) and read it actively
   - Run the tests you added through the "Signs of a wrong turn" section of the `behavior-driven-testing` skill (tests mirroring the implementation, mocks everywhere, a test with no clear behavior to protect...) — rewrite or delete the tests concerned before going further
   - Fill in section 9 of the plan with:
     - Risky areas of the diff (complex logic, shared state, security...)
     - Debt added (TODOs, hacks, shortcuts taken knowingly)
     - Points that deserve a second pair of eyes
   - Present this self-review to the user

4. **Propose follow-up actions**
   - Fill in section 10 of the plan:
     - Deferred refactorings to schedule
     - Tickets to open
     - Docs to update
     - Additional tests deliberately left out of this task. A missing test noticed while implementing was a deviation, not a line parked here
   - Present these proposals to the user

5. **Always ask**: *"Any lessons to capture in `.plans/FEEDBACK.md` so we keep improving on this project?"*
   - This question is asked **every single time**, even when everything went well.
   - Lessons must be **long-running** (durable, reusable principles), not specific to the task.
     - ✅ Good: *"In this project, tests sit next to the sources, not in `__tests__/`."*
     - ✅ Good: *"Always run `pnpm typecheck` before proposing a commit."*
     - ❌ Bad: *"We fixed a timeout bug on the login page."* (too specific)
   - If the user offers lessons → update `.plans/FEEDBACK.md` (create the file if it does not exist, otherwise append, following the existing structure). Write them in the language of the target project.
   - If the user says no → simply note *"No lesson added"* in section 9 of the plan.

6. **Final validation and moving the plan**
   - Update the status in section 1: `done` when this was the last slice, or leave it `in-progress` when a later slice remains.
   - A later slice does not start in this diff. This slice is its own merge request. The next one starts once this one is merged, from that result.
   - Once the user gives final validation:
     - If the task was carried through, and this was the last slice → move the work folder to `.plans/done/<slug>/` in the worktree, with no copy left in the checkout you started from, and commit it there
     - If it was abandoned → move it to `.plans/aborted/<slug>/`
     - If another role already archived the folder (the Orchestrator does at the end of a run), leave it where it is. A later slice keeps using that folder.
   - Confirm to the user: *"Plan archived in `.plans/done/<slug>/`."* when it moved, or which slice is ready to merge when a later one remains.
   - If you open the merge request, its description ends with the traceability section. The heading and the keys stay spelled this way in every project. `Role` is `plan-driven-dev`, or the role that wrote the code. `Plan` is the slug, or `none`. `Owner` is the person who validated the plan, by name or handle, never by e-mail address, or `unset`: do not invent one.

     ```
     ## Traceability

     - Role: plan-driven-dev
     - Plan: add-user-export
     - Owner: Ada Lovelace
     ```

---

## Validation checkpoints at a glance

**When a role runs this skill**, its own instructions say who validates and when, and they replace the explicit validations of steps 0, 2, 3, 4 and 6. The stops of this table still hold: a red start, the cap, a broken invariant, an open question, a deviation. Where the role allows it, a deviation no consumer of the feature would see is noted in section 8 and does not stop the work.

| # | Moment | Type |
|---|--------|------|
| 0 | Applying the skill | **Explicit** validation before continuing |
| 2 | Restating the goal | **Explicit** validation |
| 3 | Complete plan | **Explicit** validation, questions first |
| 3 | Reviewed lines over the cap | **Not validated** until the plan is sliced |
| 3 | A behavior with no source, or two readings | **Question** before the plan is validated |
| 4 | Risks & edge cases | **Explicit** validation |
| 4.5 | "Plan ready to run" check | **Silent if OK, stop + decision if KO** |
| 5 | Baseline script, before the first test | **Stop** on a non-zero exit; do not create the worktree by hand |
| 5 | Intermediate steps | **No validation**, a short summary is enough |
| 5 | Harness invariant violated | **Fix before moving forward**; if the remediation does not apply → deviation |
| 5 | Reorder of the TDD loop | **Noted** in section 8, no validation stop |
| 5 | Missing test, or two readings of a business rule | **Immediate stop**: propose or ask; the test waits |
| 5 | Deviation detected | **Immediate stop + validation** |
| 5-6 | Attempts on a criterion spent, or its constraint out of scope | **Stop**: ask, or report `BLOCKED` |
| 6 | Measured reviewed lines over the cap | **Stop**: split the slice before calling it done |
| 6 | Closing (review, follow-up, lessons, archiving) | Final **explicit** validation |

---

## Notes on using this skill well

- **The plan is sacred**: it is the anchor that prevents drift. If you move away from the plan, either you update it with validation, or you do not do it. The one exception is a reorder of the TDD loop, noted in section 8, which does not ask for validation.
- **The cap is measured.** Aim 200, cap 400. 400 is inside the cap; 401 is over it. A plan over the cap is sliced before it is validated, and a slice over the cap is split before it is called done. Generated files, lockfiles, mechanical renames, `.plans/`, `.metrics/`, `.reviews/`, `.proofs/`, `docs/business/decisions.md` and `MERGE_REQUEST.md` do not count. The estimate is a promise; the measured count is the check.
- **The plan is the bridge between models**: it is designed so that a planning session on a strong model can be picked up by an execution session on a lighter one. Step 4.5 is the guardrail that blocks that switch when the plan is not explicit enough.
- **The harness constrains the design, not just the result**: invariants are loaded at step 1 and checked inside the TDD loop, not discovered at closing. A plan written while ignoring an applicable invariant is a plan to redo.
- **An acknowledged dependency**: this skill relies on `behavior-driven-testing` for its test doctrine (steps 5 and 6), on `isolated-worktree` before the first test of step 5, and on `clarify-with-choices` when a business rule is not settled. When an example map exists, section 4 points at it instead of copying it. The test boundaries recorded in section 4 do, however, let an execution session test in the right place even when `behavior-driven-testing` is not loaded. The baseline command in step 5 is enough to create the worktree when `isolated-worktree` itself is not open.
- **The plan names behaviors, and the loop writes the assertions.** One failing behavior at a time. A value nobody sourced is a question. The name of a test cites the business rule it comes from.
- **Tests are specifications**: behavior tests encode the expectations. They must read like documentation.
- **The self-review is honest**: if you took a shortcut or left debt behind, say so. Section 9 of the plan is there for that.
- **FEEDBACK.md is cumulative**: it grows over time. If a lesson becomes obsolete, offer to remove it rather than piling on.
- **No automatic trimming**: if the task is too small for this workflow, the user will say so at the announcement (step 0). Never decide to skip steps on your own.
