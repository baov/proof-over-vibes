# What runs of the roles cost

Costs measured on our own runs, on small sandbox projects. They depend on the request, the model and the project: read them as an order of magnitude. The skills alone were measured on two features, [below](#compared-with-a-short-instruction).

## Summary

<!-- summary: written by tools/record-run-cost.py -->
- first story of a feature, full path to the merge request, `lean`: 1 finished, median $7.28, from $7.28 to $7.28
- first story of a feature, full path to the merge request, `lean, stronger judges`: 2 finished, median $3.11, from $2.93 to $3.29
- large feature, part A of three, `lean`: 1 finished, median $5.27, from $5.27 to $5.27
- large feature, part A of three, `lean, lighter Orchestrator`: 1 finished, median $1.15, from $1.15 to $1.15
- large feature, part B of three, `lean`: 1 finished, median $7.91, from $7.91 to $7.91
- large feature, part B of three, `lean, lighter Orchestrator`: 1 finished, median $1.60, from $1.60 to $1.60
- large feature, part C of three, `lean, lighter Orchestrator`: 1 finished, median $1.32, from $1.32 to $1.32
- review of a small branch, proof up to date, `lean, Reviewer alone`: 1 finished, median $0.18, from $0.18 to $0.18
- small feature, return uncollected parcels, `lean`: 1 finished, median $2.80, from $2.80 to $2.80
- small feature, return uncollected parcels, `lean, lighter Orchestrator, medium effort`: 2 finished, median $0.55, from $0.54 to $0.57
- small feature, return uncollected parcels, `lean, medium effort`: 1 finished, median $2.31, from $2.31 to $2.31
- small story, empty a cart, `default`: 1 finished, median $1.87, from $1.87 to $1.87
- small story, empty a cart, `lean`: 2 finished, median $0.89, from $0.83 to $0.95
- small story, empty a cart, `lean, stronger judges`: 1 finished, median $1.42, from $1.42 to $1.42
<!-- /summary -->

## Runs

`finished` went through to the last role; `paused` waits for an answer; `stopped` was cut short. Only finished runs enter the summary.

| Date | Request | Setup | Outcome | Cost | Tokens | Model |
|---|---|---|---|---|---|---|
| before 2026-12-23 | small story, empty a cart | default | finished | $1.87 | 5.8M | mid-sized |
| before 2026-12-23 | small story, empty a cart | lean | finished | $0.83 | 1.5M to 1.6M | mid-sized |
| before 2026-12-23 | small story, empty a cart | lean | finished | $0.95 | 1.5M to 1.6M | mid-sized |
| before 2026-12-23 | small story, empty a cart | lean, stronger judges | finished | $1.42 | 2.0M | mid-sized and stronger |
| before 2026-12-23 | redesign of a one-page shop, up to the example map | unknown | stopped | $22.69 | unknown | unknown |
| 2026-12-24 | feature cut into one story, delegated, up to the plan | lean | stopped | $1.40 | 1.0M | claude-opus-5-5 |
| 2026-12-24 | first story of a feature, full path to the merge request | lean | finished | $7.28 | 8.4M | claude-opus-5-5 |
| 2026-12-24 | first story of a feature, full path to the merge request | lean, stronger judges | finished | $2.93 | 3.3M | claude-opus-5-5, claude-sonnet-5-6 |
| 2026-12-24 | first story of a feature, full path to the merge request | lean, stronger judges | finished | $3.29 | 4.7M | claude-opus-5-6, claude-sonnet-5-6 |
| 2026-12-24 | small feature, return uncollected parcels | lean | finished | $2.80 | 3.6M | claude-sonnet-5-6 |
| 2026-12-25 | large feature, part A of three | lean | finished | $5.27 | 7.9M | claude-sonnet-5-6 |
| 2026-12-25 | large feature, part B of three | lean | finished | $7.91 | 13.5M | claude-sonnet-5-6 |
| 2026-12-26 | small feature, return uncollected parcels | lean, medium effort | finished | $2.31 | 3.4M | claude-haiku-5-5, claude-sonnet-5-6 |
| 2026-12-26 | small feature, return uncollected parcels | lean, lighter Orchestrator, medium effort | finished | $0.54 | 0.6M | claude-sonnet-5-6 |
| 2026-12-26 | small feature, return uncollected parcels | lean, lighter Orchestrator, medium effort | finished | $0.57 | 0.6M | claude-sonnet-5-6 |
| 2026-12-26 | large feature, part A of three | lean, lighter Orchestrator | finished | $1.15 | 1.3M | claude-sonnet-5-6 |
| 2026-12-26 | large feature, part B of three | lean, lighter Orchestrator | finished | $1.60 | 3.1M | claude-sonnet-5-6 |
| 2026-12-26 | large feature, part C of three | lean, lighter Orchestrator | finished | $1.32 | 2.4M | claude-sonnet-5-6 |
| 2026-12-27 | review of a small branch, proof up to date | lean, Reviewer alone | finished | $0.18 | 0.1M | claude-sonnet-5-6 |
| 2026-12-27 | review of a small branch, stale proof | lean, Reviewer alone | stopped | $0.16 | 0.1M | claude-sonnet-5-6 |
<!-- rows: add one with tools/record-run-cost.py -->

## Compared with a short instruction

The same small feature, once per setup, all on `claude-sonnet-5-6`. What came out of it: [end-to-end-trial.md](end-to-end-trial.md).

| Setup | Cost | Tokens |
|---|---|---|
| Five-line instruction, no skill | $0.47 | 0.4M |
| Skills | $0.92 | 1.7M |
| Roles, `lean` | $2.80 | 3.6M |

The first two parts of the large feature of the same page, once per setup, on the same model:

| Setup | Cost | Tokens |
|---|---|---|
| Five-line instruction, no skill | $1.43 | 1.7M |
| Skills | $2.15 | 4.5M |
| Roles, `lean` | $13.18 | 21.4M |

The third part cost $0.84 with the instruction and $1.51 with the skills. The roles did not run it.

The whole large feature, all its runs, with the skills [as corrected since](end-to-end-trial.md#the-large-feature-again-with-the-corrected-skills):

| Setup | Cost of each run | Tokens |
|---|---|---|
| Five-line instruction, no skill | $2.27, $2.74 | 2.9M, 3.7M |
| [Six-line instruction](end-to-end-trial.md#a-sixth-line), no skill | $2.12, $2.45 | 2.1M, 3.2M |
| Corrected skills | $3.24, $3.16, $3.11 | 6.5M, 5.8M, 5.8M |

## Limits

- One to three runs per request and setup: too few to compare them firmly.
- The first story of a feature also pays for the story cut, the architecture and the example map; later stories should cost less, which is not measured.
- On the small story, every finished run ended on a `GO` from QA and from the Reviewer, but the `lean` runs added fewer tests (5, against 9 on the default install) and recorded no decision. Equal quality is not established.
- On the first story of a feature, the two `lean, stronger judges` runs also came after a fix that stopped QA and the Reviewer from running again on unchanged code, and decisions were delegated earlier: the saving is not due to the models alone. The three runs did not build exactly the same story.
- A rounding defect was planted in copies of those three changes, with the tests edited to stay green. QA found it all three times (twice on the mid-sized model), and so did the Reviewer on the two copies it was given. One easy defect, in a commit of its own: it does not establish equal quality either.

## Add a run

After a real run, record it from its log:

```bash
python3 tools/record-run-cost.py run.jsonl --request "small story" --setup lean --outcome finished
```

`python3 tools/record-run-cost.py --help` shows how to get the log. A run in an interactive session leaves no such log and is not recorded.
