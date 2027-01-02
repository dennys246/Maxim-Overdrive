# Trust boundary, delta round on 6a4d9cac

Reader: Trust boundary (T). Copy: `<scratchpad>/review_own_d2/trust`; `simcore.__file__` resolves inside it.
Interpreter `<venv>/bin/python` (Python 3.14.6). Probes live in `<scratchpad>/trust_probe_d2/` (`forge.py`, `ctor.py`),
outside the copy. All plants were restored, and `diff -r` of `src`, `tests` and `scripts` against `tree` is clean.

## Statuses

| id | status | evidence |
|---|---|---|
| Td1 (NIT): a forged snapshot of the wrong type crashed `_check_documents` | fixed | `src/simcore/core/simulation.py::_fuel_fits` checks `type(fuel) is FuelSnapshot`, `type(fuel.limits) is WorldLimits`, `type(fuel.components) is tuple` and `all(type(c) is str ...)` before any `==`. This is option (b). Rerun of my 21 delta-1 shapes: **21 of 21 refused `content_mismatch`, 0 crash** (delta 1: 14 and 7). New test `tests/test_inputs.py::test_a_restore_refuses_a_fuel_store_of_the_wrong_type_and_never_crashes`, 8 cases. The commit's mutation claim holds: with the guard cut to `if fuel is None:`, 7 of 8 go red and "components a list" stays green, as it says. The leftover (a field forged past its type's constructor) is Te1, and two clauses no test holds are Te2 |

## Findings

### Te1 NIT: the hand-off of "a field forged past its own type's constructor" to the loader item (Td2) isn't in the checklist
`src/simcore/core/simulation.py::_fuel_fits` (docstring), `docs/plans/checklists.md` "A loader of stored fuel tables
(checkpoint, save)".

The docstring and the commit say that a field forged past its type's constructor "is the loader's (Td2)". The loader
item names only the density width, an unknown stored kind and Wd2. It doesn't name this case, and it doesn't name the
snapshot's field types, which was Td1's option (a). So the deferral lives only in a docstring and a commit message,
and the loader's build step won't find it on its list.

What still gets past the guard (measured, `forge.py`, restored with `documents=_fuelled()`):
- **A `WorldLimits` made with `object.__new__` and a field set to `np.zeros(6)`:** `ValueError` (ambiguous array
  truth), raised in the dataclass `__eq__`.
- **The same, with a field whose `__eq__` raises:** `RuntimeError` escapes.
- **The same, with fields missing:** `AttributeError` in `__eq__`.
- **A `FuelSnapshot` made with `object.__new__` and no fields:** `AttributeError` at `fuel.limits`, inside
  `_fuel_fits`.
- **A `WorldLimits` made with `object.__new__` and `max_objects=np.array([n])`:** adopted. It compares equal, so the
  restored store holds a limits object whose field is an ndarray.

Failure scenario: step 9's save loader rebuilds the snapshot's `WorldLimits` without its constructor (by
`object.__new__` plus `object.__setattr__`, or by `copy`-style field assignment from decoded columns). A malformed save
then crashes restore with `ValueError` or `AttributeError` instead of a coded refusal, or a one-element ndarray limit
is adopted. Nothing on the loader item points the build at it.

Why it's a NIT: a checkpoint is not input today, and `Checkpoint.take` is its only producer. Every constructor-made
`WorldLimits` is safe (see Answers), and `WorldLimits.from_document`, the natural loader path, goes through the
constructor.

Fix (unverified): add to the loader item "the snapshot is built through its types' constructors (`FuelSnapshot`,
`WorldLimits.from_document`), never past them; a test restores a stored checkpoint with a malformed limit and gets a
coded refusal".

### Te2 NIT: two kinds of clause in the new guard can be deleted with every test green
`src/simcore/core/simulation.py::_fuel_fits`, `tests/test_inputs.py::test_a_restore_refuses_a_fuel_store_of_the_wrong_type_and_never_crashes`.

I ran 7 single-clause mutations against `test_inputs.py -k fuel_store` (11 cases) and against the probe's 31 shapes:

| mutation | tests | probe (31 shapes) |
|---|---|---|
| 1. `type(fuel) is` becomes `isinstance` | 11 green | a `FuelSnapshot` subclass is adopted |
| 2. `type(fuel.limits) is` becomes `isinstance` | 11 green | a `WorldLimits` subclass with a hostile `__eq__` crashes (`RuntimeError`) |
| 3. `type(fuel.components) is tuple` becomes `isinstance` | 11 green | a tuple subclass with a hostile `__eq__` crashes |
| 4. `type(c) is str` becomes `isinstance` | 11 green | a str subclass with a hostile `__eq__` crashes |
| 5. drop the limits clause | 2 red | 3 more crashes |
| 6. **drop the `components is tuple` clause** | **11 green** | `components=None` and `components=_RaisingEq()` crash with `TypeError` (not iterable) |
| 7. drop the `all(... is str)` clause | 1 red | 1 more crash |

So no test holds:
- the exact-type choice (`type(x) is` rather than `isinstance`), which is the only thing that stops a hostile subclass;
- the tuple clause. The "components an array" case is refused anyway by the `str` clause, because an ndarray's
  elements are `np.str_`.

Per "prove a guard by deleting what it guards", these clauses are unproven. The commit's proof deleted the guard
whole, not clause by clause.

Failure scenario: a later edit "simplifies" the guard to `isinstance` (a common review suggestion), or drops the
tuple clause as redundant. The suite stays green, and a forged checkpoint with a subclassed field, or with
`components=None`, crashes restore again.

Fix (verified by the mutation table: each mutation above crashes or adopts the probe's matching shape): add four cases
to the parametrize: `limits` a `WorldLimits` subclass whose `__eq__` raises, a component a `str` subclass whose
`__eq__` raises, `components` a tuple subclass whose `__eq__` raises, and `components=None`. The probe shows the
current guard refuses all four as `content_mismatch`, and mutations 2, 3, 4 and 6 each turn one of them into a crash.
Mutation 1 (a plain `FuelSnapshot` subclass) is adopted with equal contents, so it is harmless. A case for it is
optional.

## What I checked

- **Forged restores (`forge.py`), 31 shapes, each restored with `documents=_fuelled()`:**
  - Delta-1's 21 shapes are all refused `content_mismatch`:
    - `fuel` as None, a dict, `object()` or an int;
    - `limits` as None, a dict, a tuple, a length-1 ndarray, a duck, a look-alike dataclass, a six-value ndarray, or an
      object with a raising `__eq__`;
    - `components` as a list, None, a str, one extra entry, empty, a str ndarray, an object ndarray, an object with a
      raising `__eq__`, or a tuple holding an ndarray.
  - 4 new subclass shapes are all refused `content_mismatch`: a `WorldLimits` subclass with a hostile `__eq__`, a str
    subclass with a hostile `__eq__`, a tuple subclass with a hostile `__eq__`, and a `FuelSnapshot` subclass.
  - 6 past-constructor shapes: 4 crash, 1 is adopted with an ndarray field, and 1 control (equal values) is adopted.
    All are listed under Te1.
- **The constructor's normalisation (`ctor.py`):**
  - `WorldLimits(...)` given an int subclass with a hostile `__eq__`, a float subclass, `np.int64` or `np.float64`
    stores an exact `int` or `float`.
  - It refuses an ndarray and `True`.
  - `dataclasses.replace` with a hostile int also stores an exact `int`.
- **Mutation proofs:**
  - The commit's whole-guard deletion: 7 of 8 red, confirmed.
  - 7 single-clause mutations, tabulated in Te2.
  - All were restored. The plants ran with `PYTHONDONTWRITEBYTECODE=1`.
- **Tests:** `test_inputs.py` passed 44; `test_fuel_objects.py` and `test_checkpoint.py` passed 102.
- **Order in `restore`:** `checkpoint.check()` doesn't read `fuel`, so `_check_documents` is the first reader of the
  field when documents are given.

## Not findings

- **`restore` without documents** adopts or crashes on any fuel shape (in `FuelStore.restored`). That is by design
  (O152). Wd2's loader item and the digest commit hold the rest.
- **The tables and version** are still adopted unchecked. The ruling and the checklist's digest-commit item name them.
- **Ad2's `FuelStore.of(catalogue)` per restore:** the catalogue comes from documents that `build` has already read,
  and it allocates empty tables only. It adds no failure path.
- **A `FuelSnapshot` subclass** passing under mutation 1 holds equal fields. The real guard refuses it anyway.

## Answers

**How many of the 21 are refused, and how many crash?** All 21 are refused as `content_mismatch`; none crashes. The 4
added subclass shapes are refused too.

**Can the Ad2 comparison raise on a shape that passes the type guard?** Not for any value built through its types'
constructors:
- **Components:** an exact `tuple` of exact `str`, so `==` is `tuple.__eq__` over `str.__eq__`, which can't raise.
- **Limits:** an exact `WorldLimits`, whose dataclass `__eq__` compares field tuples. Its `__post_init__` runs
  `FUEL_LIMITS.check`, which stores an exact `int` or `float` even when given a hostile int or float subclass or a
  numpy scalar (measured), so the field comparison can't raise either.

**Does `type(x) is` stop a subclass?** Yes:
- A `WorldLimits` subclass and a `str` subclass, each with a hostile `__eq__`, are both refused before comparison.
- So are a tuple subclass and a `FuelSnapshot` subclass.
- No test holds that choice, though (Te2).

**A `WorldLimits` forged with `object.__new__`:** it still crashes the comparison:
- a `ValueError` with an ndarray field;
- the hostile exception with a field whose `__eq__` raises;
- an `AttributeError` with fields missing.

A one-element ndarray field is adopted. A `FuelSnapshot` made with `object.__new__` crashes with `AttributeError` in
`_fuel_fits`.

**Does the checklist record the hand-off to the loader item (Td2)?** No. The loader line names only the density width,
the unknown kind and Wd2. The hand-off is stated only in `_fuel_fits`'s docstring and the commit message (Te1).
