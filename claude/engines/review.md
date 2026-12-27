# Review engine

Review from the code, not the diff text. A finding stands only when it is proved. Git safety, gates, delegation and the report skeleton: `engines/common.md`. Agent rules: `engines/agent-core.md`. Every source control call: `engines/ship.md`. Items: `checklists/review-core.md`, `review-domain.md`, `design-review-shared.md`, `design.md` for plan mode, `ui-verify.md` for UI, plus any domain checklist the team registers.

The failure to prevent: approving a change a good engineer would not have built this way, and a comment that makes the code bigger without need. A wrong comment costs the author more than a missed one.

The bar in the brief is the whole bar: reviewers add no checks or rounds the plan did not set, flag bolt-ons (additions outside the brief or Owns) and deviations from the Decided and Not-building lines, and report older problems in one line.

## Params

| Param | Values |
|---|---|
| `mode` | `self`, `change`, `epic`, `comments`, `plan` |
| `intensity` | `light` (default), `medium`, `intense` |
| `target` | branch, change URL, epic key, list of URLs, pasted comments, ticket or doc |

The owner's argument wins. `self` runs at `medium` (2 rounds); the raise is decided from `files.txt` before round 1: a diff touching auth, roles, permissions, input handling or secrets runs at `medium` even at the `light` default, unless the owner named a level. Other modes default to `light`.

## Round shapes

Plans and code alike; nothing else decides depth.

| Intensity | Round 1 | Round 2 |
|---|---|---|
| `light` | `cold-reviewer` | fix-check only if round 1 found a Blocker |
| `medium` | `cold-reviewer`; plus `security-reviewer` when auth, input, secrets or permissions are touched | only when round 1 confirmed a Blocker or Should-fix, or a PARTIAL one was fixed (otherwise `self` ends after round 1): `finding-refuter` fix-check on the fix delta: FIXED, NOT FIXED or REGRESSED |
| `intense` | in parallel `cold-reviewer`, `clean-code`, `test-gap-auditor`, plus `security-reviewer` as above | as `medium` |

In `self`, round 1 is the finders, then `finding-refuter` confirms each Blocker and Should-fix, then the fixes.

Plan finders: `light` `premise-attacker`; `medium` adds `approach-reviewer`; `intense` adds `approach-reviewer` gap mode and a `researcher` decision-record sweep; a full plan also gets `approach-reviewer` in `cut` and `cold-build` mode, whatever the level. `comments`: `finding-refuter` only; `intense` adds `claim-prover` runs.

Rules for every round:
- The main thread never stands in for a round's agent; it confirms findings, it does not replace the finder.
- Each findings file starts with `Round: n of 2`, written from the spawn prompt. With n > 2 no agent is spawned and the report says so.
- An open Blocker after the intensity's last round stops the run (inside a build, only that wave and its dependents) and goes to the owner with each finding and your position. There is never a further round.
- On `change` and `epic`, round 2 runs only as an owner-triggered recheck.
- Stop after any round with zero Blocker and zero Should-fix.
- `comment-cutter` runs at `medium` and above over the branch diff. `comprehension-cutter` runs on posted comments at `intense`.
- A rebase that leaves `git patch-id --stable` unchanged skips re-review only when CI is green and the base diff does not touch the patch's files.
- Prove or drop. Approach and Excess are proved by the reference plus a quoted decision record, convention line or existing `file:line`, no run needed. A bug needs a rerun or a quoted `file:line`; a plan finding a quoted `file:line` that contradicts the claim. A read-only security finding with a quoted line may still block. Anything else is listed as Dropped with why. `claim-prover` reruns without a browser when the claim needs none.
- Round 1 fixes every severity in `self` (a Blocker or Should-fix only once confirmed; the main thread settles a PARTIAL one itself, fixing it or dropping it with why), grouped by edited file and dispatched per `engines/build.md` "The graph". Round 2: a new finding counts only if it is a Blocker or Should-fix inside the fix delta or its callers; the rest is listed. `clean-code` runs in round 1 only; in `self` at `medium` it joins round 1 when the diff touches access control or tests.
- Findings per agent per round, most severe first: `cold-reviewer` 10, `clean-code` 5, the others 8.

## Modes

| Mode | Subject | Findings go to |
|---|---|---|
| `self` | your own branch; diff `git diff origin/HEAD...HEAD` plus uncommitted; no pin, no size check | fixed in the code; posts nothing |
| `change` | someone else's change, pinned | drafts, cut, shown to the owner, posted after their OK |
| `epic` | each change of an epic, as `change`, then the epic checks | as `change` |
| `comments` | other people's review comments, pinned as `change` | chat only |
| `plan` | a ticket, epic or plan before anyone builds, against the code off `origin/<base>` | a local draft; never edits the thing reviewed |

For `change`, `epic` and `comments`, read `engines/review-others.md`: the mode steps, the pinned checkout, their caps and the posting rules.

### Mode `self`

Tick the design note's Progress lines as steps pass. Without a ticket the run stops after the report: no description, no push, no CI loop.

0. For a `format: v2` note, fill each Traceability row's Status from real runs via `run-digest`; flag every FR without a passing test, test with no FR, and node whose diff left its `owns`.
1. The rounds above; then the merge-time rows of "Post-completion checks" for each plan field that is set. `self` exits with zero open Blocker or Should-fix, fix-check all FIXED and tests green.
2. Gates through `run-digest`; `comment-cutter` at `medium` and above.
3. Out: change description (`engines/write.md`), push as a draft MR, babysit CI to green; the lead marks it ready; ticket drafts are one list, asked once.
4. Record the design note (`status: shipped`, change link, Decisions as built) and project index; report each FR's Status for a v2 note.

Any source change after the final pass goes back through this mode before the push.

### Mode `plan`

Judges whether work should be built at all, and whether the plan is the shortest path to the end state the decision records want. Output is a draft for a human to send; never modify the ticket, epic or doc under review.

1. The five answers (`checklists/design.md` §0) by the main thread; `unknown` blocks.
2. `premise-attacker`, fresh, given the ticket only: it writes the end state first, then attacks the premise and the code the ticket builds on.
3. At `medium` and above `approach-reviewer`, and at `intense` independently its gap mode; neither sees the other's findings.
4. Prove every finding against the code yourself; one without a quoted `file:line` is Dropped.
5. Report shorter than the plan: the call (`build`, `build reduced`, `replace first` or `don't build`; `replace first` makes removing the violating code the first node); wrong premises first; per-ticket rollup; what is missing; sequencing; the dissenting case.

Fresh agents each round, given the ticket, the plan and every `Decided:` item. `Decided:` items are not reopened; whether to build is always open. Each prompt carries the bar: a citation read, a change to the design, not a `Decided:` item, at most five findings or exactly `CONVERGED`. Triage into verified, housekeeping, drop and unverified; a real fork goes to the owner.

## Vocabulary

| Label | Conventional Comments | Covers | `self` | `change` |
|---|---|---|---|---|
| Blocker | `issue (blocking)` | an approach a good engineer would not merge (Approach finding), wrong behaviour, security hole, data loss, broken contract, a test that proves nothing about the fix, a comment the change made false | fix before push | blocking thread |
| Refuse | | too big to review, or mechanical churn burying the change | split before push | ask for a split |
| Should-fix | `suggestion (non-blocking)` | Excess, or a bug a caller hits on a real path | fix before push | never posted on `change`/`epic`; listed in the report |
| Nit | `nitpick` | style, naming, wording | round 1 fix | never posted |

No praise label. Deleting code is never a finding. Refuter rulings: CONFIRMED, REFUTED, PARTIAL; fix-check FIXED, NOT FIXED, REGRESSED. Triage: CONTEST, ESCALATE, FIX, DECLINE. Verdict (the owner's call): `approve`, `changes`, `stop`; any Approach finding means `stop`, and the main thread corrects a reviewer's mismatched verdict; the review note's `verdict` carries the same word. A finding line: `file:line - what breaks - fix`.

## Reference answer

Before reading the diff, write at most 10 lines from the ticket, the decision records, the repo's `CLAUDE.md` and the code on base: what you would change, delete and reuse. Check a load-bearing claim in the ticket or description here, and follow a control to the object that enforces it. A decision record beats the surrounding code: a pattern that breaks one is not precedent. Check every place the change stores or reads data against where the decision records say that data lives.

Each difference from the change is one of three things:
- As good or better: say nothing.
- **Approach:** it should not exist, takes the wrong approach, duplicates something that exists, breaks a decision record, or deepens code that does; it blocks and the call is `stop`.
- **Excess:** code the reference does not need; style churn in a kept file is not Excess, and never ask to restore lines.

A fix moves toward the reference, the same size or smaller unless it fixes a real bug, and a bug counts only when a caller hits it on a real path. In `self` the full bug hunt stays beside the comparison: correctness, tests, fix-check rounds, every severity fixed before push. On `change` and `epic` approach comes first and only Blocker-grade bugs are raised (wrong behaviour on a real path, security, data loss, broken contract); Excess and lesser bugs are listed in the report and never posted; with no Blocker the call is approve. "Nothing worth raising" is a normal result. The reference goes in the report.

## Simplicity

Excess includes: a new component where an existing mechanism would do; a more complex option chosen without a verified reason; scope beyond the acceptance criteria; an abstraction with one caller; and any added fallback, retry, gate, flag, escape hatch, compatibility shim or follow-up with no named real failure path a caller hits.

Every Excess finding names the simpler alternative and the risk of the simpler option.

In `self` fix rounds a fix may not add any of these; a fix that needs one is escalated to the owner. In `comments`, a reviewer comment asking for any of these is declined by default, firmly and with a one-line reason, unless it names a caller who hits the failure on a real path.

## Agents

| Step | Agent |
|---|---|
| Ticket and links | `change-reader` |
| Hunt | `cold-reviewer`, `clean-code`, `test-gap-auditor`; `security-reviewer` when routes, auth, input, secrets or permissions are touched |
| Approach | `approach-reviewer`; `premise-attacker` when the change produces a number |
| Refute, fix-check | `finding-refuter`: reproduces draft Blocker and Should-fix findings, and fix-checks; a fresh agent for each |
| Cross-change, claims, pipeline | `approach-reviewer` gap mode, `caller-mapper`, `claim-prover`, `run-digest` |

Hunt lanes follow `checklists/review-core.md` numbers: `cold-reviewer` §0, 1, 2, 8, 9, 10-15, 17; `clean-code` §3-6; `test-gap-auditor` §7, 16.
One exchange per disagreement, then it goes to the lead with both positions.

## Briefing

Every agent gets the diff, the full ticket, repo path, its `CLAUDE.md`, any decision record that applies and, on a change, the pinned worktree paths and SHAs, all as files in the scratch dir. `cold-reviewer`, `approach-reviewer` and `premise-attacker` do not auto-load any `CLAUDE.md`, so the repo's own goes in as one of those files. Never the author's or main thread's reasoning, the plan, earlier rounds' findings, other agents' findings, or the change's threads. `cold-reviewer`, `clean-code` and `test-gap-auditor` also get the description. Every reviewer gets `decision-records.md` when the workspace provides one (a layer append says how). `finding-refuter` gets the findings to refute and the reference; in fix-check mode the previous confirmed findings and the fix delta.

Decisions: code reviewers of our own work (`self`, a change of ours) also get `decisions.md`, the plan's `Decided:` lines and Node specs only, no reasoning. A finding that contradicts a listed decision is dropped unless it states a fact the decision did not know; such a finding goes to the lead once as "decision X may be wrong because Y". Each ruling the lead or owner makes on a finding is appended to `decisions.md`, so later rounds cannot raise it again. Reviews of other people's changes get no plan.

## Scratch dir

`${DRAFTS_DIR:-~/drafts}/reviews/<repo>-<iid>/`, never committed: `diff.patch`, `files.txt`, `ticket.md` verbatim, `description.md`, `main-drafts.md`, `decisions.md`, `decision-records.md`, `brief.md` (goal, repo path, SHAs, worktree paths, those files, and the rules: never edit pinned worktrees, never post, write findings to your path), and `<agent>[-<angle>]-<round>.md`. Self round 1 diffs `origin/HEAD...HEAD` plus uncommitted, later rounds from the last reviewed sha.

Spawn prompt: `Read <dir>/brief.md. Round: n of 2. Your findings path is <dir>/<agent>-<round>.md.` Agents return only the path, counts by severity and the top finding.

## Resolve findings

The main thread sorts every finding after reading the cited code.

| Triage | Meaning | Then |
|---|---|---|
| CONTEST | wrong, with evidence the agent could read | dropped |
| ESCALATE | wrong, but the proof is outside what the agent could read | to the owner |
| FIX | valid | fixed |
| DECLINE | a nit | recorded, skipped |

- A contest must be checkable; "this was intentional" is not evidence. A comprehension gap is a FIX to the doc.
- A finding that reverses an owner decision goes to the owner as one question with your verdict; one that would remove or shrink a `Decided:` item is never applied.
- A cut is valid only with: already exists (`file:line`), the code contradicts the premise, an ordering blocker, a named concrete risk, or a simpler version does the job (show it).
- Check investigator claims against their cited `file:line`; a mismatch is a CONTEST.
- Record rulings in the plan note Decisions or review notes and append each to `decisions.md`. Never relay an agent's verdict verbatim.

On `change` and `epic`, compare every draft against existing discussions; same point means same defect, not same line.
- Never reply in a thread someone else started or open a second thread on a raised point. Same point open by a person: drop the draft, react ➕. Resolved, answered or automated: drop.
- The last note decides. Yours last: never reply. Open or partly fixed: edit your note, prefixed `Updated at <short sha>:`. Fixed: resolve silently. Reply only when someone wrote since.
- Drop findings the description documents. Cross the ticket's testing notes against the tests: a named scenario no test covers is the highest-value finding. The ticket is a suspect, not a ruler.

### Post-completion checks

Cheap first; stop at the first failure that invalidates the later ones. Y runs, P only when the plan field is set. In `self`: none at `light`, at `medium` when the plan field is set and the story touches UI, permissions or data, at `intense` per set field. `epic`: none at `light`, Y rows at `medium`, Y rows plus every set P row at `intense`.

| Check | Agent | Plan field | Epic | UI | Perms | Data | Perf | Bug |
|---|---|---|---|---|---|---|---|---|
| Regression on merged main | `run-digest` (merged-main mode) | none | Y | - | - | - | - | - |
| Premise vs epic and designs | `approach-reviewer` (delivery check, mode `epic`) | `frames` | Y | P | - | - | - | - |
| Bug re-check | `claim-prover` (bug-list mode) | none | Y | P | P | P | P | Y |
| Risk flows end to end | `ui-verifier`, `claim-prover` | `risk_flows` | Y | Y | P | P | P | P |
| Role matrix | `role-tester` | `roles` | P | - | Y | - | - | P |
| Edge cases | `edge-case-explorer` | `risk_flows` | Y | Y | P | Y | P | - |
| Accessibility | `a11y-auditor` | `frames` | P | Y | - | - | - | P |
| Frame vs build | `ui-verifier` (frame mode) | `frames` | P | Y | - | - | - | P |
| Migration | `migration-verifier` | `migrations` | P | - | - | Y | - | P |
| Ops readiness | `ops-readiness-auditor` | `signals`, `flags` | Y | - | - | P | P | - |
| Dependency and licence | `security-reviewer` (dependency mode) | `deps_added` | P | P | P | P | P | P |
| Perf | `perf-tester` | `hot_path` | P | - | - | - | Y | - |

Story columns are UI, permissions, data, perf. Merge-time checks (all but regression, premise, bug re-check and the epic column) run in `self` and `change` on the branch or a local stack; the rest run in `epic` on merged main. `role-tester`, `edge-case-explorer` and `ui-verifier` write, so they run only on a local or ephemeral stack (`claude/hooks/shared-env-guard.py` blocks browser writes on hosts in `claude/hooks/shared-envs.txt`). `perf-tester` needs a stable local stack; with none it reports `skipped: no stable stack`.

## Reviewer conduct

- Every finding gives the file and line, what breaks, what it costs now, and the fix. A finding that could go two ways is not one yet: run it, or label the branch you believe unverified. One whose `file:line` does not resolve in the pinned tree is dropped.
- Say what you ran and what you only read. Agreement between reviewers is not evidence.
- Confirm: the main thread checks every survivor in the code. A runtime claim is confirmed only by running it on a scratch copy, never in the pinned worktree; settled by reading is partial at best.

## Report shape

The summary follows `templates/review.md` (`Review: <change or plan>, <intensity>, round <n> of 2`). Per `engines/common.md`: the verdict or call first, one line per change or comment (`self`: per-round findings, tests, node table with cost). Then the reference, approach findings first, disagreements left open after the refuter exchange, decisions that may be wrong, what was not checked, anything open with your position. `epic` adds the seam table. Before anything ships under the owner's name: the three lines.
