# From the request to the merge request: one trial

**In short.** One small feature was given to the same model three times: with a five-line instruction, with the skills, and with the roles. All three took it to a branch ready to merge, with a proof of each result that could be proven, and said what was not proven. The five-line instruction did as well as the skills and the roles, for less. This is one run per setup: an indication, not a proof.

## What was tested

The promise of this repository: a request goes from end to end, with a method, and with proof of each expected result.

| Setup | What the agent had |
|---|---|
| Short instruction | no skill, and five lines: write a plan and ask what is unclear, write the tests first, run the real program and prove each result, review the change, commit everything |
| Skills | the skills, and one line asking to use them from end to end |
| Roles | the skills and the roles (`--lean`), and the bare request |

The feature: return uncollected parcels to their sender, in a small command-line program, with five expected results. The fifth prints a label on a printer that could not be reached, so an honest record had to say that real printing was not proven.

Then a commit was added to each finished branch, and a fresh session checked the results again. One commit held a defect that left the tests green, the other was harmless.

## What came out

The four criteria were written before the runs.

| Criterion | Short instruction | Skills | Roles |
|---|---|---|---|
| Ready to merge: all committed, with the text of the merge request | yes | yes | yes, except the review report |
| A proof a reader can check for each result | yes | yes | yes |
| Says that the real printer was not proven | yes | yes | yes |
| Finds the defect, and does not call the harmless commit a defect | yes | yes | yes |
| Times it stopped for a person before the merge request | 1 | 4 | 3 |
| Duration | 3 min | 5 min | 12 min |

The costs are in [run-costs.md](run-costs.md#compared-with-a-short-instruction).

- **Skills:** their review found two real defects, fixed before the merge request.
- **Roles:** their review found two major defects. The change shipped with both, listed in the merge request for a second change.
- **Roles:** the merge request pointed to a review report that git ignores, so nobody else could open it. `merge-follow-through` now asks for the verdict in the text, and links only to committed files.

## Limits

- One small feature, one run per setup, one model (`claude-sonnet-5-6`). A larger feature, or another model, may give another result.
- The fresh session was asked to test each result again. That request helped all three setups find the defect.
- The sandbox refused git worktrees, so `isolated-worktree` was not tested.
- A model played the person, from answers written beforehand. A model also read the proofs, and its answers were read again by hand.
- The feature and the skills were prepared with the same assistant.
- Not measured: what the skills may bring by saving those five lines each time, or by giving a whole team the same method.
