# Executor, delta round on fac19736

One reader (Executor), the fold `6a4d9cac..fac19736`. It finds 0 BLOCKER, 0 SHOULD-FIX and 1 NIT. Every claim the
commit message makes about the mutation proofs reproduced exactly.

## Statuses

| id | status | evidence |
|---|---|---|
| Ee1 | fixed | `tests/test_inputs.py::test_a_restore_refuses_a_fuel_store_of_the_wrong_type_and_never_crashes[components an object array]`. With `type(fuel.components) is tuple` set to `True` it goes red with `ValueError` (ambiguous truth, `simulation.py:460`), and so do `[components None]` (`TypeError`, not iterable) and `[a components subclass]` (the hostile `__eq__`). It is green on the tree. |
| Ee2 | fixed | `docs/plans/checklists.md:371`: "from a run whose documents give one". |
| Te1 | fixed | `docs/plans/checklists.md:372–374`, the loader item: "builds the stored `FuelSnapshot` and its `WorldLimits` through their constructors (`WorldLimits.from_document`), never past them … (a test: a malformed stored limit gets a coded refusal; Te1)". `WorldLimits.from_document` exists (`src/simcore/core/world_limits.py:50`, a classmethod). The constructor really does refuse with a code: `WorldLimits(**fields, max_objects=np.array([n]))` raises `Refused` `not_int` through `__post_init__`/`FUEL_LIMITS.check` (probe `<scratchpad>/review_own_d3/probe_lim.py`). That is the one shape Te1 measured as *adopted* past the constructor, so the named test covers it. |
| Te2 | fixed | All eight single-clause mutations now turn at least one case red (table below). The exact-type choice is held per clause by `[a snapshot subclass]`, `[a limits subclass]`, `[a components subclass]` and `[a str subclass]`, and the tuple clause by `[components None]`. |

### The eight mutations, each alone (`src/simcore/core/simulation.py::_fuel_fits`, restored after each)

Run: `test_inputs.py -k wrong_type` (14 cases), `PYTHONDONTWRITEBYTECODE=1`. Every replacement string matched exactly once.

| mutation | red cases (the error each raises) | matches commit |
|---|---|---|
| snapshot type → `True` | a dict, an object, an int (`AttributeError` at `.limits`), a snapshot subclass (`RuntimeError` from `_limits_raise`) | yes (4) |
| snapshot type → `isinstance` | a snapshot subclass (`RuntimeError` from `_limits_raise`, test_inputs.py:361) | yes |
| limits type → `True` | limits an array (`ValueError`), limits whose eq raises (`_RaisingEq`), a limits subclass (`_raises`, :350) | yes (3) |
| limits type → `isinstance` | a limits subclass (`_raises`) | yes |
| components tuple → `True` | components None (`TypeError`), components an object array (`ValueError`), a components subclass (`_raises`) | yes (3) |
| components tuple → `isinstance` | a components subclass (`_raises`) | yes |
| `type(c) is str` → `True` | a component an array (`ValueError`), a str subclass (`_raises`) | yes (2) |
| `type(c) is str` → `isinstance` | a str subclass (`_raises`) | yes |

No case is red under every mutation. Each isinstance mutation's red case fails for the reason its id names: the
subclass's own `__eq__` (or the snapshot's `limits` property) raises, not some unrelated error.

## Findings

**Ef1, NIT, `tests/test_inputs.py::_hostile_snapshot`.** The helper builds a `_HostileSnapshot` and *then* installs
`limits = property(_limits_raise)` on the module-level class (`type(out).limits = …`). From then on the frozen
dataclass `__init__` can no longer set `limits`, because a property with no setter is a data descriptor that
`object.__setattr__` hits. A second call in the same process therefore fails while it builds the snapshot:
`AttributeError: property '_limits_raise' of '_HostileSnapshot' object has no setter` (measured, probe
`<scratchpad>/review_own_d3/probe_twice.py`). The leak stays on `_HostileSnapshot`. `FuelSnapshot.__dict__` gains
no `limits`, plain snapshots still read their limits, and no other test uses `_HostileSnapshot`. So today's suite is
unaffected, since pytest calls the param once per process (`xdist` workers too).

Failure scenario: someone reuses `_hostile_snapshot` in a second case, or runs the test twice in one process (a
repeat or rerun plugin, or a Hypothesis-driven variant). The second call raises `AttributeError` inside the forge,
before `restore` is reached. The case goes red for a reason that has nothing to do with `_fuel_fits`, or, worse, if
someone wraps it in `pytest.raises(Exception)`, it goes green without exercising the guard. It is also call-time
mutation of shared state, which is fragile.

Proposed fix (verified, probe `<scratchpad>/review_own_d3/probe_fix.py`, two calls in one process, each read raises
and the contents compare equal): declare the property when the class is made,
`type("_HostileSnapshot", (FuelSnapshot,), {"limits": property(_limits_raise)})`, and build the instance without
`__init__`: `out = object.__new__(_HostileSnapshot); out.__dict__.update({f.name: getattr(snapshot, f.name) for f in
fields(snapshot)})`. I didn't run the mutation table against this variant. It should be rerun for `snapshot →
isinstance`.

## What I checked

- Copy is mine: `simcore.__file__` resolves to `<scratchpad>/review_own_d3/executor/src/simcore/__init__.py`.
- Baseline: `test_inputs.py -k wrong_type` 14 passed, and `test_inputs.py` 50 passed. `test_checkpoint.py`,
  `test_replay.py` and `test_inputs.py` together: 119 passed, which matches the commit's ALL_TIERS count, though I ran
  the fast tier.
- 8 mutations, each alone, red sets and error types recorded (table above). `simulation.py` was restored from a saved
  copy after each run.
- The hostile helpers:
  - `_HostileLimits`, `_HostileTuple` and `_HostileStr` sit on the left of `==` in `_fuel_fits`, so their own `__eq__`
    (`_raises`) is the one called. The tracebacks point at test_inputs.py:350 (`_raises`).
  - `_hostile_limits` goes through `WorldLimits`'s constructor, so its fields are valid and it reaches the comparison.
  - The str-subclass case keeps the genuine limits, so the `and` reaches the components comparison.
  - The snapshot subclass's property raises on read (instance `__dict__` holds `limits`, and the class property
    shadows it). The baseline never reads it, because `type(fuel) is FuelSnapshot` short-circuits.
- `docs/plans/checklists.md`, the Wd2 and Te1 lines read in place. `WorldLimits.from_document` exists, and the
  constructor's refusal of an ndarray limit was probed.
- ruff check, ruff format --check and mypy on `tests/test_inputs.py`: clean.
- Afterwards, `diff -rq` of `src`, `tests` and `scripts` against `<scratchpad>/review_own_d3/tree` is clean. The
  `__pycache__` my `-I` probes wrote (since `-I` ignores `PYTHONDONTWRITEBYTECODE`) was removed first.

## Not findings

- The checklist's Te1 line says a value forged past its constructor "still crashes its comparison". Te1 also measured
  one shape that is *adopted* (an ndarray `max_objects`). The line names only the crash, but the test it requires (a
  malformed stored limit gets a coded refusal) together with building through the constructor covers the adoption
  too, since the constructor refuses it with `not_int`. Not worth a fold.
- `FuelSnapshot` has no named constructor beyond the dataclass's own. "Through their constructors" is accurate for it,
  and `from_document` is named only for `WorldLimits`.
- `_fuel_fits`'s docstring still says a forged field "is the loader's (Td2)". The checklist item now carries it, so the
  pointer resolves.
- The commit's suite-wide count (11,011 passed) and the lint_standards run weren't rerun. They are outside a
  module-scoped delta, and the export lacks git for some tests.
