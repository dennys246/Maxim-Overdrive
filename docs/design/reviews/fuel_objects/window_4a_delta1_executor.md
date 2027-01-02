# Step 6.0b PR (4a), the composed window: delta round 1, Executor lens

Reviewed: `FOLD_DIFF.diff`, the fold-only diff, in my own export (`<export>`). Statuses are read from the post-fold
tree and from plants run in the export. Nothing under `spikes/specgen1b/` was read, listed or searched. One `find .`
I started was blocked by the sealed-set guard before it ran, and I re-ran the step without it.

## Round-1 findings: status from the tree

| ID | Was | Status | Evidence |
|---|---|---|---|
| E1 | SHOULD-FIX: the grid's held-inside-held guard had no test once the fuel window fired first | **fixed** | `tests/test_ownership.py::test_the_grid_refuses_a_second_holding_while_one_is_held` opens `grid.holding()` twice directly. Plant P4 (drop `_refuse_a_second_owner()` from `WindowOwner.holding`) turns it red, together with `test_the_grid_window_and_the_sources_window_share_one_owner`. My round-1 suggestion to narrow the world-level test's `match` no longer applies: the fuel store and the grid now share `WindowOwner`'s single message (see N2). |
| E2 | NIT: the forged-draft test couldn't fail on the path its name claims | **fixed** | The test is replaced by `test_no_public_method_of_the_store_takes_a_draft`. Plant P3 (add a public `FuelStore.commit(self, draft: FuelDraft)`) turns it red. Its reach is narrower than its docstring: see N1. |
| E3 | NIT: a second window protocol beside `WindowOwner` | **fixed** | `FuelStore(WindowOwner[None])`: `drafting` is now `with self.writing(writer=None): yield self._open_draft()`. The one-owner check, rollback and commit-after-prepare are `WindowOwner`'s, and `is_writing` comes with it. The Architecture lens owns whether this is the right layering. As execution, it works: P1, P2 and P4 below, and round 1's M1 to M3, still hold through the shared code. |

## Fold diff: new findings

**BLOCKER 0, SHOULD-FIX 0, NIT 3.**

### N1 NIT: the public-surface test catches a method that takes a `FuelDraft`, not one that takes `Tables`
`tests/test_fuel_objects.py::test_no_public_method_of_the_store_takes_a_draft`

**Defect.** The test looks for the string `"FuelDraft"` in each public method's parameters. The bypass it stands
guard against (Ar2, Tr1, W3) is tables reaching the store outside its window. A draft is only one carrier of tables.

**Failure scenario, verified.** I planted `def replace_tables(self, tables: Tables) -> None: self._tables = tables`
on `FuelStore`. `tests/test_fuel_objects.py` gave **83 passed**, all green. The store's tables could then be replaced
with no window, no version bump and no token, and this test would not see it. The `FuelDraft` plant (P3) does turn
the test red.

**Fix, unverified.** Widen the check to `Tables` and `FuelDraft` parameters. Simpler: since `__init__` and
`restored` are the store's only constructors, assert that no public method other than `drafting`, the inherited
window methods and the listed readers assigns `self._tables`, or pin the store's public method names to an explicit
set so that any new one fails until reviewed. Either is a test-only change.

### N2 NIT: a nested world window's refusal no longer says which store refused it
`src/simcore/core/fuel.py::FuelStore` (through `window.py::WindowOwner._refuse_a_second_owner`)

**Defect.** Before the fold, the fuel store refused with "the fuel store's window is already open". Now the fuel
store and the grid raise the same `"the write window is already open: it has one owner at a time"`.
`test_the_world_window_has_one_owner_at_a_time_too` can't tell which guard fired, and neither can a traceback's
message.

**Failure scenario, verified.** With plant P7 (`World.writing` without the fuel window), that world-level test stays
green, because the grid's guard answers with the same words. The fuel store's own guard is still held directly, by
`test_the_store_has_one_window_at_a_time`, so no guard is untested. The comment added above the world test ("the fuel
store refuses a nested world window before the grid is asked") is true, but no test checks it.

**Cost.** Diagnostics only. If the message should name its owner, `WindowOwner` could take a name for its refusal,
and the test could then match it. This is optional.

### N3 NIT: the widened token scan flags every name, attribute, import or exact string equal to an owned call
`tests/test_ownership.py::_referenced`, `tests/test_ownership.py::token_uses`

**Defect.** The fold (A4, W5) now matches any `Name`, `Attribute`, `alias` or string `Constant` equal to an
`OWNED_CALLS` key. It no longer matches only calls. Those keys include generic words: `claim`, `adopt`,
`constructed`, `drafting`. A future module outside the owners with a local `adopt = ...`, an attribute
`self.constructed`, or a dict key `"claim"` fails `test_only_each_writers_owner_narrows_claims_or_names_its_token`.
The fold has already met this once: it had to add `world_of_inputs.py` to the `constructed` and `check_documents`
owners because of its own `__all__` strings.

**Why only a NIT.** The false positives fail loudly and name the file and line, so none hides a defect. The gain is
real: plants P5a and P5b show that the `bound`, `alias` and `getattr` cases go red only with the widening. The scan
still can't see a computed name (`getattr(s, "draft" + "ing")`), which is the same limit every entry has. Consider
whether `world_of_inputs.py` as an owner of `constructed` should be limited to its `__all__` strings and its
definition. As written, that module may now also *call* `constructed()` and `check_documents()` without the scan
noticing. It defines them, so this is likely harmless.

### Read and found sound (no finding)

- **`FuelStore` as a `WindowOwner`.** `_open_window` builds the draft before `_open` is set, so a raising `FuelDraft`
  constructor leaves the store unlocked. `_prepare_commit` builds the install closure before anything changes, and
  returns a no-op when the draft's tables are still the store's, so the version holds (P2 is red). `_roll_back` has
  nothing to restore, because the tables change only at the install. `_close_window` runs in `finally` after commit or
  rollback, closes the draft and clears `_draft`, so a kept draft refuses `append` in both cases (P1 and P6 are red).
- **`World.writing` ordering.** The grid's window exits first, then fuel commits in `WindowOwner.writing`'s `else`,
  then the sources are assigned. P7 (no fuel window) turns four world-level fuel tests red.
- **Inherited public `writing`/`holding` on `FuelStore`.** Any call to them outside `WINDOW_OWNERS` is caught by
  `test_only_the_named_owners_open_the_write_window`, which matches `.writing(` and `.holding(` in any function.
  `FuelStore.drafting` is now listed there, and the test passes.
- **`_same_store`.** The old `world.fuel == before` passed only through tuple identity short-circuiting, and would
  have raised `ValueError` rather than failed cleanly if the tables ever differed. The identity check plus version is
  correct and can fail.
- **`gate_rows_fuel.py`.** The new `FuelDraft.close` row keeps `lint_standards` at PASS.
- **Records.** O290's file is touched by neither `FOLD_DIFF.diff` nor `PREFOLD_FULL.patch`. O301 is a new file that
  amends O290. Regenerating the indexes with `scripts/records.py index` reproduced `fire_model.md` and
  `decisions_index.md` byte for byte.
- **The checklist's deferrals.** C1/A2 is deferred to PR (4b) under "Mid-tick fuel", with the owner's O301 option (b)
  and a real-path test named as the trigger. The D1 and async-interrupt items are new PR (4b) rows. Each deferral has
  a reason and a trigger.

## What I ran

- Import proof: `simcore.__file__` resolved to `<export>/src/simcore/__init__.py`.
- `tests/test_fuel_objects.py tests/test_scene_fuel.py tests/test_scene_v1.py tests/test_ownership.py` (`-n 4`):
  **369 passed, 2 xfailed**.
- Neighbours: `test_simulation`, `test_checkpoint`, `test_replay`, `test_tick_digest`, `test_laws`, `test_records`,
  `test_golden_fuel`, `test_fuel_fixtures`, `test_constructors`: **465 passed, 1 failed**. The failure is
  `test_records.py::test_lint_records_runs_alone_on_this_repository`, an environment artifact: it needs
  `--base HEAD`, and my export's temporary `git init` had no commits ("--base HEAD is not a commit here"). I checked
  the same ground instead by regenerating the index, which matched byte for byte.
- `ruff check`, `ruff format --check` and `mypy` on `fuel.py`, `world.py`, `window.py`, `gate_rows_fuel.py`,
  `test_fuel_objects.py` and `test_ownership.py`: clean. `scripts/lint_standards.py` (after a temporary `git init`
  for `ls-files`, since removed): **PASS, 0 findings**.
- Plants, each run with `PYTHONDONTWRITEBYTECODE=1` and then restored:

| Plant | Result |
|---|---|
| P1 `_close_window` skips `draft.close()` | red: both `..._once_its_window_has_closed` cases |
| P2 `_prepare_commit` always installs (version bump) | red: 3 tests |
| P3 public `FuelStore.commit(draft: FuelDraft)` | red: `test_no_public_method_of_the_store_takes_a_draft` |
| P4 `WindowOwner.holding` skips the one-owner check | red: the new grid holding test and the shared-owner test |
| P5a `_referenced` without the string branch | red: `token_scan_catches[getattr]` |
| P5b scan back to calls only | red: `[bound]`, `[alias]`, `[getattr]` |
| P6 `FuelDraft.append` skips the `_closed` check | red: 3 tests |
| P7 `World.writing` without the fuel window | red: 4 world fuel tests; the world one-owner test stays green (N2) |
| N1 public `replace_tables(tables: Tables)` | **green, 83 passed** (N1) |

## Counts

Round 1: E1 fixed, E2 fixed, E3 fixed. New: BLOCKER 0, SHOULD-FIX 0, NIT 3 (N1, N2, N3).
