---
name: premerge-review
description: Defect-oriented pre-merge code review — first runs the branch through a gauntlet of mechanical checks (tests, lint, harness invariants, test-case bridge, mutation on the diff), then reads the acceptance proof and the tests before the code and analyzes the diff against main at a depth calibrated on criticality (line by line on critical zones, including an irreversible change), and produces a structured report with a GO/NO-GO verdict. A red gauntlet stops the review: no point hand-reading a diff that is about to change. Use SYSTEMATICALLY when the user asks for a "code review", "review my branch", "check my diff before merge", "is my PR ready", "review what I did", or before any merge inside an agentic pipeline (pre-merge checkpoint). Covers four angles — bugs/regressions, security, ADR/architecture compliance, debt/readability. Not to be confused with code-assimilation-quiz (developer learning, not defect hunting) or ai-code-remediation (cold audit of a whole codebase, not of a diff).
---

# Premerge Review

Defect-oriented code review on a branch diff, before merge. The goal is to play the demanding but fair reviewer: find what has to be fixed before the code reaches `main`, without drowning the signal in stylistic noise.

**First cardinal principle: the review is read-only.** Never modify code during a review. If the user then wants the findings fixed, that is the job of `plan-driven-dev` (or of the pipeline in progress) — the review report becomes the input of the fix plan.

**Second cardinal principle: attention is spent after the machine, not before.** Anything a mechanical check can settle must be settled before the review starts. Hand-reading a diff the harness already rejects wastes time twice over: the fix will change the diff, and everything will have to be read again. Hence the imposed order — gauntlet, then review. The review exists for what no machine can see: an intent that does not match the need, a broken implicit contract, a complexity that will cost dearly in six months.

## Initial announcement

Before applying this skill, announce it to the user:

> I suggest applying the `premerge-review` skill: the mechanical checks first, then the acceptance proof and the tests, then the four angles with line-by-line reading on the critical zones, and a GO/NO-GO report in `.reviews/`. OK?

Phrase that message in the target project's language, as with every question this skill puts to the user. Do not invoke it silently. If the user declines, follow their instructions. When the skill runs as a role or inside a pipeline, with nobody to answer, state the announcement and carry on: the brief stands in for the answer.

## Phase 0 — Establish the diff

Before any analysis, pin down exactly what is under review:

1. Identify the target branch (`main` by default, otherwise `master`, otherwise ask).
2. Compute the comparison base with `git merge-base`, so that only the branch's own changes are reviewed, not the commits that landed on main in the meantime:
   ```bash
   git fetch origin
   BASE=$(git merge-base HEAD origin/main)
   git diff --stat $BASE..HEAD
   git log --oneline $BASE..HEAD
   git status --short
   ```
   The review covers commits. When the last command lists a change to the code, a test or a document, that change is not in the diff: have it committed on the branch before you go on.
3. Count the reviewed lines and announce them, with the files and the commits. The cap is the one the plan was written against: **aim 200, cap 400**. 400 is inside the cap; 401 is over it. Reviewed lines are the insertions plus the deletions a person has to read. Generated files, lockfiles, mechanical renames, `.plans/`, `.metrics/`, `.reviews/`, `.proofs/`, `docs/business/decisions.md` and `MERGE_REQUEST.md` do not count.

   Sum the two counts on each row of `git diff --numstat -M "$BASE"..HEAD`. Drop a row when:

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

   List every dropped path and the reason. At or under the aim, carry on. Over the aim and at or under the cap, say so in one line and carry on: the cap is the bar, the aim is what the plan was reaching for. Over the cap, stop. The verdict is NO-GO. Write the report with the count and do not run the gauntlet or the four angles: the diff is about to be sliced, and a reading of it would be redone. The gauntlet table says each check was not run, and the findings name the cap. Say so: "Four-angle review not performed — the merge request is over the cap of 400 reviewed lines." In a pipeline, with nobody to answer, this stop still holds. The only way past it is the user explicitly asking to review the diff anyway; then run the review, record the size as a major finding, and say at the top of the report that the reading was asked for on a diff over the cap.

Phase 0 pins the diff. The line-by-line reading waits until criticality is settled (phase 2) and the acceptance proof and the tests have been read (phase 4). Over the cap, no reading starts before the merge request is sliced, unless the user explicitly asked to review this diff anyway.

## Phase 1 — Load the project context

The quality of the review depends on what is known about the project. Look, in this order, for:

- `AGENTS.md` — the project's conventions.
- `docs/technical/` — architecture, ADRs, test strategy. ADRs are the reference for the compliance angle: a change that contradicts a recorded decision is a major finding at the very least.
- `docs/technical/invariants.md` and `tools/harness/` — take stock of what exists (documented invariants, available scripts, mutation threshold and its baseline). The invariants serve as the reading grid for the compliance angle; **running** them happens in phase 3, not here.
- `docs/business/` — glossary and test-cases, to judge whether the diff respects the language of the domain and whether the modified behaviors are covered.

**Degraded mode**: if all or part of this documentation is missing, carry the review through in full on the three remaining angles, and handle the compliance angle from the conventions observable in the existing code (consistency with the patterns already in place). State explicitly in the report what could not be checked for lack of reference material — an absence of verification is not an absence of problems.

## Phase 2 — Calibrate depth against criticality

Not every branch deserves the same rigor, and pretending otherwise produces either diluted reviews everywhere or an unsustainable cost. Criticality is settled before the line-by-line reading, from what the diff touches. It decides where that reading goes. It does not decide whether the gauntlet runs, and it does not decide the verdict.

Criticality signals, in order of weight:

- **Irreversible change.** Data deletion, a migration that cannot be reversed, or an external side effect that cannot be taken back: an email or another message sent, a webhook delivered, a billing charge, a mutation of public state — when the diff introduces or changes that effect. Touching a file that already has it, without changing that behavior, is not this signal. This signal sets criticality to **critical**, the maximum review depth, and that zone is read line by line. It is never calibrated down.
- The diff touches code exercised by test-cases marked `priority: critical` (front-matter of harness block B).
- It touches the domain layer, or code an ADR designates as critical.
- It touches authentication, authorization, a payment flow, a data migration, or a publicly exposed boundary (API, webhook, persisted format).
- It changes a contract consumed elsewhere: public signature, schema, event.

| Level | When | Review depth |
|--------|-------|---------------------|
| **Critical** | An irreversible change, or at least one other strong signal above | Four angles in depth on the zones that carry the signal: line by line, context widened to the callers. Mutation testing on the diff in phase 3. Another zone of the same diff is read at its own level. |
| **Standard** | The common case, and any change the guardrail below refuses to call low | Four angles, context read around the changes. A real reading of those changes, not a skim. |
| **Low** | Docs, comments, tests alone, mechanical renaming, a version bump with no behavior change — and nothing the guardrail catches | Angles 1 and 2 as a targeted skim. A low-risk zone is not read line by line. Angles 3 and 4 only if a signal shows up. |

Line-by-line reading is for those critical zones. High-risk means a zone at critical criticality. Findings stay blocking, major or minor. A zone the guardrail holds at standard is still read, with the surrounding context. A low-risk change is not read line by line.

A diff that mixes levels is not flattened to the lowest one, and a critical zone does not force a line-by-line reading of the low-risk zones beside it. Name each zone. The gauntlet and the mutation check follow the highest level; the reading follows the zone.

Announce the level retained, the signal that triggered it, and which zones will be read line by line. The user can correct it; with no answer, carry on at the announced level — the checkpoint has to stay predictable for a pipeline.

**Guardrails.**

- Criticality never moves the verdict. A red gauntlet is a NO-GO whatever the criticality, and the counts in phase 6 do not loosen because a change looked small.
- Security, authentication, authorization, payment, and data integrity never drop below standard depth, whatever the size of the change. Data integrity here means a change that can corrupt, lose, or rewrite stored data. A one-line fix in an access check, a charge, or such a write is not a low review. When that change is also irreversible, the irreversible-change signal applies and the depth is critical, the maximum review depth.
- The floor applies to a change of behavior. Docs, comments, and a mechanical rename that do not change that behavior stay low.

## Phase 3 — The gauntlet

Before the four angles, run the branch through what the machine can check on its own. The order is not a preference: it is what makes the review pay off. When the gauntlet is green, phase 4 reads the acceptance proof and the tests before the production code. A red gauntlet still stops before that reading, unless the user explicitly asks to go on, as the stop rule below says.

### What the gauntlet is made of

Run, in this order, whatever exists in the project:

1. **The test suite** on the branch. A red suite makes everything else moot.
2. **The project's linter and formatter**, in their versioned configuration.
3. **The harness invariants** — `bash tools/harness/run_all.sh`, or the individual scripts in `tools/harness/`.
4. **The test-case bridge** — `check_test_coverage.*`, which flags documented behaviors whose test has disappeared.
5. **The project's security checks, on the diff** — its secret scanner, its dependency audit, its static analysis, whichever it has. Judge only what the diff adds or changes: a problem that was there before the diff does not stop this review. A project with none of them is the degraded case below, and angle 2 reads deeper for it.
6. **Mutation testing on the diff** — `run_mutation.* --scope diff` — at **critical** criticality only, and only if block D is installed. It is the one gauntlet check whose cost justifies being conditional.

Report for each of them: run / not available / failed, with the useful output.

### The stop rule

**If a gauntlet check fails at `error` severity, the review stops there.** Immediate NO-GO verdict, report limited to the Gauntlet section, no four-angle review.

The justification comes down to two points, and is worth stating to a user who would find this brutal: the fix is going to change the diff, so any reading done now will have to be redone; and the attention spent on code the machine already rejects is taken from the attention that will be missing later, on what the machine cannot see.

Two caveats:

- Failures at `warn` severity stop nothing. They are carried over as major or minor findings in phase 5, depending on their nature.
- If the user explicitly asks for the full review despite a red gauntlet, do it — flagging at the top of the report that the diff is about to change.

### Degraded mode — and why it makes the review heavier

If the project has neither a harness nor a usable test suite, say so clearly and carry on. But **the absence of a gauntlet raises the depth of the review instead of lowering it**: what the machine does not check, nobody checks. Concretely, a project without a harness moves up to the depth level immediately above the one settled in phase 2, and the "Checks not performed" section of the report becomes the most important part of the document.

This is also the right moment to mention that `codebase-harness` exists — once, without insisting, and never in place of the review that was asked for.

## Phase 4 — Four-angle review

Go through the diff with four distinct readings, at the depth phase 2 set for each zone. A single pass that "looks at everything" misses things; four targeted passes with a precise question in mind are more reliable.

### Reading order: proof and tests, then the code

Read the acceptance proof and the tests before the production code.

1. **The acceptance proof**, when one exists for this diff (the work folder, or `.proofs/`). A PROVEN criterion already has its evidence: do not reopen it as a new finding, point back to the report. A DISPROVEN one is a defect already evidenced — point back to the report instead. A criterion left UNPROVEN because its long proof waits for this review is not a finding: name it under "Checks not performed", and read its short sample and the check itself, since a long run of a check that measures the wrong thing proves nothing. A change with observable behavior and no proof is noted under "Checks not performed". That absence is not a reason to skim a zone the guardrail holds at standard or critical.

2. **The tests**, before any production code. Read the tests the diff adds or modifies. Then the test-cases in `docs/business/test-cases/` that the diff touches, through the front-matter's `automated_test` field, which points at those tests: read them at **critical** criticality, skim them at **standard**, and at **low** read them only when the diff modifies them.

   These files describe the expected behavior (context, action, expected result). They, and the proof, are the layer the review can validate against the real need. The code itself can only be validated against them. Reading them after reading the code means reading them looking to confirm what has just been understood.

3. **The production code**, last. On every critical zone, read line by line and widen to the callers. On every zone held at standard, read the changes with the surrounding context. For each of those, read the whole function, the class, and the callers when relevant: many bugs are only visible from the unmodified code that depends on the modified code. A low-risk zone of the same diff is skimmed, not read line by line. The report names the zones read line by line and the zones skimmed. A deliberate skim is not a missing check.

### Angle 1 — Bugs and regressions
The question: *what is going to break?*
- Unhandled edge cases (null/empty/zero, bounds, concurrency, encoding, time zones).
- Contract changes: signature, return format, error behavior — check the existing callers.
- Inverted logic, incomplete conditions, off-by-one, shared state mutated.
- Secondary modes and fallbacks that production can reach: what shows that each one does its job? A format, schema or exit-code check is not behavioral evidence, whatever the proof mark says. When the diff adds or changes such a path with no more than that, it is a modified behavior with no test (major); otherwise name it under "Checks not performed".
- Tests, in both directions. Missing: are the added or modified behaviors covered by tests that test the behavior (and not the structure)? A modified behavior with no modified test is suspicious. Surplus: among the tests the diff adds, look for those that restate another test with other inputs, those that repeat for one use case a rule another test already covers, and those that pin what no decision requires (a number of reads or clock calls, a class hierarchy, a docstring). Report them as minor; report one as major only when it pins an implementation detail so tightly that a refactoring changing no behavior would break it. A count that a decision requires is not a finding. Never ask for a test to go on the strength of the mutation score alone: it does not see most of what a test asserts.
- Tests that copy the code: an expected value computed with the same formula, condition or helper as the production code proves nothing about the behavior. When no other test checks that behavior against its source, it is a modified behavior with no test (major).
- Acceptance checks that never run: a test of an acceptance criterion that is skipped by default (environment variable, build tag, short mode) and that no CI job turns on is a major finding, unless the plan marks the criterion `one-shot` with its reason. Read the CI workflow to know; a green suite does not show what it skipped. In a project with no CI, the default test command stands in for it.
- A measure that dropped: when the proof holds an earlier value of a measured criterion, compare the two. A clear drop (confidence intervals that no longer overlap) under the same conditions, that the threshold hides, and that no decision accepts, is a major finding, whatever the proof mark says.
- Performance, only where a target is declared (an acceptance criterion, the plan, an ADR, an invariant) or where the diff plainly adds unbounded work: a query inside a loop, a read with no limit, a full scan where an index is recorded. Check a declared target against a test or a measurement; a target no check exercises is a finding. Do not speculate about speed nobody asked for.

### Angle 2 — Security
The question: *what would an attacker, or hostile data, make of this?*
- Unvalidated inputs, injections (SQL, command, path, template), deserialization.
- Hardcoded secrets, verbose logs on sensitive data, widened permissions.
- AuthN/AuthZ: does every new entry point check who is calling, and with what right?
- Added dependencies: provenance and surface. For each one, check that the package exists in its registry, that it is the one the code means (a name one letter away from a well-known package is a finding), and how old it is: a release published a few days ago, or a package with no history, is a finding. A name an assistant could have invented is the case to catch. A dependency the plan does not name is at least major.

### Angle 3 — ADR / architecture compliance
The question: *does this change respect the recorded decisions?*
- Weigh every structural change against the ADRs and invariants loaded in Phase 1.
- Boundaries: dependencies between layers/modules that violate the allowed direction, domain logic leaking into the infrastructure or the UI.
- In degraded mode: consistency with the dominant patterns of the codebase (a third error-handling style is not an improvement).
- **Is the described behavior the right one?** Does a test-case the diff modifies, or adds, describe what the business really expects? A test-case that describes the wrong behavior is a **blocking** finding even if the code implements it perfectly and every test passes — it is the one error no mechanical check can catch. Weigh it against the `docs/business/` glossary and flag any vocabulary drift: a test-case that invents a term absent from the glossary often signals a misunderstanding of the need.

### Angle 4 — Debt and readability
The question: *will the next developer understand, and at what price?*
- Duplication introduced, accidental complexity, naming that betrays the intent or the business glossary.
- Dead code, TODOs with no ticket, comments that lie.
- Only flag here what carries a real maintenance cost — purely stylistic preferences a linter already handles do not deserve a finding.

## Phase 5 — Classify the findings

Every finding gets a severity. The definitions matter: they are what makes the verdict objective.

- **Blocking** — a defect that will cause an incident, an exploitable vulnerability, data corruption, or a head-on violation of an ADR. Merged as it stands, it will mean coming back in a hurry.
- **Major** — a real defect that degrades reliability, security or architecture, but with no immediate danger: a plausible edge case left unhandled, a modified behavior with no test, notable structural debt.
- **Minor** — a desirable improvement with no risk: readability, naming, small duplication, a test that restates another.

When hesitating between two levels, retain the lower one but say so in the finding — the credibility of the review rests on blocking findings that really block. A review that cries wolf ends up ignored.

## Phase 6 — Report and verdict

### Verdict rule

- **NO-GO** if the reviewed lines are over the cap (phase 0), unless the user explicitly asked to review that diff anyway, OR if a gauntlet check fails at `error` severity (phase 3), OR if there is at least one **blocking** finding, OR if there are at least three **major** findings.
- **GO** otherwise. The remaining major findings (≤2) and minor ones are listed as debt to be dealt with, without blocking the merge.

A red gauntlet is a NO-GO **whatever the criticality**. Criticality decides which zones are read line by line. It never decides what gets waved through.

Apply the rule mechanically — judgment is exercised in the classification (phase 5), not in the verdict. That is what makes the checkpoint predictable for a pipeline.

### Report structure

Write the report to `.reviews/<branch>-<YYYY-MM-DD>.md` (create the folder if needed), in the checkout the session started from when the branch has its own worktree: a file left there would block the cleanup, or go with it. The report is not part of the change, so leave it out of the branch unless the project commits its reviews. Then present its summary in conversation. **The report and the findings are written in the language of the target project**, not necessarily English: a project documented in French gets a review in French. The template below fixes the structure, not the wording. ALWAYS follow this structure:

```markdown
# Pre-merge review — <branch>
**Verdict: GO | NO-GO**
**Date**: … · **Base**: <base sha>..<head sha> · **Scope**: N files, ±N lines
**Reviewed by**: the session that wrote the code | a separate session
**Reviewed lines**: N (cap 400; excluded: <paths and why, or none>)
**Criticality**: critical | standard | low — <signal that triggered it>
**Reading**: line by line — <zones, or "none"> · skim — <zones, or "none">

## Summary
2-4 sentences: nature of the change, general state, reason for the verdict. This is the TL;DR of the report. When a finding is about a flow or a dependency, a small Mermaid diagram beside it shows it better than a paragraph.

## Gauntlet
| Check | Result |
|-------|----------|
| Test suite | OK / FAILED / not available |
| Lint / format | … |
| Harness invariants | … (failing INV-NNN, where applicable) |
| Test-case bridge | … |
| Mutation (diff) | … (score, threshold) — or "not applicable: criticality <level>" |
| Test-cases touched | N read / N skimmed / not applicable — list the files |

When stopping on a red gauntlet, stop after this section and say so explicitly: "Four-angle review not performed — the diff is about to change."

## Findings
### Blocking
- **[B1] <title>** — `file:line` · angle: <bugs|security|compliance|debt>
  Observation, concrete consequence, recommendation.
### Major
- **[M1] …** (same format)
### Minor
- **[m1] …** (same format, one-line recommendation)

## Checks not performed
Missing reference material (ADRs, invariants, business test-cases, an acceptance proof for a change with observable behavior) and its impact on the review. A zone skimmed on purpose is named in **Reading**, not here.

## Positive notes
1-3 notable points — an honest review also names what is well done.
```

**Reviewed by** reads "the session that wrote the code" when this session wrote or edited any of the code under review, and "a separate session" otherwise. It tells whoever merges how independent the verdict is, and it never changes the verdict or a severity.

Every finding cites the exact spot (`file:line`) and offers an actionable recommendation. A finding with neither a location nor a recommendation helps nobody.

### After the verdict

- **NO-GO on the cap**: offer to slice the merge request through `plan-driven-dev`, then review the first slice from phase 0. The previous diff is not the one that will merge.
- **NO-GO on the gauntlet**: offer to move straight on to the fix through step 5 of `plan-driven-dev`, on the same branch, then **restart the review from phase 3** — the diff having changed, the previous review no longer holds.
- **NO-GO on findings**: offer to move straight on to fixing the blocking and major findings through step 5 of `plan-driven-dev`, on the same branch, with the report as input.
- **GO**: recall the remaining major findings, if any, so that they get tracked (ticket, `.plans/FEEDBACK.md`, or backlog depending on the project's practices). When a long proof was waiting, it runs now, on the reviewed commit and before the merge request: this GO covers the code, not that criterion.
- **Code changed after a GO**, a fix of one of its findings included: the verdict holds only for the commit it was given on. Before the merge, review the fix:
  - Count the reviewed lines of the whole branch again (phase 0) and run the gauntlet on the new commit (phase 3). Then read only what changed, `git diff <reviewed head>..HEAD`, with the code that depends on it.
  - Write a second report, `.reviews/<branch>-<YYYY-MM-DD>-2.md`, and keep the first. Its **Base** names the whole range, `<base>..<new head>`, and its **Scope** the commits read this time. It lists every finding still open, from both readings, and the verdict rule applies to that list.
  - When only the record of the run changed (`.plans/`, `.metrics/`, `.reviews/`, `.proofs/`, `.gitignore`, `MERGE_REQUEST.md`, new entries of `docs/business/decisions.md`), the GO still holds.
  - The user may merge without this second reading. The merge request then names the commits nobody reviewed.
