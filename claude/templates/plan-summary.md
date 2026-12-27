# plan.md (owner file, at most 120 lines)

~~~
---
title: <title>
kind: <epic|story|task|bug|fix|spike>
size: <quick|full>
status: draft
date: <YYYY-MM-DD>
repos: <list>
spec: plan.agent.md
---

# <Title>

Verdict: **<build / already exists / don't>.** <One or two sentences: why, in plain words.>

## What changes
1. **<Few bold words>.** <One or two plain sentences.>
(at most 6 items)

## Decided
- <Owner decisions carried to every brief, not reopened>

## Flow after the change

```mermaid
flowchart LR
  <before and after, or the path the change touches; every plan has one; every node takes a class below>
  classDef new      fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
  classDef changed  fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
  classDef old      fill:#f3f4f6,stroke:#9ca3af,stroke-dasharray:4 3,color:#4b5563
  classDef refused  fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
  classDef store    fill:#fef3c7,stroke:#d97706,color:#78350f
  classDef external fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
```

## Nodes
| Id | What | Repo | Agent |
|---|---|---|---|

## Not building
- <item>

## Assumptions to confirm
- <yes/no question>

## Done
- <how we know>
~~~

Real Markdown headings, never bold labels standing in for them. Reference shape: a plain-word summary a reader takes in within a minute, with the diagram doing the explaining. Render `plan.pdf` from `plan.md` only; `wc -l plan.md` must be 120 or less.

# plan.agent.md (builder file, no length cap)

```
---
title: <title>
status: draft
---
Decided: see plan.md; the work tab copies the lines into each brief
Paths and branches: <repos, worktrees, branch names>

## <Node id> <title> (<agent>) owns <files>
1. <file:line>: <current text or code> -> <change>
Done when: <command and result>

## Not building
<list>

## Ship
<PR and ship steps, commands>
```

# Design note (vault, from `templates/design.md`)

- Where the interview goes: Assumptions under Context and scope, the Not-building list under Goals and non-goals, Shape and the verdict in Design, the past-corrections quotes in Decisions. `notes-lint` fixes the headings, so no new section.
- Format: prose sections are bullets, each opening with a few bold words naming its point, one fact per bullet, `file:line` refs and numbers kept; nothing cut for brevity, same content in a new shape (`engines/write.md` Registers "Note"). Sections and headings stay as the template has them; Requirements, the node table, Progress and Traceability keep their exact shape because agents read them.
- Shape: the design after the change, with the three lines from `engines/write.md` when a boundary moves, and the expected lines removed against added. A plan that only adds says why nothing goes.
- `## Progress` is one `- [ ] N1 <title>` line per node, then `- [ ] review`, `- [ ] change`, `- [ ] CI green`.

## Plan header

One field per line. Empty means the check that reads it is skipped (`engines/review.md` "Post-completion checks").

| Field | Holds | Drives |
|---|---|---|
| size, repos, plan kind | as stated | routing |
| `vault` | paths of the notes used, or `nothing relevant` | the lookup is on record |
| `concurrency_cap` | `build_concurrency_cap` from `claude/resource-policy.json` (default 6), copied at planning | how many nodes the build runs at once |
| `risk_flows` | named end-to-end flows, each with start and expected end state | flows, edge cases |
| `roles` | roles and the actions each may and may not do | `role-tester` |
| `hot_path` | endpoint or flow, target p95, error budget, expected load | `perf-tester` |
| `migrations` | yes or no, reversible yes or no, expected row scale | `migration-verifier`, rollback |
| `frames` | design frame URLs with node ids, and which are shared platform components | frame diff, a11y states |
| `flags` | flag names and defaults | on/off test, rollback |
| `signals` | metrics, alerts and events the change must emit | `ops-readiness-auditor` |
| `deps_added` | filled by the builder, never the planner | dependency and licence scan |

## Spec and coverage

| Part | Sections | Written by |
|---|---|---|
| Team review | Context and scope, Goals and non-goals, Design, Alternatives considered, Cross-cutting concerns | epic and story in full; task and bug may drop them |
| Spec | User Scenarios & Testing (Given/When/Then), Requirements (`FR-001: System MUST ...`), Success Criteria (`SC-001`) | epic and story in full; task and bug need Requirements only; a spike has one FR for the finding it must produce |
| Build | Plan header, Node table with `covers`, Node specs, Progress, Traceability, Decisions, Traps, Out, Links | every plan |

- One FR per ticket acceptance criterion; behaviour a tester drives is also a scenario. A bug's FR-001 is the symptom gone plus the unchanged behaviour. An unanswered question stays `[NEEDS CLARIFICATION: ...]`; none may remain at approval.
- Every FR is covered by at least one node and every node covers at least one FR; a verification node lists the FRs it proves.
- Traceability: one row per FR and SC (Req, Nodes, Test, Status `open`), filled from real runs at the `self` review. An SC with a number also sets the plan field whose agent proves it (`hot_path`, `frames`).
