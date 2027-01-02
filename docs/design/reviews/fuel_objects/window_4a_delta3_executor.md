# Step 6.0b PR (4a), the composed window: delta round 3, Executor lens

Reviewed: `FOLD3_CODE.diff` in my own export. I first confirmed that `simcore` imports from the export's `src/`
(`exp_executor/src/simcore/__init__.py`). Statuses come from the tree and from plants I ran in the export. Backups
went to `exp_executor/_bak/`. After each plant I restored the file and checked it with `cmp`, and at the end I deleted
`_bak/`. The mypy cache is `exp_executor/.mypy_cache_x`. I wrote nothing outside my export. Nothing under
`spikes/specgen1b/` was read, listed or searched.

**Baseline.** `tests/test_fuel_objects.py` and `tests/test_ownership.py` give **204 passed**. Bare `mypy` with the
export's pyproject config gives `Success: no issues found in 312 source files`. `ruff check` and `ruff format --check`
are clean on the two test files and on `fuel.py`.

## Statuses from the tree

| ID | Status | Evidence |
|---|---|---|
| E4 (BLOCKER: mypy fails on `_store_state_writes`) | **fixed** | `_state_writes` narrows inline with `isinstance(child, FunctionDef \| AsyncFunctionDef \| ClassDef)`. Bare mypy is clean on 312 files, so the author's claim holds. |
| E5 (state-write scan misses keyword, `_draft`, out-of-class writes) | **fixed**. Its sub-item (3), a name computed at run time, is **rejected** as beyond any source scan, with the reason stated in the test's docstring. A residual in other modules is E7. | Each author plant, run by me, turned `test_the_stores_tables_and_version_change_only_in_its_commit` **red**: P1 a public `install` that assigns `self._tables`; P2 `vars(self).update(_version=0)`; P3 `self._draft = FuelDraft(t, ...)` followed by `self._prepare_commit()()`; P4 a module-level `def _swap(store, t): setattr(store, '_tables', t)` in `fuel.py`; P5 `class _S(FuelStore)` in `world.py`. One plant of my own also turned it red: P8, a new `FuelDraft.replace` that assigns `self._tables`, which bypasses `append`'s token. Equality with the six-path allowlist keeps the test non-vacuous, and the allowlist matches the tree (`fuel.py` lines 194, 240, 274-275, 323, 332, 341). |
| E6 (`_exported` exempts every node in `__all__`) | **fixed** as proposed. A residual is E8. | Without the new `isinstance(element, ast.Constant) and isinstance(element.value, str)` filter, `test_the_token_scan_catches[in-all]` goes **red**, so the new case carries weight. Of my delta-2 probes, `__all__ = [str(s.drafting())]` and the walrus `__all__ = [(d := s.drafting)]` are now reported (`reaches drafting`). The `getattr` form is still exempt (E8). |
| Concurrency N4 (same as E6) | **fixed** | Its exact probe, `__all__ = [str(constructed())]`, is the committed `in-all` case, and it goes red without the filter (above). |
| Concurrency N5 (keyword spelling missed) | **fixed** | `_state_writes` now matches an `ast.keyword` whose `arg` is a watched name. P2 (`vars(self).update(_version=0)`) goes red. N5's `self.__dict__.update(_tables=t)` is the same keyword node. |

## Fold 3: findings

**BLOCKER 0, SHOULD-FIX 0, NIT 3.**

### E7 NIT: the docstring says SLF001 holds other modules off the store's state, but three spellings pass both ruff and the test
`tests/test_fuel_objects.py::test_the_stores_tables_and_version_change_only_in_its_commit` (docstring: "Other modules
are held off them by ruff's SLF001")

**Failure scenario, verified.** I planted a line in `World.__init__` in `src/simcore/core/world.py`, after
`self._fuel = ...`, one spelling at a time:
- `vars(self._fuel).update(_tables=...)`: `ruff check` says **All checks passed**, and the state-write test **passes**
  (only `fuel.py` is scanned).
- `self._fuel.__dict__['_tables'] = ...`: ruff passes. SLF001 ignores dunders, and `self._fuel` is the world's own
  private attribute.
- `object.__setattr__(self._fuel, '_tables', ...)`: ruff passes.
- `setattr(self._fuel, '_tables', ...)`: caught, but by B010, not SLF001.

So a `World` method, or any module that holds a store, can replace its tables with no window open, and no check sees
it. This is the delta-2 E5(4) "any other module" half. The fold closed it inside `fuel.py` only, and the docstring
now states a guarantee that is wider than what holds.

**Why only a NIT.** Each spelling is a deliberate reflective write in core code that review would see. It is the same
severity as E5 was.

**Fix, unverified.** Two choices:
- Narrow the docstring to what holds: "attribute spellings in other modules fall to SLF001, and `setattr` to B010;
  `vars()`, `__dict__` and `object.__setattr__` elsewhere are review's". This is the minimum.
- Extend the scan to every module under `src/` for the string and keyword forms. The names `_tables`, `_version` and
  `_draft` also appear in 5 other modules (`kindle.py`, `items.py`, `body/store.py`, `stimuli/wire.py`,
  `host/intent_log.py`, 14 lines), so the scan would need a per-module allowlist, or it would have to be keyed to
  expressions that reach a `FuelStore` (`_fuel`). That is about 20 lines of test.

### E8 NIT: a `getattr` with a string, written inside `__all__`, is still exempt
`tests/test_ownership.py::_exported`

**Failure scenario, verified.** `token_uses("simcore/core/applier.py", "__all__ = [getattr(s, 'drafting')()]\n")`
returns `[]`, and so does the same line with `'constructed'`. The identical expression assigned to `x` is reported
(`reaches constructed`). The string is an `ast.Constant` anywhere under the value, so the filter still exempts it.
This was the third of my delta-2 E6 probes, and my own proposed fix missed it too.

**Mitigation, verified.** The gate's ruff flags the line as `PLE0604 Invalid object in __all__` and `B009`, so the
real gate closes the hole.

**Fix, unverified.** Exempt only the direct elements of a `List` or `Tuple` value (`statement.value.elts`), not
`ast.walk(statement.value)`.

### E9 NIT: the subclass scan matches a base only by how its name is written
`tests/test_fuel_objects.py::_subclasses_of_the_store`

**Failure scenario, verified.** In `world.py`, `from simcore.core.fuel import FuelStore as _Base` followed by
`class _S(_Base): pass` leaves the test **green**. (In my plant, ruff's only complaint was E402, because I put the
import mid-file; an import at the top would pass ruff too.) A class built with `type("S", (FuelStore,), {})` is also
unseen.

**Why only a NIT.** An aliased subclass of a core store is a deliberate edit.

**Fix, unverified.** Check at run time instead of reading source: import every `simcore` module (the import-linter
graph already lists them) and assert `FuelStore.__subclasses__() == []`. That catches aliases and `type()` alike.

## Read and found sound

- The module-wide scan gives a write at module level the empty path, which is not in the allowlist, so a top-level
  reflective write fails the test (P4).
- `ClassDef` now extends the path, so the allowlist's `FuelDraft.*` and `FuelStore.*` entries are exact, and a nested
  class's writes could not hide under its parent.
- `SRC = parents[2]` of `fuel.py` resolves to the export's `src/`. The non-vacuity assert checks that
  `src/simcore/core/fuel.py` is there, and P5 proves that the scan reads `world.py`.
- The checklist and O301 edits only reword provenance and cite the test. The O301 record is new on this branch
  (untracked), so editing it in place does not amend a merged record. Its generated index row matches the record.
- `window.py` and `world.py` are unchanged in this fold.

## Counts

Delta-2 findings: E4, E5, E6, N4 and N5 fixed, with E5's computed-name sub-item rejected as beyond any scan.
New: BLOCKER 0, SHOULD-FIX 0, NIT 3 (E7, E8, E9). None should hold the PR. E7's docstring narrowing is a one-line fix
and the one I would fold, because the sentence as written claims a guard that does not hold.

## Status check on fold 4 (`_post4/`, `FOLD4_DIFF.diff`)

Confirmed `simcore` imports from `_post4/src/`. The two test files: 204 passed. Bare mypy: clean on 312 files.
**`ruff check` fails: 6 × E501** (E10 below).

| ID | Status | Evidence |
|---|---|---|
| E7 | **deferred**, reason: no writer reaches the store by reflection today and the stop rule ends the rounds; trigger: PR (4b), `imagine` as the store's first writer beyond construction, scanning all of `src/` with a per-module allowlist (checklists.md, "The store's state, beyond its source scan") | The docstring and O301 no longer claim SLF001 holds other modules; they name the three reflective spellings as unseen. The false claim is gone. |
| E8 | **deferred**, reason: ruff's PLE0604 and B009 refuse it in the gate, so no tree that passes the gate holds it; trigger: the same checklist row (PR (4b)) | Recorded in that row. |
| E9 | **fixed** | `FuelStore` is `@final`. I planted an aliased subclass (`FuelStore as _Base`; `class _S(_Base)`) in `world.py`, and bare mypy failed with `Cannot inherit from final class "FuelStore"`. Restored and checked with `cmp`. |
| Place-and-field pairs | verified | A planted `self._draft = None` in `install`, a place allowed other fields, turns the test red. |

### E10 BLOCKER (broken gate): the citation rewording pushed six lines past 120 columns
`src/simcore/core/fuel.py` lines 12, 267 and 311; `tests/test_fuel_objects.py` lines 409 and 494;
`tests/test_ownership.py` line 684.

`ruff check` reports `Found 6 errors` (E501). `ruff format --check` passes because it does not rewrap docstrings or
comments. So `scripts/prepush.sh` cannot print PASS on this tree. **Fix:** rewrap those six lines by hand, then rerun
ruff check.
