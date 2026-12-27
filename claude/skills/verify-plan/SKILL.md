---
name: verify-plan
description: Attack a ticket, epic or written plan before anyone builds it: premises, approach, gaps, sequencing. Never edits the thing reviewed. Use for /verify-plan <ticket, epic or doc>.
engine: review
params: {mode: plan, intensity: light, target: ticket-epic-or-doc}
---
## When
A plan or epic written by someone else, or a `plan-*` output you want challenged on its own. Judging code is `verify-change`. Writing the plan is a `plan-*` skill; every plan skill already runs a premise attack.

## Inputs
A ticket key, epic, design note or document.

## Differs
- Rounds follow `engines/review.md` "Round shapes".
- A full plan also gets the `cut` and `cold-build` runs from `engines/plan.md` step 7.
- Never modifies a ticket, epic or doc under review; the report is a local draft.
- Read `engines/write.md` before writing the report; check it against `## Rules`.
- Checks `plan.md` is at most 120 lines and `plan.agent.md` has a file:line reference for every edit.
- Stops early and says so first when `premise-attacker` finds the plan resting on something untrue.

## Output
Checks both plan files and the PDF. Engine report for `plan` per `templates/review.md`: the call, wrong premises, per-ticket verdicts, what is missing, sequencing, the dissenting case.
