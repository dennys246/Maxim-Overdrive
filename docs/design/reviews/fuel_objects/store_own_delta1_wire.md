# Wire integrity, delta round on 2a46e74a

## Statuses

| id | status | evidence |
|---|---|---|
| Wo1 | fixed (shape); tables and version deferred | `src/simcore/core/simulation.py::_check_documents` now calls `_fuel_fits`: present, `limits == catalogue.limits`, `components == component_order(catalogue.chemistry)`, refused as `content_mismatch`. My round's two forged cases both refuse now (probe below). What stays open is the tables and the version, deferred to the digest commit with its tests named in `docs/plans/checklists.md` ("The digest commit (after O275)": "a restore with one fuel column changed, or its version, is refused"). The trigger is O275. Wo1's proposal (a) also asked `Checkpoint.check` to refuse `named` with no fuel; that half wasn't taken (Wd2). |
| Wo2 | fixed | `Simulation.from_scene` no longer has a `catalogue` parameter; it passes `catalogue=None` to `_constructed`, and its docstring says a scene with fuel raises TypeError. `grep catalogue=` over `src scripts tests` finds no other caller. |

## Findings

**Wd1, NIT, `src/simcore/core/checkpoint.py::Checkpoint.fuel` (the field's comment, lines 66-67).** It still says
"no member digest covers it, so `Simulation.restore` adopts it unchecked". After this fold that's half false: a
restore with documents checks that the store is present and checks its limits and components (`_fuel_fits`). Only
the tables and version go unchecked. The diff touched line 142 of this file but not the comment. Failure scenario:
the step 9 save loader's author reads the field comment, takes it that restore checks nothing about the fuel, and
duplicates the shape check in the loader, or decides a dropped store is acceptable. The checklist line says it
correctly, so the code and the plan now disagree. Proposed fix (unverified): "restore with documents checks only its
shape (`_check_documents`); its tables and version are adopted unchecked until that commit adds its members."

**Wd2, NIT, `src/simcore/core/checkpoint.py::Checkpoint.check` (Wo1 (a)'s second half).** A checkpoint with `named`
set and `fuel=None` can't come from any run this code builds: `from_documents` always builds a store. Without
documents, `Simulation.restore` adopts it anyway. Probe: `restore(replace(cp, fuel=None))` gives a world whose
`fuel` is `None`. The restored simulation inherits `named`, so the next segment's header names documents that build a
store its world doesn't hold. Today that is caught loudly, not silently: replaying the segment goes through `restore`
with documents (`host/replay.py`'s docstring), which now refuses it as "fuel store". So the cost is a late refusal (at
replay, not at restore) on a path no shipped producer takes: every `restore` caller is a test. `restore`'s docstring
does promise "a checkpoint whose parts disagree is refused", and this is a disagreement between parts that
`Checkpoint.check` could see without documents, like its other consistency checks. Proposed fix (unverified): in
`Checkpoint.check`, `if self.named is not None and self.fuel is None: raise ValueError(...)`, with a `test_checkpoint`
case. Or record it as the save loader's (step 9) and not this PR's.

## What I checked

- **Readers of `World.fuel`** (grep `world.fuel`, `.fuel.` and `_fuel` over `src scripts tests`): one shipped reader,
  `checkpoint.py::take` (`fuel=world.fuel`). It stores the snapshot in `Checkpoint.fuel: FuelSnapshot | None`, and the
  types match. `Checkpoint.world` rebuilds through `FuelStore.restored`. One test reader,
  `test_fuel_objects.py::test_a_reader_of_a_worlds_fuel_...`. Nothing in `src/simcore/host`, `src/maxim_overdrive`,
  `scripts` or the protocol reads `World.fuel`, so no caller still expects a `FuelStore` (no `.draft()` or `.commit()`
  on it anywhere). `World.__init__` still takes a `FuelStore` (callers: `_constructed` and `Checkpoint.world`), which
  is right.
- **Restore probe** (`<scratchpad>/review_own_d1/wire_probe/probe_d1.py`, rebuilt from my round's probe). `simcore`
  resolved inside my copy. Live checkpoint: 1 object, 4 components, version 1. With documents:
  - dropped store: refused, `content_mismatch`
  - my round's empty, zero-component store: refused
  - `max_objects=1`: refused
  - reversed components: refused
  - empty tables of the right width: adopted (the named gap)
  - version 7: adopted (the named gap)

  Without documents, all six are adopted, as designed. A plain `restore(cp)` keeps the same tables object and
  version, and the restored simulation steps with the store intact (1 object).
- **Replay** still builds through `from_documents` or `restore` with documents. There are no shipped `restore`
  callers; `tests/test_replay.py`'s 10 restore sites are green.
- **Modules run:** `test_inputs`, `test_fuel_objects`, `test_checkpoint`, `test_replay`, `test_scene_fuel`,
  `test_tick_digest`, and `test_determinism::test_runs_in_processes_with_different_hash_seeds_agree` (with the new
  fuel case): 249 passed, 2 xfailed.
- **4 mutations, each restored**, and all four went red:
  - `_fuel_fits` without its components clause: 1 of 3 forged cases red (components)
  - without its limits clause: 1 red (limits)
  - with `fuel is None` accepted: 1 red (no store)
  - `World.fuel` returning the live store: the reader test red

  So each clause has its own red case, which confirms the commit's claim.
- `diff -r` of `src`, `tests` and `scripts` against `<scratchpad>/review_own_d1/tree`: clean.

## Not findings

- **The forged version and tables pass a restore with documents.** The commit and the checklist name this, with
  tests and a trigger (the digest commit after O275, ruling (c)).
- **Components right but the density width wrong.** `FuelStore.__init__` raises TypeError inside `Checkpoint.world`.
  That is loud, and it is the save loader's coded-refusal item (Td2) in the checklist.
- **A new `FuelSnapshot` per `World.fuel` call.** It is cheap, its columns are shared and read-only, and only
  `take` calls it.
- **The shipped data's chemistry has no components.** `_fuel_fits` compares `()` with `()`, so recorded logs and
  goldens still restore and replay (`test_replay` is green).
