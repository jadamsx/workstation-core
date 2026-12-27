# Review engine: other people's changes

Modes `change`, `epic` and `comments`. Read `engines/review.md` first: rounds, agents, reference answer and triage live there.

## Mode `change`

Optional review note `${NOTES_DIR:-~/notes}/projects/reviews/mrs/<repo>-<number>.md` per `templates/review.md`, with `reviewed_sha`, `verdict` and one line per posted thread.

`light` and `medium` skip the approach pass and merge-time checks. Read the cited code yourself for anything Blocker or Refuse. A control missing from this repo may live in the caller, gateway or shared library.

`intense` adds an approach pass; it costs 50 to 100 times `medium`: use it when the owner asks, or offer it for auth, migrations, money or public contracts. The approach pass: read the whole ticket and description; does the premise hold and the bug reproduce by the path a caller takes; does the control run or is it only declared; does the work already exist in a sibling repo. Name approach-level findings in the report.

Recheck runs only on the owner's request, for a note with a `reviewed_sha`. Same head: report thread state only. Otherwise `diff.patch` is `reviewed_sha..head`, and `finding-refuter` fix-check rules each open thread of yours (`PARTIAL` when only partly addressed). Propose per thread: resolve, edit my note, reply (only when someone wrote after my last note), or leave.

## Mode `epic`

`change-reader` for the epic and children. Each change through `change` in parallel, one `finding-refuter` over all findings. Seam pass: `approach-reviewer` in gap mode, `caller-mapper`, `claim-prover`; each seam names its owner change, a safe merge order, and what is inert until another change lands. Show the owner the three lines, drafts and epic table; post per change after their go. After every change merges, run the epic column of "Post-completion checks" on merged main.

Delivery check (after merge): `approach-reviewer` in delivery mode: per story `delivered`, `partial` or `missing` against the epic and designs, then anything built that nobody asked for.

## Mode `comments`

A reviewer's comment is a claim about the code, checked like a finding. It hunts nothing new.
1. Collect the comments, pinned head, description, ticket and linked designs. Write `decisions.md`: the plan's `Decided:` lines, the description, the author's earlier replies.
2. `finding-refuter` gets the comments as drafts in `comments.md` with `brief.md`, `decisions.md` and `diff.patch`, and no opinion of yours. It also says whether each belongs in this change.
3. Confirm every verdict in the code yourself; `claim-prover` runs what needs a run. True is not the same as belongs here: scope creep and pre-existing issues become a follow-up ticket; a comment against a decision is declined citing it, unless it brings evidence the decision lacked.
4. Report per comment: verdict with `file:line`, severity, outcome (fix, follow-up, or decline) and a reply ("Not fixing: <why>" for a decline) per `engines/write.md` Registers.

## Pin a real checkout

Never review off the local branch or an unfetched base.

```bash
R=<repo>; WT=<scratchpad>/wt; git -C $R fetch origin
BASE=$(git -C $R symbolic-ref --short refs/remotes/origin/HEAD)
git -C $R worktree add -q --detach $WT/head <head_sha>
git -C $R worktree add -q --detach $WT/base $BASE
git -C $WT/head rev-parse HEAD   # MUST equal the head SHA
```

- Read the change's discussions now (`engines/ship.md`); they are for triage and never go to an agent.
- Size first (`git diff --stat`); too big is a refusal: ask for a split.

## Caps on others' changes

On others' changes `test-gap-auditor` trusts a green CI run and runs nothing; mutation only for trust-boundary guards, at most 5 mutants and 10 minutes, on a scratch copy. `finding-refuter` may run one targeted test, capped at 5 minutes; otherwise its ruling is partial. In `self`, mutation and tests stay.

## Posting rules

`change` and `epic` only. Nothing posts before the owner's OK. With no Blocker open the ask is "post these comments and approve the change?" and a yes posts, then approves; with a Blocker open it asks only to post and approves nothing. Never merge. The owner is shown the three lines (`engines/write.md`), the drafts, the anchors and per item: `new thread`, `edit my note`, `reply in my thread`, `react ➕`, `resolve` or `dropped: already raised by <author>`.

Anchor on lines the change adds, on the line that causes the finding; every anchor is a post-image line of an added hunk line, checked against:

```bash
git -C $WT/head diff <base_sha>..<head_sha> -U0 -- <paths>
```

Before posting, re-read the discussions and re-run the triage comparison. One thread per finding, worst first. A claim one command can prove is run before it is posted; one that cannot be run is cut. A clean change gets no comment: say "clean" in chat.

Comprehension test: read each comment as the author will. The first sentence says what breaks in words they already have; evidence goes underneath. A finding you would not defend out loud is not posted. At `intense`, `comprehension-cutter` gets the drafts and the ticket only and is told that deleting a true finding is the expected outcome.

Comment style: register and caps in `engines/write.md` Registers "Review comment", labels per `engines/review.md` "Vocabulary". Hedge the judgement, never the fact; cite `path:line`; offer the fix as a possibility. Never defend prose the author deleted: removing a ticket ID, decision-record number, attribution or tutorial comment is correct every time; a change that adds one is a finding.
