# The grid.py split: round 1 and its fold

Round 1 ran on `42f6e0a0` (gate `prepush: PASS 42f6e0a04efe`, every tier, on the Mac mini) with six readers in a
`git archive` export: Executor, Architecture, Wire integrity, Determinism and replay, Physics and resolution, Trust
boundary. Their reports are `split_*.md` beside this file.

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 0 | 0 | 2 |
| Architecture | 0 | 2 | 3 |
| Wire integrity | 0 | 0 | 4 (N4 pre-existing) |
| Determinism and replay | 0 | 0 | 0 |
| Physics and resolution | 0 | 0 | 0 |
| Trust boundary | 0 | 0 | 1 (pre-existing) |

## What the author did

The delta round set each status (O25), reading the tree at `7c41961d`; the reports are `split_delta_*.md`.

| Finding | What was done | Status |
|---|---|---|
| A1 (SF): O264 and O265 overrule the landing order, but the roadmap, `fire_solid.md` §0 and the plan still state the old gate | `fire_solid.md`'s status line names O264 and O265, and §0 item 2 reads "6.0b runs beside 5b's PR (3) (O264)" (5,903 words before and after); the roadmap's 6.0b row names both; the plan's gate paragraph names both, and its "you start after 5b's code" line now says 5b's answers reach the tree only as its PRs (3) and (4) merge | fixed (Architecture, Wire) |
| A2 (SF), Wire N4, Trust N1: the clash rule and the cap had copies in `paint` and `judge` | `regions.taken` (the clash under `entity_key`) and `regions.full` (the cap) are the one rule; `new_row` composes them and `judge` calls both, keeping its own wording, which `test_validation.py` pins. `paint`'s copy is gone: `_new_region` refuses before any cell or row is written. *Correction:* the test this row named could not fail on that order (delta Executor S1); delta 1 below folds it | fixed (Architecture, Wire, Trust, for the rule) |
| A3, Wire N1, Executor N1: the known gap and plan item 6 cite grid for the id rule | `world-text-taint-is-permanent.md` cites `regions.py`'s `new_row`, `known_gaps.md` regenerated; plan item 6 names `regions.new_row` (called by `grid._new_region`) | fixed (Architecture, Wire, Executor) |
| A4, Wire N2: `Region`'s docstring cites the superseded `world_v2.md` §2.4 | It cites `world_model.md` §5's one accessor. Wire N2 named §3, but the accessor clause (line 128) is under §5's heading, "Ownership" (line 124) | fixed (Architecture, Wire) |
| A5, Wire N3: `fire_solid.md` §2's table is stamped "read at 396ae10" and named `regions.Region.solid` | The row is back to `grid.Region.solid`, true at its stamp | fixed (Architecture, Wire) |
| Executor N2: no direct test of the pure `new_row` | `test_validation.py::test_new_row_writes_nothing_and_gives_the_next_id` calls it on a read-only mapping and checks the id, `taken` and `full` | fixed (Executor) |

**Not findings, answered:**
- Determinism's out-of-lens note (an implicit re-export through grid): the gate's own mypy refuses it. A probe
  `from simcore.core.grid import Region` in `tests/` gave `Module "simcore.core.grid" does not explicitly export
  attribute "Region"` under `python -m mypy`, the gate's command.
- Trust's note (`MaterialGrid(regions=...)` takes a table unchecked): today only the in-memory checkpoint calls it;
  step 9's save reader rebuilds the table through `regions` rules.
- Physics's note (`Bounds` spelled out rather than `tuple[Point, Point]`): the same type; left.

**Guards proven by breaking them:** `regions.full` returning False turns
`test_ownership.py::test_a_world_out_of_region_ids_refuses_another_region` and
`test_imagination.py::test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records` red together, so
the two cap readers are one rule; `regions.taken` returning None turns the two new tests,
`test_imagination.py::test_the_world_refuses_impossible_objects`'s "already exists" cases and
`test_stage_1_reads_no_world_and_stage_2_judges_against_the_world_now` red.

## Delta round and its fold

The delta ran on `7c41961d` (gate `prepush: PASS 7c41961d1025`, every tier) with Executor, Architecture, Wire integrity
and Trust boundary, each in a `git archive` export. Every round-1 finding is `fixed`. New: BLOCKER 0, SHOULD-FIX 1,
NIT 9, several of them the same defect seen by two lenses.

The charter stops review after one delta, so a narrow verifier set these statuses (O25): Executor, on the fold's
uncommitted tree in an export, with S1's mutation rerun.

| Finding | What was done | Status (Executor, verifier) |
|---|---|---|
| Executor S1, Trust N1: the paint-order test catches the refusal outside the window, whose rollback hides a write made before it; two older tests share the blind spot | `test_paint_refuses_a_confusable_name_before_painting` and `test_a_later_paint_..._a_refused_paint_changes_nothing` now catch the refusal inside `constructing(g)` and check the material and `region_id` there; the first also pins the code, the `(as 'crate')` suffix and the table. Proven: `paint` made to write material, original material and integrity before `_new_region` turns both tests red at 0.2 m and 0.1 m (4 failed); restored, no diff | fixed |
| Executor N3, Architecture N3: the new paint test duplicated the older one | Deleted; its assertions moved into the parametrised older test | fixed |
| Executor N4: removing `paint`'s check changed what a direct call refuses first on a taken name | Recorded here: a missing footprint, a bad name, a closed window or an unknown material (a bare `KeyError`) now wins over `name_taken`, and the clash message gains `(as '<name>')`. No shipped caller reaches the first four (the delta's probe), and nothing reads the message beyond "already exists" | fixed |
| Architecture N1, Wire D2: the plan's gate still quoted §0's removed line | It reads "§0's order before O264" | Wire D2 fixed; Architecture N1: the quote is fixed, but the plan's bold gate still reads "Start when step 5b's code … has merged" with O264's override two sentences later. **Deferred** (owner's ruling, 2026-12-22): PR (2)'s first commit rewords the bold gate; trigger: PR (2), the store PR |
| Wire D1: plan item 6 names only `new_row` for `region_ids_exhausted` | It names both sites, `imagination.judge` first, and says PR (4) changes both | fixed |
| Wire D3: `regions.full` cites `sim_core.md` §7 for "never reused" | It cites §7 for "from 1" and `world_model.md` §5 (F10) for "never reused" | fixed |
| Architecture N2: `name_region`'s docstring restated the clash rule | It points at `regions.new_row`'s rules | fixed |

**The verifier's new finding, deferred (owner's ruling, 2026-12-22; trigger: PR (2), the store PR, on its checklist):** X1 (NIT), `grid.py::MaterialGrid.name_region`. Its docstring
says the name is refused before any cell is written, and no test would catch a break: writing `region_id` before
`_new_region` left every test green, because the tests that refuse a `name_region` catch outside the window. It also
noted, outside the fold, that `test_a_named_region_needs_its_authored_bounds` and
`test_ownership.py::test_a_world_out_of_region_ids_refuses_another_region` have the same blind spot. PR (2) tests `name_region`'s refuse-before-write inside the window, and those two tests too.
