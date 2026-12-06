# Step 6b's review: `imagine` as an intent kind

The step's brief is `docs/plans/next_steps/6b_imagine_intent.md`; the rules every step follows are
`docs/plans/next_steps/rules.md`. The diff reviewed is `phase1/imagine-intent` against `origin/main`.

## Lenses

Executor, Architecture, Wire integrity and Trust boundary (imagined geometry is untrusted input). Each reads
independently; their reports are kept here verbatim, one file per lens and round.

## The stop rule (written before round 1)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left. Either way it is recorded here with its reviewer's trigger, and
  it becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25).

## What the author flags for the reviewers

- **One judgement, two callers.** `imagination.judge` is stage 2 (the applier calls it inside the tick's window) and,
  after `parse`, the spike's validator (`validate`, at rest). It writes nothing; `requests` turns a judged object into
  Topology requests and judges nothing. `place` is gone.
- **Check order moved for one case.** Stage 1 now refuses a malformed origin or primitive, or an empty listing,
  before stage 2's name clash; `place` judged the clash first. On a world with regions, a spec with both faults now
  gets the malformed code, not `name_taken`. On the spike's empty scene the order can't differ, and every check
  after the clash kept `place`'s order (materials and air interleaved per primitive, then extent, ownership, mass,
  occupancy, too small), so the corpus verdicts are unchanged.
- **The corpus test** (`tests/test_imagination_corpus.py`, slow tier, about 75 s) replays the 26,041
  (spec, offset, spacing) calls the two stages' committed pipelines made (`tests/_spec_corpus.py`, which reruns the
  spikes' own conversion) and compares a digest of the sorted verdicts with what `place` gave at 2109aa1, recorded
  from an untouched checkout. The fixture holds the digest and the counts, not the 4.4 MB list. The collector's call
  set was cross-checked against the real `classify` and `check_attempt` with `place_verdict` instrumented (10,145 and
  4,770 calls, no difference); its M3 half-cell and 0.2 m calls are a superset. The corpus never reaches an occupied
  grid or a name clash (every call is an empty scene).
- **`place_verdict` shares one empty grid per spacing** (`protocol._judging_grid`), safe because `validate` writes
  nothing; replaying the corpus fell from 339 s to 40 s.
- **The per-record batch.** `Physics.resolve_loads` runs the per-record laws on the state the record found, then
  applies the record's stage-2 requests and every law's edits as one Topology batch. With one per-record law and no
  action that has both, nothing shipped changes; the destroyed-cell cross-check now sums over the batch.
- **One budget.** Stage 2 judges against `imagination.DEFAULT_BUDGET`; stage 1 takes the caller's budget, so a stricter
  door is possible and a looser one is refused at stage 2. No per-actor budget and no header digest yet (6c's header,
  `boundaries.md` §6.3).
- **An imagine record's target is the object's name**, so an imagined name must also be an identity key (at most 64
  characters, no `:`): a narrowing for names with `:`.
- **Fuzz reach is counted per example now** (`tests/test_extremes.py`): the old counts were calls, several per example.
  Main at 2109aa1 measured 24% / 18.5% / 3.5% per example (constructed, valid, masked); this branch 30.5% / 23.5% /
  2.5% on its own examples. The floors are 20% / 15% / 2%; masked sits at 2.5% against 2%.
- **Guards proved by planting** (each red, then restored): the batch split in two (bumps twice), a refused imagine
  that leaves a primitive painted, the record's target check removed, stage 2 on a 50 kg budget, occupancy skipped,
  and a mass off by one part in 10¹⁵ (the corpus digest). The first versions of two tests stayed green under their
  plants (the leftover paint, the budget) and were strengthened.
- **The brief is wrong about `m5_golden_recorder.py`:** it runs only inside a `git archive c6d4f10` (its header),
  where `place` and `World.advance` exist, and never steps; it is left unchanged. `burn.py` moved to records and still
  matches its committed golden (`burn.check_engine`).
- **Files beyond the brief's list:** `tests/_spec_corpus.py` and `tests/fixtures/imagination/` (under `tests/`),
  `tests/_imports.py` (an unused name the core's list no longer needs), and CLAUDE.md's line on imagined objects
  entering through `place`, rewritten on the owner's ruling (2026-12-06), beside the sentence the brief names.

## Open items this step leaves, each with an owner and a trigger

- The known gap `place-accepts-an-object-that-loses-most-of-its-geometry-or` says its bounds refusal closes at step
  5a's stage 2, which 6b built without it (owner's ruling, 2026-12-06: leave it). Its gate stays red and its
  `closes_at` is stale: the third planning session assigns it (O118).
- Design documents outside 6b's list still name `place` for imagine's validation: `generation_harness.md`,
  `fire_solid.md`, `kinematics.md`, `subcell_solids.md`, `boundaries.md` §2–§5, `sim_core.md` §13, `fire_model.md`,
  `docs/code_review.md`'s Call row and the roadmap's Phase 6 IP gate line. Owner: the next edit of each, or the third
  planning session.
