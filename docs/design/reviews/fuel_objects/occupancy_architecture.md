# 6.0b PR (3) occupancy: Architecture lens

Reviewer: Architecture lens, an independent reader. Tree: the export `occ_export_architecture`, diffed against b0bea6ac
(`occ_review_diff.patch`). I made no mutations in the export.

## Findings

### A1 SHOULD-FIX: `docs/design/fire_solid.md` §3.1 "The guard", now worded so it can't catch the failure it names

**Defect.** The diff changes §3.1's guard from "sums each **law's** power into `material == AIR_ID` cells" to "each
**source's** power". In this codebase a source is a `HeatSource`, and `deposit.py` is "where a heat source's power
lands". The new guard therefore tests `Deposit`, which its "except `Deposit`'s fallback" clause already implies. The
rule it is meant to hold is that no law sends an object's ambient loss into air cells, and that loss is never a source's
power: 6.1 books it as `open_air_loss` from the object's own surface law. The section still says "An object's loss in
its cells turns it red", but under the new wording it doesn't.

**Failure scenario.** In 6.1 the solid law's ambient loss is wired, wrongly, as a write to the overlapped cells'
temperature. Every `HeatSource`'s deposit into air is still zero apart from the fallback, so the guard as §3.1 now
states it stays green. The checklist's own proof step ("Prove it by sending an object's loss to its cells") would fail
to go red, and 6.1 would only find out then, against a contract that already told it what to build.

**Why it's in scope.** The old wording was red today: heat conducts into air by design, as the checklist says. It needed
rewording, but the rewording swapped the subject (law → source) and kept the claim. The same sentence is now copied into
two more places (A4), so the weaker guard is stated three times.

**Proposed fix (unverified).** Reword the guard around what the object loses: "no law writes any part of a fuel
object's loss to a cell; a test sums, per tick, the object laws' writes to every cell's energy and requires zero". It
could also be "each law's power from a fuel object into any cell". Then restate nothing in the checklist or the gap; they
link to §3.1. Confirm with the owner that "agreeing the recommendation" (checklist) covered the wording and not only the
deferral to 6.1.

### A2 SHOULD-FIX: `docs/design/decisions/fire_model/O299-…md`, the claim that every point "lives in `fuel.object_holds` and its tests", is false, so the pending ruling can't be changed in one place

**Defect.** The record says: "Every one of them lives in `fuel.object_holds` and its tests." The task brief asks for the
O299 logic to be confined so the owner's pending ruling can change it in one place. In the tree it is split between two
modules:

| O299 point | Where it lives |
|---|---|
| (1) placed shape, (6) every state, (8) no rounding | `fuel.object_holds` |
| (2) surface included | `object_holds`, via its closed comparisons |
| (2) "the strike's width widens only the target's reach" | `applier._on_region`: `inside(region, sigma_m)`, and no margin in `owns` |
| (3) the target's own footprint wins | `applier._on_region`: `inside(region, 0.0) or …` |
| (4) the only effect is to exclude | `applier._check_region`, which refuses an object target first |
| (5) cell regions keep footprint boxes | `applier._on_region::owns`, the `None → inside(name, 0.0)` fallback |
| (9) it reads the fuel snapshot | `applier._on_region` |

**Failure scenario.** The owner rules (3) the other way, so an object overlapping the target's face within 1 mm should
win. Or the owner rules (2) to give objects a margin. The session applying the ruling edits `fuel.object_holds`, as the
record directs, finds nothing to change there, and may then "fix" it in the wrong layer. The tests named as holding the
points (`tests/test_object_only.py`) have no test for (3) or (5) in isolation, so a wrong edit can stay green.

**Proposed fix (unverified).** The cheap fix is to correct the record so each point names its site
(`fuel.object_holds` or `applier._on_region`). The structural fix, if wanted, is one function that owns strike-point
precedence. It would take the region table, the fuel snapshot, the target and the point, and return the owner. The
applier would then call it, and the O299 points would live in that one function and `object_holds`.

### A3 NIT: `docs/design/decisions/fire_model/O299-…md` point (7), "an object with no row owns nothing", doesn't match the code

In the code a region with no object row (`object_holds` returns `None`) falls back to its footprint box
(`applier._on_region::owns`). So a solid region with no row owns points by its box; it does not own nothing. An object
region without a row cannot exist today: `topology` names it and appends its rows in one request, and rows are
append-only. So the point is either vacuous or states the opposite of what is built. **Fix (unverified):** drop it, or
restate it as "a region with no object row is a cell region and owns by its footprint box (point 5)".

### A4 NIT: `docs/known_gaps/fuel-objects-lose-heat-…md` and `docs/plans/checklists.md` restate §3.1's costs and guard (one owner per contract)

The gap copies §3.1's three cost bullets word for word ("The costs, from §3.1:"), and it and the checklist both restate
the guard's definition. §3.1 itself asks for the gap to be "recorded … with its costs", so the copy is what the design
asked for. It is still two owners of the same list: edit one and the other goes stale. A1 shows the guard sentence is
already wrong in all three places at once. **Fix (unverified):** the gap owns the costs and §3.1 links to it (or the
reverse), and the checklist item says "§3.1's guard" without restating it. This is a choice between two owners; raise it
rather than pick one silently.

### A5 NIT: `src/simcore/core/fuel.py::object_holds`, a geometric predicate placed in the store module

`fuel.py`'s docstring scopes it as the store: tables, drafts, `judge`, commit. `object_holds` does two jobs. It looks up
a row, which is the store's job. It also tests whether a metre point lies in a `Box` or `Cylinder`, including the µm → m
conversion and the closed-surface rule, which is geometry. The shape types live in `overlap.py`, whose docstring says
"integers only, no float", and the placement → solid conversion lives in `fuel_geometry.py`. The scene primitives
already have their own `holds(at_um)`, integer and half-open (`scene.Box.holds`, `scene.Cylinder.holds`).

**Scenario.** The next consumer that asks "is this point in that object" will either call a store function for a
geometry question or write a third `holds`. Candidates are 6.1b's `kindle` target (§2's last row), contact (§3.2) and
S3's widening. Whichever it does, the metre/µm and closed/half-open rules drift apart.

**Fix (unverified):** split it into `fuel.object_solid(tables, region_id) -> Solid | None` (the store lookup) and a pure
`holds_m(solid, point)` next to `solid_of` in `fuel_geometry.py`. This is not a blocker. It matters more if A2's
structural fix is taken, because the O299 points would then sit in geometry plus one precedence function.

### A6 NIT: `src/simcore/core/refusals.py::CLASSES[OBJECT_ONLY_REGION]`, the refusal contract names only stage 2, but `Frame.reading` also produces it

The class is `_c(_2)`, and the generated `refusals.md` row says "stage 2 | built". Stage 2 means the reply is
`intent_result` and the input is logged. A `Frame.reading` refusal is neither: it reaches a lab instrument's `value()` or
`read()` as an exception. The code comment admits it ("which no stage carries"), but the generated contract table, which
is what readers use, doesn't. `NO_REGION`, which the bridge also raises at instrument construction, is classed
`(_M, _2)`: that is the precedent for a membrane-side producer. **Scenario:** a reader of `refusals.md` expects every
`object_only_region` to be a logged stage-2 outcome with a receipt (`test_stimuli_rows` maps it to one). A lab harness
that catches only `intent_result` refusals then crashes on a reading. **Fix:** either class it `(_M, _2)`, as
`NO_REGION` is, or add the reading path to the stage taxonomy. The second is a contract decision for the owner. Neither
is verified.

### A7 NIT: `src/simcore/core/checkpoint.py::Checkpoint.check`, `Frame.object_only` now rides in the checkpoint unchecked

`Frame.object_only` is derived state stored on the frame. The checkpoint carries the last frame whole and republishes it
as the restored run's first frame (`Simulation.restore`). `check()` promises to "refuse a checkpoint whose parts
disagree". It compares the frame with the grid and clock but not `frame.object_only` with
`fuel.object_only(self.fuel.tables, frame.cells.regions)`. Today checkpoints are built only in-process, so nothing can
disagree. **Scenario (trigger: step 9's save, O113, which "serializes" the frame):** a save carries `object_only`, or
rebuilds it from the wrong regions. Either way, the restored first frame lets `reading("rod", …)` return 0.0 or NaN, or
refuses a cell region. That is exactly the "reads as a measurement" case §2 exists to prevent. **Fix (unverified):** a
one-line cross-check in `check()` now, or a checklist item under step 9 saying the save derives `object_only` and never
stores it.

### A8 NIT: `src/simcore/core/simulation.py` (496 of 500 lines), frame publication repeated at two sites

Both `__init__` and `_publish` build a frame as `Frame(cells, _part(...), object_only=object_only(tables,
cells.regions))`. The required keyword argument is good: an omission fails in mypy and at runtime. But the module is 4
lines under its 500-line limit, and the next field on `Frame` repeats at both sites again. **Fix (unverified):** one
builder (`Frame.published(cells, bodies, fuel_tables)` in `frames.py`, or a module-level `_frame` in `simulation.py`)
makes the two sites one call and moves lines out of the module at its limit.

### A9 NIT: `src/simcore/adapters/sem/bridge.py::RegionInstrument.__init__`, `StructureModulator.__init__`, the object-only rule is applied in `region_parts` only

The constructors refuse `NO_REGION` and `NOT_SOLID` at construction, but they accept an object-only region. The root
guards hold: `Frame.reading` raises and the applier refuses at stage 2. So this isn't a hole, just an inconsistency. An
instrument built directly on `"rod"` constructs fine and then raises from `read()` inside whatever loop polls it. **Fix
(unverified):** refuse `OBJECT_ONLY_REGION` in the two constructors, which would make `region_parts`' early return
redundant but harmless. Alternatively, leave it and say in the docstring that the constructors are not the gate.

### A10 NIT: `src/simcore/core/frames.py::Frame.reading` computes the cells before refusing

`cells = self._region(region).cells` builds the whole-grid mask (a `cached_property`) before the `object_only` check
refuses. Nothing is wrong, but it computes work it then throws away. Moving the check to just after `_region(region)`,
which is still needed for `no region`, reads better. The same goes for the ordering comment.

### A11 NIT: `src/simcore/core/fuel.py::object_holds` uses float `** 2`

`scene.Cylinder.mask` carries a comment that `**2` goes through libm `pow`, which differs across platforms, and that
`r*r` is the portable form (B28). `object_holds` uses `(…) ** 2` for both the offset and the radius. Across machines only
the outcome class is promised. Still, a strike on a rod's curved side is exactly the kind of knife edge that comment
warns about. Use `d*d` (unverified; the Determinism lens's call).

## The question asked: is "has an object row" a sound definition of object-only?

**Yes, today, and it is the better implementation.** The design's "no cells AND an object row" reduces to "an object
row", because a region with a row can never have cells:
- `grid.name_object` writes no cell.
- A region gets cells only when it is named (`paint` / `name_region` create a new row; a later paint can only take cells
  to region 0 or to a new name, because `regions.new_row` refuses `name_taken`).
- A cell edit after a fuel insert in one batch is refused.
- Two existing tests pin it: `tests/test_fuel_objects.py:498` ("an object owns no cell") and
  `tests/test_scene_fuel.py:251`.

Testing `cells.any()` on every region at each publication would build a whole-grid mask per region per tick, for no
gain. The definition also keeps a gone cell region (cells, no row) as `region_gone`. The check runs before the gone
check in `_check_region`, so an object region is never misreported as gone. The one thing to watch is S3
(`subcell_solids.md` §4.3), which may give objects cells or occupancy; the §2 row already says S3 widens the rule. The
docstring states the reduction.

## What I checked and found sound

- **Layering:** `lint-imports` (export, `PYTHONPATH=src`): 18 contracts kept, 0 broken. `frames → refusals`,
  `applier → fuel`, `fuel → regions, geometry, overlap` and `simulation → fuel` are all core-internal. The bridge reads
  only `frames.latest.object_only`, through `FrameSource`, and never the simulation or the store.
- **Sizes, lint, types:** `lint_sizes.check_sizes` is clean on the six changed source files (simulation.py 496/500).
  `ruff check` is clean on the changed files and the new test. `mypy` is clean on fuel, applier, frames and bridge.
  `lint_contracts.check_contracts` and `lint_gates.check_gates` both return `[]` over the export.
- **Tests:** `test_object_only`, `test_frames`, `test_refusals`, `test_stimuli_rows`, `test_sem_bridge` and
  `test_sem_compat` give 161 passed (`-n 4`).
- **One owner for "which regions are object-only":** `fuel.object_only`, called at the two publication sites and the
  applier. The frame stores the result and doesn't re-derive it by its own rule. The `Frame.object_only` field is
  required and keyword-only, so a publisher can't forget it. All `Frame(` constructions are found and updated:
  `simulation.py`'s two sites, plus `test_frames`, which now uses `dataclasses.replace`. `Checkpoint` carries the frame
  whole (A7).
- **Observation consumers:** in `src/` only `bridge.py` (and `encoding.py`, which calls no `reading`) read `latest`. The
  protocol's surface test was updated. No test fakes implement `Observation`.
- **`fire_solid.md` §2's rows** for `_check_region`, `_on_region`, `region_parts` and `Frame.reading` match the code.
  The refusal sits at the root (applier stage 2, `Frame.reading`). `region_parts` returning nothing is a consequence of
  those, not the gate.
- **The root-cause shape of the refusal:** an object region used to fall through to `region_gone`, or read 0.0 and NaN.
  Now it is refused by name at both consumers rather than special-cased per caller.
- The refusal code is appended at 75, and the generated `refusals.md`, `digest_numbers.md` and decision index regenerate
  consistently with the records.

## What I didn't check

- The full gate (`prepush.sh`), coverage, diff coverage, Godot, the 0.05 m tier.
- Guard-deletion proofs. I reasoned that removing the `region_parts` early return, the applier check or `owns` turns
  specific tests red; I did not run it.
- Performance: `object_only` is built per act, and `object_holds` scans the objects table once per other solid region
  per off-footprint strike, so O(N²) at 2,000 objects. It is unmeasured and belongs to the Performance lens.
- Physics correctness of the ambient rule, and whether the owner's "agreeing the recommendation" covered §3.1's
  rewording (A1).
- Maxim-side effects of an `Entity` with no sensors or modulators from `to_maxim_entity`.
