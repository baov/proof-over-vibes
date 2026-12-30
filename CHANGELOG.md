# Changelog

Notable changes to this repository. Format based on [Keep a Changelog](https://keepachangelog.com/1.1.0/), versioning follows [semantic versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **A security policy:** `SECURITY.md` says how to report a vulnerability privately, what is in scope, and what the prompt rules do not guarantee.

### Security

- **`examples/professional-network`:** `vite`, `cross-spawn`, `fast-uri` and `semver` move to patched versions. `qs` and `minimatch`, pulled in by the mutation testing tool, have no compatible fix yet.

## [0.8.7] — 2026-12-29

A measure that drops is now seen, even when its threshold still holds. The rule comes from a field test. No run has tried it from the skills yet.

### Added

- **A fix is compared with the version before it:** `acceptance-proof` reports a measured criterion beside its last value, and a clear drop (confidence intervals that no longer overlap) goes to the user even when the threshold holds. `premerge-review` reports as major a drop nobody accepted. In a field test, a fix took a win rate from 90% to 72% and every check stayed green, because the threshold was 50%.

## [0.8.6] — 2026-12-29

A long proof waits for the review of the code, each criterion says what keeps it true, and a test no longer counts when it copies the rule it checks. The three rules come from one run of a field test. No run has tried them from the skills yet.

### Added

- **A long proof runs after the review:** a proof expected to take longer than about thirty minutes waits for a GO on the code, then runs on the reviewed commit. A short sample runs first. In a field test, a review sent the code back after a tournament of about three hours, which had to run again.
- **Each criterion says what keeps it true:** the plan marks it `ci`, or `one-shot` with a reason. `premerge-review` reports as major an acceptance test that is skipped by default and that no CI job runs.
- **A test does not copy the rule it checks:** `behavior-driven-testing` takes the expected value from the need, and `premerge-review` reports as major a behavior whose only test recomputes it the way the code does. In the same field test, such a test passed on a defect.

## [0.8.5] — 2026-12-28

A run now stops when a criterion does not give way, instead of iterating on it. The rule comes from a field test on a small project. No run has tried it yet.

### Added

- **A criterion that does not give way stops the run:** `plan-driven-dev` and `acceptance-proof` stop after three attempts on the same criterion, or sooner when a measurement shows the constraint is out of scope, and report `BLOCKED` with what was measured. The plan fixes the threshold and the number before the first attempt.

## [0.8.4] — 2026-12-28

A secondary mode that only a format check covers no longer counts as proven, and two things that fail late are checked early: the wiring of the harness, and the runtime the code ships to. They come from two field tests on small projects. No run has tried these rules yet.

### Added

- **The harness is tested through its entry point:** `codebase-harness` now proposes one negative test in the target project, which plants a violation and expects `run_all.sh` to fail on it. Calling a `check_*` script directly left the wiring untested.
- **A format check no longer proves a secondary mode:** `acceptance-proof` asks for the outcome of every fallback production can reach, and `premerge-review` reports one that only a format or exit-code check covers.
- **Code that ships to an external runtime is checked against it:** `plan-driven-dev` records the target's version and verifies the input and output format before coding, and `behavior-driven-testing` asks for one real two-way exchange when the I/O is interactive.

## [0.8.3] — 2026-12-27

A test-case check that no longer passes when there is nothing to check, and a review report that says who reviewed. Both come from a field test on a small project. The tests cover the fix and the wording of the new line; no run has tried the line yet.

### Added

- **A review report says who reviewed:** its header reads whether the session that wrote the code reviewed it, or a separate one. The verdict rule does not change.

### Fixed

- **A missing test-cases folder fails the test-case bridge:** the starter printed that the folder was not found and exited 0, so deleting the test-cases turned the check off with a green job. It now exits 1. A project that already holds a copy of the script keeps the old behavior until the copy is updated.

## [0.8.2] — 2026-12-27

Repairs, and a README that says what our last trial showed. The repairs come from a reading of the repository: the wording is checked by tests, and no run has tried the new rules yet.

### Changed

- **The README no longer says that the skills hold a request better:** one more line in the short instruction does it too, in two runs out of two, for less. The README now gives the six lines first, and says that no advantage of the skills over them was measured. The trial is in `docs/end-to-end-trial.md`.
- **The line for `AGENTS.md` is a choice:** the README and `install.sh` asked everyone to send every feature and bug fix through the skills, against what the README says of their value. Naming a skill is now the default.

### Fixed

Rules that said different things from one file to another.

- **A fix replays the whole proof:** the Orchestrator proved again only what the fix touched, while `acceptance-proof` asked for everything and the Reviewer refused a proof of another commit. Committing the proof itself no longer makes it stale.
- **The change is committed before it is proven and reviewed:** `plan-driven-dev` never said so, and `premerge-review` reads commits only.
- **A fix after a `NO-GO` stays on its branch and its plan:** without a role, `plan-driven-dev` started a new task, in a worktree without the feature.
- **Each report has one place:** a review report left in the worktree blocked its cleanup. It goes to the checkout the session started from, and the proof is committed on the branch.
- **The proofs no longer count in the merge-request cap, nor make a `GO` stale.** Generated files, lockfiles, mechanical renames, `.plans/`, `.metrics/`, `.reviews/`, `.proofs/`, `docs/business/decisions.md` and `MERGE_REQUEST.md` do not count.
- **The Reviewer no longer escalates every risky change:** it had to escalate on every change that touched a sensitive zone, the main reason it is started. It names the zone, and a person merges.
- **When a role runs `plan-driven-dev`, the role says who validates:** the skill asked for five validations, the Orchestrator for a single round.

## [0.8.1] — 2026-12-27

Repairs only. Two rules went wrong in our own trial runs, and a third was found while correcting them. The wording is checked by tests; no run has tried the new rules yet.

### Fixed

- **A fix made after a `GO` is reviewed (`premerge-review`, Orchestrator, Reviewer):** a `GO` can leave up to two major findings open. The Orchestrator fixed them and handed over without a second review, and a merge request could show a `GO` given on older code: it happened in a run of the roles and in a run of the skills alone. The verdict now holds only for the commit it was given on. A second review reads only the fix, and there is no third one in a run of the roles. Without it, the merge request names the commits nobody reviewed.
- **The review reports no longer count in the merge-request cap:** in a trial run, a change of 395 lines reached 466 with its own reports, and was split into two merge requests. Generated files, lockfiles, mechanical renames, `.plans/`, `.metrics/`, `.reviews/`, `docs/business/decisions.md` and `MERGE_REQUEST.md` do not count.
- **The text of the merge request no longer makes a `GO` stale (`merge-follow-through`):** `MERGE_REQUEST.md` holds the verdict, so it is committed after the review. It is now part of the record of the run, like the plan.

### Changed

- **The README says first whether the skills are worth it:** the section comes before the list of skills.

## [0.8.0] — 2026-12-27

The Orchestrator does the work itself and starts another role only where a fresh pair of eyes is worth it. On one small feature, a run cost $0.54 and $0.57 against $2.31 with the former chain of roles. The README says when the skills are worth it, and when a short instruction is enough. The `session-start` skill is removed. The roles stay experimental: of those rewritten here, only the Reviewer has been run since, alone, on two small branches.

### Merge-request cap

- **The text of the merge request no longer counts:** on a trial run it put a change over the cap and stopped it for a human decision. Generated files, lockfiles, mechanical renames, `.plans/`, `.metrics/`, `docs/business/decisions.md` and `MERGE_REQUEST.md` do not count.

### Added

- **License:** the repository is under the MIT license. It was public without one, which left nobody a clear right to reuse the skills.
- **Two end-to-end trials:** `docs/end-to-end-trial.md` compares a five-line instruction, the skills and the roles on a small feature and on a large one in three parts. What each delivered came with a proof of each result that could be proven; the short instruction did it for less. The limits are stated.

### Changed

- **The README states the promise:** a feature goes from the request to the merge request, with a method and proof of each expected result. The sentence about the number of bugs is gone: the repository never promised fewer.
- **The README says when the skills are worth it, and when not:** to hold a request over several sessions, not for fewer bugs nor a lower cost. Three more runs of the corrected skills and a second one of the five-line instruction back it, in `docs/end-to-end-trial.md`, which now gives the five lines.
- **Older pages say what they describe:** `workflows.md`, `examples/README.md` and `docs/duration-analysis.md` no longer present the former chain of roles as the current one. The examples no longer say what you would not have without the repository, which was never compared.
- **The plan keeps the rest of the request (`plan-driven-dev`):** when a request holds parts left for later, section 7 copies them word for word, so the next session does not ask for them again. The closing step also names the skills that come next.
- **The Orchestrator does the work itself:** it plans, builds and proves with the skills in its own session, and starts only the Reviewer on a risky change and the Diagnostician on a hard bug. The other roles run when you ask. On a small feature it cost about a quarter of the former chain ($0.54 and $0.57 against $2.31). It no longer cuts stories, keeps a brief, writes `.metrics/`, pauses for cost, holds the review queue or follows an open merge request on its own. `--lean` preloads its skills. `docs/agent-organization.svg`, the diagram of the former flows, is gone.
- **Each role works from what it is started with:** the roles other than the Orchestrator still expected a brief, a relay, an iteration counter and a Developer's note that the Orchestrator no longer writes. They now take a prompt, a ticket or a file, return their questions to whoever started them, and number their reports themselves. The Reviewer, the one the Orchestrator starts on a risky change, finds the branch and the proof without that note; its reason `qa-stale` becomes `proof-stale`. Only the Reviewer and the Diagnostician still name the Orchestrator. The wording is checked by a test. The Reviewer alone was run, on two small branches; no run has tried the others yet.
- **The roles are presented as experimental:** the README and `docs/agent-organization.md` no longer promise a chain without a human in the loop.

### Removed

- **`session-start`, with `install.sh --with-session-start` and `--with-hooks`:** one line in the project's `AGENTS.md` starts the skills instead. The README and the end of `install.sh` give it. `plan-driven-dev` now names the skills that follow it, and `workflows.md` holds every order. If you had turned the reminder on, remove from your project the `proof-over-vibes:session-start` block of `AGENTS.md`, the `session-callback: ran` entry of `.claude/settings.json` or `.codex/hooks.json`, and the `session-start` folder or link among the installed skills.

### Fixed

- **A result outside the app is not called proven (`acceptance-proof`):** the report and the merge request name it as not proven, when only the message the app sent was observed. In one trial run out of two, a payment by the bank passed for proven.
- **No dead link to the review report:** the merge request could point to a report in `.reviews/`, which git ignores. `merge-follow-through` now writes the verdict, the reviewed commits and the findings count in the description, and gives a path only to a committed file.
- **The Failure Analyst reads QA's reports:** the role's input named the review reports only, so it could miss why a change kept coming back.
- **Contradictions between the documents:** the README and `workflows.md` name the file `systematic-debugging` writes (`.debug/`) and list `ux-redesign` among the skills that load `clarify-with-choices`; the artifact table of `workflows.md` covers `docs/product/`, the design document and `.debug/`; stale section references, model names in `plan-driven-dev` and words the glossary rejects are gone. The open points of `docs/agent-organization.md` say what the real runs showed.

## [0.7.0] — 2026-12-24

The roles cost less and start only when asked. A run pauses for the human before it gets expensive, and QA and the Reviewer no longer run again on unchanged code after a `GO`. The first story of a feature, up to the merge request, went from $7.28 to $2.93 and $3.29 in two more runs. Those two also ran the roles that do not judge on a mid-sized model and delegated decisions earlier, so the saving does not come from this version alone. Equal quality is not established: the three runs did not build exactly the same story, and only one easy defect was planted (figures and limits in `docs/run-costs.md`). Later stories of a feature and larger plans have not been measured.

### Changed

- **The roles start only when asked:** the Orchestrator described itself as the entry point of every request, and the Planner or the Diagnostician of any feature or bug, so installing the roles could start a run nobody asked for. Each description now waits for the human or the Orchestrator. This is a precaution: on one ordinary feature request, 3 sessions with the old descriptions and 3 with the new ones all left the roles alone.
- **Two cost pauses (`agents/orchestrator.md`):** the Orchestrator asks whether to go on after the story cut, before any code, and before a third correction of the same story (`pause-after:` in the brief, 2 by default). `delegation: yes` skips the first, never the second. Each pause was seen once on the sandbox repository: the run stopped after a cut into 5 stories ($0.48), and before a third correction, from a work folder written by hand. After the second pause, "go on" started the Developer again; after the first, the run took the one story asked for as far as the example map. The second pause held under `delegation: yes`. One run was then taken to its end, on the first story of that feature: merge request opened, 14 criteria proven, no correction round, $7.28. It stopped three times for questions before any code.
- **Cost figures in one place:** `docs/run-costs.md` holds what our runs cost, and `tools/record-run-cost.py` adds a run from its log and recomputes the summary. The README says that a run uses more than a single session and links there; its Installation section starts with the skills alone and recommends `--lean` for the roles on Claude Code.

### Fixed

- **The decision log ships with the change:** on a full run, the Orchestrator committed `docs/business/decisions.md` with the archived plan after the `GO`. No rule knew it as part of the record, so the `GO` became stale, then the log put the change over the cap; QA and the Reviewer each ran two more times on unchanged code ($0.98 of a $7.28 run), and the log was left out of the merge request. It now travels like the plan. Generated files, lockfiles, mechanical renames, `.plans/`, `.metrics/` and `docs/business/decisions.md` do not count. A `GO` survives it as long as no line is removed, and `isolated-worktree` no longer refuses to start when new entries of the log are the only change. Replayed once from the state of that run just after the `GO`, on a local remote: the `GO` held, the branch was pushed with the whole log, and neither QA nor the Reviewer ran again ($0.52 for the hand-over, against $1.49).

## [0.6.1] — 2026-12-24

Two fixes to the roles, both found on the validation run of 0.6.0: the Planner and the Developer now load their skills, and the Developer takes the business rules one at a time. Both were measured on one small story, role by role. The full path has not been run again since, and a larger plan has not been tried.

### Fixed

- **The Planner and the Developer load their skills:** run as subagents, with the detailed prompt the Orchestrator writes, the Planner skipped `plan-driven-dev`, and the Developer skipped `plan-driven-dev` and `behavior-driven-testing`. Loading them is now the first action of both roles. Measured on one small story, 6 runs per role: 0 of 6 before, 6 of 6 after, for each role. The other roles were not measured.
- **The Developer takes the business rules one at a time:** its role said how many tests to write, not when, so it wrote them all in one block (5 to 7 tests), even with the loop of `plan-driven-dev` loaded. They then all failed because the method did not exist, which proves nothing about each rule. The role now states the cycle, and its hand-off note carries a "Red seen" line per test. Measured on one small story, 6 runs before and 6 after: the first block went from 6 or 7 tests in 5 runs of 6 to the first rule alone in 6 of 6, and each rule that needed code was seen failing for its own reason before that code. Tests that pass at once are still often written two or three together, then seen red by breaking the code. A run costs about 40% more ($0.35 instead of $0.25).

## [0.6.0] — 2026-12-23

A change now goes from the request to a merge request ready to merge: QA maps the criteria before the code and proves them after it, the Developer works in an isolated worktree, and the Shepherd opens the merge request and follows it. The full path ran once end to end on a sandbox repository, on a one-method feature, with a GO on the first pass. A plan of several slices, a NO-GO sent back to the Developer and the hold of the review queue have not been watched on a real run. On that run the Planner and the Developer did not load every skill their role names.

### Added

- **Harness CI workflow (`codebase-harness`):** setting up the harness proposes one workflow matching the repository's forge (GitHub Actions or GitLab CI; another CI file gets the same command) that runs `bash tools/harness/run_all.sh`. Exit 2 stays green while invariants are at `warn`; exit 1 fails the job. The skill recommends requiring that check on the default branch, so a failing harness blocks the merge before review, and it does not change the setting. Covered by `tools/tests/test_harness_ci.py`.
- **`merge-follow-through`:** the skill form of the Shepherd, for a session that does not install the roles. After a GO from `premerge-review` it opens the merge request, then in one pass reads its checks, conflicts and comments and sorts them into `fix`, `question` and `declined` (an argued refusal: the reason and its source). The GO has to be on the current commit: a stale one stops the pass, and the Orchestrator sends the change back to its review. It never fixes, merges, approves or force-pushes. Questions follow `clarify-with-choices`. The Shepherd (`agents/shepherd.md`) loads the skill instead of carrying the pass itself. On a lean install the role preloads `merge-follow-through` and `clarify-with-choices`. Tried on one real run, from the opening of the merge request to `ready`; no comment and no failing check came back on it.
- **`isolated-worktree`:** a supporting skill `plan-driven-dev` loads before the TDD loop. Its baseline script creates a dedicated branch in a Git worktree only when no tracked file is modified (untracked files are allowed) and the tests and the gauntlet are green, and removes that worktree only after the branch is merged. A second `prepare` of the same branch reuses the worktree and checks nothing. A plan that ships in several merge requests takes one branch for each: the plan's slug, then `<slug>-2`, `<slug>-3`. A project with no recognized test command goes on, with the start stated as not verified. Each branch has its own record. A squash merge is cleaned up when merging the branch into the start branch would change nothing. A gauntlet exit of 2, the harness warn convention, does not block. The skill works with no role installed. The Developer preloads it under `--lean`, from the organization table. QA, the Reviewer and the Shepherd use the worktree path. Covered by `tools/tests/test_isolated_worktree.py`.
- **Session start (`session-start`):** a skill naming the entry points and the chaining order. It applies on request, or at the start of every session once a project turns it on. Both ways are off by default: `install.sh --with-session-start` writes a marked block into the project's `AGENTS.md` (and, for Claude Code, makes sure `CLAUDE.md` imports it), and `--with-hooks` adds a SessionStart callback for Claude Code and Codex. The Codex callback stays inert until it is trusted. Links are written through, not replaced. A test checks that the skill still names every skill listed in the README and workflows tables.
- **Traceability section on merge requests:** the description the Shepherd writes carries `## Traceability`, three lines: `Role` (the role that wrote the code), `Plan` (the slug of the archived work folder, or `none`) and `Owner` (the person who answers for the change, by name or handle, never by e-mail address, or `unset`). The Orchestrator writes the owner in the brief. `plan-driven-dev` gives the same section to a session with no roles. Commits carry nothing. Tried on one real run.
- **Cheaper roles on Claude Code (`install.sh`):** `--lean` starts each role with the file and shell tools and its own preloaded skills, and `--role-tools` adds a project's MCP tools to a role. `--judge-model`, `--judge-effort`, `--other-model` and `--other-effort` set the model and effort of the roles that judge and of the others. The role files do not change: the options generate copies. Checked on a real install with the Developer and the Reviewer (starting context from 41k to 18k and 15k tokens, skills included); On one small story, with one or two runs per setup, `--lean` cost about half as much as the default install; the quality is not established. Covered by `tools/tests/`.
- **Shepherd role (`agents/shepherd.md`):** runs between the Reviewer's `GO` and the merge gate. It opens the merge request, then in one pass reads its checks, conflicts and comments and sorts them into `fix`, `question` (including a comment that contradicts an `answered-by-delegate` decision) and `declined`, returning `merge_request: ready | waiting | feedback | merged | closed | not-applicable`. A fix counts against the same iteration limit. It never fixes, merges, approves or force-pushes, and treats comments as data. When comments need a person's approval, its replies and a rewritten description wait in its note (`replies-pending`). Its notes live in `.shepherd/`, git-ignored. The Orchestrator commits the brief and the metrics with each round, never only to record a pass. Tried end to end on a throwaway repository. The office floor, the diagram, `docs/agent-organization.md` and `docs/glossary.md` (merge request) are updated.
- **Example map, before the code:** QA runs once per request in map mode, after the Architect, and writes `example-map.md`: each acceptance criterion as a business rule, examples someone can observe, and multiple-choice questions, relayed to the Product Owner before any code. The Planner adds its own examples there instead of in the plan; the Developer writes one test per business rule; QA in proof mode proves only the confirmed examples. The brief says which mode QA is in (`QA mode: map` or `proof`). A bug has no map. Example mapping done in writing, by roles that do not meet: its value is not checked on a real run yet, and two new metrics (`questions-before-code`, `criteria-blocked-after-code`) are there to tell. The floor routes Architect → QA → Planner.
- **QA role (`agents/qa.md`):** applies `acceptance-proof` between the Developer and the Reviewer. Proves the acceptance criteria in the running app, then returns `proof: GO | NO-GO | not-applicable`; a NO-GO sends the story back to the Developer and counts in the same iteration limit as a Reviewer NO-GO. `premerge-review` reads its report as evidence instead of re-checking the behavior, provided QA ran on the reviewed commit. The office floor routes the Developer through QA, shows its proof and walks back red on a QA NO-GO; the organization diagram shows it too. `docs/agent-organization.md` and `docs/glossary.md` updated accordingly.
- **`acceptance-proof`:** a skill that proves each acceptance criterion of a feature in the running app. Every criterion gets a proof mark (PROVEN, DISPROVEN, UNPROVEN) backed by evidence (a screenshot read against an assertion, or captured output); the report in `.proofs/` ends in a GO / NO-GO verdict. It names no driving tool, covers any surface the agent can drive (web, mobile, desktop, CLI, API), and never fixes while proving. Not yet checked on a real project.
- **UX Designer and `ux-redesign`:** a role and its skill for a UX redesign or a new journey. It inspects the live product, then writes a design document (diagnosis, three art directions with a recommendation, journey, text wireframes, components, microcopy, priorities) and invents no business rule. The Orchestrator routes it: UX Designer, one compliance review by the Product Owner, the human picks the direction (a planned step, not an escalation; a delegated choice takes the recommended direction), then the flow of a feature with the design document in place of the PRD. The Product Owner checks business rules only, never taste, says so when the project has no business documentation, and reads that documentation where the project keeps it. Checked by paper simulations, run once, alone, on a live bilingual product, then on a trial project from the design document to the example map (review, direction choice, story cut, architecture); planning, code, proof and merge of a redesign have not run yet. The office floor (`tools/office/`) seats the UX Designer with the design team and reads its `ux-designer.md`.
- **Documents of a session, from the floor** (`tools/office/`): a `Documents` button on the run card, or `M`, lists the Markdown files written under `docs/` and `.audit/` and opens one in the side panel (the output of a framing, a PRD, an audit). Read-only: a document is served only when the listing finds it.
- **Duration of a finished task** (`tools/office/`): the pipeline strip, the tooltip and the panel say how long a role's report took, measured from the previous file of the run.
- **Resting agents** (`tools/office/`): an agent with nothing to do glances around, stretches, sips a drink and daydreams, and the head follows the typing of one at work.
- **TL;DR and diagrams in generated documents:** a shared rule (`AGENTS.md`, `docs/glossary.md`) applied by `codebase-cartographer`, `product-strategy`, `premerge-review`, `ai-code-remediation`, `ddd-advisor` and the Architect: a long document opens with a TL;DR, and a Mermaid diagram is drawn where a structure or a flow is easier seen than read.
- **Security and performance targets:** the PRD gets a "Security and performance targets" section, measurable and sourced, only when the feature calls for it. The Architect gets a step that runs only on a signal (a stated target, a new way into the system, a new dependency, sensitive data) and decides trust boundaries, authorization and the structure that meets a target, never inventing one. `premerge-review` checks performance where a target is declared or the diff adds unbounded work.
- `examples/copro-parking/` — a fourth worked example, in Python: a register of the lots and parking spaces of a co-ownership, from a one-sentence idea to eight reviewed stories (the register; the first story of a legal-rules skeleton that configures duration-bounds rules without encoding any legal text; then the offers of a space in four stories: offer, no overlap, withdraw, no removal or renumbering while an offer is open). The human answered every product question; one review-driven fix iteration; 303 tests, a stdlib mutation script. The human delegated the questions that had a recommended option and no ambiguity; its README lists the frictions noted for the roles (test volume, a mutation scope that does nothing in a nested folder). It is the first run watched live on the office floor. Its README lists what it does not show: no NO-GO, no person reviewing the sensitive zones, roles that predate the security and performance targets.

### Changed

- **Risk-based pre-merge review** (`premerge-review`): the acceptance proof and the tests are read before the production code, and line-by-line reading stays on the critical zones. A low-risk change is not read line by line in full. Security, authentication, authorization, payment and data integrity never drop below standard depth. An irreversible change — data deletion, a migration that cannot be reversed, an email or other message sent, a webhook, a billing charge, a mutation of public state — is a criticality signal at maximum review depth, when the diff introduces or changes that effect. Touching a file that already has it, without changing that behavior, is not the signal. `workflows.md` and the Reviewer restate the same rule. Not yet replayed on an example.
- **Merge-request cap:** `plan-driven-dev` plans against aim 200, cap 400 reviewed lines (insertions plus deletions a person must read). 400 is inside the cap; 401 is over it. Generated files, lockfiles, mechanical renames, `.plans/` and `.metrics/` do not count. The plan and the metrics ship in the merge request; counting them would put a later review over the cap with nothing left to slice. A plan over the cap is sliced into sequential merge requests, each independently verifiable, before it is validated, and the measured count is checked again when the slice closes. The Orchestrator will not start the Developer on a missing count or a slice over the cap, and it runs the slices one merge request at a time. The Product Owner uses the same cap when it cuts stories; a story that cannot ship apart stays one story and the plan slices the implementation. `premerge-review` measures the same count and returns NO-GO above 400, instead of offering to skim a diff past about 2,000 lines. Not yet watched on a real run. The shared sentences and the count are locked by `tools/tests/`.
- **Review queue:** `docs/agent-organization.md` measures the human review bottleneck with three lines in `.metrics/` — `open-merge-requests:`, `oldest-open-merge-request:` and `go-to-merge:` (the time from a GO to the merge, filled in afterwards, like a regression). The Orchestrator and the Shepherd count unreviewed merge requests before opening another. At the brief's `review-wip:` limit, or 2 when the line is absent, they do not open: the human is told the open count, how many are unreviewed and the age of the oldest, and a `review-wip-override: yes` line is what lets this change open anyway. The Shepherd holds with `status: blocked` and the reason `review-queue`, and its note says that no merge request was opened. The same count warns the human before the first Developer of a change. At the start of the next run the Orchestrator resumes the oldest held change once the queue has room. Not yet checked on a real run.
- **Output sized to the request, on the redesign route:** a trial run on a one-page shop gave a 434-line design document, 11 stories and an example map of 59 business rules and 10 questions (about 35 agent-minutes and 1M tokens up to the Architect), and the Product Owner reported that its cutting rule had no stop. Each role now sizes from what it reads. `ux-redesign` and the UX Designer: one place for the microcopy, directions with the same fields at one line each, steps of the journey that are user goals, not screens, and every essential priority labelled `path`, a step, or `every step` (every accessibility fix is essential). The Product Owner cuts a redesign from those labels (a first story for `path` and `every step`, then at most one per step, `every step` joining the first step's story when nothing is `path`; the first story is never cut, past one merge request it escalates once), writes a sourced edge case into the criterion it bounds instead of a story or a criterion of its own, and may cite a whole wireframe as one criterion. The example map and the Planner treat their list of edge situations as a menu; QA reads the design sections a criterion cites. One paper replay by a fresh agent, on an invented one-page coffee shop (not the trial's product): 158-line design, 4 stories, 13 business rules and 4 questions, before the fix that folds `every step` into the first step's story. One real run on a sandbox repository, with a reworded request, stopped after the example map: 318-line design, 3 stories following the labels, 19 business rules and 7 questions, in 56 minutes for the whole run at a reported cost of 22.69 USD. It is a single run; the criteria came out as long paragraphs, so part of the drop in rules is grouping, and the Planner, the code and QA's proof mode have not run under these rules.
- **Criteria and the example map cite instead of copying, on every feature:** the real run above wrote acceptance criteria of 111 words on average and an example map of 89 examples. The Product Owner numbers the criteria and leaves the values a source lists in that source, and on a redesign names an edge case in the criterion it bounds; an entry of the decision log spells out the values it settles, QA reads every source cited for its values, and each story brief carries its criteria whole. The example map heads a business rule by its criterion's number and first sentence, values treated alike share one example, and an example is not repeated in a story that relies on the one holding it. On the answers pass QA edits the map in place. The UX Designer now says how to find the documentation's language. Two paper replays by fresh agents, old rules against new, one run per side. With the real run's answers fed back, the values stayed in their sources (1 of 17 quantity bounds named in the criteria, against 17), the map was 16% shorter, almost all of it in its headings, and one logged answer could be read on its own only with the new rules. Criteria did not get shorter (50 words on average against 49): they still grow with the exceptions folded into them. A shorter run is not shown: the final documents were roughly a tenth of the real run's output tokens (estimated). Coverage of the bounds was better in one replay and equal in the other, and neither side rewrote the whole map. The line on the story brief was not replayed. Folding edge cases into criteria first applied to every feature and made ordinary criteria long; it is now limited to a redesign (a `direction:` line in the brief). Replayed on the Product Owner alone, 5 calls per case, with the final text: on an ordinary feature the answers pass matched `main` (16 criteria, the longest 45 words on average against 53) and cited the refused values instead of copying them; the story cut gave 10.0 criteria, against 12.4 on `main` and 7.2 with the wider rule. On a redesign cut, 5 calls gave 23.6 criteria against 24.6 over 10 calls with the wider rule (from 19 to 34), for 1161 words against 1216; the message for an unknown product got a criterion of its own in 3 outputs of 5 against 1 of 10, too few to tell from noise. The redesign answers pass was not replayed. One real run on an ordinary feature with the final text, stopped after the first plan: 3 stories, 18 criteria, the longest 46 words, the refused values of a decision cited rather than copied. No real run of a redesign.
- **The plan does not stand in for the tests** (`plan-driven-dev`): section 4 names behaviors in business language, each with its source, or points at the confirmed business rules of an existing example map and leaves a `proposed` example unimplemented. Assertions, computed expected values and function bodies stay out of the plan; steps still name the files or symbols they touch. The TDD loop takes the behaviors from the simplest case toward the ones that generalize it, one failing test at a time, and does not follow the order of the steps. A business rule with two readings a consumer could tell apart is a multiple-choice question. A missing test found while implementing is proposed, with its source, and written only after confirmation. A delegated reading is cited as `answered-by-delegate`. On a lean install the Planner and the Developer preload `clarify-with-choices`, which the skill now defers to. Motivated by a common critique of AI-driven TDD.
- **Walkers finish their way home** (`tools/office/`): an agent who handed the folder over now walks back to its desk even when the next handoff has already begun, instead of being cut short and put on its chair. It walks back empty-handed, without the `A → B` badge. Only a walker who has not yet reached the receiver, or who must walk again, is cut short. The scripted demo hands over every 10 s while a round trip takes 11 to 13 s, so it always cut the return.
- **Room signs on the glass** (`tools/office/`): the `build` and `quality` signs, standing plaques on the front edge, now hang on top of the glass partition at the back of their room, facing the desks, like `product` and `design` on the north wall.
- **Test volume:** `behavior-driven-testing` gains a "How many tests" section (one test per business rule, its examples as cases; a rule shared by use cases tested once; no assertion on call counts, types or docstrings unless a decision requires it). `plan-driven-dev` plans and tests by rule with examples instead of one test per edge case; `premerge-review` flags surplus tests (minor) as well as missing ones; the Planner and the Developer point to it. Motivated by the 303-test run of `examples/copro-parking/`; not yet checked on a new run.

### Fixed

- **The Shepherd's note no longer blocks the next request:** `merge-follow-through` added `.shepherd/` to `.gitignore` in the starting checkout and left the edit uncommitted. `isolated-worktree` then refused the next request, and git refused to bring the merge in. The line now goes to git's local exclude file. Found by a full run of the roles on a sandbox repository.
- **Contradictions found by a review of the documents:** the glossary gives the `status` values the coverage script accepts (`covered`, `pending`, `manual`) and says which skill writes the test-case front-matter; `plan-driven-dev` keeps `.plans/aborted/` local, like the Orchestrator; the Auditor translates the audit's three classes into its `severity`; block A of `codebase-harness` now creates `tools/harness/run_all.sh`, which block C's job skips; the Orchestrator writes the ticket rule in each brief, the only place the other roles can read it; `codebase-cartographer`, `codebase-harness`, `premerge-review` and `ai-code-remediation` announce themselves; `examples/README.md` warns that the examples' test cases use values outside the contract.
- **Orchestrator, gaps found by a paper simulation:** an explicit delegation (`delegation: yes` in the brief) takes precedence over the "nobody reachable" rule, and never covers a costly choice, a sensitive zone or a failing loop; the Product Owner always leaves a recommended option when it escalates, and appends every answer from a person or a delegate to the decision log; a technical answer goes back to the role that asked; a superseded `human-needed` entry is no longer read as pending; any role returning `escalate` stops the run; a feature without CI goes on to its next story once the previous one is merged; story briefs carry the feature's `delegation:` line and `Carried over`, and the open majors of the previous story. What the simulations found and this does not settle is listed in the open points of `docs/agent-organization.md`.
- **Floor, decisions:** a pending decision raises `Human needed`, and a slug counts as one run across its stages.
- **Floor, reports:** the reviewer's reports are also read from a visible `reviews/` folder.
- **Floor, archived runs:** a run that was archived no longer waits for a human.
- **Floor, panel neighbours:** "From" and "To" are the reports written just before and after the one on screen, and open that report, instead of the roles next to it in the pipeline strip. A role that acts twice showed the wrong neighbours: QA's example map ("From Developer, To Reviewer"), and the final review of a bug ("From Diagnostician"). The reports of a run are ordered by their round numbers rather than their dates, so a run checked out from git reads in order too; the dates decide only when a file has no number.
- **Floor, story folders:** a subfolder of a run is a story only when it holds a brief or a role's file. The Diagnostician's `repro/`, and now QA's evidence (`qa-<n>/`), made a single story or a bug look like a feature.

## [0.5.0] — 2026-11-11

The roles can now be watched at work. `tools/office/` is application code, a read-only local web page: it is not a skill or a role, and the roles themselves do not change. It has been checked on its scripted demo and on hand-made project folders, and its tests pass in CI; it has not yet been watched on a real run of the roles in an installed client.

### Added

- `tools/office/` — a local web page that shows the roles of a run working, live, on an isometric office floor floating above Seoul, by day and by night. It reads the files the roles write (`.plans/`, `.reviews/`), is read-only, needs only Python 3 and a browser, and has a scripted `--demo`.
  - **The floor:** four open spaces and a hub, one agent per role, a walk from one desk to the next at each handoff, a state dot above each head.
  - **Around it:** a pipeline strip of the run's roles, a run switcher, a journal of events, and a banner (`Ready to merge`, `Human needed`, `<role> is blocked`).
  - **Reading an agent:** hover for its state, click for the report it wrote (chips, reasons, the question of a blocked role, a switch between its several reports, the brief for the Orchestrator, who it got the file from and who gets it next); `F` follows the role that works now.
  - **Decisions to review:** a chip on the run card and a drawer (`D`) list the decisions of the run that nobody read (`answered-by-delegate`) or that wait for a person (`human-needed`), read from `docs/business/decisions.md`. Read-only: the page never writes the log.
  - **Day and night:** the hour comes from the machine's clock; the sun, the sky, a daylight or night city map, glass towers, the Namsan tower, a holographic `서울` sign and the office lights follow it. A manual mode picks a period or an hour (`N`, buttons, slider, `?time=HH:MM`).

### Fixed

- The count of skills was stale since 0.3.0 ("ten", when `product-strategy` made it eleven). `README.md`, `workflows.md`, `AGENTS.md`, `docs/glossary.md` and `docs/agent-organization.md` no longer state a count of skills or roles, so it cannot drift again.
- `workflows.md` names the `premerge-review` report `.reviews/<branch>-<date>.md`, as the skill does (the roles add the iteration counter).
- `setup-repo.sh` is executable, as the README runs it.

## [0.4.0] — 2026-11-06

The roles have now run end to end on three worked examples, as fresh agents that read their role files and their skills. They have not run in an installed client (`install.sh --with-agents`), and the rules added to the Developer and the Reviewer after the examples rest on two single replays, not on a measured average.

### Added

- `examples/` — three worked examples, each built from a one-sentence idea by the roles and skills of this repository: a professional network (TypeScript, with a regression planted by a separate agent, then its diagnosis and fix), medical appointments (Java) and a meal-delivery cart (Kotlin). Each one goes from the Product Manager's market watch and PRD through the foundations (ADRs, harness) and two stories to two edge-case requests. Each README says what you get, what you would not have without the repository, where a role avoided an error and where it did not, and what the example does not show. In the first one the human delegated every decision; in the other two the human answered the product bets and the choices costly to reverse. No review was a NO-GO and no person reviewed the sensitive zones, which the READMEs say. The Reviewer's reports are kept in `reviews/`, as an exception to the convention that `.reviews/` stays out of git.
- `docs/duration-analysis.md` — where the agents' time went on the three examples, the changes it led to in the Developer, the Reviewer and the Orchestrator, and two replays that check them.
- A test case names where its behavior comes from: the `codebase-cartographer` template gets a `## Source` section (a PRD line, a glossary entry, an ADR, a decision; `none` when nobody states it), and the `codebase-harness` test-case bridge counts the cases that name no source. It is information only, never an error or a warning: most terse cases name none in practice, and a warning on every one would drown the ones that matter. The front-matter keys do not change.
- A decision answered by the human's delegate is `answered-by-delegate` in the decision log, not `answered`, and the Orchestrator counts them in the metrics (`delegated-decisions:`), so that a decision nobody read is visible.

### Changed

- The Product Owner checks every story against INVEST before writing it to `stories.md`. Independence is read for the pipeline: a story may rely on an earlier one in the order, never on a later one or on a feature not yet `done`; stories that cannot ship apart are merged. Size is bound to one merge request and one Developer and Reviewer loop, and a story that no axis can cut stays whole and is escalated, independence winning over size. A technical prerequisite goes into the first story that needs it. All open points of a feature go into a single escalation, and a point the human settled in the brief is not raised again. The Orchestrator sends a request to the Product Owner when it is unsure whether it is a single story.
- Business decisions can no longer slip through silently. The Product Owner writes only acceptance criteria it can source, and lists the others as open points; the Planner also asks about the behaviors its own plan creates (a repeated call, an absent or invalid value, an edge, an order); the Developer lists the public behaviors it added and blocks on a consumer-visible one; the Reviewer rates an undecided consumer-visible behavior `major`, which carries to the next planner; and the Orchestrator reads the plans' technical choices and the stories' open points and sends back what a consumer would see.
- The files the roles write for a request now live in a work folder, `.plans/in-progress/<slug>/` (`brief.md`, `stories.md`, `architect.md`, `plan.md`, `<role>.md`), instead of flat `.plans/<slug>-*.md` files. A feature gets one folder with one subfolder per story. The Orchestrator archives the folder to `.plans/done/` or `.plans/aborted/` at the end of the run; a feature is archived story by story, so each merge request ships its own plan. `plan-driven-dev` follows the same layout: its plan is `.plans/in-progress/<slug>/plan.md`, archived as a folder. The Failure Analyst's improvement plan gets its own folder. The Product Manager is now listed among the hand-off note writers.
- The Developer's note is `developer-<n>.md` and the Reviewer's report `.reviews/<branch>-<date>-<n>.md`, `<n>` being the iteration counter of the brief: a round no longer overwrites the previous one. The Diagnostician's proof and the Failure Analyst's improvement plan have their own lines in the hand-off table, which closes the open point on where the proof sits.
- `.plans/in-progress/` and `.reviews/` are git-ignored (the Orchestrator and `plan-driven-dev` add the lines); `.plans/done/` (committed by the Orchestrator on the change's branch), `.plans/FEEDBACK.md`, `.audit/` and `.metrics/` are versioned; `.plans/aborted/` stays local. The Reviewer's check of a proof is written to `.reviews/<branch>-<date>-proof.md`, and a bug, which has no plan, has the proof stand in for it in the Developer's and the Reviewer's input.
- The Product Owner keeps a decision log, `docs/business/decisions.md`: it reads it before answering and appends every answer, `answered` or `human-needed`, so the same question is never asked twice and a pending decision is visible. The Orchestrator may continue on the recommended option of a pending decision when no person is reachable and the choice is cheap to reverse, and counts it in the metrics.
- A `GO` no longer buries a known defect: the Reviewer lists its open major findings in `open_majors`, the Orchestrator carries them into the brief of the project's next request, and the Planner plans or defers each one by a question.
- The iteration limit lives in the brief (5 by default), a single source that the Failure Analyst and the documentation read; the human may change it for a run.
- The Planner no longer settles an open point that the consumer of the feature would see (a business rule, an order, a tie-break, the shape of a response): it writes a multiple-choice question and stops, at most three per round. Only choices no consumer can observe stay in the plan.
- The Developer and the Reviewer spend their build time where it pays, as measured on the three examples, where the reviews and the builds took two thirds of the agents' time. The Developer runs, on each return to green, the tests of the behavior in hand and the invariants of the files it touched, and the full suite and gauntlet once before handing over, with mutation on the diff only. The Reviewer still runs the gauntlet itself, with mutation on the diff at critical criticality only, and an experiment beyond the gauntlet (a scratch copy, repeated runs, a mutation by hand) now starts from a named suspicion and stays short; what it cannot settle becomes a finding. Once an experiment confirms a defect, the Reviewer looks for the other effects of the same cause before concluding. Both rules restate `plan-driven-dev` and `premerge-review` in the roles, so that a brief asking for more has to say so.
- Questions for the human come in rounds: when several roles are blocked on one at the same moment, the Orchestrator asks them together, and the roles the answer does not block go on. It never holds back a question a blocked role waits for.
- Sensitive zones have a home: a `Sensitive zones` section of `docs/technical/invariants.md`, written by the Harness Engineer, with `None` valid only after an explicit answer. The Orchestrator and the Reviewer escalate on those zones; when the section is absent they fall back on security, data and migration and the metrics record `sensitive-zones: undeclared`.

## [0.3.0] — 2026-10-18

Two roles and one skill for the work upstream of the plan: what to build, and
how it is structured. The Product Owner and the flow of a feature change with
them. The roles are written from the design and have not yet run end to end.

### Added

- `product-strategy` — a skill for the epic and the feature, never the user story: market watch (competitors, blue or red ocean), vision and roadmap, story map, a prioritized backlog, and the PRD of one chosen feature, written on demand. Everything goes under `docs/product/`; its conclusions are hypotheses the user validates, and without web access it says so and marks what it could not check.
- `agents/product-manager.md` — the Product Manager. It runs outside a run, only at the human's request, and starts none: the human picks a backlog item and creates the request, citing its PRD. On an existing product it maps the features already built as `done`, citing the business documentation. It judges, and its questions go to the human, never to the Product Owner.
- `agents/architect.md` — the Architect. It decides the structure before the Planner plans, once per feature, and exits at once when there is nothing to decide. A choice costly to reverse goes to the human; a lasting decision becomes an ADR; debt it meets becomes an ADR with the status `proposed`, without blocking the feature. On an empty project it runs first, with the Harness Engineer, and proposes the architectural style as ADR-0001. It judges.
- `structure: unchanged | decided | escalated` in the hand-off front-matter, written by the Architect only, in `docs/glossary.md`.

### Changed

- The Product Owner cuts a picked feature into ordered user stories from its PRD, the story map and the business documentation, and writes them to `.plans/<slug>-stories.md`. It keeps answering multiple-choice questions, and still never touches the roadmap or the story map.
- A feature now flows `Orchestrator → Product Owner → Architect → for each story: Planner → Developer ⇄ Reviewer → merge gate`. The Orchestrator runs the stories one by one, each with its own brief, iteration counter and merge request, and stops at the first escalation. A request that is a single story skips the Product Owner. The Planner stops with `status: blocked` when a story needs a structural decision, and the Architect runs again for that story.
- The Harness Engineer turns each ADR of the Architect into an invariant, starting in `warn`.
- `docs/agent-organization.md` and `README.md` now count thirteen roles, five of them judging. `docs/agent-organization.svg` is redrawn: idea, feature, bug and escalation paths. `workflows.md` lists `product-strategy` among the entry points.

## [0.2.0] — 2026-10-07

One `SKILL.md` changed, and only the last sentence of its `description`: nine of
the ten are still identical to 0.1.0, and the triggers of the tenth are untouched.
What is new is the layer of roles above them; the rest corrects the repository's
own documentation, one overstated claim and one description.

### Added

- Agent roles: eleven files in `agents/` — Orchestrator, Product Owner, Cartographer, Harness Engineer, Planner, Developer, Diagnostician, Reviewer, Failure Analyst, Auditor, Coach — most of them loading the skills that fit their job, all of them handing their result to the next through a file. They carry no model, no reasoning effort and no tracker: each inherits the session's model, and a request is a prompt or a ticket from any tracker.
- A merge gate ends every run, outside the agents: the CI where there is one, a person otherwise (the default), or a local script a person starts. The Orchestrator never merges.
- `docs/agent-organization.svg` — the diagram of the flows, standalone, with a dark mode.
- `docs/agent-organization.md` — the flows, the governance, the 5-iteration loop, the hand-off contract, the metrics, and the open risks.
- `install.sh --with-agents` installs the roles for Claude Code and Gemini CLI (linked or copied) and for Codex (generated as TOML). `--client` now also accepts `codex` and `gemini`. The Codex and Gemini CLI adapters are written from their documentation and not yet run end to end.
- `tools/validate-skills.py` checks the roles: name matching the file, one-line `description`, no model name, no tracker name.
- `docs/glossary.md` gains `role`, `brief`, `hand-off`, `escalation` and `iteration`, and the hand-off front-matter contract.

### Changed

- `AGENTS.md` forbids a model name anywhere in `agents/`, and limits naming a client to where it cannot be avoided.
- `docs/glossary.md` is now indexed on the English term rather than on the French
  one it replaced. The French column was migration scaffolding — it forced ten
  parallel translators onto one word per term — and it pointed at the wrong risk
  once the translation was done: the plausible slip is no longer a leftover
  French word, it is writing "module B" for "block B". Each term now lists the
  synonyms it displaces, and the "Renamed paths" table moved out, migration
  information belonging to the commit that performed the renames.
- `tools/check-glossary.sh` no longer exempts `docs/glossary.md`, which is now
  entirely English and checked like every other file.

### Fixed

- The `description` of `ddd-advisor` said that `codebase-cartographer` and
  `codebase-harness` may invoke it. Neither does: only `ai-code-remediation`
  invokes it, `ddd-advisor` reads the cartographer's glossary, and it hands
  confirmed boundaries to `codebase-harness`, not the reverse. The description now
  says so, as the body of the skill, the README and `workflows.md` already did.
- 0.1.0 described the glossary as "mechanically enforced" and the check as
  catching "off-glossary vocabulary". Both overstated it. The script catches
  leftover French — the mechanically checkable half. It does not catch rejected
  synonyms, and deliberately so: "module", "rule" and "framework" are ordinary
  English words elsewhere, so matching on them would raise false alarms far more
  often than real ones. One word per concept binds the writer and is caught in
  review. `AGENTS.md` and `README.md` now say so.

## [0.1.0] — 2026-09-21

First public version. Ten skills conformant to the [Agent Skills specification](https://agentskills.io/specification), the tooling that keeps them consistent, and the documentation that chains them.

### Skills

Entry points, triggered by a user request:

- `codebase-cartographer` — maps a project into business and technical documentation
- `codebase-harness` — the enforcement layer: executable invariants, test-case bridge, mutation testing, doc-gardening
- `plan-driven-dev` — implementation workflow: validated plan, behavior-driven TDD, invariants inside the loop
- `premerge-review` — pre-merge review: mechanical gauntlet, four angles, GO/NO-GO verdict
- `systematic-debugging` — diagnosis down to a proven root cause, no fix
- `ai-code-remediation` — cold audit of an AI-generated codebase, eight symptoms, Mikado plan
- `code-assimilation-quiz` — assimilation quiz on the diff, never automatic

Supporting skills, loaded by another skill:

- `behavior-driven-testing` — test doctrine: behaviors rather than classes
- `ddd-advisor` — Domain-Driven Design audit and guidance
- `clarify-with-choices` — multiple-choice validation doctrine, and its degraded mode per host agent

### Tooling

- `tools/validate-skills.py` — checks the specification rules and the 500-line cap on a `SKILL.md`; `--explain` describes each rule without checking anything
- `tools/check-glossary.sh` — catches leftover French and off-glossary vocabulary
- Both run in pre-commit and in CI, with no dependency to install
- `install.sh` — symlink or copy install, user or project scope, every conformant client
- `setup-repo.sh` — publishes your own copy to a private GitHub repository

### Documentation

- `README.md` — the ten skills, their installation, the conventions they share
- `workflows.md` — which skill to use when, how artifacts circulate, the common chaining mistakes
- `docs/glossary.md` — the binding vocabulary, mechanically enforced
- `AGENTS.md` — the contribution conventions

[0.8.7]: https://github.com/baov/proof-over-vibes/releases/tag/v0.8.7
[0.8.6]: https://github.com/baov/proof-over-vibes/releases/tag/v0.8.6
[0.8.5]: https://github.com/baov/proof-over-vibes/releases/tag/v0.8.5
[0.8.4]: https://github.com/baov/proof-over-vibes/releases/tag/v0.8.4
[0.8.3]: https://github.com/baov/proof-over-vibes/releases/tag/v0.8.3
[0.8.2]: https://github.com/baov/proof-over-vibes/releases/tag/v0.8.2
[0.8.1]: https://github.com/baov/proof-over-vibes/releases/tag/v0.8.1
[0.8.0]: https://github.com/baov/proof-over-vibes/releases/tag/v0.8.0
[0.7.0]: https://github.com/baov/proof-over-vibes/releases/tag/v0.7.0
[0.6.1]: https://github.com/baov/proof-over-vibes/releases/tag/v0.6.1
[0.6.0]: https://github.com/baov/proof-over-vibes/releases/tag/v0.6.0
[0.5.0]: https://github.com/baov/proof-over-vibes/releases/tag/v0.5.0
[0.4.0]: https://github.com/baov/proof-over-vibes/releases/tag/v0.4.0
[0.3.0]: https://github.com/baov/proof-over-vibes/releases/tag/v0.3.0
[0.2.0]: https://github.com/baov/proof-over-vibes/releases/tag/v0.2.0
[0.1.0]: https://github.com/baov/proof-over-vibes/releases/tag/v0.1.0
