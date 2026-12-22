# Mandate

Review the change on the current branch of `<path>`: everything in `git diff <base>...HEAD`.

What the change is meant to do is in <the issue, spec or description, with paths>.

## What the council must produce

One review that every member stands behind. This is a closed outcome: where talking does not settle a point, the position most members hold goes in and each other member's dissent is recorded beside it; with no majority, each position goes in, in its holder's words. A defect that a member reproduced is never dropped by majority: if the others do not accept it, it goes in the review marked as a dissent, with its reproduction.

The review says, for the author of the change:

- **Defects**: behaviour that is wrong, each with a way to reproduce it.
- **Cases left uncovered** that real use reaches and the change should handle.
- **Cases covered that it should not cover**: handling that complicates the code for inputs nothing produces.
- **Code that can be simpler** and do the same.
- **Tests that add nothing**, and tests that are missing.
- Anything else the author must change before this merges.

For each point: where it is, what to change, and whether it must change before merging or can follow later. Then one verdict: approve, or request changes.

The review states which of the project's checks were run, by whom, with what result, and which were not run.

The review also lists what the council considered and dropped, with the reason, so the author is not asked the same thing twice.

Your opening position is your own complete review, written alone, in your work folder.

## Where you work

- The repository is `<path>`. <How to start an environment, run tests and lint, or the file that says it.>
- Run the code. A defect you report must be one you reproduced.
- Run the project's checks on this change, or say which you did not run and why.
- Leave every tracked file of the repository unchanged. Probe scripts and outputs go in your work folder.
