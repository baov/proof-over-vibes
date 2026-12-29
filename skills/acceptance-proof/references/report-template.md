# Report template

The structure stays as below; headings and content go in the target project's language. The verdict comes first and the TL;DR next, so the reader knows the outcome before the detail.

```markdown
# Acceptance proof - <feature>
**Verdict: GO | NO-GO**

## Summary
<Two to four lines: what was run, how many criteria are PROVEN / DISPROVEN / UNPROVEN, what the reader has to decide, and any result outside the app that is not proven.>

## Environment
- Application: <address or command> | version or commit: <id>
- Long proofs: <criterion> ran on <commit>, <duration> (or: none)
- Surface: <web | mobile | desktop | CLI | API>
- Test data: <what was created for the run>
- Criteria source: <brief | test cases | stated by the user>

## Criteria
| # | Criterion | Proof mark | Evidence |
|---|-----------|------------|----------|
| C1 | <Given / When / Then> | PROVEN | `screenshots/01-c1-after-add.png` |
| C2 | <Given / When / Then> | DISPROVEN | `screenshots/02-c2-after-remove.png` |
| C3 | <Given / When / Then> | UNPROVEN - <reason> | - |

## Measures
<only when a criterion is a measure; otherwise drop the section>
| Criterion | Threshold | Previous (commit) | This run (commit) | Same conditions |
|---|---|---|---|---|
| <id> | <value> | <value> [<interval>] (<commit>), or "first measure" | <value> [<interval>] (<commit>) | <yes, or what differs> |

## Raw log
- C1 step 1: expected <X> | observed <Y> | `01-c1-start.png`
- C1 step 2: expected <X> | observed <Y> | `02-c1-after-add.png`
- C2 step 2: expected <X> | observed <Y> | `03-c2-after-remove.png`

## Checks not performed
- <criterion or surface left out, and why> (or: none)
- Not proven: <result that happens outside the app>; observed only: <what the app handed over>
- Not proven: <secondary mode or fallback production can reach>; observed only: <format, exit code>

## Other observations
- <something seen while running that no criterion covers (a broken area, a stray warning), stated as seen and not diagnosed> (or: none)

## Hand-off
- DISPROVEN: <criterion> -> `systematic-debugging`, symptom = the raw log line above
- UNPROVEN: <criterion> -> what is needed to reach the state

## Blocked
<only when the attempts on a criterion are spent, or its constraint is out of scope; otherwise drop the section>
- Criterion: <id> — expected <threshold>
- Attempts: <change> -> <measured>, one line each
- Bottleneck: <what holds it back and the measurement that shows it, or "not identified">
- Options: <two or three>

## Replay
1. <how to start the app and load the test data>
2. <steps of C1>
3. <steps of C2>
Automated version, if any: `<script file in this folder>`
```

A short run needs no diagram. When a feature has a flow worth seeing (several screens, a sequence of calls), add a Mermaid diagram of it under the Environment section, labeled in the project's language.
