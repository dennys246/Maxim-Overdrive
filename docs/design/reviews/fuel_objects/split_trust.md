# Trust boundary, round 1: the grid.py split (42f6e0a0)

## Summary

I found no blockers and nothing at SHOULD-FIX. The region-name rule, the region-id cap and the name-clash refusal are
copied into `regions.new_row` unchanged. Each still fires on every route, before the table or any cell changes, with the
same refusal code and message. Removing any of them turns a test red. The import contracts and the input lint still
keep the outer layers away from the new module. I have one NIT, and it was already there before this diff.

## What I checked

- **The moved logic, line by line.** I compared base `grid.py::MaterialGrid._new_region` with HEAD `regions.py::new_row`
  and the new `_new_region` wrapper.
  - Same order of checks: `REGION_NAME.convert`, then the clash test by `entity_key`, then `rid = len + 1 >
    MAX_REGION_ID`.
  - Same message strings and the same codes (`NAME_TAKEN`, `OUT_OF_RANGE`).
  - The only differences are that `self._regions` became a `table` parameter, and the row is now returned and added by
    the caller.
  - `_new_region` still calls `new_row` before `self._regions[region] = row`. Both callers (`paint`, `name_region`)
    still name the region before `_set_cells`. So a refusal still leaves both the table and the cells untouched, exactly
    as on base.
- **One name rule on every route.** The scene schema (`scene._LABELS`), imagination stage 1 (`imagination._named`) and
  code (`new_row`) all use the same object. I ran `scene.REGION_NAME is regions.REGION_NAME is imagination.REGION_NAME`
  and it printed `True`.
- **Stage 2's cap.** `imagination.judge` now reads `regions.MAX_REGION_ID` through the module. `new_row` reads the
  module global in that same module. So a monkeypatch of `regions.MAX_REGION_ID` moves both checks, just as patching
  `grid` did on base.
- **Stale references.** I grepped the whole HEAD export (`src`, `tests`, `scripts`, `spikes`, `tools`, `client`,
  non-review docs) for anything still importing the moved names from grid: imports (single-line and parenthesised),
  `grid.REGION_NAME`, `grid.MAX_REGION_ID`, `grid.Footprint`, `grid.Region`, `grid.RegionEntry`, `grid.Point`,
  `grid.CellState`, and `grid_module`. None remain outside the historical review reports under `docs/design/reviews/`,
  which record past rounds and should stay as they are.
- **Import contracts.** In my copy, `lint-imports --no-cache` reported "13 kept, 0 broken". `simcore.core.regions` is in
  the forbidden lists of both `skip-layer` and `membrane-reads-frames`. `CellState` moved to `reductions` and `Point` to
  `geometry`, and both modules were already forbidden in both lists. The `network-lane-off-the-world` contract counts
  indirect imports, so it still covers anything `regions` reaches through `world`, `simulation` or `applier`.
- **Input allowlist and lint.**
  - `tests/test_input_allowlist.py` passes.
  - `scripts/lint_inputs.py::check_inputs` over all 240 `.py` files under `src`, `scripts` and `tests` returned `[]`.
  - `regions.py` imports only numpy and core modules.
  - `scripts/gate_rows.py` names no moved symbol.
- **Tests.** I ran `test_tooling_config`, `test_input_allowlist`, `test_ownership`, `test_imagination` and
  `test_scene_v1`: 446 passed, 2 xfailed, 3 failed.
  - The 3 failures call `git ls-files`, which fails because the export is not a git repository. They are not caused by
    the diff.
  - The same reason explains the two `test_validation.py::test_every_shipped_*` failures that appear in every mutation
    run below. They also fail on the unmutated copy.
- **Branch coverage.** Over `test_ownership`, `test_imagination`, `test_scene_v1`, `test_validation` and
  `test_act_validation`, `regions.py` has 100% branch coverage. Without `test_validation` it drops to 94%, because the
  clash branch (lines 81–82) is tested only there.
- **Mutations.** Each was run in my copy over the five modules above, and the copy was restored afterwards; `diff -r`
  against the export was clean. All five were caught:

| Mutation | Tests that went red |
|---|---|
| `new_row` name check removed (`REGION_NAME.convert` → `pass`) | `test_scene_v1::test_name_region_itself_keeps_the_region_name_rule` (Player, CGJ, variation selector, braille blank) |
| `new_row` clash check disabled | `test_validation::test_name_region_itself_refuses_a_name_maxim_would_confuse`, `test_a_named_region_needs_its_authored_bounds` |
| `new_row` cap hard-coded to `2**16 - 1` | `test_ownership::test_a_world_out_of_region_ids_refuses_another_region` (confirms the commit message's claim) |
| `judge` cap hard-coded | `test_imagination::test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records` (confirms the commit message's claim) |
| `shown()` dropped from the "(as …)" clash message | `test_validation::test_name_region_itself_refuses_a_name_maxim_would_confuse` |

## Findings

### BLOCKER
None.

### SHOULD-FIX
None.

### NIT

**N1 (NIT, already there before this diff): `src/simcore/core/imagination.py::judge` and
`src/simcore/core/grid.py::MaterialGrid.paint`. The clash and cap rules still exist in three places.**

- **Defect.** The commit makes `new_row` the "one rule" for a region's name and next id, and makes it pure: it writes
  nothing. Two other places still keep their own copies:
  - `judge` has its own clash check ("something called … already exists") and its own cap check (`len >=
    MAX_REGION_ID`).
  - `paint` has its own clash pre-check (line 345). Its message has no "(as …)" part.

  The commit message says as much: "each guards its own read of regions.MAX_REGION_ID". Two hand-copied boundary checks
  is the "fix repeated at each call site" pattern from CLAUDE.md.
- **Failure scenario.** Later work changes the rule only in `new_row`, for example 6.0b's writer rule or a wider
  `region_id` type. Then `judge` disagrees with Topology. If `judge` lets through what `new_row` refuses, the refusal is
  raised inside the write window and aborts the whole tick, including that tick's other records. That is exactly the T1
  failure the imagine round fixed. Today the two agree: `len + 1 > MAX` is the same as `len >= MAX`, and a test guards
  each copy. So this is a hazard, not a defect.
- **Proposed fix (*unverified*).** In `judge`, call `regions.new_row(grid.regions, action.name, footprint, solid=True)`
  before building any request, and map its `Refused` to `SpecRejected` with the same code. This works only if imagine's
  error strings may change. `test_validation.py:542` pins "something called 'crate' already exists", so the change needs
  a ruling on the wire message. Otherwise leave it as it is and record that `judge` and `new_row` must move together.
  The current pair of mutation-proven tests already does part of that job.

## Notes (not findings)

- `MaterialGrid(regions=...)` takes a region table without running it through `new_row`. Its only caller today is the
  in-memory checkpoint and restore path (`checkpoint.py` says it "has no file format"), so it is not a trust boundary
  yet. When step 9's save reader lands, it should rebuild that table through `regions.new_row` or an equivalent check.
  The split puts that rule where a loader can reach it.

## Counts
BLOCKER: 0. SHOULD-FIX: 0. NIT: 1.
