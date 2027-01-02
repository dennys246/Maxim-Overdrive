# Step 6.0b PR (4a), the composed window: delta round 2, Executor lens

Reviewed: `FOLD2_CODE.diff` (src/ and tests/) in my own export. First I confirmed that `simcore` imports from the
export's `src/`. Statuses come from the post-fold tree and from plants I ran in the export. Each plant was restored
and `cmp`-checked against its backup. Nothing under `spikes/specgen1b/` was read, listed or searched.

Baseline: `tests/test_fuel_objects.py` and `tests/test_ownership.py` give **203 passed**. Ruff check and ruff format
pass on the changed files. **The gate's mypy fails** (E4 below).

Process note: my first plant backups and a mypy cache went into the parent folder `w4a_d2/`, outside my export. I
deleted them (`fuel_exec.bak`, `world_exec.bak`, `window_exec.bak`, `town_exec.bak`, `mypycache_exec`). Nothing of
another lens's export was touched.

## Delta-1 findings: status from the tree

| ID | Status | Evidence |
|---|---|---|
| N1 (public surface caught `FuelDraft`, not `Tables`) | **fixed**, with residual holes (E5, NIT) | `test_the_stores_tables_and_version_change_only_in_its_commit` went red for each of these planted `FuelStore` methods: `self._version += 1` (augmented assignment), `setattr(self, "_tables", t)` and `vars(self)["_tables"] = t`. My delta-1 plant, `replace_tables(self, t): self._tables = t`, is the same `Store`-attribute case, and a public `install` falls to the same path-equality check. The author's setattr claim is verified. The test is mypy-red as written (E4). |
| N2 (the refusal didn't name its store) | **fixed** | With `World.writing` planted without `self._fuel.drafting()`, `test_the_world_window_has_one_owner_at_a_time_too` goes **red**; before the fold it stayed green. The author's claim is verified. With the message reverted to the generic text in `window.py`, both that test and `test_the_grid_refuses_a_second_holding_while_one_is_held` go red, so the owner-naming matches carry weight. |
| N3 (world_of_inputs as an owner of `constructed`/`check_documents`) | **fixed**, with a residual hole closed by ruff (E6, NIT) | The owner sets are now `{"simcore/core/simulation.py"}`. I removed the `_exported` skip from `token_uses`, and `test_only_each_writers_owner_narrows_claims_or_names_its_token` went red on `world_of_inputs.py:24` (its `__all__`), so the exemption is load-bearing. `token_uses` on the "definer" source reports `reaches constructed`, so a call in the defining module is now caught. |

## Fold 2 code: findings

**BLOCKER 1, SHOULD-FIX 0, NIT 2.**

### E4 BLOCKER: the new AST test fails the gate's strict mypy
`tests/test_fuel_objects.py::_store_state_writes` (line 438)

**Defect.** `named = isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef)` puts the check in a bool variable.
mypy does not narrow `child` through it, so `child.name` on the next line is `"AST" has no attribute "name"`
`[attr-defined]`.

**Failure scenario, verified.** I ran `python -m mypy`, exactly as `scripts/prepush.sh` does, over the export with
`files = conftest, src, tests, scripts`. It printed `Found 1 error in 1 file (checked 312 source files)`. So
`prepush: PASS` cannot be printed for this tree, and the CI mypy step fails too. pytest and ruff don't see it, which
is presumably why the fold went through.

**Fix, verified in my export, then reverted.** Narrow inline:
```python
            if isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef):
                visit(child, f"{path}.{child.name}" if path else child.name)
            else:
                visit(child, path)
```
After it: mypy `Success: no issues found in 312 source files`, the test passes, and ruff is clean.

### E5 NIT: the state-write test misses keyword-spelt, computed and out-of-class writes
`tests/test_fuel_objects.py::_store_state_writes`, `test_the_stores_tables_and_version_change_only_in_its_commit`

**Failure scenarios, verified.** Each plant left the test **green**:
1. `self.__dict__.update(_tables=t)` and `vars(self).update(_version=0)`. The name is an `ast.keyword.arg`, a plain
   `str`, not an `ast.Constant`, so the scan never sees it. This is the one hole that needs no string trickery.
2. `self._draft = FuelDraft(t, self._limits, self._components); self._prepare_commit()()` in a new `FuelStore`
   method. It installs arbitrary tables and bumps the version with no window open. The only write is to `_draft`,
   which is not in `_STORE_STATE`, and the install happens inside `_prepare_commit.install`, which the test allows.
   This fits the test's name ("change only in its commit") but defeats its purpose ("a path around the window").
3. `setattr(self, "_tab" + "les", t)`: a computed name, the limit every AST scan has.
4. A module-level `def _swap(store, t): setattr(store, "_tables", t)` in `fuel.py`: the test scans only the
   `FuelStore` class body. The attribute spelling `store._tables = t` outside the class is caught by ruff `SLF001`
   in `src/`. The `setattr` spelling is not, and neither is the same line in any other module (`world.py`, say).

**Why only a NIT.** Each hole needs a deliberate edit to core code that review would see. The test does close the
case I raised in delta 1 (a plain method that assigns `self._tables`).

**Fix, unverified.** For (1), also match `ast.keyword` whose `arg` is in `_STORE_STATE`. For (2), add `_draft` to the
watched state, with its own allowed writers (`__init__`, `_open_window`, `_close_window`). For (4), widen the scan
from the class to the whole module, at least for the string forms. (3) can't be closed by an AST scan. A runtime
alternative is to hold the store's public surface to an explicit name set.

### E6 NIT: the `__all__` exemption skips every node in the value, not only its strings
`tests/test_ownership.py::_exported`

**Defect.** The docstring says "the string nodes of a module's own `__all__`". The code collects `id()` of every node
in `ast.walk(statement.value)`: calls, attributes, names, walrus targets.

**Failure scenario, verified.** `token_uses("simcore/core/applier.py", ...)` returns `[]` for
`__all__ = [str(s.drafting())]`, `__all__ = [getattr(s, 'constructed')()]` and `__all__ = [(d := s.drafting)]` (the
last then calls `d()` unseen). The ownership scan is blind to all three.

**Mitigation, verified.** The gate's ruff (PL is selected) flags all three as `PLE0604 Invalid object in __all__`, so
the real gate closes the hole. Annotated (`__all__: list[str] = [...]`) and augmented (`__all__ += [...]`) forms are
not exempted. They fail loudly as false positives, which is the safe direction.

**Fix, unverified.** Collect only `ast.Constant` string elements, matching the docstring, so that the test stands
without relying on ruff.

## Read and found sound

- `window.py::_refuse_a_second_owner` now uses `type(self).__name__`. Subclass names are `FuelStore` and
  `MaterialGrid`, and no other code or test depends on the old text. The remaining matches on "one owner at a time"
  still pass. The old string survives only as a quotation in the committed delta-1 report, which is correct.
- The `FuelStore` docstring's claim about inherited `writing`/`holding` holds. `_open_window` always builds a draft,
  but only the private `_open_draft`/`_draft` reach it, and `SLF001` holds `src/` away from those.
- The `# pragma: no cover` rewordings in `window.py` are comment-only.
