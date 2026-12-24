# Architecture review: step 5b PR (3a), `phase1/bodies-physics` at 5bbb6b2c

## What I read and ran

Read: the brief, the charter's Architecture row, CLAUDE.md, `pr3a.diff` (all src, pyproject, docs/design, decisions
O260/O261/O262, fields.md, checklists, roadmap hunks), `commits.txt`; at HEAD in full: `core/body/store.py`,
`core/body/needs/registry.py`, `core/body/needs/run.py`, `core/body/held_rows.py`, `core/body/world.py` (BodyTick,
BodySnapshot, BodyState), `core/law.py`, `core/physics.py` (check_laws, run_tick), `core/writers.py`,
`core/applier.py`, `core/body/stage2.py::room_for`, `core/imagination.py::requests/solid_cells`,
`core/stimuli/lanes.py`; design owners `bodies.md` §5.2, §8.2; `sem_stimuli.md` §2.2, §4.1, §7.1, §7.3, §7.4;
`sim_core.md` §6; `boundaries.md` §6.4; `tile_and_client.md` §3.3; decision O195.

Ran (copy at `<R>/work-architecture`, `simcore.__file__` checked to be the copy, venv read-only,
PYTHONDONTWRITEBYTECODE=1):
- `probe_join.py`: `start(needs=probe_registry())`, step quiet to tick 10, then a `join` at tick 10. Result: `KeyError: 1`
  from `store.py::Points.read` via `run.py::NeedLaw._step_body` (finding A1).
- `probe_lane.py`: `laws(registry).reads` and `lane_key` for rows reading `probe.level` and `probe.capacity` (A2).
- Plant: appended `import simcore.core.body.needs.registry` to `core/body/spec.py`; `lint-imports --no-cache` reported
  `body-layers` BROKEN (13 kept, 1 broken); restored from a copy, rerun 14 kept. The contract bites.
- `spikes/specgen/burn.py::check_engine()` from the copy: `TypeError: Simulation.__init__() missing 1 required
  keyword-only argument: 'needs'` (N4).
No other plants. The probes are in my work dir only.

## Counts

BLOCKER 1 · SHOULD-FIX 3 · NIT 5

## Findings

### A1 BLOCKER: a body that joins on a due tick of a need with plant inputs crashes the step
`src/simcore/core/body/needs/run.py::NeedLaw._step_body`, with `src/simcore/core/simulation.py::Simulation.step`
(`held = self._body.points`).

`held` is the store at rest, as the tick found it. A body that joins this tick has rows only in the draft
(`PointsDraft.add`, from `stage2` at step 1). `NeedLaw.step` goes over `store.actors()` (the draft, so the joiner is
included), and on a due tick `_step_body` reads `held.read(<need>.<plant input>, actor)`. The joiner's rows aren't in
`held`, so it raises `KeyError`. Any read of another need's field (`reads` in `self.others`) fails the same way.
Scenario, run: the probe registry (cadence 1 s = 10 ticks, one plant input), join at tick 10 → `KeyError: 1` out of
`Simulation.step`. Every join lands on a due tick of some need about 1 time in N, so with the 3b needs or any need
that has a plant input, a player or NPC joining crashes the world. The tests miss it because every join in them
applies at tick 1 (`tests/test_need_run.py::_joined`, the replay session).
Root cause: "as the tick found it" (sem_stimuli §4.1) isn't defined for a body that wasn't there when the tick
started, and the code doesn't define it. The fix belongs in the contract, not in a `.get` default. One option
(*unverified*): take `held` as a read-only snapshot of the draft after step 1's records and before step 3, so a joiner's
held values are the ones its join wrote. That changes what "tick's start" means for records applied this tick, so
§4.1's owner has to say which it is. The fix needs a test that joins on a due tick, at a cadence of 1 tick and at N.

### A2 SHOULD-FIX: store laws declare no reads, so the producer closure and "reads what it declares" don't see them
`src/simcore/core/body/needs/run.py::_PerTick.reads` (returns `()`); `src/simcore/core/stimuli/lanes.py::lane_key`.

`NeedLaw` reads its plant inputs, other needs' fields and body-law fields (`module.reads`). `CouplingLaw` reads its
stores. All of them declare `reads == ()`, because `Law.reads` stands for cell fields at the grid gate. sim_core §6 says
"every reader takes the assembled tuple: … sem_stimuli §5's producer closure, over every law whatever its cadence",
and the closure follows `law.reads`. Run: with the probe need and coupling, a row reading `probe.capacity` gets producers
`(('coupling/probe_coupling', 1),)` and is missing `need/probe`, whose store that coupling reads. A row reading a
3b store that a coupling feeds would keep its lane key across a change in the upstream law, so replay would report a
moved lane digest instead of a changed key (O195 item 1's rule). The store's `read` has no read gate either, so
`tests/test_laws.py::test_a_law_reads_and_writes_only_what_it_declares` can't hold a store law to its reads.
Not reachable today: `lanes.check_rows` checks against `fields.FIELDS`, not the assembled tuple, so no row may read a
`body_points` field yet. That second deviation from §6's "every reader" is fail-closed. Root fix (*unverified*): keep a
store law's store reads apart from its cell reads (say `store_reads`), have the closure use both, and have
`PointsDraft.read` gate on them while narrowed. Trigger, if deferred: the first row that reads a `body_points` field
(the tissue row or 3b).

### A3 SHOULD-FIX: O261 R1 narrows bodies.md §8.2 but is stated only in the decision record (brief point 1)
`src/simcore/core/body/needs/registry.py::_one_writer_each`, `::_check_coupling`; `docs/design/bodies.md` §8.2;
O261 R1.

Where they differ: §8.2 says plant inputs are "written only by couplings" and that "adding a need, or a coupling into
an existing plant input, edits no other need". It never says one coupling per input. R1 refuses a second coupling into
an already coupled input. A second plant limit on one input (dehydration and, later, fatigue, both capping
`sweat_rate`'s delivery) would then have to be merged into the existing coupling's module and file. That is an edit to
another coupling, which §8.2's sentence leaves open. "Reads stores only" agrees with §8.2 ("the stores it reads") and
with §4.1's ordering claim. R1 is what makes §4.1's "the order changes no result" true for couplings.
Where it's recorded: only in O261, whose `owner_section` names `bodies.md` §8.2, which this diff doesn't edit. R1 is a
contract that another module (any future coupling) depends on, so under CLAUDE.md ("a design document holds the
contract", "one owner per contract") it belongs in §8.2's text. The decision record holds the ruling. The code also
cites the wrong source: `_one_writer_each` says "One coupling per plant input … (bodies.md §8.2)", and
`_check_coupling` cites §8.2 for "reads stores only". §8.2 says neither. Fix: one clause in §8.2, with a cut elsewhere
in the section so it doesn't grow, and the docstrings pointing to O261 R1.

### A4 SHOULD-FIX: O261 R6 declares a writer that writes nothing, in a registry contract it doesn't own, and the owner hasn't ruled (brief point 5)
`src/simcore/core/fields.py::FIELDS` (`held_type`, `held_charged`), `::APPLIER`/`WRITERS`;
`src/simcore/core/body/held_rows.py::held_rows`; O261 R6.

- The rows aren't stored and nothing writes them. `held_rows()` has no caller in `src/` (grep: only
  `tests/test_held_rows.py`; `held.py` imports `pays` alone). The registry says `held_type` and `held_charged` have one
  writer, `applier`, in a container `held rows`. sim_core §6's container list (cells, zone, pool, body, keyed table)
  has no such container, and sim_core §6 makes the writers column "the writers' one owner". That column now names a
  writer for data no code writes. sem_stimuli §2.2 defines these as stimulus rows, derived "as step 1 left it". They are
  a model's output over the item table, not world fields. If they are registered as fields so §7.4's "reads a
  perceivable field" can be met, that is a contract decision for sim_core §6 or sem_stimuli §7.4. O261 records it with
  only `bodies.md` §8.2 as its owner section.
- The writer it names isn't the one in the code. What the rows derive from (the item table's holder and charge) is
  written by `body/stage2.py` (grab, drop, join and leave rows) and `body/held.py` (charge), and at load by
  construction or the loader. `fields.py`'s own input-appender table names those modules `STAGE2`, `HELD` and
  `CONSTRUCTION`, apart from `APPLIER`. boundaries §6.4 groups them as "the applier", so R6 can be defended under §6.4.
  But the comment at `fields.py::APPLIER` ("a join's initial values, a hold, a charge" as "the body store's rows") mixes
  `body_points` rows with item-table rows.
- `STORE` joins `WRITERS` so that `claim` will grant it, but it's a window holder, not a field writer. No field lists
  it. sim_core §6 doesn't list it.
- R6 is recorded as the author's and unruled, and the store's `body_points` fields (`_need_fields`'s `built = (LOADER,
  APPLIER)`), the generated `fields.md` and the `v2/` golden header all depend on it. If the owner rules otherwise, the
  golden and registry digests move again. Fix: get the owner's ruling before hand-off, or name it in the hand-off as an
  open ruling the PR depends on. Then either drop the two `FieldSpec`s until their stimulus model lands with a real
  container and writer, or state the derived-row container and the applier's writer class in sim_core §6 (the owner),
  and give O261 that owner section.

### N1 NIT: the imagine's solid cells are computed twice
`src/simcore/core/imagination.py::solid_cells` repeats `requests`' union loop, so every imagine builds each
primitive's mask twice. `requests`' docstring promises "the batch never holds every primitive's mask at once", and two
copies of the union rule can drift (a later non-solid primitive, a carve). Brief point 2 otherwise holds. I traced
every route by which an `imagine` reaches cells: `Simulation.step` → `Applier.apply_record` (inside the window) →
`stage2.down` → `_imagine`: `judge` → `room_for` → `resolve(requests)`. `_region_act` refuses `Imagine` (TypeError).
No other `src/` caller of `imagination.requests` exists. Scene construction takes no imagine (O262 R2). Confirmed.

### N2 NIT: `NeedRegistry` is checkpoint state but mutable and shared
`src/simcore/core/body/needs/registry.py::NeedRegistry`; `body/world.py::BodySnapshot.needs`. R2 makes the registry
part of a frozen `BodySnapshot`, but it's a plain class with assignable `needs`, `couplings`, `fields` and `tick_us`,
and the same object is shared by the live simulation, every checkpoint and every restored run. Reassigning
`checkpoint.bodies.needs.fields` changes a running simulation's `document()`. CLAUDE.md prefers frozen dataclasses for
persisted state. A save format will also need the registry to be data plus module names, not code objects (save v1's
step).

### N3 NIT: the module docstring and the code disagree on coupling reads
`registry.py` module docstring: "a coupling that … reads a field no need registered". The code refuses any read that
isn't a store (`_check_coupling`).

### N4 NIT: `spikes/specgen/burn.py` no longer constructs a Simulation
`burn.py::lit` calls `Simulation(world, config=CONFIG)` without the new required `needs=`. Run: `check_engine()` →
TypeError. Not collected by any testpath, and the roadmap says stage 1 runs are scored only at their recorded commit,
so it's spike rot. The PR updated `spikes/slice*` and missed this one.

### N5 NIT: the bodies.md §5.2 cut isn't named
The diff deletes "Neither act has a wire message yet …" to keep the word count (5365 vs 5368). I checked that the rule
survives: it restates tile_and_client §3.3 ("The other v1 kinds have no client message yet … joins as a versioned
addition"), and `grab`/`drop` are still not client messages, so the cut removes a duplicate and drops no rule. The
commit message should say so. Otherwise the design-doc edits stay inside owner sections (§5.2 for O262) and no
design doc grew. sim_core.md, sem_stimuli.md and boundaries.md are untouched.

## Also checked, no finding
- Import contracts: `body-layers` (needs > store > need_files > spec) is a proper subset of sem_stimuli §7.3's order,
  and its comment says contact, tissue, irradiance, sites and geometry join later. The new modules are in both
  `forbidden` lists. The planted upward import breaks it (above).
- The store's token (O195): claimed once in `physics.py`, held to `physics.py` by the token scan
  (`tests/test_ownership.py` `_STORE_TOKEN`). `PointsDraft.narrow` checks `holds`, one writer at a time, and hands
  arrays back read-only on exit. `check_laws` admits outside-cells writes only for per-tick `body_points` writers. Known
  and scheduled: `add`, `remove` and the public `rows` are ungated, and the store writer scan is checklist PR (4)'s
  item (A3-S6).
- `needs=` is a required keyword on every constructor (pushes the invariant into the type). `restore` takes the
  checkpoint's registry (R2), and a tick mismatch and a field mismatch are both refused.
