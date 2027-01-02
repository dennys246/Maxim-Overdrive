# Trust boundary, round on c5905641: the world owns the fuel store

Reader: Trust boundary (T). Copy: `<scratchpad>/review_own/trust`, `simcore.__file__` confirmed inside it. Interpreter
`<venv>/bin/python`. All plants restored; `diff -r` of `src`, `tests` and `scripts` against `tree` is clean.

## Findings

### To1 SHOULD-FIX: `World.fuel` hands out the live store, which anyone holding a world can change outside any window and without a token, and no scan sees it. Nothing in the deferrals covers `FuelStore.commit` or the settable `FuelDraft.tables`
`src/simcore/core/world.py::World.fuel`, `src/simcore/core/fuel.py::FuelStore.commit`, `::FuelDraft` (public
`tables` attribute), `tests/test_ownership.py`.

Before this commit, the store existed only in tests. Now every holder of a `World` reaches the live `FuelStore`:
`Applier` holds one, `Checkpoint.world()` makes one, and so does a test. `FuelStore.commit` doesn't check for an
open window, and `FuelDraft.tables` is a plain public attribute. So `d = w.fuel.draft(); d.tables = <anything>;
w.fuel.commit(d)` replaces the tables at rest. It skips `admit`, `judge`, overlap and the counter, and needs no
token.

Failure scenario (measured, plant P2 below): I added a function to `simcore/core/applier.py` that does exactly that.
It moved a built world's fuel from `(version 1, next_object_id 2)` to `(2, 9)` at rest. The next `sim.step(())`
succeeded and the checkpoint carried version 2. `tests/test_ownership.py` stayed green (108 passed).
`tests/test_fields.py`, `tests/test_laws.py` and `tests/test_input_allowlist.py` stayed green too (160 passed).

What is recorded:
- Architecture A2 (`store_architecture.md`) is deferred to the digest commit. Its fix is "FuelDraft.admit/append
  refuse without Topology's token" or adding them to `WORLD_EDITS`. The checklist's digest-commit line says
  "`FuelDraft` takes its token".
- Neither names `FuelStore.commit` or assigning `draft.tables`. A token on `admit`/`append` alone leaves this plant
  green.
- The window joining the store at PR (4) is recorded only in `world.py`'s module docstring. No checklist line under
  PR (4) and no backlog row or known gap carries it.

Today's only caller is `simulation._constructed`, so nothing ships wrong. The gap is that this commit published the
surface without recording it.

Fix (unverified), either option:
- (a) Extend the digest-commit checklist line: the token gates every path to new tables (`commit` accepts only a
  draft that was opened under the token; `FuelDraft.tables` becomes read-only, set only by `append`). Add a scan plant
  like P2 as its test.
- (b) Add a PR (4) checklist line: "`World.writing` composes the fuel store's draft and commit; a commit outside it
  raises", with P2 as the red test.

### To2 SHOULD-FIX: `Simulation.restore(..., documents=...)` doesn't hold the restored store to the documents, and the digest commit's named test won't catch it either
`src/simcore/core/simulation.py::_check_documents`, `src/simcore/core/checkpoint.py::Checkpoint.world`.

`_check_documents` checks the identity, and also "the material table and action limits its world holds" against the
documents. This commit adds a third thing the world holds that comes from the documents: the fuel store's limits and
components, and whether a store exists at all. It doesn't extend the check.

Measured (probe, then deleted), on a run built from `_fuelled()` and restored with `documents=_fuelled()`:
- `replace(cp, fuel=None)`: adopted, and the restored world's `fuel` is `None`. A world from documents now has no
  store.
- `replace(cp, fuel=replace(cp.fuel, limits=replace(limits, max_objects=10**6)))`: adopted with `max_objects`
  1,000,000. That is the limit PR (4)'s `imagine` would judge against.

The commit and the checklist do name "restore adopts unchecked until the digest commit". But the test that item
names ("a restore with one fuel column changed is refused") only covers the tables. Limits, components and presence
are not columns, so they stay unchecked unless the members hash them.

There is no input today (in-memory checkpoints from `take` only), so the `no input` row on `FuelStore.restored`
holds. The defect is that the closing test is scoped too narrowly.

Fix (unverified): `_check_documents` also refuses with `content_mismatch` when either holds:
- `checkpoint.fuel is None`;
- `(fuel.limits, fuel.components) != (inputs.catalogue.limits, component_order(inputs.catalogue.chemistry))`.

Alternatively, widen the digest-commit item's test to cover the three cases above.

### To3 NIT: the overlap test doesn't pin which `space_taken` it got
`tests/test_inputs.py::test_fuel_overlapping_fuel_refuses_the_world_at_construction`.

Scene read refuses fuel through a solid primitive with the same code. I checked that the second stick alone builds
(probe: `[second]` builds, `[first, second]` is refused with "a rod here overlaps fuel object 1"), so the test is
sound today. But a later edit to the fixture that moved the second stick into a primitive would keep it green while
the store's check went unexercised. Asserting `"fuel object 1" in str(caught.value)` would pin it (unverified).

## What I checked

- **Every scene-fuel rejection on the shipped path is a `Refused`, never a crash.** I ran `Simulation.from_documents`
  on 1,500 random fuel lists (seed 7; 1 to 8 entries; rods and slabs; good and bad recipes; in and out of the extent;
  duplicated entries). Outcomes: 634 `space_taken`, 428 `outside_extent`, 262 `out_of_range`, 51
  `kind_not_admitted`, 19 `unknown_recipe`, 106 built, **0 other exceptions**. A first run of 400 also produced
  `bad_axis`, again with no crash.
- **World limits at construction.** With two 1 m sticks and only the stick recipe, each limit refuses with its own
  code: `max_objects` 1 gives `world_limit_objects`, `max_segments` 60 gives `world_limit_segments`,
  `max_padded_nodes` 1300 gives `world_limit_nodes`, `max_surface_m2` 0.2 gives `world_limit_area`. With the board
  recipe present, the catalogue refuses first (`range_exceeds_limits`).
- **Fuel against fuel.** A coincident rod and a rod contained in another are both `space_taken`. The shipped default
  chemistry with a fuel entry gives `unknown_recipe`.
- **The width-0 fix and other shapes that could crash.**
  - A chemistry with components but a recipe with none: `sums_to_one` refuses it (an empty fsum is not 1), and so
    does `_references_resolve`.
  - With zero components, no recipe can resolve, so the store is always empty and `(0, 0)` is the only density shape.
  - `initial_density` and `np.tile` give `(n, k)` for any `k >= 1`, and `n >= 2`, because a length > 0 gives at least
    one segment and `max_nodes_per_part >= 1`.
  - `region_id` u2: `MAX_REGION_ID = 2**16 - 1`, which `new_row` refuses, so there is no overflow.
  - `FuelStore.__init__` raises an `IndexError`, not its `TypeError`, on a 1-D density. Only a forged or loaded
    snapshot reaches it, and that is the loader item's (Td2).
- **The four new gate rows' "no input" claims.**
  - `FuelStore.of` takes only an `inputs.build` catalogue that `FuelCatalogue` has judged. Its one raise is
    unreachable: `Tables.empty(len(components))`.
  - `restored` is called only from `Checkpoint.world()`, and no code builds a `Checkpoint` from bytes; `take` is the
    only producer in `src`.
  - `snapshot` and `FuelSnapshot` don't raise.
  - All four are true today; To2 covers what the loader will need.
- **Tests run:** `tests/test_ownership.py` (108 passed, clean and with plants), `test_fields.py` + `test_laws.py` +
  `test_input_allowlist.py` (160 passed, with the plant), `test_lint_gates.py` + `test_inputs.py` +
  `test_fuel_objects.py` (125 passed). The determinism hidden-source scan: 1 passed.

## Not findings

- `from_scene` with a fuel scene and no catalogue still raises the `TypeError` in `Scene._fuel_requests`. The shipped
  path (`from_documents`) always has a catalogue, and no `src` caller uses `from_scene`, so this is a programming
  error, not input.
- A refused construction leaves no store behind: the store is local to `_constructed` until `World` takes it.
- Restoring with documents a checkpoint from a `from_scene` world (fuel `None`) is refused, because `named` is `None`
  (`content_mismatch`).
- Body tables use the same draft/commit pattern behind `_STORE_TOKEN`. Fuel lacking that is A2's deferral, not new
  here, except for the surface To1 names.

## Answers

**Question W.**

(1) **No scan sees a fuel commit.**
- Plant P1 added a function to `simcore/core/applier.py` calling `store.commit(store.draft())` and
  `world.fuel.commit(world.fuel.draft())`, and one to `simcore/host/replay.py` calling
  `sim._world.fuel.commit(sim._world.fuel.draft())`. `tests/test_ownership.py`: **green, 108 passed.**
- P1's draft was unchanged, so its commit was a no-op. Plant P2 makes a real write: in `applier.py`,
  `d = store.draft(); d.tables = replace(d.tables, next_object_id=+7); store.commit(d)`.
  `tests/test_ownership.py`: **green, 108 passed**. `test_fields`, `test_laws` and `test_input_allowlist`: green, 160
  passed.
- At runtime, P2 moved a built world's fuel from version 1 to 2 and `next_object_id` from 2 to 9, at rest, with no
  window or token. The next step succeeded.
- None of the scans looks at fuel:
  - `WORLD_EDITS` is `destroy`, `paint`, `name_region` and `name_object`.
  - `OWNED_CALLS` is `as_writer`, `claim`, `constructing` and `adopt`.
  - The applier's `OUTCOME_CALLS` doesn't include `commit` or `draft`.
  - The writer scan sees subscript and channel writes only.
- Both plants were restored and the copy is clean.

(2) **Only partly recorded, and not with PR (4) as the trigger where it matters.**
- A2 (Architecture, `store_architecture.md`; deferred in `store_delta_architecture.md`) is held by the checklist's
  digest-commit line ("the registry declares Topology the fuel tables' writer, `FuelDraft` takes its token"). Its
  trigger is the digest commit, not PR (4). Its scope is `admit` and `append`, which P2 bypasses.
- The window joining the store "at PR (4)" is stated only in `world.py`'s module docstring. It is not in
  `docs/plans/checklists.md` (the PR (4) line covers range checks and `initial_density` only), any
  `docs/standards_backlog/` row, any `docs/known_gaps/` file or any fuel_objects fold report.
- So the answer shows a defect, filed as **To1**.
