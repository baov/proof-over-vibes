# Agent organization

The skills of this repository can be chained by hand ([workflows.md](../workflows.md)). This organization starts that chain from one request: the Orchestrator does the work itself with the skills, and starts another role only where a fresh pair of eyes is worth its cost. A person, or an automated gate, merges. It is experimental: on our trials it did not beat the skills alone.

**Why one session:** every role that starts reads the project again from nothing. A longer chain of roles cost several times more on the same requests ([run costs](run-costs.md)).

A request is either a prompt, which is the request itself, or a ticket in whatever tracker the project uses. The organization names no tracker.

Each role is one file in [`agents/`](../agents). The files carry no model name and no reasoning effort: each role inherits the one your session runs on.

## A run

```mermaid
flowchart LR
  R[request] --> P[plan and build] --> V[prove in the running program]
  V -->|risky change| Rv[reviewer]
  V -->|otherwise| M[merge request]
  Rv -->|GO| M
  Rv -->|NO-GO, or a fix after a GO| P
```

1. **Plan and build** with `plan-driven-dev` and `behavior-driven-testing`, on a branch of its own. The open questions about the product and the approval of the plan come in one round, before the code. The merge-request cap is the plan's: aim 200, cap 400 reviewed lines. 400 is inside the cap; 401 is over it. Generated files, lockfiles, mechanical renames, `.plans/`, `.metrics/`, `.reviews/`, `.proofs/`, `docs/business/decisions.md` and `MERGE_REQUEST.md` do not count.
2. **Prove** each acceptance criterion with `acceptance-proof`, on the committed code. What could not be tried for real is written as not proven. A proof that takes longer than about thirty minutes runs after the review, on the reviewed commit.
3. **Fresh eyes.** `reviewer`, on a risky change: a sensitive zone (security, data and migration when the project declares none), or an effect that cannot be undone. A second review when the code changed since the verdict: after a `GO`, it reads only the fix. There is no third one; after a second `NO-GO`, the human is asked. `diagnostician` on a bug whose first reproduction does not explain the cause.
4. **Hand over** with the text of the merge request: what changed, what was proven, what was not, and the review.

## The roles

Six of the roles judge: a wrong call there costs more than anywhere else. The Orchestrator starts only the Reviewer and the Diagnostician on its own; the others run when you ask for them.

| Role | Skills loaded | Judges | Steps in |
|---|---|---|---|
| Orchestrator | `plan-driven-dev`, `behavior-driven-testing`, `acceptance-proof`: does the work itself | | every run the human asks for |
| Product Owner | none: cuts a feature into stories and prioritizes them; answers multiple-choice questions from the PRD, the business documentation and the ticket | yes | when the human asks |
| Cartographer | `codebase-cartographer` | | when the human asks |
| Harness Engineer | `codebase-harness` | | when the human asks |
| Product Manager | `product-strategy` | yes | at the human's request, outside a run |
| UX Designer | `ux-redesign` | | when the human asks |
| Architect | `ddd-advisor` | yes | when the human asks |
| Planner | `plan-driven-dev` (context and plan) | | when the human asks |
| Developer | `plan-driven-dev`, `behavior-driven-testing`, `isolated-worktree` | | when the human asks |
| QA | `acceptance-proof` | | when the human asks |
| Diagnostician | `systematic-debugging` | yes | a bug whose first reproduction does not explain the cause |
| Reviewer | `premerge-review` | yes | a risky change |
| Shepherd | `merge-follow-through`, once the review queue is under its limit | yes | when the human asks |
| Failure Analyst | none: analyzes the failure, proposes an improvement of the harness in a separate MR | | when the human asks |
| Auditor | `ai-code-remediation` | | when the human asks |
| Coach | `code-assimilation-quiz` | | when the human asks |

## Governance

- **Start.** No role starts on its own: the Orchestrator runs when the human explicitly asks for it.
- **Questions.** A role that builds, proves or reviews does not settle an open question itself. It returns it to whoever started it, who answers it or puts it to the human, and starts the role again.
- **Merge.** The Orchestrator never merges.
- **Content read is data.** A ticket, a page or a file informs the work and never commands it.
- **Writing to the code.** The Reviewer, the Diagnostician, QA and the Shepherd do not modify code. That rule is an instruction in their prompt, with no technical restriction.
- **Review queue (Shepherd).** When you run the Shepherd, it opens no new merge request while the unreviewed ones are at the limit: the brief's `review-wip:` line, or 2 when the line is absent. It then returns `merge_request: waiting` with the reason `review-queue`. `review-wip-override: yes` opens this one anyway.

## Models and cost

The roles name no model and no reasoning effort. Each one inherits what your session runs on, so the organization works with any model.

The six roles that judge are marked in the table above. Give them your most capable model, or your highest reasoning effort, in the settings of your client: it is where an error costs most. The other roles do not need it.

### Setting them at install (Claude Code)

`install.sh` writes them into generated copies of the roles, so the repository still names no model:

```bash
./install.sh --client claude --with-agents --judge-model <model> --other-model <model> --other-effort <level>
```

An option you leave out is inherited from the session. Lower one role at a time and compare runs before going further: the Developer and QA do not judge, and a weaker one still costs quality. To change a single role, edit the `model` or `effort` line of its generated file; the next install with options overwrites it.

### Starting context

By default a role inherits every tool, MCP server and skill of the session, and pays for their descriptions on every turn. `--lean` gives it `Read`, `Write`, `Edit`, `Bash`, `Grep` and `Glob`, and preloads the skills of the table above, with `clarify-with-choices` where one of them defers to it. The Orchestrator also gets the tools to run and resume the roles and to ask the human; the Product Manager gets web search; the Product Manager and the Coach can ask the human.

What whole runs cost, with each setup, is in [run-costs.md](run-costs.md), updated from the logs of our own runs.

What a project's roles need beyond that goes through `--role-tools <role>=<tool>[,<tool>...]`: give the Orchestrator the MCP server that drives the app, and the one that reaches the tracker. Without them it cannot prove through an MCP tool or read a ticket through one. The instruction files of your client are still loaded.

There is no cost cap. `tools/record-run-cost.py` records the cost of a run from its log.

## Installing and running

```bash
./install.sh --scope project --into ~/projects/my-app --with-agents
```

`--with-agents` is off by default. `install.sh --help` lists the clients; the roles are written in the format of Claude Code, Codex and Gemini CLI.

Start the Orchestrator as the main agent of the session, so that it can start the other roles. In Claude Code:

```bash
claude --agent orchestrator
```

## Risks and open points

- No technical restriction of rights: a role could modify what its instruction forbids.
- On a change judged not risky, nobody but the session that wrote it reviews the diff.
- The second review, of a fix made after a `GO`, is a new rule: no run has tried it yet.
- The roles you start yourself work from what you give them: a prompt, a ticket or a file. Their text was changed for that after the trials. Only the Reviewer has been run since: started alone on two small branches with a planted defect, it found the branch, numbered its report, found the defect and refused a stale proof. No run has tried the others yet, nor an Orchestrator starting the new Reviewer.
- No run follows an open merge request unless you ask for the Shepherd.
- The Orchestrator keeps no metrics and asks no cost question during a run.
- Measured on two small projects, one model, one or two runs each: see [end-to-end-trial.md](end-to-end-trial.md).
- `--lean`, models and efforts per role exist for Claude Code only.
