# Architecture, round on c5905641: the world owns the fuel store

Lens: Architecture (`docs/code_review.md` row). Diff `84286a16..c5905641`, read in `<scratchpad>/review_own/architecture`,
run with `<venv>/bin/python`, `simcore.__file__` confirmed inside the copy.

## Findings

### Ao1 SHOULD-FIX: the fuel store can be written outside the world's window, no scan sees it, and the only record of the fix's trigger is a code docstring
`src/simcore/core/world.py::World.fuel` (module docstring), `src/simcore/core/fuel.py::FuelStore.commit`,
`tests/test_ownership.py` (`KNOWN_WRITERS`, `WORLD_EDITS`, `OWNED_CALLS`), `docs/plans/checklists.md` (PR (4) item).

`World.fuel` hands out the live store, and `FuelStore.draft()`/`.commit()` are public and take no token. The world's
module docstring still says "The world changes only inside its write window (`World.writing`) ... `tests/test_ownership.py`
holds that", and the commit adds that "no tick does [write it] until `imagine` inserts fuel (6.0b PR (4)), and the window
joins it then". Planted, each in my copy, each restored:
- `def _planted_fuel_commit(world): world.fuel.commit(world.fuel.draft())` appended to `src/simcore/core/applier.py`:
  `tests/test_ownership.py tests/test_fields.py tests/test_laws.py` 183 passed (green).
- The same in `src/simcore/host/sessions.py` (outside the core): 183 passed (green).
- A harmful version in `host/sessions.py` (`d = world.fuel.draft(); d.append(d.admit(rows)); world.fuel.commit(d)`):
  `tests/test_ownership.py tests/test_input_allowlist.py` 193 passed (green).

Failure scenario: PR (4) wires `imagine` and calls `store.commit(draft)` inside `Applier` after its own record rather than
after `World.writing` closes; a later record in the same tick raises; the grid and sources roll back, the fuel row stays,
and its region id points at a region the rolled-back grid never named. Nothing red catches it: the writer scan, the
window-opener scan, the world-edit scan and the token scan don't name `commit`, `draft`, `admit` or `append`. Only
host code holding a live `World` can't do it today, since `Simulation` exposes no world, and `Checkpoint.world()` builds
a fresh store, so the harm is core-internal for now.
What is recorded: A2 (draft writes take Topology's token) is deferred to the digest commit, which would make the harmful
plant fail at `admit`/`append`. Not recorded anywhere outside the `world.py` docstring: fire_solid §1.1's composed window
(the store's draft inside `World.writing`, committed after the grid, rolled back with it) and a test for it. The PR (4)
item in `checklists.md` names the range check and E7 only; no backlog row or known gap names it.
Fix (unverified): add a PR (4) line to `checklists.md`: "the world's window composes the fuel store (fire_solid §1.1):
its draft opens in `World.writing` and commits after the grid's; a test: a tick whose second record raises after an
`imagine` leaves the store's version and tables unchanged; the ownership scans name `commit` with `world.py` as its one
caller". Soften the docstring's "`tests/test_ownership.py` holds that" to the cells and sources.

### Ao2 SHOULD-FIX (owner's call on timing): "a world with no store" is a second world shape that only tests make, and it will split the digest
`src/simcore/core/world.py::World.__init__` (`fuel: FuelStore | None = None`),
`src/simcore/core/simulation.py::Simulation.from_scene` (`catalogue: FuelCatalogue | None = None`), `::_constructed`.

fire_solid §1.1 has one world shape: a world-level window over both stores. The shipped path, `from_documents`, always
has a catalogue (`WorldInputs.catalogue` is required), so it always builds a store, empty for a scene without fuel. A
world with `fuel=None` comes only from `from_scene` (no caller in `src/` or `scripts/`; 5 test sites through `tests/_sim.py`,
`tests/_log.py`, `test_simulation.py`, `test_checkpoint.py`) and from `World(...)` built directly (7 test sites). So the
default-None keeps the tests' constructors unchanged, and every reader branches on it: two today
(`checkpoint.take`, `Checkpoint.world`), and the composed window, the digest commit and step 7's fuel view next.
Failure scenarios:
1. The digest commit (plan item 7: "the `FuelStore` members' tick-digest break named") adds fuel members. Two fuel-free
   worlds then digest differently by constructor: one with an empty store's members, one with none. The tests that pin
   the fuel-free digest (`from_scene` worlds) would pin the shape nothing ships.
2. `from_scene` with no catalogue skips O179 R1's ambient cap (`Scene._fuel_requests` checks it only given a catalogue),
   so a test world can run above the chemistry's cap without a refusal.
3. PR (4)'s `imagine` into a `fuel=None` world needs its own branch (refusal or crash) that no document can reach.
The CLAUDE.md rule is "push invariants into types: a collaborator that must be passed is a required keyword-only
parameter". The catalogue is that collaborator for every world the game builds.
Fix (unverified): make `World`'s `fuel` and `from_scene`'s `catalogue` required (tests pass `tests/_fuel.CATALOGUE` or
the shipped documents' catalogue), and drop the None branches. If that is larger than this commit should carry, defer
it with the digest commit as its trigger, since that is where the two shapes first diverge observably.

### Ao3 NIT: `from_scene`'s new `catalogue` parameter has no caller
`src/simcore/core/simulation.py::Simulation.from_scene`.

Searched `src scripts tests` for any `from_scene(` call passing `catalogue`: none. The commit message says from_scene
"(given a catalogue)" builds through `_constructed`; that path runs only via `from_documents`. New capability with no
caller ("a fix ships with a caller"). Fix (unverified): either Ao2's fix (it then has every caller) or drop the
parameter until one needs it.

### Ao4 NIT: sim_core §2's composition table doesn't list the store World now holds
`docs/design/sim_core.md` §2 (the `World` row: "the `MaterialGrid`, `sources`, regions, `topology_version`").

The owner of where the store lives is fire_solid §1.1 (and its §7 placement table), so this isn't a second owner. But
§2's table is the composition contract, and a reader of it finds no fuel store on any part. Fix (unverified): add
"the `FuelStore` (fire_solid §1.1)" to the `World` row's "Holds" cell, a link, not a restatement.

## What I checked
- The diff, all 9 files; the commit message's claims on ownership and the named gap (the digest-commit checklist item
  now names restore's unchecked fuel and the test that closes it: present at `checklists.md:360–363`).
- Design text: fire_solid §1.1–§1.4, §5.5, §7 (placement); sim_core §2, §4, §13; the 6.0b plan's scope items 1, 6, 7
  and its file list; `fields.py`'s docstring (accurate for this commit).
- Ownership plants: 3 (core no-op commit, host no-op commit, host harmful write), all green; restored, `diff -r` of
  `src`, `tests`, `scripts` against `<scratchpad>/review_own/tree` clean (one stray `__pycache__` from my first import
  removed).
- Touched tests: `tests/test_inputs.py tests/test_fuel_objects.py tests/test_checkpoint.py` 134 passed.
- Records searched for the window gap: `docs/plans/checklists.md`, `docs/plans/next_steps/6_0b_fuel_objects.md`,
  `docs/standards_backlog/`, `docs/known_gaps/`, 30-odd files in `docs/design/reviews/fuel_objects/` (terms:
  `FuelStore.commit`, `store.commit`, `window joins`, `composed window`, `world-level window`, `compos`, `PR (4)`).
- Callers: `World(` (3 in src, 7 in tests), `from_scene(` (0 in src/scripts, 5 in tests), `Simulation(` (6 in tests).

## Not findings
- `_constructed`'s atomicity: the draft commits after `Scene.build`'s construction window; a refusal raises before
  `commit`, and no `World` exists yet, so nothing is left behind. Correct.
- `FuelSnapshot` carrying `limits` and `components`: the checkpoint already carries `materials` and action `limits`;
  restore with documents checks the identity, which covers the catalogue's documents. Consistent with the checkpoint's
  pattern; the save (fire_solid §5.5) takes tables and counter only, which is step 9's.
- The object-id counter is in `Tables` (`next_object_id`), so the snapshot carries it.
- `FuelStore.commit` doesn't check that the draft was drawn from its current tables (a stale draft would overwrite a
  later commit). Pre-existing, unreachable today (one commit, at construction); Ao1's PR (4) test would cover it.
- Restore adopting unchecked fuel, and replay digests not seeing fuel: named in the commit and the checklist under
  ruling (c); Determinism's lens.
- "a scene with fuel is refused as before" (commit message) is a `TypeError`, not a `Refused`: wording only.

## Answers

**Q1 (is `World`, not `Simulation`, the right owner?)** Confirmed. fire_solid §1.1: "A world-level window composes both
stores: one owner, and a rollback across both." fire_solid §7's placement table puts "Insertion, the composed window" in
`core/applier.py, core/world.py`, layer 6. sim_core §2 makes `World` the part that holds the state changed "inside the
write window", and `Simulation` the orchestrator of time, construction and publication; the store is world state in the
window, so it is `World`'s. The checklist's "Simulation owns the store" was a loose name, used the same way across the
review reports (the commit that wires it into a Simulation). The commit's second reason (Simulation's 12 public members)
is true but isn't needed; the design text decides it. One gap: sim_core §2's table doesn't yet list it (Ao4).

**Q2 (`_constructed`: one job? does the None branch hide a required collaborator?)** One job, yes: it builds the tick-0
world, the grid and the store in one construction batch, committing the store only after the grid's window. It decides
one thing (whether there is a catalogue) and does the rest in four lines; that's within the rule. The None branch does
hide a collaborator that should be required. Every world the game builds has a catalogue, and "no store" exists only
because tests construct worlds without one. It costs a None branch in every store reader, skips the ambient cap,
and will give fuel-free worlds two digests once the digest commit adds fuel members. See Ao2 (and Ao3).

**Question W.** (1) No scan sees a fuel commit. A planted `world.fuel.commit(world.fuel.draft())` in
`src/simcore/core/applier.py`: `tests/test_ownership.py` (with `test_fields.py`, `test_laws.py`) green, 183 passed. The
same in `src/simcore/host/sessions.py`: green, 183 passed. A harmful version (draft, `admit`, `append`, `commit`) in the host
module: `test_ownership.py` + `test_input_allowlist.py` green, 193 passed. All restored, trees clean. The writer scan looks
for writes to owned surfaces, the opener scan for `writing`/`holding`, the world-edit scan for
`destroy`/`paint`/`name_region`/`name_object`, the token scan for `as_writer`/`claim`/`constructing`/`adopt`; none names a
fuel call. The planted no-op commit changes nothing (an unchanged draft bumps no version), but the harmful one changes
the live tables outside any window. Today only core code holding the live `World` could do that, since `Simulation` exposes
none and `Checkpoint.world()` builds a fresh store. (2) Half recorded. The token on draft writes is A2, deferred to the
digest commit (`checklists.md:360`; `store_delta3_architecture.md` A2), and once built it would turn the harmful plant red at
`admit`/`append`. The commit outside the window, and §1.1's composed window with PR (4) as its trigger, are recorded only in
`world.py`'s module docstring: no checklist line, backlog row, known gap or fold report names them. That is a defect: Ao1.
