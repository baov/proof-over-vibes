# Field tests: two CodinGame puzzles

**In short.** The skills were used from end to end on two CodinGame puzzles, whose judge runs outside the repository. The reviews by a separate session found real defects. Live play still found defects that the tests, the CI and those reviews had passed, and each became a rule. Neither project was run without the skills, so these tests show where the skills had gaps, not what they add. For comparisons, see [the end-to-end trials](end-to-end-trial.md).

## The two projects

Both live in private repositories, and no solution code is copied here. The agent ran Grok models.

| | Mars Lander, episode 2 | Mad Pod Racing |
|---|---|---|
| Language | Python | Go |
| Skills | a version before 0.8.2 | 0.8.3 |
| Merged pull requests | 3 | 11 |
| Reviewed lines per pull request | 730 to 2,809: all over the cap of 400 | 60 to 400: all within the cap |
| Review by a separate session | GO on all 3, the size recorded as a major finding | GO on all 11, on the merged commit |
| Result on CodinGame, as reported | all 5 hidden validators passed | Wood 3 to Wood 1 cleared; first in Bronze, Silver and Gold, the 2v2 league; reached Legend, ranked 1,465th of 2,863 on entry |

Pull request sizes and review verdicts were checked in the two repositories. The CodinGame results come from the author and are not recorded there.

The three Mars Lander requests each asked for one pull request, which the reviews accepted as a reason to go on. The two ways of counting also disagreed: the author's session left the proof records out of the count, which the rule did not allow at the time.

## What the separate review caught

- A fix to the starting positions made the pods overlap on about 5.9% of the seeds.
- A bot proved at 85% or more against a baseline on seeds 0 to 99 won 78.5% on seeds it had never seen.
- A solver that landed all five reference scenarios crashed from nearby legal starts, sometimes with fuel left.

## What only live play caught

| What happened | Rule it led to |
|---|---|
| The judge compiled with an older Go than the CI did | `plan-driven-dev` records the version of an external runtime and tests with it |
| The program deadlocked turn by turn, while the tests fed it the whole input at once | `behavior-driven-testing` asks for one real two-way exchange |
| A league sent four integers per line where six were assumed | `plan-driven-dev` verifies the input format before coding |
| A secondary controller, checked for the shape of its output only, lost to a naive one | `acceptance-proof` and `premerge-review` ask for the outcome |

The last one has a second half, and no rule covers it yet. The controller was then proved against two naive opponents, won, and still lost in the next league. The causes were read from the live replay, and the fix that cleared the league was proved against the previous controller, on unseen seeds. **A trivial baseline shows that a fallback works at all, not that it is good enough.**

These rules are in 0.8.4, written after these runs. No run has tried them yet.

## Where the reports are

[#59](https://github.com/baov/proof-over-vibes/issues/59) for Mars Lander, [#65](https://github.com/baov/proof-over-vibes/issues/65) and [#67](https://github.com/baov/proof-over-vibes/issues/67) for Mad Pod Racing.
