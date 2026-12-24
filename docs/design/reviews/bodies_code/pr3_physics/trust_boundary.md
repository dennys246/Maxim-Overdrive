# Trust boundary review: 5b PR (3a), phase1/bodies-physics at 5bbb6b2c

## What I read and ran

Read: the charter's Trust boundary row; the diff's applier.py, imagination.py (`solid_cells`), body/stage2.py
(`join`, `leave`, `drop`, `room_for`), body/held.py, body/held_rows.py, body/need_files.py, body/needs/initial.py,
body/needs/registry.py, body/needs/run.py (bounds check), body/store.py (`Points`, `PointsDraft`), body/world.py
(`Navigation.solids`, `BodyTick`, `BodyState.restored`), simulation.py (`step`, `_run`), walk.py (`Solids`, `blocked`,
`open_point`, `rest_z`), scene.py (`_check_items`, `_check_items_in_open_space`), body/spec.py (`BodyInstance.read`),
scripts/gate_rows.py, scripts/gate_rows_bodies.py, scripts/lint_need_names.py, tests/_kindled.py, and the room_for
and initial-value tests.

Ran (copy at `work-trust/`, `simcore` import checked to resolve to it, PYTHONDONTWRITEBYTECODE=1):
- `probes-trust/edge_item.py`: the alley with one more scene item authored on the extent's far x (or y) face, then
  any `imagine`.
- `probes-trust/linear_rate.py`: a `linear` need whose store has no `rate`, a negative `rate`, or a `rate` in K.
- Plant 1: `Applier._imagine`'s `room_for` call replaced by `pass`. Red: 4 cases of
  `test_a_solid_imagined_where_an_item_rests_or_a_body_stands_is_refused_at_every_grid`; nothing in
  `tests/test_bodies.py` went red. Restored (diff against tree clean).
- Plant 2 (a proposed fix): `room_for` clamps the item's cell index to the grid. The edge-item probe then succeeds;
  the room_for and held-item tests pass (9 passed). Restored (diff clean).
No full-suite baseline was taken: I ran only targeted tests, and each run is reported above.

## Counts

BLOCKER 0, SHOULD-FIX 3, NIT 3.

## Brief point 2 (O262 R4): confirmed, with one crash (SF-1)

Every path from an `imagine` record to the cells goes through `Simulation.step` → `_run` (inside
`self._world.writing(...)`) → `Applier.apply_record` → `_imagine`. `apply_record` checks `stage2.down` first, then
routes `Imagine` to `_imagine`. `_imagine` calls `imagination.judge`, then `stage2.room_for(t, solid_cells(...))`,
and only after both does `resolve((), requests(...))` hand Topology the batch. Both refusals (`SpecRejected`,
`ActionRefused`) return before `resolve`, so a refusal writes nothing. `_region_act` now raises `TypeError` for an
`Imagine`, and `Applier.apply` is gone, so no record can skip `room_for`. The only other callers of `judge` and
`requests` are `imagination.validate` (writes nothing) and the spec-gen scorer `spikes/specgen/score.py` (an empty
grid of its own, not the world). `t.solids()` is keyed on (material version, topology version), so a second imagine
in one tick checks against the first. Plant 1 shows the check is guarded. The one hole is SF-1: `room_for` itself can
raise something other than a refusal.

## Findings

### SF-1 SHOULD-FIX: any `imagine` crashes the tick when a scene item sits on the extent's far face

`src/simcore/core/body/stage2.py::room_for` indexes `solid[x // d, y // d, z // d]` with no bound.
`scene.py::Scene._check_items` accepts an item at `0 <= c <= e`, so the extent's far face is allowed. On that face no
primitive `holds` the point, so `_check_items_in_open_space` lets it through. `motion`'s rest keeps x and y as they
are (`rest_z` clamps its own lookup but never the stored position). The item therefore stays at `x == extent`
forever.

Failure scenario, reproduced (`probes-trust/edge_item.py`): the alley (12 x 4 x 4.8 m) plus an extinguisher at
`at_m: [12.0, 1.2, 0.4]`, at 0.2 m. After one tick, an `imagine` of a 0.4 m box at (1.0, 1.0, 0.4), nowhere near the
item, raises `IndexError: index 60 is out of bounds for axis 0 with size 60` from inside the window. The y face
behaves the same way (`index 20 ... axis 1`). The window rolls back cleanly (tick stays 2, and the next empty step
runs). But the exception is not a `Refused`, so it goes past the host's handlers in `host/server.py`, which catch
only `Refused`, `ConnectionClosed` and `TimeoutError`. The result is the case the client-is-untrusted rule forbids:
a client's well-formed `imagine` crashes the session. It happens on every imagine for the life of that world, and it
replays the same way. No shipped scene places an item on the far face, which is why I rate this SHOULD-FIX and not
BLOCKER. It is new with this PR: before O262, no code indexed the grid by an item's stored point.

Root cause: two conventions for a point on the extent's far face. The scene gate uses a closed interval;
`open_point` and `room_for` use half-open. Fix, either way:
- (a) Refuse `c == e` for items (and spawns) in `Scene._check_items`, half-open like `open_point`. Root-cause, but it
  is a scene-format rule change. *Unverified.*
- (b) Clamp the index in `room_for` as `rest_z` does:
  `i, j, k = (min(c // d, n - 1) for c, n in zip(item.pos_mm, solid.shape, strict=True))`. *Verified* by plant 2:
  the probe succeeds, and the room_for and held-item tests pass.
Either way, a test that places an item on the far face and imagines must ship with the fix.

### SF-2 SHOULD-FIX: the `linear` law's `rate` is never checked when the need registers, so a need file reaches an in-window exception

`src/simcore/core/body/needs/registry.py::_need` and `Linear.step`. `Linear.step` reads
`spec.params["rate"]["value"]` for each store, but registration checks only names, law, version, cadence and units.
Reproduced with `probes-trust/linear_rate.py`, a `linear` need joined in the alley:
- Store with no `rate`: registers and joins, then at tick 10 (its 1 s cadence) `KeyError: 'rate'` is raised inside
  the window. Every retry raises the same way, so the world cannot advance.
- `rate: -1000`: tick 10 raises `StoreBoundExceeded ... [1010.]`. `run.py` calls this "an engine error, never input",
  but here it is reached from a data file.
- `rate` in `K` (not a per-second unit of the store's quantity): accepted, and it runs.
Today no need ships (no `data/needs/`), so the shipped path doesn't reach this. 3b's warmth ships through this
registration and this loader. The trust-boundary rule is that every loader refuses bad files before anything runs,
and the registry's own docstring lists "refuses, before anything runs".

Fix (*unverified*): at registration, `Linear` checks that each store has a `rate` that is finite and ≥ 0, with a unit
of the store's unit per second. Each refusal gets a test, and a row goes in the gate registry (SF-3).

### SF-3 SHOULD-FIX: two new gates have no row in the gate registry

The charter requires a row for each gate. This PR adds two gates with refusal paths and registers neither:
- `src/simcore/core/body/needs/initial.py::initial_values` refuses a join's `initial_stores`
  (`dangling_reference`, `out_of_range`) and a missing archetype initial (`missing_field`). Its input is the body
  instance a join carries inline from a log others hold (`BODY_INSTANCE`, `held_by_others=True`). It is a stage-2
  check on untrusted input, the same kind as `room_for`, which did get a row. Its refusals are tested
  (`test_need_laws.py::test_an_override_naming_no_store_or_outside_its_bounds_is_refused`,
  `test_need_run.py::test_a_join_whose_instance_starts_a_store_outside_its_bounds_is_refused_and_writes_nothing`), so
  only the row is missing.
- `src/simcore/core/body/needs/registry.py::NeedRegistry` (`_need`, `_coupling`, `_ticks`, `_quantities`) refuses
  need and coupling files for unknown laws, mismatched names or versions, fractional cadences and non-quantity units.
  These are checks on data-file input that the format can't state, the same kind as `ItemTypes.build`, which has a
  row.
`lint_gates` is silent because neither module is in `GATE_MODULES`/`BODY_GATE_MODULES`. Failure scenario: a later
change drops a refusal path from either gate, and no registry row or `check_gates` problem flags the gate as needing
its rejection tests. Fix (*unverified*): add both modules to `BODY_GATE_MODULES` and add their rows (`authorization`
for `initial_values`, `validation` for the registry), naming the test files above.

### N-1 NIT: the `room_for` gate row names a test file that doesn't guard it

`scripts/gate_rows.py`, row `src/simcore/core/body/stage2.py::room_for` → `tests/test_bodies.py`. With `room_for`
removed (plant 1), nothing in `tests/test_bodies.py` goes red. The red cases are in `tests/test_rest_cross_grid.py`.
`test_bodies.py` holds only the accepting control (`test_a_solid_may_be_imagined_where_a_held_item_was_last_let_go`)
and an indirect use. Point the row at `tests/test_rest_cross_grid.py`.

### N-2 NIT: an unreachable fallback in `held._offered`'s spent message

`src/simcore/core/body/held.py::_offered`: `pays` returns True whenever `kind.consumable is None`, so the
`else "charge"` arm of the message can never run. Branch coverage doesn't see it because it is inside an expression.
Drop the conditional and read `kind.consumable.name` (with an assert or a type narrowing).

### N-3 NIT: `lint_need_names` checks nothing today and crashes on a malformed need file

`scripts/lint_need_names.py::need_names`/`_members`: no `data/needs/` ships, so `check_need_names` returns `[]` from
its first `if not names`, and the lint is vacuous until 3b. Separately, a need file whose `plant_inputs` entry is a
bare string (`plant_inputs: [capacity]`) raises `TypeError` in `_members`, where the docstring's "a file the lint
can't parse is a finding" would report it. Only repo files feed it, so this is a robustness NIT, not a trust gap.

## Checked and clean

- **Ordering of room_for:** `judge` is grid-only, and `room_for` reads the tick's drafts at the record's place in the
  batch. A join or drop later in the same tick re-reads the solids (the version key), so neither can land inside the
  new object. A drop earlier in the tick leaves an unrested item at its drop point. An imagine over that point is
  refused, and one beneath it lets the item rest on the object in step 2. Nothing is buried.
- **Join and initial stores:** `initial_values` runs before any row is written (`bodies.rows`, `points.add`), so a
  refused join writes only `last_actor_id`, by design (O224 R9). NaN or ±inf overrides fail the bounds comparison
  and are refused. Overrides for site-set stores fill every point.
- **Need and coupling file schemas:** bounds and ranges are finite and ordered, initial values lie within them, the
  wire scale fits i32 for every value in bounds, a wire scale on a site-set store is refused, and band margins are
  checked. Couplings write plant inputs only and read stores only (a `ValueError`, programming error), with one
  writer per input.
- **Kindle:** `_offered` now uses `held_rows.pays`, the same rule as `held_charged`. The target check (`_target`,
  reach, one pilot per region) is unchanged by this PR.
- **Checkpoint `body_points`:** `BodyState.restored` checks only field names, not shapes, finiteness or bounds. Today
  a checkpoint comes only from `Simulation.checkpoint` in memory, with no reader from bytes, so this is no trust
  boundary yet. The save-v1 reader will need these checks.
