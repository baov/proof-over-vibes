# Vocabulary

One concept, one word. The skills only read as one system if they name the same
thing the same way — a reader who meets "block B" here and "module B" there has
to stop and ask whether they are the same thing.

The **Use** column is binding. The **Not** column lists the words that would
otherwise creep in: plausible synonyms, not mistakes. Reaching for one of them
is a defect, not a variation.

A term is listed here because it is load-bearing across several skills. A word
used once, in one file, does not need an entry.

## Doctrine terms

| Use | Not | Why |
|---|---|---|
| block (A/B/C/D) | module, brick, component | The four harness building blocks |
| multiple-choice question | MCQ, poll, survey | Never abbreviated; "quiz" belongs to `code-assimilation-quiz` alone |
| business | functional | The documentation side: `docs/business/`, business glossary |
| domain | business | The DDD side: domain logic, domain model, domain expert |
| scope | perimeter, extent, coverage | What a piece of work covers |
| framing | scoping | The phase-0 activity, so that "scope" stays free for the noun |
| delivery stage | tier, level, milestone | A step a feature ships in (proof of concept, first version, next increment): named by the project, never a fixed list |
| symptom | issue, smell, problem | The eight audit symptoms |
| gauntlet | pipeline, CI run, pre-checks | The mechanical barrier a branch clears before review |
| degraded mode | fallback, reduced mode, safe mode | A skill works without its reference material, and says so |
| doctrine | principles, guidelines, conventions | The rules every skill shares |
| invariant | rule, constraint, policy | An executable check, never a written wish |
| harness | framework, tooling, scaffolding | `tools/harness/` and what it enforces |
| enforcement | validation, gating, policing | Making a rule mechanical |
| doc-gardening | doc maintenance, upkeep, grooming | Block C |
| test-case bridge | test mapping, traceability matrix | Block B |
| verdict | decision, outcome, result | GO / NO-GO, nothing else |
| proof mark | status, grade, test result | PROVEN / DISPROVEN / UNPROVEN: what the evidence says of one acceptance criterion. Not a verdict, which covers the whole run |
| example map | example table, scenario list, spec by example | `example-map.md`: per story, each business rule with its examples and the open questions, written before the code by the QA role and the Planner. Always "business rule" in it, never a bare "rule", which the glossary keeps from meaning an invariant |
| evidence | artifact, attachment, exhibit | A file that shows an observation (screenshot, captured output), kept next to the report. A proof mark without evidence is invalid |
| root cause | underlying issue, real problem | It is proven, never guessed |
| debt | cruft, legacy, mess | Technical debt |
| cold audit | baseline audit, fresh audit | Auditing a codebase you did not write |
| announcement | notice, heads-up, disclosure | A skill announces itself before applying |
| Mikado plan | dependency plan, unblocking plan | |
| worksite | workstream, chunk, batch | One unit of a Mikado plan |
| TDD loop | red-green cycle | |
| test boundary | test scope, seam | What a test is allowed to touch |
| trigger | keyword, hook | What makes a `description` fire |
| session callback | session hook | What injects the `session-start` reminder when a session begins. Optional |
| capture lessons learned | retrospective, post-mortem | `.plans/FEEDBACK.md` |
| supporting skill | helper, sub-skill, utility skill | Loaded by another skill |
| entry point | main skill, top-level skill | Invoked by the user |
| micro-iteration | small steps, baby steps | |
| reviewer | referee, checker, approver | |
| pre-merge review | code review | "code review" stays in the triggers, since that is what users type |
| angle | axis, dimension | The four review angles |
| criticality | severity, importance | critical / standard / low — what a change is worth, not what a finding is worth |
| blocking / major / minor | critical / high / low | Finding severities — deliberately different words from criticality, so the two never blur |
| drift | divergence, rot, staleness | Documentation or tests falling out of step |
| silent auto-fix | autofix | Always named to be forbidden |
| role | persona, profile, actor | One file in `agents/`: the Orchestrator, the Reviewer… Capitalized when named |
| request | job, task, work item | What starts a run: a prompt, or a ticket |
| sensitive zone | critical area, danger zone, risk area | A part of the project where a diff goes to a person: declared in the `Sensitive zones` section of `invariants.md` |
| tracker | ticketing tool, issue system | Where tickets live. Never named: any tracker works |
| small story | quick story, trivial story, fast track | A single story the Orchestrator sends straight to the Developer, with no Architect, example map or Planner; the brief says why it qualifies |
| brief | task file, ticket summary, spec | The file the Orchestrator writes first; every role reads it |
| work folder | task folder, workspace, run directory | `.plans/in-progress/<slug>/`: every file the roles write for one request. The Orchestrator moves it to `.plans/done/` or `.plans/aborted/` when the run ends; a feature's stories move one by one |
| worktree | workspace, working copy | The checkout `isolated-worktree` creates for one dedicated branch, beside the checkout the session started in. "workspace" stays the rejected synonym of work folder |
| baseline script | preflight, sanity check | `scripts/baseline.sh` of `isolated-worktree`: the tests and the gauntlet before that worktree exists. Not a mutation baseline |
| decision log | decision register, answers file, ADR log | `docs/business/decisions.md`: every business decision with its status (`answered`, `answered-by-delegate`, `human-needed`) and its source, kept by the Product Owner. Not an ADR, which records a technical choice |
| carried over | inherited, leftover, backlog | The major findings a `GO` leaves open, copied by the Orchestrator into the next brief |
| hand-off | handover, relay, transfer | A role passing its result to the next through a file |
| merge gate | CI merge, merge check, release gate | The last step before the merge, outside the agents: a CI, or a person where there is none |
| merge request | pull request, PR | The change open on the platform that hosts the repository; MR once it is spelled out. "pull request" appears only in parentheses, for a reader who knows only that word |
| reviewed lines | diff size, LOC, line budget | Insertions plus deletions a person must read in one merge request: aim 200, cap 400. 400 is inside the cap; 401 is over it. Generated files, lockfiles, mechanical renames, `.plans/`, `.metrics/` and `docs/business/decisions.md` do not count. |
| human owner | assignee, accountable party | The person who answers for a change, named by `Owner` in the brief and the merge request; `unset` when nobody is named. Not the Product Owner, which is a role |
| escalation | handover to a human, bubble-up | A run stopping to call a person |
| iteration | cycle, round, loop turn | One Developer round started by a NO-GO from the QA role or the Reviewer, or by a fix the Shepherd found on the merge request, counted toward the one limit of 5 |
| cost pause | budget stop, checkpoint | A moment where the Orchestrator asks the human whether to go on: after the story cut, and before the correction that would exceed the brief's `pause-after:` (2 by default). Not an escalation |
| TL;DR | abstract, executive summary, digest | The two-to-four-line block that opens a long generated document. A report whose template already opens with a `Summary` section keeps it: that section is its TL;DR |
| diagram | schema, chart, figure | A Mermaid drawing in a generated document, kept for structure, flow or dependencies |
| declined | rejection, dismissal | A comment `merge-follow-through` sorts aside. The note tags it `declined` and carries the reason and the source. A trigger may call that an argued refusal; the tag stays `declined`. |

## Front-matter contract

`codebase-harness` (block B) adds these keys to the test cases
`codebase-cartographer` writes; `codebase-harness` and `premerge-review` read
them. They are a contract between skills, so they are spelled one way only — and
changing one is a breaking change for every project already decorated.

```yaml
feature: cart
type: nominal              # nominal | error | edge-case
priority: critical         # critical | important | nice-to-have
automated_test: tests/test_cart.py::test_add_product   # or null
status: covered            # covered | pending | manual
```

`covered_ok` and `covered_broken` are not values of `status`: they are how the
coverage script sorts the test cases it reads.

The hand-off front-matter is the other contract: it is written by every role and
read by the Orchestrator, which decides from it alone. Its keys are spelled one
way only, for the same reason. Its `status` is not the `status` of a test case:
another file, other values.

```yaml
role: reviewer
status: done               # done | blocked | escalate
verdict: GO                # the Reviewer only: GO | NO-GO
proof: GO                  # the QA role only: GO | NO-GO | not-applicable
structure: decided         # the Architect only: unchanged | decided | escalated
recommended_direction: editorial   # the UX Designer only: the art direction it recommends
merge_request: ready       # the Shepherd, via merge-follow-through: ready | waiting | feedback | merged | closed | not-applicable
reviewed_lines: 180        # the Planner only: reviewed lines of the largest slice
slices: 1                  # the Planner only: how many sequential merge requests the plan is
reasons: []
severity: major            # blocking | major | minor
```

## Spelling

American spelling throughout: behavior, prioritize, modeling, analyze, honor.
The skill identifier `behavior-driven-testing` settles it for the whole
repository.

## Language

Which language goes where — the repository versus what a skill writes into
someone else's project — is defined in [AGENTS.md](../AGENTS.md), not here.
