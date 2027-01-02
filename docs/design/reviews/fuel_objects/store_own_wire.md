# Wire integrity, round on c5905641: the world owns the fuel store

## Findings

**Wo1, SHOULD-FIX, `src/simcore/core/simulation.py::_check_documents` (and `checkpoint.py::Checkpoint.check`).**
`Simulation.restore(checkpoint, documents=...)` checks the documents' identity, and also compares the materials and
action limits the checkpoint's world holds with the documents' own. It does not compare the checkpoint's fuel with the
documents' catalogue, and nothing refuses a documents-built checkpoint (`named` set) that has no fuel. Every world
`from_documents` builds holds a store, so a `named` checkpoint with `fuel=None` cannot be one this code made.
Failure scenario, run in my copy (`<scratchpad>/review_own/wire_probe/probe_restore.py`): build from `_fuelled()`
documents (1 object, 4 components) and take a checkpoint.
- `Simulation.restore(replace(cp, fuel=None), documents=docs)` succeeds, and the restored world's `fuel` is `None`.
  The stick is silently gone.
- `replace(cp, fuel=replace(cp.fuel, tables=Tables.empty(0), components=(), version=0))` restores to a world with
  0 objects and 0 components. It steps, and its `identity` equals the live run's, so a later segment's header names
  documents its world no longer matches.

The commit names "restore adopts a checkpoint's fuel unchecked" as a gap, so the value case is disclosed. The test the
checklist names to close it, though, is "a restore with one fuel column changed is refused". That test can pass while
both cases above stay open: a store that is dropped, and limits or components that differ from the catalogue (a
member digest of the tables alone may not hash the limits or whether a store exists at all). Today no shipped producer
makes such a checkpoint (`checkpoint.take` always carries `world.fuel.snapshot()`), which is why this is SHOULD-FIX
and not BLOCKER. Step 9's save loader is the first real producer.

Proposed fix (unverified), either of:
- (a) now: in `_check_documents`, compare `checkpoint.fuel`'s `limits` and `components` with
  `inputs.catalogue.limits` and `component_order(inputs.catalogue.chemistry)`, as it already does for materials and
  limits. In `Checkpoint.check`, refuse `named is not None and fuel is None`.
- (b) widen the digest-commit item in `docs/plans/checklists.md` so its test also covers a dropped store and a
  swapped catalogue, and make the fuel member hash the limits, the components and whether a store exists.

**Wo2, NIT, `src/simcore/core/simulation.py::Simulation.from_scene` (the new `catalogue=` parameter).** Nothing calls
it: there is no caller in `src`, `scripts` or `tests` (I grepped every `from_scene(` call site; none passes
`catalogue`). The docstring promises behaviour that no test holds. Mutation (in my copy, restored): I made
`from_scene` pass `catalogue=None` to `_constructed`. `test_inputs`, `test_fuel_objects`, `test_simulation`,
`test_checkpoint` and `test_scene_fuel` stayed green (251 passed, 2 xfailed). diff-cover passes because the line runs
on every `from_scene` call. This is capability without a caller ("a fix ships with a caller"). Proposed fix
(unverified): drop the parameter until a caller needs it (`from_documents` is the only shipped builder), or add a
`from_scene(..., catalogue=CATALOGUE)` test that asserts the store holds the scene's fuel.

## What I checked

Every way a `Simulation` is built, and whether its world holds the store:

| Builder | Store? | Catalogue reaches it? |
|---|---|---|
| `Simulation.from_documents` (`simulation.py:217`) | Always | Yes. `inputs.build` always returns a `WorldInputs.catalogue` (typed non-optional, `inputs.py:100`), passed to `_constructed`, then `FuelStore.of` |
| `Simulation.from_scene`, no catalogue (`tests/_sim.py`, `tests/_log.py`, `test_simulation`, `test_checkpoint`) | None | No. A scene with fuel raises `TypeError` in `Scene._fuel_requests` (held by `test_scene_fuel.py:293,295`): loud, not silent |
| `Simulation.from_scene`, with a catalogue | Yes | Yes, but no caller anywhere (Wo2) |
| `Simulation.restore` | Whatever the checkpoint carries (`FuelStore.restored`) | Not checked against the documents (Wo1) |
| `host/replay.py::replay` | Builds no world of its own: it takes the caller's simulation (`from_documents`, or `restore` with documents, per its docstring) | Inherits the above |
| `host/server.py`, `host/sessions.py` | Build no simulation (the server holds no world yet) | n/a |
| `src/maxim_overdrive` (`__init__.py`, `data.py`) | No entry point builds a simulation. `data.fuel_catalogue()` is called only by `tests/test_fuel_catalogue.py:117` | n/a |
| `Checkpoint.world` / `checkpoint.take` | Carries `world.fuel.snapshot()` and rebuilds it | Yes |

Conclusion: no shipped builder silently gets `fuel=None` when its documents carry fuel. The only shipped
document-to-world path, `from_documents`, always builds a store. The one silent route is a restore of a checkpoint
whose fuel was dropped (Wo1), and no shipped producer makes one.

The commit's claim that "nothing on main or at 84286a16 builds a store from documents":
- Verified against the diff for 84286a16. The removed lines show `from_documents` built
  `World(inputs.scene.build(...), limits=...)`, with no store. Before this commit the tree's only `FuelStore`
  constructions are in `tests/_fuel.py::empty_store` (non-zero `COMPONENTS`) and `tests/test_fuel_objects.py`.
- Main itself I could not check (no git in the export). Its premise is consistent with this: `data/materials/chemistry.yaml`
  has `components: {}`, so the shipped documents' store is zero-component, which is the bug the commit fixes first.

Counts:
- 4 modules run (`test_inputs`, `test_fuel_objects`, `test_checkpoint`, `test_replay`): 170 passed.
- 1 mutation (Wo2): green, restored.
- 1 probe script, 2 cases (Wo1), both accepted.
- `diff -r` of `src`, `tests` and `scripts` against `<scratchpad>/review_own/tree`: clean.
- Stale references to the removed red gate or to "Simulation owns the store" outside the reviews: none (checklist line
  updated).

## Not findings

- **Replay's tick digests don't see the fuel.** The commit names this gap. On the shipped path, no tick writes fuel
  before `imagine` (6.0b PR (4)), so a replayed store is a function of the documents, which the identity check
  (`replay._check_world`) already covers. Today there is no undetectable divergence except through Wo1.
- **Old intent logs and replay goldens.** `from_documents` now builds a store, but the identity entries and the
  raw-3 tick digest are unchanged, so recorded logs still replay (`test_replay.py` green).
- **The client and protocol carry no fuel yet.** That is out of this commit's scope, not a regression.
- **`FuelSnapshot` sharing the store's columns.** They are read-only, and `test_a_snapshot_keeps_the_store_...`
  shows a later commit leaves the snapshot alone.
