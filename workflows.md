# Workflows — chaining the skills

Two families of skills, and one rule: artifacts circulate, and skills are never called into a vacuum.

Everything below is the chain run by hand. To run it with a team of agents — a Planner, a Developer, QA, a Reviewer, and the roles around them — see [docs/agent-organization.md](docs/agent-organization.md).

## Session start

`session-start` recalls the entry points and the chaining order below. It applies when someone asks for it, or at the start of every session once the project turned it on (`install.sh --with-session-start` or `--with-hooks`). The orders in the scenarios do not change.

## Two families

**Entry points** — invoked by a user request.

| Skill | Trigger | Produces |
|---|---|---|
| `product-strategy` | "what should we build", "frame this brief", "roadmap", "write the PRD" | `docs/product/` (framing, research, vision, roadmap, story map, backlog, PRDs) |
| `ux-redesign` | "redesign the experience", "rethink this journey", "propose an art direction" | `.plans/<slug>-ux.md` (design document) |
| `codebase-cartographer` | "document the project" | `docs/business/`, `docs/technical/`, a section in `AGENTS.md` |
| `codebase-harness` | "set up the guardrails" | `tools/harness/`, `docs/technical/invariants.md`, a CI workflow running the gauntlet |
| `ai-code-remediation` | "audit this codebase" | `.audit/<project>-<date>.md` + a remediation plan |
| `systematic-debugging` | "why does this crash" | `.debug/INVESTIGATION-<slug>.md`: a proven root cause, no fix |
| `plan-driven-dev` | "implement", "fix" | `.plans/done/<slug>/plan.md`, `.plans/FEEDBACK.md` |
| `acceptance-proof` | "prove the feature works", "validate the acceptance criteria with screenshots" | `.proofs/<slug>-<date>/REPORT.md` + screenshots + a verdict |
| `premerge-review` | "review my branch" | `.reviews/<branch>-<date>.md` + a verdict |
| `merge-follow-through` | "open the PR", "the checks failed", "address the review comments" | `.shepherd/<branch>-<date>.md` + a merge-request state |
| `code-assimilation-quiz` | "quiz me" — **never automatic** | Nothing (learning) |
| `session-start` | "which skill do I use", or the start of a session where the project turned it on | Nothing (a reminder of the chain) |

**Supporting skills** — loaded by another skill, rarely requested directly.

| Skill | Loaded by | Role |
|---|---|---|
| `behavior-driven-testing` | `plan-driven-dev` (steps 5-6), `ai-code-remediation` (S3) | Test doctrine |
| `ddd-advisor` | `ai-code-remediation` (when S8 dominates) | Design qualification |
| `clarify-with-choices` | `acceptance-proof`, `codebase-cartographer`, `codebase-harness`, `ddd-advisor`, `plan-driven-dev`, `product-strategy`, `merge-follow-through`, `ux-redesign` | Shapes the validation multiple-choice questions, and the degraded mode when the host agent has no question tool |
| `isolated-worktree` | `plan-driven-dev` (before the TDD loop) | Dedicated branch in a worktree; the baseline script checks a green start; cleanup after the merge |

---

## Scenario 1 — A new feature on a tooled project

The nominal case, the one the chain was designed for.

```
plan-driven-dev
  step 1    reads invariants.md + tools/harness/ + .plans/FEEDBACK.md
  step 3    plan validated, applicable invariants noted in section 3
  step 5    baseline script, then TDD in the worktree; the invariants run on every return to green
            └─ loads isolated-worktree before the first test
            └─ loads behavior-driven-testing for the test boundaries
  step 6    full suite + run_all.sh + check_test_coverage
       ↓
acceptance-proof          (when the feature has a behavior to observe)
  phase 2   each criterion run in the app, evidence kept
  phase 3   a proof mark per criterion, GO/NO-GO verdict
       ↓
premerge-review
  phase 2   criticality determined; an irreversible change is critical
  phase 3   gauntlet — green by construction if step 6 was done
  phase 4   acceptance proof and tests first, then line-by-line on the critical zones
  phase 6   GO/NO-GO verdict
       ↓
merge-follow-through     only when the verdict is GO
  one pass  checks, conflicts, comments
            a fix goes to plan-driven-dev; a question is asked; a declined comment states its reason and its source
            the skill does not merge
       ↓
code-assimilation-quiz   (optional, on explicit request)
```

**The point that matters**: step 6 of `plan-driven-dev` replays exactly the gauntlet of phase 3 of `premerge-review`. A review stopped by a mechanical check means step 6 was rushed. `merge-follow-through` comes after the verdict: it opens only on a GO given on the current commit, and the checks it reads are the platform's.

Step 3 slices a plan whose reviewed lines exceed the cap into sequential merge requests, each independently verifiable. The size is aim 200, cap 400. 400 is inside the cap; 401 is over it. Generated files, lockfiles, mechanical renames, `.plans/`, `.metrics/` and `docs/business/decisions.md` do not count. Phase 0 of `premerge-review` measures the same count and stops on a diff over the cap. A review stopped by the cap means the plan was not sliced.

---

## Scenario 2 — A production bug

```
systematic-debugging      diagnosis only, up to the proven cause
       ↓                  never fix here
plan-driven-dev           the root cause becomes the input to step 2
       ↓
acceptance-proof          the reproduction becomes a criterion: it must no longer reproduce
       ↓
premerge-review           criticality raised when the change touches security or is irreversible
       ↓
merge-follow-through      only on a GO
```

**The classic mistake**: fixing during the diagnosis. The separation exists because a fix applied before the proof usually masks the real problem.

---

## Scenario 3 — Inheriting a vibe-coded codebase

```
ai-code-remediation
  phase 1   signals measured, including a sampled mutation score
  phase 2   the eight symptoms
            └─ if S8 dominates → ddd-advisor
            └─ if S3 is suspected → the mutation score proves or disproves it
  phase 4   plan cut into worksites
       ↓
codebase-cartographer     if the missing documentation is itself a finding
       ↓
plan-driven-dev           one pass per worksite
       ↓
codebase-harness          last — the remediation decisions
                          become executable invariants
```

**Why the harness comes last**: it freezes rules. Freezing them before knowing which ones matter produces a harness everyone disables at the first red build. The audit also supplies the mutation baseline.

---

## Scenario 4 — Tooling a healthy project

```
codebase-cartographer     ADRs, architecture, test-cases
       ↓
codebase-harness
  block A    the ADRs become linters — start in `warn`
  block B    front-matter on the test-cases
  block D    mutation testing — scope calibrated on the `priority: critical` cases
  block C    doc-gardening
```

The order A → B → D → C is mandatory: D targets its scope from the test-cases prioritized by B.

Once a `check_*` script exists, the skill proposes a CI workflow that runs `bash tools/harness/run_all.sh` on the merge request, and recommends requiring that check on the default branch. A red harness then blocks the merge before review. The skill does not change that setting.

**Two weeks in `warn` before switching to `error`.** A blocking linter on existing non-conformant code stops the whole team.

---

## Scenario 5 — "My tests are worthless"

```
behavior-driven-testing   doctrine diagnosis: what do they actually test?
       ↓
codebase-harness          block D alone — measure before concluding
```

A mutation score turns an impression into a number. If the tests really are hollow, the rewrite goes through `plan-driven-dev`, one behavior at a time.

---

## How the artifacts circulate

This table is what makes the whole coherent: every file one skill produces is read by another.

| Artifact | Written by | Read by |
|---|---|---|
| `docs/product/**` | product-strategy | ux-redesign (a new project, from its PRD), plan-driven-dev (the PRD gives the goal and the acceptance criteria) |
| `.plans/<slug>-ux.md` | ux-redesign | plan-driven-dev (once a direction is chosen) |
| `docs/business/glossary.md` | cartographer | premerge-review (angle 3), ddd-advisor, product-strategy, ux-redesign |
| `docs/business/test-cases/**` | cartographer | harness (B decorates), premerge-review (phase 4) |
| `docs/technical/adr/**` | cartographer | harness (A extracts), premerge-review (angle 3) |
| `docs/technical/invariants.md` | harness | plan-driven-dev (step 1), premerge-review (phase 1) |
| `tools/harness/*` | harness | plan-driven-dev (step 5), premerge-review (phase 3) |
| `.plans/FEEDBACK.md` | plan-driven-dev | plan-driven-dev (step 1, later tasks) |
| `.proofs/<slug>-<date>/REPORT.md` | acceptance-proof | premerge-review (phase 4, as evidence of the criteria), systematic-debugging (a DISPROVEN criterion is the symptom) |
| `.reviews/<branch>-<date>.md` | premerge-review | plan-driven-dev (input to the fix), merge-follow-through (the GO it requires before opening) |
| `.shepherd/<branch>-<date>.md` | merge-follow-through | the person following the merge request; plan-driven-dev (each `fix`) |
| `.debug/INVESTIGATION-<slug>.md` | systematic-debugging | plan-driven-dev (the proven cause is the input to step 2) |
| `.audit/<project>-<date>.md` | ai-code-remediation | plan-driven-dev (one worksite per pass) |

**Degraded mode**: every skill works without these files, but says so. In `premerge-review`, a missing reference **increases** the review depth instead of reducing it.

---

## Chaining mistakes

| What people do | Why it misses |
|---|---|
| `premerge-review` to learn the code | That is `code-assimilation-quiz`. A review hunts defects, it does not teach. |
| `premerge-review` on a whole codebase | That is `ai-code-remediation`. A review works on a diff. |
| `ai-code-remediation` on a branch | The inverse of the above. |
| `codebase-harness` before `codebase-cartographer` | It works, but the agent will have to ask every architecture question by hand. |
| Fixing during `systematic-debugging` | The skill stops at the proven cause, by construction. |
| Opening a merge request during `merge-follow-through` with no GO on file | The verdict is read from the review report. A promise is not a GO. |
| Fixing, merging or resolving a conflict during `merge-follow-through` | The skill sorts and replies. A fix goes through `plan-driven-dev`, in a visible commit. The merge gate merges. |
| `code-assimilation-quiz` triggering on its own | Forbidden: explicit request only. |
| Mutation testing inside the TDD loop | Too slow. Its place is the gauntlet and CI. |
| Implementing in the checkout you started from | `isolated-worktree` creates the branch in a worktree, and only after its baseline script has seen no tracked modification and a green start. |

---

## One principle across the board

Three skills modulate their depth on **criticality**: `systematic-debugging`, `premerge-review`, `codebase-harness` (block D).

Criticality modulates what gets looked at and how deeply. It never moves a blocking threshold: a red gauntlet stays a NO-GO.

For `premerge-review` the reading is risk-based. The acceptance proof and the tests come first. Line-by-line reading stays on the critical zones, and an irreversible change is one of them, at maximum review depth. The signal is an effect the diff introduces or changes, not a file that already has it. A low-risk change is not read line by line in full. Security, authentication, authorization, payment and data integrity never drop below standard depth.
