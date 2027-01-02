# Delta round 3 (owner's rulings fold): Executor + Architecture

Scope: the export at `scratchpad/export_rulings` (not a git repo). Imports proven to land in the export
(`simcore.__file__` and `tests._fuel.__file__` both under `export_rulings/`). Mutations ran in a separate scratch copy
(`scratchpad/d3mut`), each restored and checked byte-identical with `cmp`.

## What I ran

- `pytest -n 2 tests/test_object_only.py tests/test_act_validation.py tests/test_bodies.py`: 325 passed, 1 skipped
  (the 0.1 m tier test, `MAXIM_OVERDRIVE_ALL_TIERS` unset), 6 xfailed.
- `pytest -n 2 tests/test_replay.py tests/test_frames.py tests/test_validation.py tests/test_determinism.py`: 576
  passed, 2 failed. Both failures are `test_validation.py::test_every_shipped_*`, which call `git ls-files` and fail
  with exit 128 because the export is not a git checkout. This is an artifact of the export, not a finding.
- Mutation M1, `kindle.target` with the `or name in object_only` exclusion dropped: the kindle test goes red at
  line 222 (`['rod'] == []`).
- Mutation M2, `applier._body_act` passing `objects = frozenset()` with `target` intact: the kindle test goes red at
  line 234 (`success True != False`). The full act through the simulation is therefore proven on its own, not only
  `target()`.
- Bridge mutations. Removing `_refuse_object_only` from `RegionInstrument` alone, or from `StructureModulator` alone,
  leaves the two new `test_act_validation` tests green: the other builder still refuses. Removing both turns both new
  tests red. Each single builder is guarded elsewhere: `test_frames.py::test_a_region_instrument_refuses_an_object_only_region`
  and `test_validation.py::test_a_structure_modulator_refuses_an_object_only_region` exist. I did not mutate against
  those two files in this round.
- A probe of `to_maxim_entity` with pymaxim present:
  - `"rod"` → `object_only_region`
  - `np.str_("rod")` → `object_only_region`
  - `["rod"]`, `7`, `None` → `no_region`
  - with `HAVE_MAXIM = False` → `RuntimeError` before any region check
- A probe of `target` on the rod scene:
  - (2000, 450, 600) and (2000, 430, 600) gave `['rod', 'wall_south']` before the exclusion and `['wall_south']` after.
  - (2000, 430, 600) lies inside the rod's cylinder.
- Tooling:
  - ruff check and format: clean on all 7 touched files.
  - mypy: clean on the 4 source files.
  - `lint_sizes.check_sizes` with the pyproject limits: clean on the 4 source files.
  - Module lengths are 132, 126, 272 and 260 lines.
  - `fire_solid.md` is 5,892 words, within the 5,901 limit.
- Read-only `git show` in the worktree: at 396ae10, `kindle.target` did not exist and neither did `src/simcore/core/fuel.py`.

## Findings

**SHOULD-FIX 1: `docs/plans/checklists.md` ("Mid-tick fuel" bullet) misses the new reader of the committed store.**
`applier._body_act` now computes `object_only(self._world.fuel.tables, t.grid.regions)`. That reads the committed
store, the same as `_check_region`, `_on_region` and `Frame.object_only`. The bullet lists those three as the things
PR (4) must move to the draft's tables, but not this one.

Failure scenario in PR (4): a batch holds an `imagine` that inserts a fuel object, followed in the same tick by a
`kindle` beside it.
- The object's region is already named in `t.grid.regions`, because Topology resolves per record.
- Its row is only in the draft, so the region is not in the committed object-only set.
- `target` therefore names it, and a pilot is lit on an object-only region, which is exactly what ruling 2 forbids.

Today nothing inserts fuel mid-tick, so this is not live. Fix (unverified, a docs change): add
"`_body_act`'s kindle exclusion" to the bullet's list.

**SHOULD-FIX 2: `docs/design/fire_solid.md` §2 table, row "`kindle`'s target", "Today" column.**
The table is headed "read at 396ae10". At that commit there was no `kindle.target` and no fuel store, so the old "none"
was the truthful reading. The new "solid regions' boxes, objects' too" describes the state after #198, not 396ae10.

Fix (unverified, no word growth): restore "none" in "Today", and say in the 6.0–6.1 column: "cell regions' only
(PR (3), owner 2027-01-01); 6.1b, `torch_pilot.md` §3".

**SHOULD-FIX 3: attribution of ruling 1's wording, `fire_solid.md` §3.1 "The guard" and the checklist's "wording ruled by the owner".**
The owner's sentence was: "every writer of temperature except heat's conduction and Deposit's fallback puts zero power
into air cells". The doc's text adds four qualifiers the owner did not state:
1. "within a step";
2. conduction "checked to sum to zero over the grid";
3. `Deposit`'s fallback narrowed to "a source an act made";
4. "§3.2's contact writes solid cells only".

All four narrow the exemptions, so the guard is stricter, not looser. "A source an act made" is true of the code today:
the only `HeatSource(` producers in `src/` are `applier._ignite` and `held.kindle`, plus checkpoint restore. The
substance is defensible. But the checklist attributes the wording to the owner while the text is the author's
elaboration.

Two ways to fix it:
- quote the owner's sentence and mark the qualifiers as the author's, pending confirmation; or
- ask the owner to confirm the qualifiers.

This is a reporting and honesty issue, not a code defect.

**NIT 1: `tests/test_object_only.py::test_a_kindle_never_targets_an_object_only_region` only tests the "nothing left" case.**
The ruling's visible behaviour change is bigger. A kindle near both a rod and the wall, or aimed inside the rod's
cylinder (2000, 430, 600), used to be `ambiguous_point`. It now lights `wall_south`, with the sphere source placed
inside the rod.

This is option (a) as ruled, but no test pins it. Suggested assertion (verified by probe, not added):
`target(regions, (2000, 450, 600), object_only=frame.object_only) == ["wall_south"]`. Whether a kindle aimed into an
object should light the wall behind it is worth one line to the owner; see interpreted decision (b) below.

**NIT 2: `applier.py::Applier._body_act` computes `object_only(...)` for every v1 act** (move, gaze and the rest),
although only `Kindle` reads it. The cost is O(rows + regions) plus a snapshot object per act, which is negligible
today. It could be computed in `_body_stage2`'s `Kindle` case instead, but the required keyword-only `objects=` is the
right shape for the project's push-invariants rule. Optional.

No BLOCKER found.

## Per-question answers

- **Callers.** `kindle.target` has three callers: `held._target`, `tests/test_object_only.py` and
  `tests/test_bodies.py:622-624`, all updated. `held.kindle` has two: `applier._body_stage2` and
  `tests/test_bodies.py:490`, both updated. There are no callers in `scripts/` and no other entity builder in `src/`.
  The keyword-only required `object_only=` makes a missed caller a `TypeError`.
- **State and timing.** `t.grid` is `self._world.grid`, the same object (`simulation._run` passes `grid=self._world.grid`).
  The fuel tables are the committed store's snapshot. This is correct for 6.0b because object rows appear only at
  construction, and a burnt-out object's row stays. It becomes wrong only under PR (4)'s mid-tick fuel (SHOULD-FIX 1).
- **Determinism and replay.**
  - No shipped scene under `data/` has `fuel:` entries; `alley_box.yaml` has `fuel: []`.
  - The only fixture with fuel is `tests/fixtures/formats/v3/scene.yaml`, a formats fixture, not a replay.
  - The replay logs in `tests/fixtures/replay/v2/` contain kindles but no fuel objects, so no recorded outcome changes.
  - `test_replay.py` and `test_determinism.py` passed.
- **Dropping the explicit `to_maxim_entity` refusal.** Correct. `region_parts` refuses through `RegionInstrument`,
  whose constructor runs first, so nothing is built. A non-string region still gets `no_region`. Without pymaxim,
  `RuntimeError` comes first for every region, which is right, since no entity can be built at all. This resolves DW-4:
  both entry points now refuse.
- **O299 point 3 against `applier._on_region`.**
  - `return inside(region, 0.0) or not any(owns(r) for r in others)`: the target wins anywhere in its own footprint box
    before any shape test.
  - Scenes allow cylinder primitives (`scene.CYLINDER`), so a round cell post's box corners are the post's.
  - Object-only targets never reach `_on_region`, because `_check_region` refuses them first.
  - The text matches the code. O299's title and its "pending" mark stay, as ruled.

## Status per ruling

1. **§3.1 guard wording, pending mark dropped: met in substance.** No "pending" remains in `fire_solid.md`. The text
   extends the owner's sentence with four stricter qualifiers, yet is attributed to the owner (SHOULD-FIX 3).
2. **Kindle option (a): met.**
   - Object-only regions are excluded from the candidates.
   - The test returns ['rod'] before and [] after at (2000, 490, 600), and includes a full kindle act through
     `sim.step`: `not_on_surface`, no pilot, sources unchanged.
   - Proven red by M1 and by M2 separately.
   - fire_solid §2's kindle row and O299 point 4 are corrected. The row's "Today" column is now wrong for its stated
     commit (SHOULD-FIX 2).
3. **`to_maxim_entity` refuses an object-only region: met.** Pending mark gone, test present, proven red with both
   builders' checks removed. DW-4 is resolved by making `region_parts` refuse too.
4. **O299 point 3 records the footprint-box scope: met.** It matches `_on_region`, and O299 stays pending overall.

## Decisions I interpreted

- (a) I treated the four qualifiers in §3.1 as the author's elaboration rather than the owner's wording, since the
  relayed ruling lacks them.
- (b) I read option (a) as permitting a kindle aimed into an object to light the cell region behind it. This follows
  from excluding objects from the candidates, but nobody has stated it.
- (c) I read fire_solid §2's "Today" column as pinned to 396ae10 by its heading.
- (d) I counted the single-builder guards in `test_frames.py` and `test_validation.py` as covering the builders,
  without mutating them in this round.
- (e) I treated the two `git ls-files` failures as artifacts of the export.
- (f) I used a read-only `git show` in the worktree once, to establish what 396ae10 contained.
