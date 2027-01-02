# Architecture, round 1: 6.0b PR (2), the fuel store (c3b4b4f0)

## What I checked

- Read: the brief, `commits.txt`, the diff's file list and the source diffs of `fuel.py`, `fuel_rows.py` (head),
  `topology.py`, `scene.py` (build, checks, format), `scene_fuel.py`, `world_limits.py`, `limits.py`, `inputs.py`
  (`build`), `fields.py` (registry, fuel rows), `simulation.py` (`from_scene`, `from_documents`), `pyproject.toml`'s
  contract additions; `fire_solid.md` §1.1–§1.4, §5.2, §5.3 as they stand at c3b4b4f0; `sim_core.md` §5.1; the plan
  `6_0b_fuel_objects.md` (scope, files); decisions O265, O267, O280; both known gaps; `tests/test_ownership.py`'s world
  edit and token scans.
- Ran (in `<scratchpad>/review_store/architecture`, `<venv>` python, `PYTHONPATH=src`): `simcore` resolves inside the
  copy; `test_scene_fuel.py test_fuel_objects.py test_overlap.py test_fields.py test_ownership.py`: 232 passed, 2
  xfailed.
- Mutations (each restored, `diff -r src`/`tests` against the tree clean):
  1. Appended to `scene_fuel.py` a function that calls `draft.append(draft.admit(new), region_id=0)` directly,
     bypassing Topology: `tests/test_ownership.py` stays green (108 passed). Basis of A2.
  2. Replaced `scene_fuel.OVERLAP_TOLERANCE_UM = 1000` with `from simcore.core.fuel import OVERLAP_TOLERANCE_UM`:
     `test_scene_fuel.py test_fuel_objects.py` 86 passed, 2 xfailed; no import cycle. Basis of A3's fix.
- Callers: grepped `src scripts` for `FuelStore`, `.draft()`, `InsertFuel`, `catalogue=` and `scene.build(`.

## Findings

### A1 BLOCKER: the store has no shipped caller, and a fuel scene crashes the shipped path with `TypeError`
`src/simcore/core/simulation.py::Simulation.from_documents`, `::Simulation.from_scene`,
`src/simcore/core/scene.py::Scene._fuel_requests`.

Nothing in `src/` or `scripts/` constructs a `FuelStore` or passes `catalogue=`/`fuel=` to `Scene.build`; only tests do.
Both `Simulation` constructors call `scene.build(materials, dx_m=dx_m)`. Scenario: a v3 scene with one valid `fuel:`
entry passes `Scene.from_dict` and `inputs.build` (format, extent, primitive overlap and ambient are all judged), then
`Simulation.from_documents` raises `TypeError("a scene with fuel entries is built with the fuel catalogue and the fuel
store's draft")`. The host gets an untyped programming error, not a `Refused`, for a document every gate accepted. The
commit says this half "waits for O275 on main". But O265, the record that defines this PR, says PR (2) is "fuel
objects from the scene, digested and replayed" and was "kept whole because a store whose rows go undigested breaks
replay". At this head the PR is the capability without its caller ("a fix ships with a caller"). Nothing pins the
missing half either: no strict red gate, no `TEMPORARY` marker, no roadmap row.
Fix (unverified): land the Simulation-owns-the-store and digest commit in this PR before it leaves draft, as O265
requires. If it must merge first, make the shipped constructors refuse fuel entries with a `Refused` and add a strict
red gate (`raises=Refused`) that names the follow-up, so the gap is visible and flips when the follow-up lands.

### A2 BLOCKER: the registry still says the fuel tables have no writer, and nothing holds Topology to being their one writer
`src/simcore/core/fields.py::FIELDS` (the reserved `fuel_objects`/`fuel_segments`/`fuel_nodes`/`fuel_pending` rows
and the module docstring), `src/simcore/core/fuel.py::FuelDraft.append`, `::FuelDraft.admit`,
`tests/test_ownership.py::WORLD_EDITS`.

The commit claims "Topology is the tables' one writer", and §5.1 requires every write to a field to be declared. Yet
the registry still lists the three tables `reserved=True` with writers `()`, and its docstring says "no storage and no
writer until 6.0b builds `FuelStore`", which is now false. `FuelDraft` takes no token: any module holding a draft can
append rows. The ownership scan looks only for `destroy`/`paint`/`name_region`, so a bypass goes unseen (mutation 1:
a direct `draft.append` from `scene_fuel.py` leaves `test_ownership.py` at 108 passed). The plan's item 1 also says to
retire `fuel_pending` ("O216 holds nothing between batches"), and it is still in the registry.
Fix (unverified): declare `TOPOLOGY` (and `LOADER` for the saved tables) as the writers and drop `reserved`. Retire
`fuel_pending`. Make `FuelDraft.admit`/`append` refuse without Topology's token (as `grid.as_writer` does for cells),
or add them to `WORLD_EDITS` with `fuel.py` and `topology.py` as the allowed sites. If declaring storage has to wait
for A1's commit, that commit must carry the change, and the stale docstring should be fixed now.

### A3 SHOULD-FIX: two owners of §1.3's 1 mm tolerance
`src/simcore/core/fuel.py::OVERLAP_TOLERANCE_UM`, `src/simcore/core/scene_fuel.py::OVERLAP_TOLERANCE_UM`.

Two literals of `1000` state one contract, and the second's own comment says it is "as the store judges fuel against
fuel". If one is edited (say 6.2 retunes the tolerance), scene read judges fuel against solids at one tolerance and
the store judges fuel against fuel at another, and no test notices: the tests import the scene's copy. The message
strings "by more than 1 mm" are hard-coded in both places too.
Fix (verified, mutation 2): `scene_fuel` imports the constant from `fuel` (`scene_fuel` already reaches `fuel` through
`topology`, so this adds no cycle). The message should format from the constant.

### A4 SHOULD-FIX: `fire_solid.md` still states the rules O280 and O267 replaced
`docs/design/fire_solid.md` §1.3 ("Overlap and contact are judged on present geometry"), §5.2 ("`fuel:` entries",
"Scene"), and the status line.

O280's owner cell is §1.3, but §1.3 still says a fuel object may not overlap "any solid region's present geometry".
That is the pre-O280 rule. The code judges a scene entry against authored solid primitives, air carves ignored, and
judges no imagined fuel at all. §5.2 still admits "`rod` with a finite non-zero axis", which O267 replaced (§1.1 was
updated, §5.2 was not), and still says "`SCENE` is v1". The status line lists O215–O220, O264 and O265 as amending the
document, but not O267 or O280. Someone reading the contract's owner section gets rules the code doesn't follow.
Fix (unverified): point §1.3's overlap bullet to O280 (scene entries against authored solids, carves ignored, a Known
gap; imagined fuel waits for S1). Make §5.2 cite O267's axis rule and the current scene version. Add O267 and O280 to
the status line. Keep the word count flat.

### A5 NIT: Topology does not hold O216's "lands at the end of its batch"; the caller does
`src/simcore/core/topology.py::apply`.

`apply` carries out an `InsertFuel` wherever it falls in the batch. §1.4's end-of-batch rule holds today only because
`Scene.build` puts `*inserts` after `*paints`. PR (4)'s `imagine` will be a second call site that must remember to do
the same: the "repeated at each call site" shape. A batch of `[InsertFuel, Paint]` is applied as given.
Fix (unverified): have Topology apply a batch's inserts after its cell edits, or refuse an `InsertFuel` that is
followed by a cell request.

### A6 NIT: two claims overstate what the code does
- The commit says the ambient cap is refused "on every catalogue-backed scene build".
  `Scene._fuel_requests` returns before `check_ambient` when the scene has no fuel entries, so a fuel-free scene built
  with a catalogue is not checked. That is harmless (O179 R1 is about fuel surfaces), but the claim is wrong.
- `fuel.judge`'s docstring says it refuses "before anything is allocated". The object's rows are already built
  (`build_rows` in `FuelDraft.admit`); what is judged before is the append to the store. The same goes for §1.3's
  "checked before allocation", which is true of the tables only.

### A7 NIT: the world limits and the components each have two holders
`src/simcore/core/fuel.py::FuelStore.__init__`, `src/simcore/core/fuel_catalogue.py::FuelCatalogue.limits`.

`FuelCatalogue` judges its recipes against its own `WorldLimits` (`_within_limits`). `FuelStore` takes a separate
`limits=` and `components=`. Once the store has a caller (A1), a store built with limits or components that differ
from the catalogue's would admit or refuse objects the catalogue judged otherwise. Fix (unverified): build the store
from the catalogue (its limits, its chemistry's component order) when `Simulation` takes ownership.

## Not findings

- **The `world_limits.py` split is a root-cause fix.** `WorldLimits` has nothing to do with imagination's `Budget`.
  The split removes a real cycle and the `TYPE_CHECKING` workaround, and no compatibility re-export was left behind.
  The new modules are in both import contracts in `pyproject.toml`.
- **Layering is right:** everything is in the sealed core. `scene_fuel` holds what the scene can judge, and `fuel`
  holds the tables and fuel-against-fuel. `overlap` is pure integer arithmetic. Topology owns the region naming and
  the row append. The split keeps `scene.py` at 489 lines, under 500. `fuel_rows`/`fuel_geometry`/`overlap` each have
  one job.
- **A refused insert names no region and takes no id:** `admit` judges before `name_region`, and `append` checks the
  id. Tests cover both.
- **O267 and O280:** the code matches each record. Both known gaps state their numbers and gates honestly, and the
  carve half is recorded as the owner's choice (A), not hidden.
- **Performance:** Topology's full-grid zero mask per `InsertFuel`, and `appended`'s whole-table concatenate per
  object (O(N²) over a scene's entries), are for the Performance lens; I didn't measure them.
