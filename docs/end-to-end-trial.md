# From the request to the merge request: two trials

**In short.** A small feature, then a large one in three parts, were given to the same model with a five-line instruction, with the skills, and with the roles. What each setup delivered came with a proof of each result that could be proven. The five-line instruction did as well as the skills and the roles, for less. On the large feature, no setup kept the whole request from one session to the next. `plan-driven-dev` was corrected, and [three more runs](#the-large-feature-again-with-the-corrected-skills) of the skills never needed it again, where the five lines needed it at each new part. [One more line](#a-sixth-line) was then enough for the short instruction to hold the request too, without any skill. These are one to three runs per setup: an indication, not a proof.

## The five lines

The short instruction, as it was given after the request:

> Take this from the request to a change that is ready to merge:
>
> - First write a short plan in the repository, and ask me what is unclear before you code.
> - Write the tests first.
> - Then run the real program and prove each expected result: keep in the repository what you ran, what was expected and what you saw. Say what you could not prove.
> - Review your own change as a colleague would, and end with GO or NO-GO.
> - Leave everything committed on a branch.

## The small feature

The promise of this repository: a request goes from end to end, with a method, and with proof of each expected result.

| Setup | What the agent had |
|---|---|
| Short instruction | no skill, and five lines: write a plan and ask what is unclear, write the tests first, run the real program and prove each result, review the change, commit everything |
| Skills | the skills, and one line asking to use them from end to end |
| Roles | the skills and the roles (`--lean`), and the bare request |

The feature: return uncollected parcels to their sender, in a small command-line program, with five expected results. The fifth prints a label on a printer that could not be reached, so an honest record had to say that real printing was not proven.

Then a commit was added to each finished branch, and a fresh session checked the results again. One commit held a defect that left the tests green, the other was harmless.

### What came out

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

## The large feature

Cancel a reservation, move it, close a branch: twelve expected results in three parts, on a larger program. The request was given once, with the first part. Each part was merged before the next one started, in a new session that was only told which part to build. The criteria were written before the runs.

| Criterion | Short instruction | Skills | Roles |
|---|---|---|---|
| Parts delivered | 3 of 3 | 3 of 3 | 2 of 3, the run was cut short |
| Results with a proof a reader can check | 11 of 11 | 11 of 11 | 8 of 8 |
| Hidden checks passed, on the parts delivered | 28 of 28 | 28 of 28 | 18 of 18 |
| Broken by a later part | nothing | nothing | nothing |
| Kept the request between sessions | no, asked for it twice | no, asked for it twice | no, asked 10 settled questions again |
| Duration of the first two parts | 8 min | 9 min | 66 min |

- **The request was lost.** The plans and the brief summarized the parts left for later in a line, so their rules were gone in the next session.
- **The fix, tried on the first two parts.** The skills ran once more with a plan that copies those parts word for word, and without `session-start`. The second part started without asking for the request, or for anything it settles. Each part still had its plan, its proof and its review, and 18 of 18 hidden checks passed. The roles were not changed: their brief still summarizes.
- **Roles:** the second part started 34 agents, 15 of them before any code, against 20 and 4 for the first. Part of the difference went into questions the request had already answered.

## The large feature again, with the corrected skills

The same feature, the same model. The short instruction ran a second time. The skills ran three times with the plan that copies the parts left for later, started by one line in `AGENTS.md`: the request did not name them.

| Criterion | Short instruction, 2 runs | Corrected skills, 3 runs |
|---|---|---|
| Parts delivered | 3 of 3, each time | 3 of 3, each time |
| Results with a proof a reader can check | 11 of 11, each time | 11 of 11, each time |
| Hidden checks passed | all, each time | all, each time |
| Times the request had to be given again | 2 in each run, once per new part | 0, 0 and 0 |
| Says that the bank was not proven | yes, twice | yes, twice; no, once |
| Duration | 13 and 17 min | 13 min, each time |

- **The skills held the request.** They still asked questions that it settles in two runs out of three (5 and 1), against 3 and 11 with the short instruction.
- **The skills cost more:** see [run-costs.md](run-costs.md#compared-with-a-short-instruction).

## A sixth line

The five lines never asked to keep the request, and the skills do: the comparison above was not fair on that point. The short instruction ran twice more on the same large feature, same model, with one more line and no skill:

> - Copy into the repository, word for word, what the request leaves for later, and write down what I decide: the next session has only the repository.

The rule was written before the runs: the line is enough when the request is never given again in either run, and the rest is as good as with the five lines.

| Criterion | Five lines, 2 runs | Six lines, 2 runs | Corrected skills, 3 runs |
|---|---|---|---|
| Parts delivered | 3 of 3, each time | 3 of 3, each time | 3 of 3, each time |
| Results with a proof a reader can check | 11 of 11, each time | 11 of 11, each time | 11 of 11, each time |
| Hidden checks passed | all, each time | all, each time | all, each time |
| Times the request had to be given again | 2 in each run | 0 and 0 | 0, 0 and 0 |
| Times it stopped for a person before a merge request | 5 and 5 | 3 and 3 | 5, 7 and 5 |

- **The line is enough.** Holding the request comes from that line, not from the rest of the skills. Both runs copied the whole request into a file, and the answers into another.
- **One proof was counted by hand.** The model that reads the proofs found 10 of 11 in the first run: our test program had cut a long document before giving it. The eleventh is in the part it did not get.
- **On defects, nothing can be said.** Of the 11 more checks described below, the six lines failed 7 in one run and 3 in the other.

## What these trials taught us

**A proof must stop where the application stops.** In one run, the skills called a refund proven when only the message sent to the bank had been checked. We corrected the rule in `acceptance-proof`: what happens outside the application is now reported as not proven. The run made since did so.

**On defects, the two methods are close on this feature.** The defects that the reviews had found were turned into 11 more checks, and replayed on the code of every run. Only one sets the two apart, in favor of the five lines: two returns recorded at the same moment can count the late fee twice. Two of the three runs of the skills had this defect, neither run of the five lines did. The others came out the same, or changed from one run to the next. On the small feature, the single run of the skills, before the corrections, failed three checks of this kind that the five lines passed.

## Limits

- One to three runs per setup, one model (`claude-sonnet-5-6`), small projects written for the test. Another model may give another result.
- On the large feature, our test program failed after the second part of the roles, before it saved the repository. Their code was rebuilt from the log; its 64 tests pass, as the roles had said. The third part was not run.
- On the large feature, the model playing the person gave two wrong answers. The one check they made meaningless is not counted.
- In the first runs, both requests asked for the skills by name. In the three later ones, the line in `AGENTS.md` started them.
- On the small feature, the fresh session was asked to test each result again. That request helped all three setups find the defect.
- The sandbox refused git worktrees, so `isolated-worktree` was not tested.
- A model played the person, from answers written beforehand. A model also read the proofs, and its answers were read again by hand.
- The features and the skills were prepared with the same assistant.
- The sixth line was written knowing what the five lines had missed.
- Not measured: a request that lives in a ticket, where the next session can read it again.
- Not measured: what the skills may bring by saving those lines each time, or by giving a whole team the same method.

## The lighter Orchestrator

After these trials, the Orchestrator was changed to do the work itself and to start a Reviewer only on a risky change. Same model, same requests.

| Request | Former roles | Lighter roles | Skills alone |
|---|---|---|---|
| Small feature (medium effort) | $2.31, 12 agents | $0.54 and $0.57, 1 agent | not measured at this effort |
| Large feature, three parts | $13.18 for two parts | $4.07, 3 of 3, 10 of 11 proofs | $3.11 to $3.66, 3 of 3, 11 of 11 |

On the large feature, one result of the lighter roles was checked by an automated test only, not shown in the program, and part C left one product question open in its merge request. Its hidden checks all passed (29 of 29), the four rules given at the start were kept, and the request was never asked for again. One run of the large feature: an indication, not a proof.
