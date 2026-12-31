# Executor, round 1: the grid.py split (42f6e0a0)

## What I checked

**Setup.** I copied the HEAD export to `review_split/executor_copy` and ran it with the fuel-objects venv,
`PYTHONDONTWRITEBYTECODE=1` and `PYTHONPATH=src`. `simcore.__file__` and `simcore.core.regions.__file__` both resolve
inside the copy, so the results below come from the tree under review. I never touched git, and I diffed every mutation
against the export afterwards to confirm it was restored (`diff -r src ../tree/src`, `cmp pyproject.toml`).

**What I read.**
- The whole diff and the commit message.
- The new `src/simcore/core/regions.py` in full, and `grid.py::MaterialGrid._new_region`.
- `reductions.py::CellState`, plus the import moves in applier, checkpoint, deposit, exposure, frames, geometry,
  imagination, kindle, law, physics, scene, tick_digest and topology.
- The tests the commit edits: `_cells.py`, test_imagination, test_ownership, test_scene_v1, test_tick_digest and
  test_validation.
- The two import-linter lists in `pyproject.toml`, and the B43 scans in `tests/test_ownership.py` (`OUTCOME_MODULES`,
  `WORLD_EDITORS`, `KNOWN_WRITERS`).

**Leftover references.** I grepped src, tests and scripts for any remaining use of the moved names through grid:
`grid.Point`, `Region`, `REGION_NAME`, `MAX_REGION_ID`, `Footprint`, `Bounds`, `CellState`, a `cells.` or
`grid_module` alias, and multi-line `from simcore.core.grid import (` blocks. There are none. Every remaining doc mention
of `grid.Footprint`, `grid.MAX_REGION_ID` and the like is in `docs/design/reviews/` or `docs/design/decisions/`, which
are historical records. The one exception is noted under NIT below.

**Tests run (pytest, HEAD copy).** Nineteen modules: test_ownership, test_imagination, test_scene_v1, test_tick_digest,
test_tooling_config, test_input_allowlist, test_frames, test_checkpoint, test_fields, test_laws, test_exposure,
test_deposit, test_validation, test_replay, test_determinism, test_sem_bridge, test_simulation, test_damage and
test_debris.
- Result: 1233 passed, 3 xfailed, 5 failed.
- All 5 failures are environmental. The export is not a git repository, so `git ls-files` exits 128:
  - `test_tooling_config::test_the_gate_runs_every_tests_directory_in_the_tree`
  - `test_ruff_lints_every_tracked_python_file`
  - `test_no_nested_ruff_config_can_override_the_root_one`
  - `test_validation::test_every_shipped_body_and_item_file_loads_at_its_formats_current_version`
  - `test_every_shipped_data_file_is_at_its_formats_current_version`
- None of the 5 touches the split, but I could not run them, so they are unverified here.
- I did not run the full suite or the 0.05 m tier.

**Static checks (HEAD copy).**
- `lint-imports --no-cache`: 13 contracts kept, 0 broken. This includes laws-independent: `regions` imports checks,
  geometry, readonly, refusals and schema, and no law.
- `mypy` with the project config: no issues in 241 files.
- `ruff check src tests scripts`: clean. `ruff format --check` on the touched files: clean.
- `lint_sizes.check_sizes` over src and scripts: no findings. `grid.py` is 422 lines, as the commit says; `regions.py`
  is 86 and `reductions.py` is 54.

**Coverage of the moved code.** I ran test_ownership, test_imagination, test_scene_v1 and test_frames with branch
coverage. `regions.py` reaches 94%: lines 81–82 (the name-clash branch) are not reached by those four files.
test_validation reaches them (`test_name_region_itself_refuses_a_name_maxim_would_confuse` matches `region 'Crate'
already exists \(as 'crate'\)`), and the "no clash" mutation below shows the branch is guarded.

**Mutations.** Each was made in my copy and run against test_ownership, test_imagination, test_scene_v1,
test_validation, test_act_validation and test_frames (or a narrower set where stated). Every one went red. The failure
counts below exclude the two environmental git failures.

| Mutation | Result |
|---|---|
| `regions.new_row` cap hard-coded to `2**16 - 1` (commit claim 1) | red: `test_ownership::test_a_world_out_of_region_ids_refuses_another_region` |
| `imagination.judge` cap hard-coded to `2**16 - 1` (commit claim 2) | red: `test_imagination::test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records` |
| `REGION_NAME.convert` removed from `new_row` | red: 6 cases of `test_scene_v1::test_name_region_itself_keeps_the_region_name_rule` |
| Name-clash check disabled (`if False:`) | red: 4 test_validation cases (`test_a_named_region_needs_its_authored_bounds`, `test_name_region_itself_refuses_a_name_maxim_would_confuse`) |
| The `" (as …)"` alias suffix dropped | red: `test_name_region_itself_refuses_a_name_maxim_would_confuse` ×2 |
| `Region.__post_init__` writeable check disabled | red: `test_ownership::test_a_region_reads_only_a_read_only_region_id` |
| `Region.cells` returned unfrozen | red: 5 cases of `test_every_outward_array_refuses_every_write_at_rest` |
| Ids start at `len + 2` instead of `len + 1` | red: `test_each_cell_has_one_owner_and_ids_are_given_in_naming_order`, plus two test_imagination tests |
| `grid._new_region` stops storing the row | red: 18 failures in test_ownership and test_scene_v1 |
| `simcore.core.regions` removed from both forbidden lists in `pyproject.toml` | red: `test_the_skip_layer_contract_forbids_every_core_module_outside_the_public_surface`, `test_the_membrane_contract_leaves_it_frames_the_applier_and_the_intents_only` |

So both "Guards proven by breaking them" claims in the commit message hold as stated.

**Path from real entry points.** `Simulation.step` → applier → `imagination.judge`, which reads `regions.MAX_REGION_ID`,
then Topology → `MaterialGrid._new_region` → `regions.new_row`. Scene construction reaches `_new_region` the same way.
- Both cap readers read the same module attribute, `regions.MAX_REGION_ID`. One monkeypatch therefore moves both, as it
  did under base, where both read `grid.MAX_REGION_ID`.
- `grid` itself no longer reads the cap, so no stale copy is left behind.
- `new_row` is pure: it never changes `table`, and the write stays in `_new_region` inside the window. The ownership
  scan's `KNOWN_WRITERS` entry `grid.py::MaterialGrid._new_region` is still accurate.
- test_replay, test_determinism and test_tick_digest pass, so the move changed no digested state.
- No digest or checkpoint path keys on `__module__` or `__qualname__`; I grepped src to check.

## Findings

### BLOCKER
None.

### SHOULD-FIX
None.

### NIT

**N1 (NIT), `docs/plans/next_steps/6_0b_fuel_objects.md` line 95.** The plan says `region_ids_exhausted` is the code
"which `grid._new_region` refuses with".
- **Defect.** After this split, the refusal is raised in `regions.new_row`; `_new_region` only calls it. The sentence is
  still loosely true, because the refusal does propagate out of `_new_region`.
- **Failure scenario.** A 6.0b author follows the plan, changes the code in `_new_region`, and finds nothing to change
  there. At worst they add a second check in grid and so duplicate the one rule this split just centralised.
- **Proposed fix (unverified).** When 6.0b next edits this plan, write "`regions.new_row` (called by
  `grid._new_region`)".

**N2 (NIT), `regions.py::new_row`: no direct unit test of the pure function.**
- **Defect.** Every branch is exercised only through `MaterialGrid.name_region` / `_new_region`. The mutations above
  show those tests bite, so nothing is unguarded today.
- **Failure scenario.** The function's contract is "writes nothing". A regression that changed `table` (for example, a
  future refactor passing in a mutable dict and writing to it) would only be caught indirectly, by the window-rollback
  test `test_a_region_table_taken_before_a_failed_window_still_shows_the_table_before_it`, and then only if the write
  happened outside the window.
- **Proposed fix (unverified).** Optionally, add one test that calls `new_row` on a `MappingProxyType` table and asserts
  the returned id and that the table is unchanged. This is not required for the split, which is a behaviour-preserving
  move whose shipped path is covered.

## Counts
BLOCKER 0, SHOULD-FIX 0, NIT 2.
