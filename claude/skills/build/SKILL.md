---
name: build
description: Execute an approved plan's node graph in a worktrees, dependency-driven, then hand to verify-self. Use for /build <plan note or ticket>. Refuses without an approved plan.
engine: build
params: {}
---
## When
After a plan skill produced a plan and you said go. Anything without an approved plan goes to the matching `plan-*` skill first. Review of the result: `verify-self`.

## Inputs
`plan.md` (read `plan.agent.md` beside it), a ticket key with an approved design note, or an epic piece. Routes: `engines/build.md` "Input".

## Differs
- Default is the whole ready graph, every node whose needs are done, up to the concurrency cap; `node` builds one node.
- Notes are written with `notes-write`.
- Nodes route to `builder-small` or `builder` by size, per `engines/build.md` "Node prompts"; `done-check` runs last before the node counts as done.

## Output
The engine's node report, then `/verify-self`.
