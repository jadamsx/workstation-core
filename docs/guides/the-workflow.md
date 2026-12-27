# The workflow

Work goes plan, build, review, ship. Each stage has one engine, and each skill is a thin entry point to one of them. [Engines](../reference/engines.md) has the parameters.

In a [herdr space](herdr-spaces.md) the lead plans and answers questions, and the work tab owns the plan, builds, reviews and babysits. Roles: `claude/templates/lead-brief.md` and `manager-brief.md`. Without herdr, one session does every step.

## Plan

A plan is a node table: for each node the agent, discipline, files it owns, wave, intensity, reviewer and one acceptance sentence. The plan engine writes it, a plan review attacks it, and you approve it. Intensity (`light`, `medium`, `intense`, default `medium`) only informs the plan. Each wave gets one plan-match check and one `/verify-self` self review.

| Skill | Use it for |
| --- | --- |
| `plan-task` | A bounded change with a known shape |
| `plan-bug` | One defect: reproduce first, find the root cause and every caller |
| `plan-spike` | A time-boxed question |
| `plan-story` | One story that touches several files or an interface |
| `plan-epic` | A whole epic: premise attack, flow diagram, ticket table |
| `plan-fix` | The response to human review comments on your change |
| `verify-plan` | An attack on a ticket or plan someone else wrote |

## Build

`build` takes an approved plan and runs its nodes in worktrees, ready node by ready node. `builder` edits, one plan-match check per wave compares the diff with each node's acceptance line, and the discipline a node names (tdd, refactor, migration and others) sets how it proves the node done. A last gate runs the whole suite once, then each stated behaviour is run against the real thing, and each wave gets one `/verify-self` self review.

## Review

| Skill | Reviews | Posts |
| --- | --- | --- |
| `verify-self` | Your own branch, then fixes it | Nothing |
| `verify-change` | Someone else's change, or every change of an epic and the seams | Findings, after your OK |
| `verify-comments` | Other people's review comments on your change | Nothing |
| `verify-plan` | A plan or ticket, before it is built | Nothing |

`verify-change` is `light` by default. Say `medium` for a fix-check round after the fixes, `intense` for the multi-agent review, `epic` for an epic and `recheck` after the author pushes fixes. A finding is proved by a rerun or a quoted line, and only what survives is shown.

## Ship

`change-write` and `ticket-write` write the description from the repo's template. `babysit` watches the pipeline after the push, fixes valid failures and valid automated comments, and stops at green. It never merges or approves. See [automated reviewers](automated-reviewers.md).

## Around the edges

`notes-write` saves to your notes vault as a refactor of the existing note. `handoff` carries a session across a full context. `reflect` mines a session for reusable procedures and proposes updates without applying them. `debt-ledger` and `diagrams` stand alone. See [skills](../reference/skills.md).
