# The SEM 5a half's review: lanes, intent log v1 and the slot policy

The step's brief is `docs/plans/next_steps/sem_5a_half.md`; the rules every step follows are
`docs/plans/next_steps/rules.md`. The diff reviewed is `phase1/sem-5a` against `origin/main`. The owner's rulings
are O177 (the cut) and O191 (the version, per-lane typing and the slot policy).

## Lenses

Executor, Architecture, Wire integrity, Determinism and replay, and Bio-faithful integration. Each reads
independently; their reports are kept here verbatim, one file per lens and round.

## The stop rule (written before the contract round)

- The contract edit is read first, on paper, before any code (CLAUDE.md: a design that changes a header format is
  reviewed before code). That paper read is one round, then at most one delta, then it stops.
- The code then gets its pre-push round on the whole diff, then at most one delta, then stops (the brief's "one
  round, one delta"; CLAUDE.md, "Review before push").
- A BLOCKER or SHOULD-FIX is folded. If a fold changes text or code, one delta round reads only that fold's diff, and
  no round follows it. A BLOCKER a delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left. Either way it is recorded here with its reviewer's trigger, and
  it becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25).

## What the author flags for the reviewers (contract round)

- **Two owner sections outside the brief's file list,** edited with the owner's go (O191): `sim_core.md` §14, the
  intent log format's owner, and the version lines of checklist "Step 5b" (§6.1, digest bytes, §12), which named
  `intent log` v1 and the `v1/` golden for 5b.
- **The slot meanings are stated at `boundaries.md` §6.3,** the header's owner, not at `sem_stimuli.md` §5 as the brief
  words it: §5 already delegates the slots to §6.3, and stating them twice would break "one owner per contract". §5
  holds the lanes and the policy that judges a changed slot.
- **Word budgets:** each edited design is at or under its `origin/main` word count (`wc -w`): `sem_stimuli.md` 5887 →
  5886, `boundaries.md` 10645 → 10644, `sim_core.md` 3756 → 3755, `bodies.md` 5390 → 5386. The cuts are
  restatements of another owner (replay reproduces the world, `boundaries.md` §6.2; dilation's client path,
  `npcs_and_sem.md` §5.4; `sim_core.md` §14's header bullet, `boundaries.md` §6.3) and rationale clauses.
- **A lane chains only on published ticks;** an unpublished or rolled-back tick's line carries `lanes: null`, as its
  `digest` is null. The chain starts from 32 zero bytes at each segment's first tick.

## The contract round's fold (author's notes; statuses are the delta round's to set)

- **Owner's second batch** (2026-12-17, each the recommended option; recorded in O191 items 2, 4, 5 and 6): a
  test-only row over probe points (the three BLOCKERs that no lane could exist without an NPC); a combined chain on
  every published tick line plus per-lane chains at least every 100 ticks (Determinism's cost finding); other slots
  judged through the lane keys holding them, physics constants joining the world part; and edits outside the
  brief's list: the 5b, imagination-budget, chemistry v1 and 6.1b briefs, `contracts.md`'s `record.kinds` line and
  the cross-environment replay known gap.
- **Folded at the owner sections:** `sem_stimuli.md` §5 (row lanes, step 4's lane digests, the replay verdicts),
  `boundaries.md` §6.3 (`binding_vocabulary`, `derivation_version`s in "Every version", the stale "SEM vocabulary"
  out of the world part) and §4.4 (BD3), `sim_core.md` §14 (chains, `lanes`, `lane_chains`, the v0 migration) and
  §12 (the newest golden directory), `bodies.md` §6.1 and §12.
- **Moved to the checklist:** `sem_stimuli.md` §6.2's receipt gates (the agent line), the test row's plants (S2:
  the one-quantum change goes to the toy row's reduction, so world digests stay equal and only the lane differs),
  the chain format fixture (S1), the v0 golden's fate and its migration tests, the tick-line byte budget, the BD3
  route through Maxim tool registration, and 5b's v1→v2 migration test.
- **Word budgets** (`wc -w` against `origin/main` at the merge base): `sem_stimuli.md` 5887 → 5887, `boundaries.md`
  10645 → 10644, `sim_core.md` 3756 → 3755 (§9's cost bullet keeps its 30–40% and cites the 6a review for the
  hash times), `bodies.md` 5390 → 5384. O191 is 362 words, under the 400-word decision budget.
