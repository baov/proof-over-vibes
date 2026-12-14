---
name: session-start
description: >
  At the start of every session, before any other work, apply this skill.
  It reminds the agent of the entry points and the chaining order: tool a
  project once (codebase-cartographer, then codebase-harness), then on each
  feature plan-driven-dev, acceptance-proof, and premerge-review. A bug
  starts at systematic-debugging. Use it when a session starts or resumes,
  including when no session callback ran: say that the session is in
  degraded mode, then apply the skill anyway.
---

# session-start

The reminder that opens a session. The entry points and the chaining order below are the whole of it. This skill writes nothing and starts no other skill on its own.

## Announce, then read the signal

Say, in the language of the project, that `session-start` applies.

Then look for this line in the conversation:

```
session-callback: ran
```

When the line is present, a session callback injected it. Apply the reminder.

When the line is absent, the session is in degraded mode: no session callback ran. Say so in one line, in the language of the project, and apply the reminder anyway. Degraded mode is not a reason to skip it. The skill description and, on a project install, the block in `AGENTS.md` are what loaded you.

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
| `systematic-debugging` | find a root cause, and do not fix it here |
| `ai-code-remediation` | cold audit of a codebase |
| `code-assimilation-quiz` | quiz on a diff. Explicit request only, never on your own |

Loaded by another skill:

| Skill | Loaded by |
|---|---|
| `behavior-driven-testing` | `plan-driven-dev`, `ai-code-remediation` |
| `ddd-advisor` | `ai-code-remediation` |
| `clarify-with-choices` | the skills that ask a multiple-choice question |

## Chaining order

Tool a project once, then take each feature through the same gate:

```
codebase-cartographer → codebase-harness
plan-driven-dev → acceptance-proof → premerge-review
```

`acceptance-proof` runs when the feature has a behavior someone can observe.

The other orders:

- A bug: `systematic-debugging`, then `plan-driven-dev`, then `acceptance-proof`, then `premerge-review`. The diagnosis does not fix.
- A codebase you did not write: `ai-code-remediation`, then `codebase-cartographer` when documentation is a finding, then `plan-driven-dev`, and `codebase-harness` last.
- A healthy project with no guardrails: `codebase-cartographer`, then `codebase-harness`.
- Tests that prove nothing: `behavior-driven-testing`, then block D of `codebase-harness`.

`code-assimilation-quiz` stays out of every order above. It runs only when the person asks.

## Stop

The reminder is the work of this skill. Pick the next skill from the request, not from this list, and announce that skill before applying it.
