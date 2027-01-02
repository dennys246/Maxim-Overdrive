# Trust boundary, delta round on 2a46e74a

Reader: Trust boundary (T). Copy: `<scratchpad>/review_own_d1/trust`; `simcore.__file__` resolves inside it.
Interpreter `<venv>/bin/python`. Probes live in `<scratchpad>/trust_probe/`, outside the copy. All plants were restored,
and `diff -r` of `src`, `tests` and `scripts` against `tree` is clean.

## Statuses

| id | status | evidence |
|---|---|---|
| To1 (SHOULD-FIX): `World.fuel` handed out the live store | fixed | `src/simcore/core/world.py::World.fuel` returns `self._fuel.snapshot()`. The snapshot has no `draft`, `commit` or `_tables` (probe: `[False, False, False]`). The leftover private path is named in three places, as my option (b) asked: `world.py`'s module docstring ("core code can still reach the private store"), O290 "The limit", and `checklists.md`'s new "PR (4), the composed window (O290; Ao1, To1)" line (an ownership scan holds `FuelStore.commit`'s callers, trigger PR (4)). Red-proven: with `World.fuel` returning `self._fuel`, `tests/test_fuel_objects.py::test_a_reader_of_a_worlds_fuel_holds_a_value_and_cannot_change_the_worlds_store` fails |
| To2 (SHOULD-FIX): restore didn't hold the store to the documents | fixed | `src/simcore/core/simulation.py::_check_documents` calls `_fuel_fits`, which checks presence, `limits ==` and `components == component_order(...)` and refuses with `content_mismatch`. `tests/test_inputs.py::test_a_restore_refuses_a_fuel_store_its_documents_do_not_build` has three cases. Red-proven: with the check replaced by `if False:`, all 3 fail. The tables and version stay unchecked, named in the checklist's digest-commit item, whose tests now include the version |
| To3 (NIT): the overlap test didn't pin which `space_taken` it got | fixed | `tests/test_inputs.py::test_fuel_overlapping_fuel_refuses_the_world_at_construction` asserts `"overlaps fuel object 1" in str(caught.value)` |

## Findings

### Td1 NIT: a forged snapshot of the wrong type crashes `_check_documents` instead of getting `content_mismatch`, and the loader item doesn't name the field types
`src/simcore/core/simulation.py::_fuel_fits`, and the `checklists.md` line "A loader of stored fuel tables (checkpoint,
save)".

The new check compares with `==` and assumes it has a `FuelSnapshot` whose `limits` and `components` compare as scalars.
I ran 24 forged checkpoints (`replace(cp, fuel=...)`, restored with `documents=_fuelled()`):
- **Refused, `CONTENT_MISMATCH` (14):**
  - `fuel` is `None`.
  - `limits` is `None`, a dict, a tuple, a length-1 ndarray, a duck object with equal attributes, or a look-alike
    dataclass with equal fields (the dataclass `__eq__` checks the class).
  - `components` is a list, `None`, a str, has one extra entry, or is empty.
- **Crash (7):**
  - `fuel` is a dict, `object()` or an int: `AttributeError` (no `.limits`).
  - `limits` is an ndarray of the six values: `ValueError`, the truth value of an array is ambiguous.
  - `components` is an ndarray (str or object dtype): the same `ValueError`.
  - `limits` or `components` has an `__eq__` that raises: that exception escapes.
- **Past the check (out of scope by design):**
  - Forged tables (`None`, density 1 wide, density 1-D) crash later, in `FuelStore.__init__`, with
    `AttributeError`, `TypeError` and `IndexError`. The checklist gives these to the digest commit and the loader (Td2).
  - Version −1 is adopted. The checklist names it under the digest commit.

Why it's a NIT:
- A checkpoint isn't input today. `Checkpoint.take` is its only producer, and it always carries a real
  `FuelSnapshot`.
- The sibling checks behave the same way. `checkpoint.materials=None` would raise `AttributeError` in the same
  function, and `restore` answers wrong-typed bodies with a `TypeError`.

Failure scenario: step 9's save loader builds a `FuelSnapshot` from stored bytes. If it hands `components` over as an
ndarray (the natural type for a stored column) or skips building a `WorldLimits`, a malformed save crashes restore with
a `ValueError` rather than a coded refusal. The loader item names only the density width and the stored kind, so
nothing on the plan points at this.

Fix (unverified), either option:
- (a) Add "the snapshot's types: a `FuelSnapshot`, `WorldLimits`, a tuple of str" to the loader item's coded refusals.
- (b) Guard now in `_fuel_fits`: `isinstance(fuel, FuelSnapshot) and type(fuel.limits) is WorldLimits and
  type(fuel.components) is tuple` before the `==`, mirroring `restore`'s bodies `isinstance` check.

## What I checked

- **Question W rerun on the fold (runtime probe `w.py`, a world built from `fuelled_documents(SIX_STICKS)`):**
  - **The snapshot's fields:** `setattr` on the snapshot, on its `Tables` and on its `WorldLimits` raises
    `FrozenInstanceError`. Its column mappings are `mappingproxy`, so there is no `__setitem__`.
  - **The columns:** every column in all three tables refuses `setflags(write=True)`. No column has a writable base,
    and none has object dtype (`geometry` is float64, shape (6, 12)).
  - **`checkpoint().fuel`:** frozen.
  - **A reader's own store:** `FuelStore.restored(world.fuel)`, then a draft, `next_object_id=99`, a commit and a
    `sim.step(())`. The world's version, its next id and every column's bytes are unchanged, and `world.fuel` is a new
    value on each read.
  - **My round's P2 plant:** `world.fuel.draft()` no longer exists.
  - **The named limit:** `w._fuel.draft()` → commit moves the world to version 2, `next_object_id` 50, as expected.
    The docs name it, so it is not a finding.
- **Who reaches the store in `src`:** `FuelStore` appears only in `simulation._constructed` (built, committed, handed
  to `World`), `World.__init__` / `World.fuel` and `Checkpoint.world` (a new world from a snapshot). No other accessor
  exists.
- **Forged restores:** 24 cases, listed under Td1.
- **Mutation proofs:** 2 of the commit's claims re-run (the fuel check removed: 3 red; `World.fuel` returning the
  store: the reader test red). Both were restored.
- **Tests:** `test_inputs.py`, `test_fuel_objects.py`, `test_ownership.py` and `test_lint_gates.py`: 237 passed.

## Not findings

- `World._fuel` is reachable from core code. O290, `world.py` and the checklist's PR (4) line all name it, with PR
  (4)'s scan as the trigger.
- `Tables._built` (the overlap cache) is shared between a snapshot and the store. A reader can poison it only with
  `object.__setattr__` on a frozen dataclass, a deliberate bypass of the same class as reaching `_fuel`. Today no tick
  reads it, because no tick inserts fuel. PR (4)'s composed window is where it matters.
- `restore` without `documents` adopts any fuel shape. That is by design: documents are optional and checked only when
  given (O152). The digest commit covers the rest.
- Version and tables are adopted unchecked. The ruling and the checklist's digest-commit item, which now tests the
  version too, name this.
- `from_scene` losing its catalogue parameter removes no rejection path: no `src` caller used it.

## Answers

**Question W, rerun:** no. Through `World.fuel` a reader can't change the world's fuel tables or version between
ticks:
- Every field, mapping and column of the snapshot is frozen or read-only.
- A store a reader builds from the snapshot is its own: its commit changes nothing in the world (measured).

The only path left is the private `World._fuel`. O290, `world.py`'s docstring and the checklist's PR (4) line name it,
so it is not a finding.

**The `_check_documents` refusal:** it is coded `content_mismatch` for every forged case the new test covers. It
holds for 14 of 21 forged shapes of `fuel`, `limits` and `components`, including `None`, a dict, a tuple, a list and
a str. It crashes on 7: a `fuel` that isn't a snapshot (`AttributeError`), an ndarray `limits` or `components`
(`ValueError`), and an `__eq__` that raises. There is no input today, so this is filed as the NIT Td1.
