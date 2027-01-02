# 6.0b PR (4a), the composed window: delta 3, Architecture lens

Reviewed: `FOLD3_CODE.diff`, with `FOLD3_DIFF.diff` checked against the post-fold tree in this export. Tests ran with
the fuel-spec venv's interpreter, `PYTHONPATH=src` and `PYTHONDONTWRITEBYTECODE=1`, from inside the export. Import
proof: `simcore.__file__` resolved to `<export>/src/simcore/__init__.py`. Every mutation was reverted and checked with
`cmp`, and its backups were deleted. Nothing was written outside this export.

## What I ran

- Baseline: `test_fuel_objects.py test_ownership.py test_scene_fuel.py test_scene_v1.py` gave 372 passed and 2
  xfailed. `test_records.py test_lint_contracts.py` gave 177 passed and 1 failed. The failure is
  `test_lint_records_runs_alone_on_this_repository`, where `git ls-files` exits 128 because the export is not a git
  repository. That is the same environmental failure as in deltas 1 and 2. Rerun it in the worktree.
- `ruff check` and `ruff format --check` pass on `fuel.py` and the two test files. `lint_paths.check_paths` over the
  checklist, the O301 record, `fuel.py`, the two test files and the four delta-2 reports returned `[]`.
- **M3:** I added a `FuelStore.restore` that does `vars(self).update(_tables=tables)`. This is delta 2's M-A3.
  `test_the_stores_tables_and_version_change_only_in_its_commit` went red.
- **M4:** I added a module-level `restore(store, tables)` in `fuel.py` that does `setattr(store, "_tables", tables)`. It
  went red, so the scan now reads the whole module.
- **M5:** I added `class _Sneaky(FuelStore)` in `world.py`. `_subclasses_of_the_store` went red.
- **M6:** I added a new `src/simcore/core/` module that imports `FuelStore as _S` and defines `class Sneaky(_S)`, whose
  method assigns `self._tables`. The test and `ruff check` both stayed **green**. See N3-A1.
- **M1:** `_close_window` does `self._tables = self._open_draft().tables` first, which installs the draft even on a
  rollback. The structural test stayed **green**. Five behaviour tests went red, among them
  `test_a_world_window_that_raises_commits_no_fuel`. See N3-A2.
- **M2:** `_open_window` does `self._version += 1`. The structural test stayed **green**, and 13 behaviour tests went
  red. See N3-A2.
- **M7:** I removed the new `isinstance(element, ast.Constant) and isinstance(element.value, str)` filter from
  `_exported`. The `in-all` plant went red, so the narrowing is guarded.

## Status of the earlier findings (read from the tree)

| ID | Status | Reason |
|---|---|---|
| N-A2 part 1 | **rejected** | I accept the author's reason. If the scan matched only `getattr` and `setattr` arguments, it would miss `name = "drafting"; getattr(s, name)()`, which is a real reach. Counting every literal equal to an owned name is the only source-level way to see a name that travels through a variable. The cost is a false positive such as `STATE = "constructed"`. That failure is loud, it names the module, and it is fixed by a rename or an owner entry, never by silence. This report is where the reviewer records the rejection. |
| N2-A1 | **fixed** (the gap shrinks to N3-A1 and N3-A2) | `_state_writes` now walks all of `fuel.py` and records keyword arguments. `_STORE_STATE` adds `_draft`. `_subclasses_of_the_store` scans `src/`. M3, M4 and M5 each turn it red. The docstring accurately says that a name computed at run time is beyond any source scan, and that SLF001 holds other modules off. |
| N2-A2 | **fixed** | O301 now names `window_4a_wire.md` (W4), `window_4a_concurrency.md` (C1) and `window_4a_architecture.md` (A2). All three files exist, and each holds that heading (W4 at line 92, C1 at line 46, A2 at line 53). The checklist's 4b row cites `window_4a_delta1_determinism.md`, "The probe, for 4b", and that heading exists at line 106. The new citations in the fold name their round and lens. The bare `delta N, X` citations that remain in the tree belong to other PRs' rounds and are outside this scope. |

## O301: accuracy and citations

- Every citation resolves. That covers the three round-1 reports and their findings, and `docs/plans/checklists.md`,
  whose "Mid-tick fuel" row is at line 482 and cites "4a's round 1, C1, A2". It also covers
  `tests/test_fuel_objects.py::test_the_stores_tables_and_version_change_only_in_its_commit`, which exists and
  passes.
- The claim "holds where its tables, version and draft are written" is true of where the writes sit. It is not true
  of which field each site writes: see N3-A2.
- "Code that keeps a store it built can no longer change it outside a window the scans see" holds, with two
  exceptions. N3-A1 is an aliased subclass. Names computed at run time are the other, and the test's docstring says so.
  That is fair for an O-record's summary.
- The O301 row in `fire_model.md` matches the record word for word. `amends: [O290]` and O290's "live; amended by
  O301" agree, and so does `decisions_index.md`. `test_records.py` is green apart from the environmental failure.
- The record is unmerged, so editing it in place is allowed (decisions become immutable once they reach main).

## New findings

### N3-A1 NIT `tests/test_fuel_objects.py::_subclasses_of_the_store`: an aliased or indirect base escapes the subclass check

**Defect.** The check matches `ast.unparse(base).endswith("FuelStore")`. It misses three kinds of base:

- `from simcore.core.fuel import FuelStore as _S` followed by `class X(_S)`. I verified this with M6: the test and ruff
  both stayed green.
- A subclass of a subclass, once the first one is exempt or named differently.
- `type("X", (FuelStore,), {})`.

Inside such a subclass, `self._tables = t` is not SLF001, because the access goes through `self`. The docstring's
"no class extends the store" is therefore stronger than the check. This needs deliberate code, so it stays a NIT.

**Failure scenario.** A later helper imports the store under a short alias, subclasses it to add a `restore`, and
writes `self._tables` and `self._version` outside any window. No check goes red, and O301's path around the window
reopens.

**Fix (verified in part).** Mark `FuelStore` `@typing.final`. mypy strict then refuses every subclass, however the
base is spelt. I verified that mypy reports `Cannot inherit from final class` on an aliased base, in a standalone
probe, not on this tree. This puts the invariant in a type, as the project's standards ask. The AST check can stay as
a backstop, or be replaced by a check that `FuelStore` carries `__final__`. Nothing in `src/`, `tests/` or `scripts/`
subclasses `FuelStore` today.

### N3-A2 NIT `tests/test_fuel_objects.py::_STORE_STATE_WRITERS`: the allowlist lists places, not (place, field) pairs, so adding `_draft` widened where `_tables` and `_version` writes go unseen

**Defect.** `_state_writes` returns a set of paths, and the test compares that set with the six allowed paths. Any
watched name written at an allowed path passes. Before this fold, the only sites allowed to write `_tables` or
`_version` were `__init__` and `install`. Now `_tables` and `_version` writes also pass unseen in
`FuelStore._open_window`, `FuelStore._close_window`, `FuelDraft.append` and `FuelDraft.__init__`, which were allowed
only for `_draft` or for the draft's own tables. M1 (which commits on rollback) and M2 (which bumps the version on
every open) both left the structural test green. The test's docstring, "a store's tables and version change only as
its window commits", is stronger than what it checks.

**Failure scenario.** Behaviour tests caught M1 and M2, so the practical risk is low. A subtler write at one of these
sites would be caught by nothing. One example is `_close_window` refreshing `self._version` from a draft counter on
the path where the draft is unchanged. Those are exactly the writes the structural guard exists for.

**Fix (unverified).** Return and compare `(path, name)` pairs:
`{("FuelStore.__init__", "_tables"), ("FuelStore.__init__", "_version"), ("FuelStore.__init__", "_draft"),
("FuelStore._prepare_commit.install", "_tables"), ("FuelStore._prepare_commit.install", "_version"),
("FuelStore._open_window", "_draft"), ("FuelStore._close_window", "_draft"), ("FuelDraft.__init__", "_tables"),
("FuelDraft.append", "_tables")}`. A string literal or keyword carries its own name. Then rerun M1 and M2, which should
go red.

## Contract restatement

I found none. The fold changes citations, a test and the O301 record. `test_lint_contracts.py` passes.

## Counts

BLOCKER 0, SHOULD-FIX 0, NIT 2 (N3-A1, N3-A2).

Earlier findings: N-A2 part 1 is rejected (I accept the author's reason). N2-A1 and N2-A2 are fixed.

## Status check (fold 4, `_post4/`)

Run from `_post4` with `PYTHONPATH=src`. simcore imported from `_post4/src`. The four fuel and scene files gave 372
passed and 2 xfailed. `test_records.py` and `test_lint_contracts.py` gave 177 passed, and 1 failed for the
environmental reason already given (`git ls-files` exits 128 outside a git repository).

| ID | Status | Evidence |
|---|---|---|
| N3-A1 | **fixed** | `FuelStore` is `@final`. I planted a new `src/` module that imports `FuelStore as _S`, subclasses it and writes `self._tables`. mypy reported `Cannot inherit from final class "FuelStore"`. The plant is removed. |
| N3-A2 | **fixed** | `_STORE_STATE_WRITERS` holds (place, field) pairs. M1 (`_close_window` installs the draft) and M2 (`_open_window` bumps `_version`) each turn `test_the_stores_tables_and_version_change_only_in_its_commit` red. Both mutations are reverted and checked with `cmp`. |

O301's new text is accurate. The checklist row "The store's state, beyond its source scan" exists, at line 452.

### Broken gate (raised under the stop rule): `ruff check` fails on the fold

`ruff check --no-cache` reports 6 E501 errors (the limit is 120 characters). Every one is a citation line the fold
lengthened:

- `src/simcore/core/fuel.py` lines 12, 267 and 311;
- `tests/test_fuel_objects.py` lines 409 and 494;
- `tests/test_ownership.py` line 684.

`ruff format --check` passes, because the formatter does not rewrap comments or docstrings. `scripts/prepush.sh` runs
ruff, so it cannot print PASS on this tree. The fix is to rewrap those six lines. The pre-fold tree was clean.
