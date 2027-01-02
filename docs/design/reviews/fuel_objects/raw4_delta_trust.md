# Trust boundary, delta round on cc2f1d54: the raw-4 fold

Reader: Trust boundary (T). Copy: `<scratchpad>/delta_raw4/trust` (export of cc2f1d54; `simcore.__file__` confirmed
inside it). Interpreter `<venv>/bin/python`, run from the copy's root with `PYTHONPATH=src:.` and
`PYTHONDONTWRITEBYTECODE=1`. Probes in `<scratchpad>/delta_raw4/trust-scratch/` (`probe_delta.py`, `gates_probe.py`,
`ruff_probe.py`). The gate-registry check and ruff ran through `box_quiet.py wait --kind check`. The two test modules
ran directly and serially. Three plants were made in `src` and all are restored: each file was `cmp`-checked against
its pre-plant copy and against `<scratchpad>/delta_raw4/tree`. No search named the sealed set or any `runs/` or
`labels/` directory.

## Statuses

- **Tr1 (= Ar2): fixed.** I read `fuel.py::FuelDraft.tables`, `::FuelStore.draft` and `::FuelStore.commit`, then tried
  to get around them (probe_delta.py):
  - `draft.tables = x` and `object.__setattr__(draft, "tables", x)` raise `AttributeError` (the property has no
    setter).
  - `draft.__dict__["tables"] = x` doesn't shadow the property: it is a data descriptor, and `draft.tables` still
    returns the real tables.
  - Hand-built `FuelDraft(...)`: refused. Another store's issued draft: refused. A superseded draft and a second commit
    are refused too (the new test covers them).
  - `setattr(draft, "_tables", x)` and `draft._tables = x` do work, but outside `fuel.py` ruff flags them (B010, then
    SLF001; ruff_probe.py). `object.__setattr__(draft, "_tables", x)` and `vars(draft)["_tables"] = x` go unflagged.
    The same holds for every object in the core, and `src` already calls `object.__setattr__` 72 times for frozen
    dataclasses, so this is not a defect of this fold.
  - The public `FuelStore(tables, ...)` constructor still takes any tables without the token. The only `src` caller
    that hands a store to a world is construction (Tr6), and world.py's docstring already names this (Ad1). So
    `commit`'s new docstring ("tables reach the store only through `FuelDraft.append`") is true of `commit`.
  - Plant: with commit's identity guard removed,
    `test_a_store_commits_only_the_draft_it_handed_out_last_and_only_once` goes red. Restored.
  - One residual is noted below as Tx1. An issued draft whose window rolled back can still be committed later, because
    "last issued" knows nothing of the window's outcome. Today the store in `world_of_inputs.constructed` is local and
    is dropped on a raise, so nothing reaches this. It is PR (4)'s composed window (Ad1), not a token bypass.
- **Tr2: fixed.** `tick_digest.py::fuel_members` now hashes `t.area_m2` raw. Probe, every case with and without
  documents:
  - text and `int`: `ValueError` (digest mismatch).
  - `np.float64`, `np.float32`, `Decimal`, `Fraction`, `bool`, `None` and a `float` subclass: `TypeError` ("no form
    for a …").
  - Plant: with `float(t.area_m2)` put back, the numpy case of
    `test_a_restore_refuses_a_fuel_surface_of_another_type_that_holds_the_same_value` goes red (2 failed). Restored.
  - Limit: this protects only against honest digests. A checkpoint whose `members` is `None` skips the check entirely
    (Tx2).
- **Tr3: deferred, accepted.** Re-verified that it is still open: a `Tables` whose `_built` index is empty, built
  around the real geometry column, is adopted with its broad phase empty (0 boxes). No input reaches it today (no
  `.restore(` caller in `src` or `scripts`). The trigger, PR (4) or step 9's loader (whichever first restores a store
  that then admits fuel), and the fix that comes with it (`FuelStore.restored` rebuilds `Tables` without `_built`)
  are concrete. I accept the deferral as the reader's.
- **Tr4: fixed for what it named as verified (a `tables` of the wrong type). The rest is open.**
  - The two `type(...) is` checks do what the getattr did, and they pass the determinism scan.
  - Every rejection path, alone and with documents:
    - `fuel` of `None` or a dict: `TypeError` alone, and `Refused` CONTENT_MISMATCH with documents (`_fuel_fits`
      runs first).
    - `tables` of `None`, a dict or a `Tables` subclass: `TypeError` "a FuelSnapshot of Tables, got a FuelSnapshot
      of …" both ways.
  - Plant: with the tables check removed, all 4 test cases go red. Restored.
  - Not fixed, and not deferred in the fold note: a `Tables` that is the right type but malformed still crashes
    inside `FuelStore.__init__` or the digest, with or without documents. The round-1 finding listed the first two:
    - nodes without `density`: `KeyError`
    - a 1-D `density`: `IndexError`
    - `objects=None`: `AttributeError: 'NoneType' object has no attribute 'items'`
    - list columns: `AttributeError: 'list' object has no attribute 'shape'`
  - So the new test's docstring, "never an AttributeError from inside it", is true only for a non-`Tables`. No input
    reaches this today. I'd accept a deferral if the author records it, with step 9's loader as the trigger: the
    loader's Td2 line builds `Tables` through its schema. Until then, status `open`.
- **Tr5: fixed, with one wording caveat.** I ran `check_gates` over the copy's `src`, `scripts` and `tests`
  (gates_probe.py): 0 problems.
  - Both rows are present, with status "no input".
  - Removing the `FuelDraft.tables` row is caught ("an entry point with no row"), because `fuel.py` is a gate module.
  - Pointing the `restore` row at `test_fuel_objects.py` is caught ("never names restore").
  - Removing the `restore` row is not caught, because `simulation.py` is not a gate module. The row is documentation
    the lint keeps honest, not a requirement the lint enforces. That matches round 1's proposal.
  - "No input" is true: no caller of `.restore(` in `src` or `scripts`. "Meets" will be true of `FuelDraft.tables` and
    `Simulation.restore` only once a loader exists.
  - The restore row's comment says it checks "every member against its digests". That is untrue for a checkpoint whose
    `members` is `None` (Tx2).
- **Tr6: deferred, accepted. The check is verified.** `grep "World(" src` finds exactly
  `world_of_inputs.py:36` (`constructed`) and `checkpoint.py:99` (`Checkpoint.world`). No other construction exists
  (no `World.__new__`, no `cls(` in `world.py`). The trigger, PR (4)'s `imagine` inserting into a store restored
  without documents, is the right one.

## New findings

### Tx1 NIT: `FuelStore.commit`'s guard uses `None` as its "no draft out" sentinel, so `commit(None)` passes the guard
`src/simcore/core/fuel.py::FuelStore.commit`.

`_issued` is `None` before any `draft()` and after every commit, so `draft is not self._issued` is false for
`commit(None)`. Execution reaches `draft.tables`, which raises `AttributeError: 'NoneType' object has no attribute
'tables'` (verified, probe_delta.py, on a fresh store). Nothing is written, and mypy rejects the call statically, so
the only harm is a programming error reported as an `AttributeError` instead of the guard's `TypeError`.

Related, and recorded here rather than as its own finding: a draft whose window rolled back stays "last issued", so a
later `commit(draft)` adopts its rows (verified: objects_count 1 after an append on an uncommitted draft). Only PR (4)'s
composed window (Ad1) can reach this. Its checklist line should say that the window, not `commit`, decides whether a
draft commits.

Fix (unverified): refuse `draft is None or draft is not self._issued` (or use a private sentinel), and add one case to
the new test.

### Tx2 NIT (pre-existing; the fold's new gate row states the opposite): `Simulation.restore` adopts a checkpoint whose `members` is `None` without checking any digest
`src/simcore/core/simulation.py::Simulation.restore`, `::Simulation._adopt` (`if members is not None and …`),
`scripts/gate_rows_fuel.py` (the restore row's comment).

`_adopt` treats `members=None` as an authored world (the `__init__` path), and `restore` passes
`checkpoint.members` through unchecked. `Checkpoint.members` is typed as a tuple, but nothing enforces the type at
runtime. Verified (probe_delta.py): `replace(cp, fuel=<surface as text>, members=None)` is adopted, and the restored
store's `area_m2` is the string. With `members=()` the same forge is refused (`ValueError`). So every forge Tr2, Tr4
and the 14 digest-forge tests refuse is adopted once `members` is `None`. This is the same class of hole as Tr4, a part
of the wrong type, and the fold closed that class for `fuel` but not for `members`. No input reaches it today; step 9's
loader is where it would.

Fix (unverified): in `restore`, beside the fuel checks, `if type(checkpoint.members) is not tuple: raise TypeError(...)`.
Better still, make `_adopt`'s `members` required and keyword-only, with an explicit "authored" path for `__init__`
(CLAUDE.md, "push invariants into types"). Add one test case beside
`test_a_restore_refuses_a_fuel_store_its_digests_do_not_hold`.

## Commands run
- `probe_delta.py` (direct): the Tr1 bypasses, Tr2's 9 surface types × 2, Tr3 re-check, Tr4's 11 cases × 2, members
  None and empty.
- `pytest tests/test_inputs.py -k restore` (39 passed); `pytest tests/test_fuel_objects.py -k "draft or commit or token"` (12 passed).
- Plants (each restored and `cmp`-checked): commit's guard removed (1 red), tables check removed (4 red), `float()`
  restored in member 10 (2 red).
- Through box_quiet: `gates_probe.py` (check_gates: 0 problems, plus 3 row plants in memory) and ruff on
  `ruff_probe.py`.

0 BLOCKER, 0 SHOULD-FIX, 2 NIT

## Fold check (tree 75cab797)

Copy: `<scratchpad>/delta_raw4/trust2` (the staged fold; `simcore.__file__` confirmed inside it). Same interpreter
and environment as above. Probes: `trust-scratch/probe_delta.py`'s cases re-run as `probe_fold2.py`, plus
`probe_fold3.py` and `probe_fold4.py`. Results, each run directly and serially:
- `tests/test_checkpoint.py`: 33 passed.
- `tests/test_inputs.py`: 88 passed.
- `tests/test_fuel_objects.py`: 75 passed.

I made two plants and restored both, `cmp`-checked; `grep "if False:" src` finds nothing:
- `commit`'s guard put back to `draft is not self._issued`: `test_a_store_commits_only_the_draft_it_handed_out_last_and_only_once` went red.
- `Checkpoint.check`'s tuple check made inert (`if False:`): both cases of
  `test_a_restore_refuses_a_checkpoint_whose_digests_are_not_a_tuple` went red.

- **Tx1: fixed.** `commit(None)` now gets the guard's `TypeError` ("handed out last"), both on a fresh store and after a
  commit (probe_fold2.py). The rolled-back-draft note is on PR (4)'s composed-window item in
  `docs/plans/checklists.md`: "the window, not `FuelStore.commit`, decides…".
- **Tx2: fixed for what it named.** `Checkpoint.check` refuses `members` that aren't exactly a tuple. `restore` calls
  `check()` first, before the documents are checked.
  - Probe, with a text surface, alone and with documents:
    - `None`, a list or a tuple subclass: `TypeError`.
    - an empty tuple, one member fewer, one more, a reordered tuple or the honest tuple: `ValueError` (digest
      mismatch).
  - So no container of the wrong type or length adopts anything unchecked.
  - Two adjacent paths are still open, both pre-existing. They are Tx3.
- **Tr4: deferred, accepted.** The rest of Tr4 (`Tables` with malformed columns) is now recorded on the checklist
  item for the loader of stored fuel tables, and the test's docstring says so.
- **Checklists.** Ar4, Ar5, Tr3, Tr6 and Dr3 now sit on the items their triggers name. I read this; I didn't run it.

### Tx3 NIT (pre-existing; still makes the restore gate row's "every member against its digests" untrue): restore compares members with `!=`, so a member's own `__eq__` decides, and it trusts the checkpoint's own `check`
`src/simcore/core/simulation.py::Simulation._adopt` (`self._state_members() != members`),
`::Simulation.restore` (no `type(checkpoint) is Checkpoint`), `scripts/gate_rows_fuel.py` (the restore row's comment).

Verified with a text surface (member 10's Tr2 forge), alone and with documents. Each of these is **adopted**, and the
restored store's `area_m2` is a `str`:
- a tuple of 37 objects whose `__eq__` returns True (probe_fold2.py);
- a tuple of `Member` subclasses with that `__eq__`;
- the honest tuple with only its last element replaced by one;
- a tuple of real `Member`s whose `digest` field is such an object (probe_fold3.py). Here the dataclass's field
  comparison falls through to the reflected `__eq__`.
- a `Checkpoint` subclass whose `check()` is a no-op, with `members=None` (probe_fold4.py). This skips the new tuple
  check, because `restore` calls the checkpoint's own method.

This is the class of hole Tx2 named: a part of the checkpoint whose type is wrong. Tx2's fix holds it at the container
and not at the elements or the checkpoint's own class. No input reaches this today: checkpoints are in-memory, from
`take`, and step 9's loader would build `Checkpoint` and `Member` itself.

Fix (unverified):
- In `restore`, refuse with a `TypeError` unless `type(checkpoint) is Checkpoint`.
- In `Checkpoint.check`, refuse unless every member is exactly a `Member` whose fields are exactly `str`, `str`,
  `tuple` of `int`, and `bytes`. Alternatively, compare canonical bytes, for example each side's
  `(name, dtype, shape, digest)` after those checks, so no `__eq__` the checkpoint supplies is ever called.
- Add one case per path beside `test_a_restore_refuses_a_checkpoint_whose_digests_are_not_a_tuple`.
- If this is deferred, step 9's loader item is the trigger.

Fold check: 0 BLOCKER, 0 SHOULD-FIX, 1 NIT
