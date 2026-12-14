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
