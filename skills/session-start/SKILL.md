---
name: session-start
description: >
  Reminds the agent of the entry points and the chaining order of the skills.
  Use when the project's instructions or a session callback ask for
  session-start, or when the user asks "which skill do I use", "where do I
  start" or "what is the order". Not for a session that asked for nothing of
  the kind, and not for a role, which already has its own instructions.
---

# session-start

The reminder that opens a session. The entry points and the chaining order below are the whole of it. This skill writes nothing and starts no other skill on its own.

## Announce

Say in one line, in the language of the project, that `session-start` applies. Then go on with the request.

A project turns the reminder on with a block in `AGENTS.md`, or a session callback prints it. With neither, nothing is missing: the skill waits until someone asks for it.

## Entry points

Invoked by a request:

| Skill | When |
|---|---|
| `product-strategy` | what to build: framing, research, vision, roadmap, story map, backlog, PRD |
| `ux-redesign` | redesign a journey from the live product |
| `codebase-cartographer` | document the project |
| `codebase-harness` | set up the guardrails |
| `plan-driven-dev` | implement or fix |
| `acceptance-proof` | prove a behavior in the running app |
| `premerge-review` | review a branch before merge |
| `merge-follow-through` | open the merge request after a GO, then follow it |
| `systematic-debugging` | find a root cause, and do not fix it here |
| `ai-code-remediation` | cold audit of a codebase |
| `code-assimilation-quiz` | quiz on a diff. Explicit request only, never on your own |

Loaded by another skill:

| Skill | Loaded by |
|---|---|
| `behavior-driven-testing` | `plan-driven-dev`, `ai-code-remediation` |
| `ddd-advisor` | `ai-code-remediation` |
| `isolated-worktree` | `plan-driven-dev`, before the TDD loop; cleanup after the merge |
| `clarify-with-choices` | the skills that ask a multiple-choice question |

## Chaining order

Tool a project once, then take each feature through the same gate:

```
codebase-cartographer → codebase-harness
plan-driven-dev → acceptance-proof → premerge-review
```

`acceptance-proof` runs when the feature has a behavior someone can observe. `merge-follow-through` comes after `premerge-review`, and only when the verdict is GO.

The other orders:

- A bug: `systematic-debugging`, then `plan-driven-dev`, then `acceptance-proof`, then `premerge-review`. The diagnosis does not fix.
- A codebase you did not write: `ai-code-remediation`, then `codebase-cartographer` when documentation is a finding, then `plan-driven-dev`, and `codebase-harness` last.
- A healthy project with no guardrails: `codebase-cartographer`, then `codebase-harness`.
- Tests that prove nothing: `behavior-driven-testing`, then block D of `codebase-harness`.

`code-assimilation-quiz` stays out of every order above. It runs only when the person asks.

## Stop

The reminder is the work of this skill. Pick the next skill from the request, not from this list, and announce that skill before applying it.
