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

## The delta round's fold (author's notes; the paper rounds stop here)

- **No BLOCKER** in any of the five delta reports. Four lenses (Executor N1, Wire D4, Determinism SF-new-1,
  Bio-faithful D-BIO-1) found one hole in the owner's combined-plus-interval ruling: replay can't always name the
  lane that differs. The owner ruled (2026-12-17, recommended option, O191 item 3): a difference no `lane_chains`
  names counts as bound when any lane in the log is bound, and the combined chain is compared only when both headers
  list the same lanes.
- **Contract clauses folded:**
  - `sim_core.md` §14 gains the chain's raw bytes, advancing on published ticks only, `lanes` as SHA-256 in hex
    over chains in header order (by name), and the reader's refusal of a `lane_chains` naming other lanes. The v0
    migration renames `vocabulary` and refuses any non-null v0 SEM slot.
  - `boundaries.md` §6.3: every law's tuple order is back in the world part, derived fields' `derivation_version`s
    only, and `lanes` is null without rows. §4.4 now says "reaches an agent only while legible".
  - `sem_stimuli.md` §5 gains the per-NPC lanes' format bump and site sets from `phase1/agents`.
- **To the checklist:** the two-lane fixture with a rounding tie, the writer's reserve at the 64 MiB bound in 5a,
  the plant that starts between checkpoints and the "compare `lane_chains` only" plant, the `derivation_version`
  control case, the migration tests, the known gap's rerun on `v1/`, the unnamed-is-bound plant for the agent line,
  the BD3 gate's step, and the stale receipt-version plant.
- **Budget cuts to make room:**
  - `sim_core.md` loses the stale OD-I1 sentence (closed at 1.3.5) and the deferral of preallocated temporaries,
    which the checklist already holds.
  - `sem_stimuli.md` loses "adding a row keeps goldens green" (covered by its version rules) and T16's restatement
    of the red-gate rule.
  - `boundaries.md` loses "Law versions are `laws`, not a slot", now implied by "Every version".
- **Word counts against `origin/main`:** `sim_core.md` 3756 → 3753, `sem_stimuli.md` 5887 → 5887, `boundaries.md`
  10645 → 10644, `contracts.md` 666 → 666.
- **Left as recorded NITs:**
  - Architecture D7: the two citations the budget cut dropped.
  - Determinism N1 (round 1, `open` in its delta report): a lane difference confined to a tick whose publication
    raised is never chained, so it is lost rather than carried forward. §14 now says the chain advances on
    published ticks only; it doesn't say the loss. Missing from this list until the author's recheck.
  - Determinism N2: why non-law writers are outside the closure.
  - Wire D1's scheme name for the lane digest: a digest change moves `derivation_version`, which is reported.
  - Executor N12: both pieces of evidence are still in the checklist, lines 169/177 and 973.
- **Not reviewed again:** this fold had no further paper round, per the stop rule. The code's pre-push round reads
  the whole diff, these clauses included.

## The code round (pre-push, on `origin/main...f3c0090`)

- **Lenses:** Executor, Architecture, Wire integrity, Determinism and replay, Bio-faithful integration and Trust
  boundary (the intent log reader parses a file a user hands over). Gate `prepush: PASS f3c0090` before the round.
- **Reports:** `code_<lens>.md`, verbatim. Counts: Executor 0/5/3, Architecture 0/3/4, Wire integrity 0/3/5,
  Determinism 0/2/4, Bio-faithful 0/3/2, Trust boundary 0/1/3 (BLOCKER/SHOULD-FIX/NIT).
- **Evidence:** the probes the reports cite under `<scratchpad>` were copied, unchanged, to
  `.worktrees/_durable/sem_5a_code_review/<lens>/` (outside the tree, so no gate reads them).
- **Author's corrections to two commit messages** (they can't be amended without a force-push): ae196b2 says the
  reserved fields moved the registry digest "in d879992" and calls them per_tick; they were added in ae196b2 and are
  §7.1 seams (Wire W6). ae196b2 also lists "a fixed tick-line reserve" among plants that went red; reverting the
  recorder to the fixed reserve keeps every test green (Executor E1), so that guard was never proven.
