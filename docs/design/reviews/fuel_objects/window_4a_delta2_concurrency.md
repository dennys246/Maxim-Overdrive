# 6.0b PR (4a), the composed window: delta round 2, Concurrency and lanes

Reader: Concurrency and lanes lens. I reviewed `FOLD2_CODE.diff` and `FOLD2_DIFF.diff` against my delta-1 report, in my
own export. The interpreter imports the export's `simcore` (`simcore.__file__` = `<export>/src/simcore/__init__.py`).
The sealed set was not read, listed or searched. Every mutation was restored, and `diff -q` against the backups is
clean. The probe script is `<export>/_probe/p.py`.

Baseline: `test_fuel_objects.py`, `test_ownership.py`, `test_scene_fuel.py`, `test_scene_v1.py`, `test_checkpoint.py`
and `test_simulation.py` gave 467 passed and 2 xfailed (`-n 4`). Delta 1 had 465; the two new tests account for the
difference.

## N1 status: **fixed** (a documentation answer, held by a check)

The `FuelStore` docstring now says three things: `drafting` is the one way in that hands out the draft; the inherited
`writing` and `holding` open the same window with no draft to write, so they change nothing; and nothing checks the
thread. I checked each claim against the tree.

- **Inherited `writing` changes nothing.** In the probe, `store.writing(writer=object())` left the version at 0
  -> 0 and `_draft` at None afterwards. The draft it makes can be reached only through the private `_draft`.
- **The claim is now enforced, not just stated.** The new AST test
  `test_the_stores_tables_and_version_change_only_in_its_commit` holds that `_tables` and `_version` are assigned
  only in `__init__` and `_prepare_commit.install`. `install` commits the open draft's tables, and only a holder of
  that draft (the caller of `drafting`) can have changed them. I proved the test can fail: mutation MA added
  `FuelStore.reset` assigning `self._tables`, and the test turned red (1 failed).
- **Ownership is the only effect left.** `holding()` on the store makes the world's next window refuse with
  "FuelStore's write window is already open" (probe). That refusal is loud and limits nobody else's writes. Only
  `World` (privately) and `constructed` (locally) hold a store.
- **The thread sentence is accurate.** The only thread in `src/` is `host/agent_channel.py`'s stderr drain, which
  never touches the world.

The `writer` argument of the inherited `writing` is still accepted and ignored. That is harmless now that the docstring
covers it.

## The fold's other changes

- **Refusal message names `type(self).__name__`.** This is message text only; the one-owner logic did not change. The
  nested-world test now matches "FuelStore's write window is already open", and the grid test matches
  "MaterialGrid's …". Together they pin which owner refuses first: the fuel store, opened outside the grid. This is a
  real improvement. If someone swapped the nesting in `World.writing`, the nested-world test would now fail on the
  message, not only the delta-1 M3 ordering test.
- **The ownership scan's `__all__` exemption.** I proved it is needed: mutation MC, dropping the exemption, turned the
  real scan red (1 failed, 118 passed). `world_of_inputs.py` is no longer in the allowed set for `constructed` and
  `check_documents`, and its own `__all__` would otherwise count as a reach. The new "definer" plant
  (`__all__ = ['constructed']` plus a call in `world_of_inputs.py`) is caught.
- **Commit and rollback order, re-entry and escaping drafts.** The fold does not touch `world.py`,
  `world_of_inputs.py`, or the window's `writing`, `_open_window`, `_prepare_commit`, `_roll_back` or `_close_window`.
  Delta 1's results stand: the fuel commits after the grid, a nested window is refused before `_draft` is overwritten,
  and a closed draft refuses appends.

## New findings

No BLOCKER and no SHOULD-FIX.

### N4 (NIT): `tests/test_ownership.py::_exported` exempts every node in `__all__`'s value, not only its strings

**Defect.** The docstring says it collects "the string nodes of a module's own `__all__`". The code collects
`ast.walk(statement.value)`, which is every node, including calls and names.

**Failure scenario, proved by the probe.** `token_uses("simcore/core/applier.py", "__all__ = [str(constructed())]\n")`
returns `[]`. The same expression assigned to `x` is caught ("reaches constructed"). Code like this would be absurd,
and ruff or review would stop it, so the practical risk is near zero. The exemption is still wider than its contract.

**Fix (unverified).** Keep only `ast.Constant` string elements:
`for element in ast.walk(statement.value) if isinstance(element, ast.Constant) and isinstance(element.value, str)`.

### N5 (NIT): `tests/test_fuel_objects.py::_store_state_writes` misses a keyword spelling

**Defect.** The helper's docstring says it also catches either name "spelt as a string (a `setattr`, say)". A keyword
argument is not an `ast.Constant`; it is an `ast.keyword` whose `.arg` is the name. So a write spelt as a keyword is
missed.

**Failure scenario, proved by mutation.** MB added `def reset(self, t): self.__dict__.update(_tables=t)` to
`FuelStore`. The test stayed green (1 passed), although the tables now change outside the commit. As with N4, code
like this is contrived, and ruff's private-member rules do not apply to `self`.

**Fix (unverified).** Also record `ast.keyword` nodes whose `arg` is in `_STORE_STATE`.

## Mutations

| Id | Change | Result |
|---|---|---|
| MA | `FuelStore.reset` assigns `self._tables` | AST test red (guard bites) |
| MB | `FuelStore.reset` uses `self.__dict__.update(_tables=…)` | AST test green (N5) |
| MC | the ownership scan drops the `__all__` exemption | real scan red (exemption needed) |

## Counts

N1 fixed. New: BLOCKER 0, SHOULD-FIX 0, NIT 2 (N4, N5). Neither NIT should hold the PR; both are one-line test fixes.
