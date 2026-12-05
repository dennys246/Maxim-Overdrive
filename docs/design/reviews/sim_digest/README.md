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

- **The first frame of a loaded state** is the frame the run last published, republished as it was (the fold carries the
  frame object itself, after D1), not a frame stamped at the checkpoint's tick. The brief says "a loaded state
  publishes its first frame at its own tick"; a first build that stamped the checkpoint's tick broke replay fidelity
  (an observer read another `time_s` than in the live run, and one sequence named two ticks), so `sim_core.md` §2
  states the run's last frame. The owner is told.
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

## Round 1: the author's fold notes

The five reports are `round1_*.md`, committed verbatim before the fold (53f351e). Each finding's status is the delta
round's reviewers' (O25); this table is the author's account of what the fold did.

| Finding | Fold |
|---|---|
| A1 (BLOCKER), P1 | `CellStore.regions` caches its `Region` objects, keyed on `field_version("region_id")`, the topology version and the table's length, and builds them over `_frozen("region_id")` (the owner at rest, the frozen view in a window). A `Region` refuses a writable array; `ids` has no default (A8, E6). Frames share masks again. |
| A2, W1 (BLOCKER) | `MaterialGrid.authored`, set only by `empty`; `Simulation(world)` refuses cells that aren't a new world's. A checkpoint's world isn't authored. A stepped grid can't be passed again either (`adopt` refuses a second simulation). |
| D1, E1 | A checkpoint carries the last published `Frame` and `restore` republishes it. `Simulation.checkpoint` hashes its members from the state it takes, in a digest of its own, not the last tick's. |
| W2, D3, A9 | Member 4 rows carry each region's `solid` (the tick-1 golden is re-recorded for it). `Checkpoint.check` refuses a tick, frame, exposure start, sources or region ids that disagree with each other, before anything is built. |
| A3, W3 | The owner's ruling, O119: the registry's `snapshot` column is gone; `simcore.protocol.encoding.CHANNELS` maps fields to channels, a test holds it to the registry, and an unmapped field is drawn raw under its name. `sim_core.md` §6 says so in place. |
| A4 | Files beyond the brief's list, listed below. |
| A5 | `SimConfig` and `T3` move to `simcore.core.config` (public surface, forbidden to the membrane); the checkpoint imports it directly and `typing.TYPE_CHECKING` leaves the core's allowlist. `simulation.py` re-exports both (`__all__`). |
| E2 | `test_a_region_named_between_ticks_moves_the_regions_member_and_still_restores`. |
| P2, W5 | §9's cost now names the physics- and strike-tick increase (30–40%); member 1 says "cell field", member 4 "digest text", and the rehash key "a field's `field_version`, the regions' included". |
| P3 | `array_member` hashes the array's buffer, no `tobytes` copy. |
| A7 | `take` keeps the members it is given; only the simulation filters per-tick members. |
| E3, A11 | Left: `empty` takes the scene's ambient for temperature by design; the registry's docstring now says so. |
| E5 | The three test comments corrected; restores at ticks 2 and 11 added. |
| W6 | `test_the_snapshots_channels_are_the_v0_display_set_in_order_and_name_only_registry_fields`. |
| D2 | Covered by the D1 test (a restore after a raising publication); rollback restores were already matched. |
| D4, E4 | Open item below (the law tuple isn't in the checkpoint). |
| A6, A10, A12, P4, W4 | Left, each with its trigger below. |

**Files beyond the brief's list (A4).** `src/simcore/core/frames.py` (a frame carries every registry cell field, the
registry's reader the brief asks for); `checkpoint.py` and `config.py` (new core modules, like `tick_digest.py`);
`pyproject.toml` and `tests/_imports.py` (the import contracts and allowlists every new core module must join);
`src/simcore/protocol/encoding.py` is listed. The brief's list names `src/simcore/core/` with examples; these are
read as inside it, recorded here for the owner.

## Open items this step leaves, each with an owner and a trigger

- `region_ids_exhausted` joins `refusals.py`, and `grid._new_region` refuses with it: the step that adds fire's
  refusal codes (fire's 6.0b or later, `fire_solid.md` §5.3), triggered by its build.
- Removing `scene._check_no_solid_overlaps` and footprint-judged reach: Phase 6's CSG footprints (`world_model.md` §5).
- The law tuple in the checkpoint (D4, E4): `restore` takes `laws` from its caller, `DEFAULT_LAWS` by default. Owner:
  6c's log header (which hashes the tuple) or step 9's save, whichever reads a checkpoint back first.
- `tick_digest.py` mixes the byte scheme with the state's members (A6): split when a second caller needs the scheme
  alone (6c's log reader).
- `sim_core.md` §7's measured cache cost (A10): kept in `reviews/sim_tick/`; B5's turn-time budget restates it.
- `restore`'s `cls.__new__` then `cls._adopt` (A12): left; revisit if a third constructor joins.
- `region_id` copied at window open and commit on ticks that don't write it (P4, 0.14 ms at 0.05 m): B5's profile pass.
- `client/tests/fixtures/snapshots/FIELDS.md` still says the engine has no region ids (W4): `client/` is outside the
  brief; the owner, or step 7, which wires the `region` channel.
