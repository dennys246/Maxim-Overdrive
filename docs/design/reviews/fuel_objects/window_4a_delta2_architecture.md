# 6.0b PR (4a), the composed window: delta 2, Architecture lens

Reviewed: `FOLD2_CODE.diff` and `FOLD2_DIFF.diff`, read against the post-fold tree in this export. I ran the tests
with the fuel-spec venv's interpreter, `PYTHONPATH=src` and `PYTHONDONTWRITEBYTECODE=1`, from inside the export.
Import proof: `simcore.__file__` resolved to `<export>/src/simcore/__init__.py`. Every mutation was reverted and
checked with `cmp`.

Process slip: I put two mutation backups (`fuel.arch.bak`, `own.arch.bak`) in the parent `w4a_d2/` folder instead of
in my export. I deleted both right after the runs. Nothing else outside the export was touched.

## What I ran

- Baseline: `test_fuel_objects.py test_ownership.py test_scene_fuel.py test_scene_v1.py` gave 371 passed and 2
  xfailed.
- `test_records.py test_lint_contracts.py` gave 177 passed and 1 failed. The failure is
  `test_lint_records_runs_alone_on_this_repository`, where `git ls-files` exits 128 because the export is not a git
  repository. It failed the same way in delta 1, so it comes from the environment. Rerun it in the worktree.
- I ran `lint_paths.check_paths` over the ten `window_4a_*.md` reports, `checklists.md` and the two test files. It
  returned `[]`.
- **M-A1:** I added a public `FuelStore.install(self, tables)` that assigns `_tables` and `_version`. The new
  `test_the_stores_tables_and_version_change_only_in_its_commit` went red. N-A1's guard is real.
- **M-A2:** I added a module-level `install(store, tables)` in `fuel.py` that assigns `store._tables`. The AST test
  stays green because it reads only the class, but `ruff check` fails it with SLF001. Covered.
- **M-A3:** I added a method on `FuelStore` doing `vars(self).update(_tables=tables)`. Both the AST test and ruff
  stay green. See N2-A1.
- **M-A4:** I put `world_of_inputs.py` back among `constructed`'s owners. The `definer` plant went red.
- **M-A5:** I dropped the `_exported` exemption from `token_uses`. `test_only_each_writers_owner_narrows_claims_or_names_its_token`
  went red on the real `world_of_inputs.py` `__all__`. So the exemption is needed, and the owner-set narrowing is
  guarded.
- **M-A6:** I widened `_exported` to walk the whole module instead of the `__all__` value. The `definer` plant went
  red, so the exemption cannot quietly grow to cover the whole module.
- Probes of `token_uses`:
  - `STATE = "constructed"` in `applier.py` is still flagged.
  - `__all__ = ["constructed"]` in `applier.py` is not flagged. That is harmless: re-exporting needs an import, and
    the import is flagged.
  - An annotated `__all__: list[str] = [...]` in the definer is flagged. That false positive is loud, not silent.

## Delta-1 status (read from the tree)

| ID | Status | Reason |
|---|---|---|
| N-A1 | **fixed** | `tests/test_fuel_objects.py::test_the_stores_tables_and_version_change_only_in_its_commit` requires the set of places that write `_tables` and `_version` to equal exactly `{__init__, _prepare_commit.install}`. Because it is an equality, it is non-vacuous. M-A1 turns it red. Writes from outside the class are SLF001's job (M-A2). The one remaining gap is dynamic and narrow: N2-A1. |
| N-A2 | **fixed in part; part 1 open** | Part 2 is fixed. The owner sets are back to `simulation.py` alone. `_exported` exempts only the module's own `__all__` value. The `definer` plant exists, and M-A4, M-A5 and M-A6 all turn it red. The checklist's "to `Simulation`" is true again. Part 1 is neither fixed nor answered: any string literal equal to an owned name is still a reach (`STATE = "constructed"` is flagged), and nothing in the tree records a rejection. It is a NIT, and it fails loudly rather than silently. The author should either restrict string matches to `getattr`'s second argument or reject it with a reason. |
| N-A3 | **fixed** | `window.py`'s docstring names both owners, and the four pragmas say "each owner implements it". `FuelStore`'s docstring now says "nothing checks the thread, and the simulation steps on one", and it says that the inherited `writing` and `holding` hand out no draft. That is accurate: `drafting` alone yields `_open_draft()`. |
| N-A4 | **fixed** | The 4b row "the world window's first writer" now says that `World.writing` yields the fuel draft and that the `_six_sticks_world` tests take it from there instead of wrapping `FuelStore.drafting`. It does not name `Simulation._run`'s unpacking or `apply_batch`'s parameters, but both follow from the changed yield, and I accept the row as written. |
| N-A5 | **fixed** | The ten reports are committed as `docs/design/reviews/fuel_objects/window_4a_<lens>.md` and `window_4a_delta1_<lens>.md`. O301's glob `reviews/fuel_objects/window_4a_*.md` now matches files. The checklist cites `reviews/fuel_objects/window_4a_determinism.md`. What is left is N2-A2. |

The one-owner message now reads `f"{type(self).__name__}'s write window is already open: ..."`. The tests use it to
tell the fuel store's refusal from the grid's (`FuelStore's ...`, `MaterialGrid's ...`). That closes delta 1's point
that `match="one owner at a time"` could not tell the two apart. I searched `src`, `tests`, `scripts`, `client`,
`docs` and the slice spikes for the old wording. Only generic `"one owner at a time"` matches remain, and the new
message still contains that text. `WindowClosed` carries no refusal code and never reaches the wire.

## New findings

### N2-A1 NIT `tests/test_fuel_objects.py::_store_state_writes`: a dynamic write inside the class escapes both guards

**Defect.** The scan sees two kinds of write: an `ast.Attribute` in store context named `_tables` or `_version`, and
a string constant equal to one of those names. It does not see:

- a keyword argument such as `vars(self).update(_tables=t)`, where the name is `keyword.arg`, not a `Constant`;
- a `setattr` whose attribute name is computed;
- a subclass of `FuelStore` in any module that assigns `self._tables`. The test parses only the `FuelStore` class in
  `fuel.py`, and SLF001 does not flag `self`.

I verified the first case (M-A3): the AST test and ruff both stayed green.

**Failure scenario.** This needs deliberate, unidiomatic code, so it is unlikely. A restore helper written as
`vars(self).update(_tables=..., _version=...)` would reopen O290's path without any check going red.

**Suggested fix (unverified).** Also record `ast.keyword` nodes whose `arg` is in `_STORE_STATE`. Either add a
one-line test that no class in `src/` derives from `FuelStore`, or accept the subclass gap with a reason. Rejecting
this finding with a reason is also reasonable.

### N2-A2 NIT `docs/plans/checklists.md` (the 4b row "the world window's first writer") and O301's `Source:`: the probe citation points at the report without the code, and O301's glob now also matches reports written after it

**Defect.** There are two parts.

1. The checklist names `window_4a_determinism.md` as the probe that is "a verified candidate". That round-1 report
   holds only prose. Its §5 and "What ran" say the probe was "written and then removed from my export". The probe's
   code is in `window_4a_delta1_determinism.md`, under "The probe, for 4b" (a fenced block at lines 110–134). DD1,
   the finding this citation was meant to fix, asked that the row point at the report that carries the probe.
2. O301 names its source as "round 1 (`reviews/fuel_objects/window_4a_*.md`)". That glob now also matches the five
   `window_4a_delta1_*.md` reports, which were written after the owner's ruling. So the immutable record points at
   more material than the ruling answered. The project rule "attribute per claim" asks for the exact files.

A smaller point: the committed reports still point at `<export>/PROBE_test_probe_window.py` and
`<scratchpad>/w4a_d1/conc_probe.py`. These placeholders are safe to commit, since `check_paths` is clean, but the
files they name are not durable. This matters only for the determinism probe, whose code is already inline.

**Failure scenario.** 4b's session opens the cited round-1 report, finds a description with no code, and writes a
weaker `World`-level test, which is DD1's scenario. Separately, a later reader of O301 reads delta-1 text as the
ruling's source.

**Fix.** Point the checklist at `reviews/fuel_objects/window_4a_delta1_determinism.md` ("The probe, for 4b"). While
O301 is still unmerged and so still editable, name the round-1 files exactly, for example
`window_4a_{wire,concurrency,architecture}.md` for W4 and C1/A2, or write `window_4a_<lens>.md` without the delta
reports.

## O301 against the checks

O301's W4 claim is that code keeping a store "can no longer change it outside a window the scans see". It now rests on
four checks:

- `test_no_public_method_of_the_store_takes_a_draft`, which stops public `draft`/`commit` coming back.
- The new AST test, which confines `_tables` and `_version` writes to `__init__` and the commit's `install` (M-A1).
- SLF001, which stops writes from outside the class (M-A2).
- `OWNED_CALLS["drafting"]` and `WINDOW_OWNERS`, which hold who opens the window.

The `Tables` columns are `frozen_columns` (read-only), so a change in place needs more than an assignment. I found no
gap in this chain apart from N2-A1's dynamic writes. C1/A2 matches the 4b checklist rows.

## The committed reports

- **Private details:** `check_paths` returns none. The reports contain no home directory, account name or host. The
  placeholders are `<export>` and `<scratchpad>`, and "fuel-spec" is a worktree name.
- **Word budgets:** the largest report is 1,662 words (round-1 architecture). All ten are under 3,000.
- **Consistency with O301:** the reports behind W4 (wire), C1 (concurrency) and A2 (architecture) are present. The
  glob's over-match is N2-A2.

## Contract restatement

I found none. `FuelStore`'s docstring ("one owner at a time, ... as the grid's") and `window.py`'s docstring point to
`WindowOwner` and boundaries §4.1 and do not restate them. The 4b row states a planned interface change, not a
contract. fire_solid §1.1 remains the one owner of "one owner, and a rollback across both". `test_lint_contracts.py`
passes.

## Counts

BLOCKER 0, SHOULD-FIX 0, NIT 2 (N2-A1, N2-A2).

Delta 1: N-A1, N-A3, N-A4 and N-A5 are fixed. N-A2 part 2 is fixed; part 1 is open, a NIT with no reason recorded.
