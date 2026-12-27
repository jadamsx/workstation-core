# Plan engine

Sizing, interview, plan note, node table. Epic mode: `engines/plan-epic.md`. Gates, git safety, delegation, report, refusals: `engines/common.md`. Plan review: `engines/review.md` plan mode. Prose: `engines/write.md`. Tracker and source control host reads: `engines/ship.md`.

## Params

| Param | Values | Effect |
|---|---|---|
| `kind` | `task`, `bug`, `spike`, `story`, `epic`, `fix` | spec depth and extra steps; never review depth; `fix` takes verified review comments and plans one node per fix or logical group |
| `intensity` | `light`, `medium`, `intense` | review depth of the plan and the default for its nodes; default `light`; see Intensity |

## Steps

1. Size (below). Say it in one line. Done when quick or full is stated.
2. Interview (below). Done when scope, done and next are answered or recorded as `none stated`.
3. Lookup (below): the vault and past corrections. Done when `vault` names the notes used or says `nothing relevant`, and each matching feedback file is quoted or `none matched`.
4. Verdict: the five answers (below), then the call: `build`, `build reduced`, `replace first` or `don't build`. `replace first` puts the removal of the violating code in the first node. `don't build` or `already exists` ends the run: no plan, no branch, no code. Done when each answer carries a `file:line`, `N/A` plus why, or `unknown` (which blocks).
5. Read and locate: the ticket and its comments, the notes, the code, every caller of anything exported. Epic: `engines/plan-epic.md`. Done when every file and caller the change touches is listed.
6. Shape and node table (below). Quick plans still write the table. Done when the Shape shows lines removed against added, each node has an acceptance sentence, a discipline and named needs, and every acceptance criterion has a verification node.
7. Review the plan: `engines/review.md` plan mode, at the plan's intensity and its round shapes. The review also checks every need and removes the false ones. A full plan then, after the mode's own finders, gets two fresh parallel `approach-reviewer` agents, one `cut` and one `cold-build`, blind to each other; quick plans skip both. The last round brings yes/no suggestions to the owner and never rewrites agreed decisions.
8. Plan note (below), status `proposed`. Done when the note passes `notes-lint` and the owner has the summary (Output).
9. Approve: the owner ticks Assumptions (yes/no) and the Not-building list, and says go. Only then set `status: approved` and `date:`, write the Progress checklist, stamp the `Decided:`, `Standing:` and `Not-building:` lines, and record the nodes with `node-index` (below). A keyless quick plan has no note; the go in the session is the approval. A build then runs through `engines/build.md`, quick plans included: never dispatch a builder from the plan run, because the node gates and the table's `review` column live only in the build.

Per kind, beyond what the skill for the kind lists:
- `bug`: acceptance names the test that fails now and passes after.
- `spike`: the box (hours or attempts), the cheapest experiment that can say no, and the next step if yes; a spike that informs no decision does not run.
- `fix`: every open human thread gets exactly one outcome (fix, follow-up or decline); every fix thread is covered by a node with an acceptance sentence; the table shows thread, author, outcome and reply; nothing is built before the owner's go. After the push, post one reply per thread (`engines/write.md` Registers) via the reply verb in `engines/ship.md`, and resolve only fixed threads.

Ends early on `don't`, `already exists`, a false premise, or (quick) a second file or interface appearing: re-size to full and say so. A spike also ends when its box runs out or one attempt answers the question.

## Sizing

Triage first, silently: only enough recon to know which repo the work lands in, no opinion on the code yet.

| Signal | Size |
|---|---|
| One file, one obvious command to verify, no interface change | quick |
| Anything else: several files, a new interface, config or infra, ambiguity, or the owner asked to be interviewed | full |

Offer `full` as an escape hatch only when quick was chosen. A spike is quick unless it needs another repo or a running stack. An epic is always full.

## Intensity

Review depth is the scale in `engines/review.md` "Round shapes". Default `light` for every `kind` and node. A node touching auth, input, secrets or permissions is raised to `medium`; migrations, money and public contracts to `intense`; the `self` review runs at `medium` whatever the node levels. An owner who names a level in the request is obeyed and recorded: never second-guessed, not raised by the auth, input, secrets or permissions rule.

## Interview

Open every plan with it, one question per message, then wait. Skip a question the input already answers.

1. Scope: for each scope word in the request, what is in and what is out.
2. Done: the command, test or observable result for each criterion.
3. Next: what comes after this and must not be blocked or pre-empted.

Never draft, guess or offer candidate answers. Challenge a vague answer once, then accept it. A skipped answer is `none stated`. A ticket key or URL is recorded verbatim. Answers become Assumptions (yes/no statements) and the Not-building list.

## Lookup

- Vault: resolve the project with `current-project`, read `projects/<slug>/index.md`, then search `${NOTES_DIR:-~/notes}` for the ticket key, each service or repo touched and the decision records in play (`grepai search` from the vault, then `rg`); read the matching lines of `index.md` before opening notes. A note marked stale or last verified over 60 days ago is a lead, not a fact; check it against the code.
- Past corrections: `run-digest` returns the memory feedback files that match the plan's topic. Quote each match in the plan; the plan obeys it or names the `Decided:` line that overrides it.

## The five answers

The questions are `checklists/design.md` §0. One `premise-attacker` per plan, never several, gets the ticket and nothing else, writes the end state the decision records want before anything else and applies `engines/review.md` Simplicity; the main thread then answers all five. A what the owner already decided is passed as a `Decided:` item: those are not reopened, whether to build is always open. Sort every finding per `engines/review.md` "Resolve findings" before use.

## Plan note

One vault note per ticket: `${NOTES_DIR:-~/notes}/projects/<slug>/designs/<KEY>-<slug>.md` (top-level `designs/` when there is no project), linked from `projects/<slug>/index.md`. Copy `templates/design.md` (`format: v2`), fill its sections in order, write it as a refactor, never an append; its `## Node specs` is one link to `plan.agent.md`. Field formats, the plan header and spec coverage: `templates/plan-summary.md` "Design note", read before writing. `plan.md`, `plan.agent.md`, `plan.pdf`, review rounds, handoffs and images live in `${DRAFTS_DIR:-~/drafts}/projects/<slug>/<key-or-slug>/`, linked by path.

- Status is the note's frontmatter `status`. Building refuses a note that is not `approved`. A change of approach after approval goes back to `proposed`. The `self` review sets `shipped`; a replaced design is `superseded` and linked both ways.
- Each `## Decisions` entry records the question and why, not just the outcome. A standing instruction from the owner goes in as `Standing:` the moment it is said; every scope decision as `Decided:`.
- The node table is the decision log: a cleared work tab resumes from note and table alone, so every row carries what it needs without chat history.
- A quick plan with no ticket key is not written down; the build takes the table from the chat.
- When `projects/<slug>/index.md` still holds the template placeholders, fill "What this stream is" and "Current state" first.
- A proposal for people who will not build it is the design note, `status: proposed`.

## Node table

A plan is a graph of nodes, built for maximum parallelism. The table is always written; the build accepts nothing else. Per node:

| Column | Holds |
|---|---|
| **agent** | a digest agent (`code-locator`, `caller-mapper`) for location and bulk reads; a builder for an independent node; the work tab does small or dependent edits inline (`inline`); `user` for a `decision` node |
| **discipline** | the file in `disciplines/` (table below); `none` for read-only nodes; a node with neither agent nor discipline is incomplete |
| **owns** | files and directories the node writes, including lockfiles, generated files and shared config; each sits in exactly one node. Then, in the same cell, `lives:` where the thing the node changes lives and who owns it, and `preflight:` the resources it needs (service, port, credentials, data, server) and whether they are available. A node that cannot answer preflight is not ready to build |
| **wave** | derived, never chosen: 1 plus the highest wave among its needs. Each need is written as `needs N<k>'s <data or file>` |
| **intensity** | `light` by default; see Intensity |
| **review** | none per node; one `self` review per wave, then the lead's whole-change check (`engines/build.md`) |
| **acceptance** | one sentence saying how we know it is done |

The plan names what each node must prove (`checklists/design.md` §15); `test-gap-auditor` checks it.

- **A need is real only if a node reads the other's output.** Otherwise stub, draft or run in parallel. A shared owned file is a need. Two nodes are disjoint when no path in one equals or is a prefix of one in the other; overlapping nodes serialise, or one is the integration owner and the others hand it a patch. The plan review checks every need and removes the false ones.
- **No wave barriers.** The wave is the commit grouping; the build starts a node as soon as its needs are done, each in its own worktree and agent, up to `concurrency_cap`.
- Titles name the work, not the file; filenames belong in `owns`.
- A node whose acceptance needs more than one sentence is too big: split it. A node that cannot fail is not a node: fold it into its neighbour. Draw the boundary where a reviewer could reject one node and keep its neighbour; fold setup, config and docs into the node whose deliverable needs them.
- A node that changes an exported symbol is followed by a `migrate-callsites` node sourced from `lsp references`.
- A question for the owner or anyone else is a node with `actor: user`, gating whatever waits on it.
- A branch that fans out gets one `claim-prover` node depending on every node in it, proving acceptance without touching product code. A straight line gets none.
- `kind` comes from `node-index kinds`; never invent one.

**Node specs.** `plan.agent.md` has one entry per node, written by the lead, with: interface (names, signatures, types), placement (`file:line` to extend, or the new file), reuse (helpers to call, `file:line`), delete, errors raised, test names, and for access control the gate or rules table extended. Each non-obvious call names its principle. A node a builder must design is not ready. Code shape: `checklists/design.md` §19.

**The table is a contract.** Once the owner says go, every row dispatches to the agent and discipline it names. A row that names an agent and is built by the main thread is the run failing silently; `agent: inline` rows are the work tab's own.

### Diagrams

Mermaid blocks in the note's Design section, drawn with `diagrams`:
- Full plan: (a) shape after, a flowchart of repos and services with what flows between them; (b) build order, a flowchart of the node table with one box per node, grouped by wave, arrows from each `needs`; (c) the main-flow sequence when a flow crosses a boundary.
- Quick plan: the build-order flowchart only, and only with two or more waves.
- A diagram never replaces the table; the table stays the contract.

Record the nodes once approved; idempotent per task slug.

```bash
node-index record --task <YYYY-MM-DD>-<slug> --repo <repo> <<'JSON'
[{"kind": "recon", "title": "map auth callsites", "actor": "code-locator"}]
JSON
```

| Node | Discipline |
|---|---|
| Unknown cause, intermittent, performance | `disciplines/investigate-first.md` |
| New behaviour with a clear input and output, or a bug or small behaviour change | `disciplines/tdd.md` |
| New behaviour, product slice, integration | `disciplines/acceptance-first.md` |
| Behaviour-preserving restructure | `disciplines/refactor.md` |
| Schema, API, protocol, config, dependency | `disciplines/migration.md` |
| Time-boxed feasibility question | `disciplines/spike.md` (one to three `spike` nodes owning a scratch branch or copy; the plan writes the box, the cheapest experiment that can say no, and the next step if yes) |
| Validation only, last-mile proof | none: a `claim-prover` node |
| Locate code | none: `code-locator` |

The main thread authors the plan and makes its decisions; agents only look things up or attack and review it. Hand a build to the `work` tab (`engines/common.md` "Delegation").

## Output

Write `plan.md` (at most 120 lines, check `wc -l`) and `plan.agent.md` (node specs and every full node field, no cap) from `templates/plan-summary.md`. After every write, render `plan.pdf` from `plan.md` only (`md-pdf plan.md ${DRAFTS_DIR:-~/drafts}/projects/<slug>/<key-or-slug>/plan.pdf`; a mermaid parse error stops the run until fixed). Give the PDF path, the verdict, What changes, the Not-building list, the Assumptions to confirm, the node table, and a "For the owner to check" line for every question the plan could not settle. Then ask for the go.
