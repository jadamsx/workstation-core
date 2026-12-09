# plan.md (owner file, at most 120 lines)

```
---
title: <title>
kind: <epic|story|task|bug|fix|spike>
size: <quick|full>
status: draft
date: <YYYY-MM-DD>
repos: <list>
spec: plan.agent.md
---
Verdict: <build / already exists / don't>, with the five answers
Decided: <what the owner signs off, not reopened>
What changes: <at most 6 numbered items, plain words>
Diagram: <mermaid, when a flow or boundary moves>
Nodes: <table: Id, What, Repo, Agent>
Not building: <list>
Assumptions to confirm (yes/no): <list>
Done: <how we know>
Go?
```

Render `plan.pdf` from `plan.md` only; `wc -l plan.md` must be 120 or less.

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
