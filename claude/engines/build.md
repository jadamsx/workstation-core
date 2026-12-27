# Build engine

Executes an approved plan's node graph in worktrees. Plan terms: `engines/plan.md`. Review rounds: `engines/review.md`. Gates, git safety, delegation, refusals: `engines/common.md`. Push and CI: `engines/ship.md`.

## Params

`scope`: `node` (one node), `wave` or `plan`. Default: every node whose needs are done.

## Input

The plan is the spec. Never ask for a ticket, or a particular input shape, when one of these is in front of you.

| Input | Route |
|---|---|
| A plan note, or a ticket key whose design note in `${NOTES_DIR:-~/notes}/projects/<slug>/designs/` has `status: approved` | build it |
| An epic design piece (a row of the epic's design note, or the epic design from this session) | plan a story for that piece, then build |

A named node or piece is what gets built. A named epic piece's "Done when" is its acceptance, and every node traces to it. A ticket key anywhere in the plan settles branch naming and change title; with none the work stays local and uncommitted.

## Steps

1. **Gate.** Done when the design note says `status: approved`, and its node table has agent, discipline, owns, wave, intensity, review and acceptance per node. For a `format: v2` note `notes-lint <note>` must report none of `fr-missing`, `fr-uncovered`, `covers-empty`, `covers-unknown`, `covers-column`, `trace-missing`, `trace-column`; refuse while any FR has no covering node or any node has no `covers`, and name the rows. A keyless quick plan has no note: the owner's go in this session and its table in chat are the gate. Otherwise refuse and name the plan step to run. Never write a Progress list for an unapproved plan.
2. **Worktrees** (below). Move the ticket to in progress when there is a key (`engines/ship.md` "Tracker"). Done when every repo the plan touches has its worktree at fresh `origin/<base>` and no node runs in the owner's checkout.
3. **Build the graph** (below), after `code-locator` (notes mode) reads the plan's area index. Done when every node passed "Per-node gates".
4. **Whole-repo gates, once**: a final `verify-run` node, `run-digest`. Done when formatter, linter, typecheck, `pre-commit` and the suite ran on the whole tree, before completion is claimed.
5. **Prove it** (below).
6. **Verify each wave, then push**: when a wave's nodes are done, run locally, in order: the wave check, `/verify-self` on the wave's diff, `comment-cutter`, the repo's gates (pre-commit, code, prose) and the proof. Only then push the wave as its own draft MR, stacked on the previous wave's MR when it depends on it. After each push run `engines/ship.md` "CI loop" on open MRs in parallel. Only the lead marks an MR ready, after its whole-change review. Done when the report shows the parallelism and plan-match line.

## Stops

- A false premise found mid-build, or one of the cases in the next bullet, stops the run and goes back to plan as a decision node. A request that adds scope beyond the node table goes back the same way.
- A node that needs a file outside its `owns` reports `scope-grew`. The work tab fixes a merge conflict, or one such extra file, itself and logs it under the note's `## Decisions`. It still stops for a scope change, a changed interface or `Decided:` line, a destructive action, anything shared, or a file another running node owns; a build change that meets one of these is a decision node in the table before building.
- A Blocker open at round 2 stops only that wave and its dependents (`engines/review.md`): report what is stuck and do not route around it.
- A blocked pre-push gate belongs to the `self` review (`engines/ship.md` "Push gate").
- Discovered work that is not this ticket becomes a ticket draft under the note's `## Out`, never scope.

## Worktrees

`EnterWorktree` for every repo the plan touches, local-only work included, after `git fetch origin` in that repo. Base: the default branch (`engines/common.md` "Glossary"). Location `<repo>/.claude/worktrees/<key>`, key = the ticket key, or `local-<plan-slug>` with none. Branch `<KEY>/<short-description>`; with no key `local/<plan-slug>`, never pushed. One ticket, one tree per repo: isolation is not permission to start a second ticket.

Independent nodes each go to a builder dispatched with agent worktree isolation (`isolation: worktree`), from that repo's ticket worktree. Never hand a builder a worktree made by hand: after `EnterWorktree` the session's agents are locked out of it. A node marked `inline` the work tab does itself. Builders read `plan.agent.md` (beside `plan.md`). The work tab does quick work outside nodes inline: CI fixes, rebases, thread replies, small review fixes.

A node's parent is the ticket branch, or the branch of the need that finished last, so changes stack and the next node starts without waiting for approval. The isolated checkout does not start there, so before its first edit the builder runs `git switch -c <ticket branch>-<node> <parent>`, merges its other needs and confirms the branch with `git branch --show-current`. It commits only on that node branch, never on the ticket or wave branch, and reports the branch, sha and worktree path. A replacement builder takes a new branch, `<ticket branch>-<node>-2`, cut from the failed one or from the parent, and that is the branch that lands. The node's worktree is that path: the work tab runs the node's pre-check there, but runs git only from the ticket worktree, where it lands the node branch.

## The graph

Start each node as soon as all its needs are done, up to `build_concurrency_cap` in `claude/resource-policy.json` (6 when the file is absent). A slow node blocks only its dependents, and a failed node does not stop its siblings. A fix round's fixes are grouped by edited file: one builder and worktree per group, never several groups each, all dispatched at once up to the cap, branches merged after. Report line: `Fix groups: <n>, builders: <n>`.

- The work tab never idle-waits on a ready node. With none ready, `/loop` wakes it to check the running gate, retry or review.
- One gate per app runs at a time (`engines/common.md` "Delegation"); the others queue and their nodes keep building. Each app keeps its own worker cap from the resource policy, and no browser gate is shared across apps.
- A wave groups commits, rebuild and MR, and never bars a start: later-wave nodes start even while an earlier wave is in review, and land on the ticket branch only after that wave is pushed (with no push, after its checks pass).
- When a wave's nodes are done, the main thread lands their branches on the ticket branch in node order, one commit group per repo trailed `Wave: Wn`, removes node worktrees, rebuilds the stack with the plan's stack file, then takes step 6. Pushes stay in wave order; no end-of-build mega push.
- A review fix in an earlier wave is merged into every started node branch that needs it, before that node's pre-check. Whole-diff rounds belong to the `self` review.
- Node builders run only their focused proof plus lint and types on touched files (the rest is step 4), and share the repo's caches so setup stays cheap.
- Overlapping `owns` is a need, or a node hands a patch to the integration owner the plan names; lockfiles, generated files and shared config sit in exactly one node's `owns`.
- Progress is a one-line plan-note edit: `[~]` at node start, `[x]` when done, adding its Decisions and Traps lines in the same edit. A v2 node's tests go in its Traceability row's Test cell. Wave decisions: one dated line each under Decisions.

The main thread holds the table, the graph and the findings.

## Node prompts

Each agent prompt gives the node spec (acceptance, `owns`, discipline, checklists), the node branch, its parent ref and the repo, and says to apply `checklists/build.md` before reporting done. Each also carries:

- **Plan lines**: the plan's `Decided:`, `Standing:` and `Not-building:` lines and the node's Node specs entry, carried verbatim, as are its `owns` paths.
- **Size routing**: an agent node that is low risk, touches one or two files and is mechanical goes to `builder-small`; every other agent node to `builder`. If a small agent fails, or its work fails its pre-check, its acceptance or the self review, rerun on the larger agent without asking.
- **Open findings**: the work tab's open Blocker and Should-fix findings go in the node's done report, not to the lead as a decision before the change opens.
- **Agent rules**: `engines/agent-core.md` applies; a file an agent says it rebuilt gets its pre-check or the self review again, and is re-proven.
- **For a v2 plan**, the FR ids the node delivers (its `covers` cell) with each FR's text. A node that would add, drop or change an FR is a decision node.
- **What already ran**: the real suite and numbers from the nodes that just finished.

## Per-node gates

In this order, per node:

1. The node's discipline: the file in `disciplines/` its row names. A node with none is incomplete unless read-only.
2. The repo's own gates from its CLAUDE.md; a UI change follows `checklists/ui-verify.md`. The bugfix test rule is `disciplines/tdd.md`.
3. `checklists/build.md` killer items against the node's own diff.
4. **Pre-check gate.** The work tab runs lint, types and the targeted tests in the node's worktree inline, once (`run-digest` only when the output passes 50 lines). A failure goes back to the builder for two fix attempts, then stop and show the error. One already present at the node's parent is only logged and reported, unless the node's acceptance depends on it. The node's focused proof runs through `run-digest` or `claim-prover` in the node's worktree.

A node is done when all four and its acceptance command pass. No node review: `self` runs per wave (step 6).

**The wave check.** `done-check` runs once per wave over `git diff <wave base> -- <all owns of the wave>`, with each node's acceptance line and the plan's `Decided:` and `Not-building:` lines. It reruns after a fix touching a quoted line. The wave report carries `Plan-match: pass`, `Plan-match: deviation <sha>` (the commit checked) or, with no diff (ops jobs), `Plan-match: n/a (no diff)`. The work tab fixes a deviation and reruns the check. It asks the lead only for a stop case in "Stops"; a plan line that looks wrong is a `Decided:` question.

## Author duties

Reuse before writing: this codebase, then stdlib, then an installed dependency. Keep one logical change, self-review the diff, follow the commit convention and prove the Done-when. Check the repo's decision records before writing code (`checklists/design.md` §5), check a UI change against its linked frame and raise a state the frame omits (§18), and follow the threat model for security items (§8). Every review thread gets a fix or an answer.

## Prove it against something real

Done when coverage gaps are closed and each stated behaviour ran against the real thing, or "no environment reachable" is said in those words; the verdict is then `NOENV`.

Before the final review, `test-gap-auditor` runs on the whole change and gaps close through `builder`; then `claim-prover` on each stated behaviour, and `ui-verifier` for a changed UI flow (`checklists/ui-verify.md`). `claim-prover` uses the real thing wherever reachable:

| Change touches | Run it against |
|---|---|
| Logic with no service dependency | the repo's own suite, in the worktree |
| One service and its deps | that service with its dependencies running locally |
| Two or more services, a contract, a schema | the full local stack, end to end |
| Something already merged | the deployed environment |

Test type per change: UI is a playwright drive; e2e or API runs against the local stack; an eval change runs the eval suite against its baseline; a plan or dry-run change pastes the dry-run output. A bug fix ends by re-running the original reproduction on the final code and pasting its before and after output. Proof is required before the first push or MR open: each wave at its HEAD before its push, cross-wave flows by the lead at the end. `claim-prover` in whole-change mode writes `verify-verdict` at HEAD, which the push guard reads per branch.

Reasoning about a response shape is not verification. The prover's prompt names what already ran and asks for a spot-check or a targeted reproduction of specific claims. **A test result that contradicts the expectation means the code is the suspect, not the test:** investigate before touching the test.

## Output

Node table with start times and actual cost; each wave's plan-match line; nodes run in parallel against the plan's maximum; open items with a position on each; then the wave's push. Report shape: `engines/common.md`.
