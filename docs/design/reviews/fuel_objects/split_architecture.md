# Architecture, round 1: the grid.py split (42f6e0a0)

## What I checked

- **The split.** I read the whole diff and commit message against CLAUDE.md, `docs/architecture.md`, `boundaries.md`
  §2, the roadmap, `fire_solid.md` §0 and §2, and the 6.0b plan.
  - `grid.py` goes from 499 to 422 lines and `regions.py` is 86, as claimed.
  - The cut follows a responsibility, not the line count. `regions.py` holds the row types, the name rule and a pure
    `new_row`. `grid.py` keeps the storage, the window, the rollback (`_Saved`) and `_new_region` as the writer.
  - `KNOWN_WRITERS` is unchanged, and `new_row` writes nothing.
  - `Point` now has one definition, in `geometry.py`. `CellState` moved next to its only user, `reductions.py`.
- **No re-export.** I grepped `src/`, `tests/`, `scripts/` and `docs/` for any remaining `grid.`/`from
  simcore.core.grid import` of `Point`, `Footprint`, `Region`, `RegionEntry`, `Bounds`, `REGION_NAME`, `MAX_REGION_ID`
  or `CellState`. Outside `docs/design/reviews/`, which is history, there are none.
- **Import contracts.** `regions` was added to `skip-layer` and `membrane-reads-frames`, the two lists that held `grid`.
  No other contract names `grid`.
- **Runs, in my copy** (`simcore.__file__` confirmed inside the copy):
  - `lint-imports`: 13 kept, 0 broken.
  - `mypy` on `regions.py`, `grid.py` and `reductions.py`: clean.
  - `pytest` on `test_ownership`, `test_tooling_config`, `test_imagination`, `test_scene_v1`, `test_tick_digest` and
    `test_records`: 487 passed, 2 xfailed, 4 failed. All 4 failures are `git ls-files` calls failing because the export
    is not a repository. They are artefacts of the export, not of the diff.
- **Records.** O264, O265 and `reviews/fuel_objects/measure.md`, checked for honesty and against the one-owner rule.
  They agree with each other on the six PRs and their items. The module sizes measure.md cites (`heat.py` 150,
  `deposit.py` 123, `debris.py` 123, `imagination.py` 284, `scene.py` 438, `tick_digest.py` 250, `fuel_catalogue.py`
  422) match the base. The four reserved fuel tables are in `fields.py`. The ±40% is honestly called the author's
  judgment, not a measurement. "Four times" the 1,500-line threshold is 4.5×, which is fair. Putting the PR cut in a
  review report is allowed.

## BLOCKER

None.

## SHOULD-FIX

### A1. O264 overrules the landing order, but every copy of that order still says the old thing

- **Locations:**
  - `docs/roadmap.md::"6.0b" next-steps row` (line 133) says "after 5b's code".
  - `docs/design/fire_solid.md::§0` still says "6.0b lands after step 5b", and the status line still says "O215–O220
    amend it".
  - `docs/plans/next_steps/6_0b_fuel_objects.md::intro` says "Start when step 5b's code … has merged" (line 4) and "You
    start after 5b's code, so the answers will be in the tree" (line 17).
- **Defect:** O264 says it overrules §0 and the plan's gate, and O265 changes how 6.0b ships. Yet none of these texts
  was edited or points to either record. `fire_solid.md` names its amending decisions on its status line (O212's
  pattern), and that line now leaves out the two records that rule its §0. The roadmap's next-steps table is where
  sessions read their triggers.
- **Failure scenarios:**
  - The K1 or 5b PR (3) session, or a reviewer of 6.0b's PR (2), reads the roadmap row or §0. They treat 6.0b's stacked
    PRs as out of order, or hold PR (2) to "after 5b".
  - A fresh 6.0b session started from the plan hits line 4's gate and stops.
  - Worse, it trusts line 17 that 5b's answers (Q1 scope, the intent_log and vocabulary bumps) are already in the tree.
    They are not while PR (3) is open. So it edits `sim_core.md` §9 and §14 or `boundaries.md` §6.3 "in place" as if 5b
    had moved them, which is the collision O264's terms are written to avoid.
- **Proposed fix (*unverified*):**
  - Status line: "O215–O220, O264, O265 amend it".
  - §0 item 2: "6.0b runs beside 5b's PR (3) (O264), in six stacked PRs (O265)". This is about the same length, so the
    design doc does not grow.
  - Roadmap row 133: replace "after 5b's code" with "beside 5b's PR (3) (O264), six stacked PRs (O265)".
  - Plan, lines 4 and 17: one-line pointers to O264, saying which 5b answers are not yet in the tree.

### A2. "The one rule for a region's name, and the next row's id" still has two other copies, and the split was the moment to fold them

- **Locations:**
  - `src/simcore/core/grid.py::MaterialGrid.paint`, lines 345–346: its own `entity_key` clash check and `NAME_TAKEN`
    message.
  - `src/simcore/core/imagination.py::judge`: its own clash check, and its own cap check `len(grid.regions) >=
    regions.MAX_REGION_ID`.
  - Both restate `src/simcore/core/regions.py::new_row`.
- **Defect:** CLAUDE.md's new layout line and the commit say `regions.py` holds "the one rule" for a name and the next
  id. It doesn't. The split made `new_row` pure, and pure is exactly what `judge` and `paint` need in order to call it
  instead of copying it. The commit even says the two guard proofs each guard "its own read of
  `regions.MAX_REGION_ID`", which confirms there are two.
- **The `paint` copy is untested.** I deleted lines 345–346 in my copy and ran `test_ownership`, `test_scene_v1`,
  `test_validation`, `test_imagination` and `test_tick_digest`: 713 passed. The only 2 failures were the git-in-export
  ones, which fail on the unmodified copy too. The copy's only effect is to raise `NAME_TAKEN` before `MISSING_FIELD` or
  the window check.
- **Failure scenario:** O265's PR (4) adds `region_ids_exhausted` (plan item 6). Two sites have to change. Each site's
  test pins its own code, so changing `new_row` and missing `judge` stays green while a scene and an `imagine` refuse
  the same full table with different codes. If the rule tightens in `new_row` but not in `judge`, Topology refuses
  inside the window and aborts the tick. That is the exact E2/T1 failure `judge`'s check exists to prevent.
- **Proposed fix (*unverified*):**
  - Split `new_row` into `regions.check_name(table, name)` and `regions.next_id(table)`, which `new_row` composes.
  - `judge` calls both and turns `Refused` into `SpecRejected` with the same code.
  - `paint` either calls `check_name` or drops its copy.
  - If this is deferred, defer it to O265's PR (4) (trigger: `region_ids_exhausted` lands), and soften CLAUDE.md's "the
    one rule" until then.

## NIT

### A3. Citations of the moved symbols that went stale

- `docs/known_gaps/world-text-taint-is-permanent.md` cites "`src/simcore/core/grid.py`, `RegionEntry`" for "ids are
  never reused". That class and the id rule now live in `regions.py`. The generated `docs/known_gaps.md` repeats it.
- `docs/plans/next_steps/6_0b_fuel_objects.md` item 6 says "`region_ids_exhausted`, which `grid._new_region` refuses
  with". The refusal is now raised in `regions.new_row`.
- *Fix (unverified):* point both at `regions.py`, then regenerate `known_gaps.md` with `scripts/records.py`.

### A4. A superseded-document citation moved into a file that O212's list doesn't name

- **Location:** `src/simcore/core/regions.py::Region`.
- **Defect:** the docstring moved verbatim with "world_v2.md §2.4's one accessor". O212 lists "docstrings in
  `core/grid.py`" among the places still citing the superseded `world_v2.md`, to be repointed "at the next edit of each
  citing section". The move was that edit, and the citation was not repointed. Now `grid.py` holds no such citation and
  `regions.py`, which O212 doesn't name, does. I found no live owner of "the one accessor" (`sim_core.md` §7 never says
  "accessor").
- *Fix (unverified):* cite `sim_core.md` §7 for the region table and drop the `world_v2` reference, or state the
  accessor rule there.

### A5. A table stamped "read at 396ae10" now names a module that commit didn't have

- **Location:** `docs/design/fire_solid.md::§2`, consumer table.
- **Defect:** the table is headed "Each consumer that asks 'is something here', read at 396ae10", and the edit renamed
  its row to `regions.Region.solid`, which did not exist at 396ae10.
- *Fix (unverified):* either leave the old name, or add "(`regions.Region` since 42f6e0a0)".

## Counts

0 BLOCKER, 2 SHOULD-FIX (A1, A2), 3 NIT (A3, A4, A5).
