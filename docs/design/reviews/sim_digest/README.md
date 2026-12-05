# Step 6a's review: the per-tick digest, `region_id` and a loaded state

The step's brief is `docs/plans/next_steps/6a_digest_and_load.md`; the rules every step follows are
`docs/plans/next_steps/rules.md`. The diff reviewed is `phase1/sim-digest` against `origin/main`.

## Lenses

Executor, Architecture, Wire integrity, Determinism and replay, and Performance (§9's cost is a contract number). Each
reads independently; their reports are kept here verbatim, one file per lens and round.

## The stop rule (written before round 1)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left. Either way it is recorded here with its reviewer's trigger, and
  it becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25).

## What the author flags for the reviewers

- **The first frame of a loaded state** is the frame the run last published (its sequence and tick), not a frame
  stamped at the checkpoint's tick. The brief says "a loaded state publishes its first frame at its own tick"; a first
  build that stamped the checkpoint's tick broke replay fidelity (an observer read another `time_s` than in the live
  run, and one sequence named two ticks), so `sim_core.md` §2 now states the run's last frame. The owner is told.
- **`region_id` replaces the region masks** (world_v2 §2.4) rather than sitting beside them: the store keeps one u16
  array and a table of `(id, footprint, solid)`; `Region.cells` is found from the array when first read. No caller
  outside `simcore.core` changed. PR 1's overlap rule (`scene._check_no_solid_overlaps`) stays: `world_model.md` §5
  says the id array alone doesn't remove it, and `scene.py` is outside the brief.
- **The destroyed-region gap stays open**: destroyed cells stay owned because the reductions read them. Its file now
  names Phase 6's CSG footprints (D26) as its step.
- **Region-id exhaustion refuses with `out_of_range`**, not `fire_solid.md`'s `region_ids_exhausted`, which isn't in
  `refusals.py` yet; adding a code to the logged enum is outside the brief. An open item, below.
- **Measured** (§9's cost, best of 15 on the author's Mac, T3 tile 12 × 4 × 4.8 m): the five cell fields hash in
  1.57 ms at 0.1 m and 12.7 ms at 0.05 m (the four before `region_id`: 1.38 and 11.1 ms); combining takes 6.4 µs,
  nine times the 0.7 µs the old §9 text gave.

## Open items this step leaves, each with an owner and a trigger

- `region_ids_exhausted` joins `refusals.py`, and `grid._new_region` refuses with it: the step that adds fire's
  refusal codes (fire's 6.0b or later, `fire_solid.md` §5.3), triggered by its build.
- Removing `scene._check_no_solid_overlaps` and footprint-judged reach: Phase 6's CSG footprints (`world_model.md` §5).
