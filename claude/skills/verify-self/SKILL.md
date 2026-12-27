---
name: verify-self
description: Review your own built work with fresh reviewers, fix everything, cut comments, describe the change, push through the gate and babysit it green. Use on each wave's diff before its push (`engines/build.md` step 6). Posts only a fix plan's replies.
engine: review
params: {mode: self, intensity: medium, target: branch}
---
## When
After a wave's nodes are done, before its push. Someone else's change is `verify-change`; an epic is `verify-change`; other people's comments are `verify-comments`. It never expands scope: it fixes findings and proves acceptance.

## Inputs
The branch, and the design note or ticket it implements. Without a ticket it stops after the report.

## Differs
Read `engines/write.md` before writing.
- Rounds follow `engines/review.md` "Round shapes": `medium` unless the owner says otherwise; the level follows the `self` rule in `engines/review.md` "Params".
- Simplicity: `engines/review.md` "Simplicity".
- Fixes: grouped by edited file, one builder per group (`engines/build.md` "The graph").
- Pushing and CI: `engines/ship.md`. Description: `change-write`; diagrams as it asks.

- Fix plan: after a successful push, the agent that pushed posts each drafted reply with the reply verb in `engines/ship.md` and resolves only fixed threads, one at a time, never one an author is still discussing. No second OK.

- Verdict: after the last fix commit and before the Pass line, run `claim-prover` in whole-change mode with `model: sonnet` and wait (its haiku default is for named claims, not driving a stack); it writes `verify-verdict` at HEAD, and any later commit makes it stale. A FAIL goes back to the builder.
- Pass: with no open Blocker or Should-fix, write `git rev-parse HEAD` to `$(git rev-parse --git-dir)/verify-self-pass` before the push; the push guard denies a first push or an MR open without it at HEAD. The MR stays draft; the lead marks it ready.

## Output
Engine report shape for `self` per `templates/review.md`, then the three lines for the owner. `/reflect` once if a procedure repeated or a correction came twice.
