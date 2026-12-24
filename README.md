# POV — Proof Over Vibes

> Agent skills for software development: documented, enforced, reviewed — not guessed.

Software development skills for AI agents — a disciplined workflow, mechanical enforcement, defect-oriented review.

Skills that chain together: documentation feeds the invariants, the invariants constrain the implementation, the implementation clears the gauntlet before the review. An optional layer of roles chains them for you, calling on a person only where a decision is needed.

Conformant to the [Agent Skills specification](https://agentskills.io/specification), so they load natively — with their description-based triggering — in Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, Amp, OpenCode and every other conformant client.

## Contents

**Entry points** — triggered by a user request.

| Skill | Role | Produces |
|---|---|---|
| [`product-strategy`](skills/product-strategy) | Market watch, vision, roadmap, story map, prioritized backlog of epics and features, PRD of a chosen feature | `docs/product/` |
| [`ux-redesign`](skills/ux-redesign) | Redesign of a product's experience from an inspection of the live product: diagnosis, three art directions, journey, text wireframes, microcopy, priorities | a design document in `.plans/` |
| [`codebase-cartographer`](skills/codebase-cartographer) | Maps a project into business + technical documentation (glossary, features, test-cases, ADRs) | `docs/`, a section in `AGENTS.md` |
| [`codebase-harness`](skills/codebase-harness) | The enforcement layer: executable invariants, test-case bridge, mutation testing, doc-gardening | `tools/harness/`, `docs/technical/invariants.md`, a CI workflow running the gauntlet |
| [`plan-driven-dev`](skills/plan-driven-dev) | Implementation workflow: validated plan sliced at the merge-request cap (aim 200, cap 400), behavior-driven TDD, invariants inside the loop | `.plans/` |
| [`acceptance-proof`](skills/acceptance-proof) | Proves each acceptance criterion in the running app: screenshots or captured output as evidence, a proof mark per criterion, GO/NO-GO verdict | `.proofs/` |
| [`premerge-review`](skills/premerge-review) | Pre-merge review: mechanical gauntlet, then four angles, GO/NO-GO verdict | `.reviews/` |
| [`merge-follow-through`](skills/merge-follow-through) | After a GO, opens the merge request and follows it: failing checks, conflicts and review comments, sorted into a fix, a question or a declined comment (an argued refusal) | `.shepherd/` |
| [`systematic-debugging`](skills/systematic-debugging) | Diagnosis down to a proven root cause — no fix | — |
| [`ai-code-remediation`](skills/ai-code-remediation) | Cold audit of an AI-generated codebase, eight symptoms, Mikado plan | `.audit/` |
| [`code-assimilation-quiz`](skills/code-assimilation-quiz) | An assimilation quiz on the diff — learning, not review. **Never automatic** | — |
| [`session-start`](skills/session-start) | On request, or at the start of a session where the project turned it on: the entry points and the chaining order | nothing (a reminder) |

**Supporting skills** — loaded by another skill, rarely requested directly.

| Skill | Role | Loaded by |
|---|---|---|
| [`behavior-driven-testing`](skills/behavior-driven-testing) | Test doctrine: behaviors rather than classes | `plan-driven-dev`, `ai-code-remediation` |
| [`ddd-advisor`](skills/ddd-advisor) | Domain-Driven Design audit and guidance | `ai-code-remediation` |
| [`clarify-with-choices`](skills/clarify-with-choices) | Multiple-choice validation doctrine, and its degraded mode per host agent | `acceptance-proof`, `codebase-cartographer`, `codebase-harness`, `ddd-advisor`, `plan-driven-dev`, `product-strategy`, `merge-follow-through` |
| [`isolated-worktree`](skills/isolated-worktree) | Dedicated branch in a worktree before implementation; the baseline script checks a clean tree and a green start, and removes the worktree after the merge | `plan-driven-dev` |

## How to chain them

The nominal case — a feature on an already-tooled project:

```
codebase-cartographer → codebase-harness      (once, to tool the project)
plan-driven-dev → acceptance-proof → premerge-review → merge-follow-through   (on every feature with a visible behavior; the last only on a GO)
```

The other cases (a production bug, a vibe-coded codebase, hollow tests…), how artifacts circulate between skills, and the common chaining mistakes are in **[workflows.md](workflows.md)**.

## Roles: an optional layer

The skills work on their own, chained by you or by your agent as above. If you want the chain to run without a human in the loop, an optional layer of roles sits on top: one file each in [`agents/`](agents) — Orchestrator, Product Owner, Planner, Developer, QA, Reviewer and the others — most of them loading the skills that fit their job. A request goes in, a ticket or a prompt, a merge request comes out, and a person is called on escalation, and to merge where the project has no CI.

The roles name no model and no reasoning effort: they inherit your session's, so the organization works with any model. Flows, governance, the iteration loop, the open risks: **[docs/agent-organization.md](docs/agent-organization.md)**.

To watch the roles work, [`tools/office/`](tools/office) draws a run live on an isometric office floor: `python3 tools/office/serve.py`.

## Installation

Installing runs no model: the script only puts files in place. Using the skills adds some tokens to your sessions. The agent roles (`--with-agents`) are optional and use far more, because several agents work on each request. Start with the skills alone.

```bash
./install.sh                    # for you, on this machine
./install.sh --scope project --into ~/projects/my-app
```

The script lays down symlinks — repository updates are picked up without reinstalling. `--copy` produces independent copies, `--help` details the options.

`--with-session-start` is off by default and needs `--scope project`. It writes a marked block at the top of the project's `AGENTS.md`: at the start of every session, apply `session-start`. Running the script again with it replaces that block and leaves the rest of the file. For Claude Code it also makes sure `CLAUDE.md` imports `AGENTS.md`; a `CLAUDE.md` that is a link to `AGENTS.md` is left alone.

`--with-hooks` is off by default too. It adds a SessionStart callback for Claude Code (`.claude/settings.json`, matcher `startup|resume|clear|compact`) and for Codex (`.codex/hooks.json`). The callback tells the agent to apply `session-start`; the chain itself stays in the skill. The Codex callback stays inert until you trust it in the client. The other clients get no callback file. Both options need `python3`.

```bash
./install.sh --scope project --into ~/projects/my-app --with-session-start
```

To install the agent roles as well, add `--with-agents`. They are written for Claude Code (`.claude/agents/`), Codex (`.codex/agents/`, generated as TOML) and Gemini CLI (`.gemini/agents/`):

```bash
./install.sh --scope project --into ~/projects/my-app --with-agents
```

A run starts only when you ask for it, for example "run the orchestrator on this ticket". It asks you whether to go on once the request is cut into stories, and again when a story still fails after two corrections. These are instructions the roles follow, not a spending cap.

For Claude Code, two options change what a run costs. `--lean` is the one we recommend: it cost about half as much on one small story (one or two runs per setup), though equal quality is not established. It starts each role with the file and shell tools and its own skills only, instead of every tool, MCP server and skill of your session. A role then has no MCP tool unless you name it:

```bash
./install.sh --client claude --scope project --into ~/projects/my-app --with-agents --lean \
  --role-tools qa=mcp__<your-browser-server>
```

`--judge-model`, `--judge-effort`, `--other-model` and `--other-effort` give the roles that judge and the others their own model and reasoning effort; see [Models and cost](docs/agent-organization.md#models-and-cost). Roles installed with any of these options are generated files: run the script again to pick up repository updates.

Everything together, with your own values in place of the `<...>`. An effort is `low`, `medium`, `high`, `xhigh` or `max`; leave out `--role-tools` if no role needs an MCP tool:

```bash
./install.sh --client claude --scope project --into ~/projects/my-app --with-agents --lean \
  --role-tools qa=mcp__<your-browser-server> \
  --judge-model <strong-model> --judge-effort <level> \
  --other-model <lighter-model> --other-effort <level>
```

Off by default, because of what a run costs. The Codex and Gemini CLI adapters are written from their documentation and have not been run end to end: report what you find.

By hand, if you prefer: skills are folders, so just put them where the client looks for them.

| Client | User scope | Project scope |
|---|---|---|
| Codex, Cursor, Gemini CLI, Copilot, Amp, OpenCode… | `~/.agents/skills/` | `.agents/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |

`.agents/skills/` is the interoperable directory: most conformant clients look there, often ahead of their own.

**Claude (web / desktop)** — zip each skill individually and upload it under Customize > Skills:

```bash
cd skills && for d in */; do zip -r "../${d%/}.zip" "$d"; done
```

**Publishing your own copy** — `setup-repo.sh` creates a private GitHub repository and pushes the contents to it, using your existing `gh` authentication:

```bash
./setup-repo.sh [repo-name]
```

## Conventions

Every skill follows the same rules:

- **Announcement** — the skill announces itself before applying, never silently; a supporting skill loaded by another is covered by that skill's announcement
- **Validation by multiple-choice question** — structural decisions go through the user, nothing is applied unasked
- **File-backed persistence** — plans, reports and invariants live in the repository, not in the context window
- **Explicit degraded mode** — a skill works without its reference material, but says so
- **No silent auto-fix** — the harness reports; a human or an agent fixes it in a visible commit
- **English repository, project-language output** — the skills are written in English, but what they write into your project follows your project's language

## Contributing

The writing conventions — format, language, what is forbidden — are in [AGENTS.md](AGENTS.md), and the binding vocabulary is in [docs/glossary.md](docs/glossary.md).

They are checked mechanically, because a check that never runs is not a check:

```bash
python3 tools/validate-skills.py --root .
tools/check-glossary.sh
```

No dependency to install. The validator covers the specification's rules (name, the 1024-character cap on `description`, name/folder match) and flags any `SKILL.md` over 500 lines. It also checks the agent roles: a name matching the file, a one-line `description`, and no model or tracker name anywhere. The glossary check catches leftover French; the one-word-per-concept rule binds the writer and is caught in review, since its rejected synonyms are ordinary English elsewhere. Both run in pre-commit (`pre-commit install`) and in CI. `--explain` describes each rule without checking anything.
