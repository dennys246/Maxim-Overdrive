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

The status column is the delta round's to set (O25); until then each row is `open`.

| Finding | What was done | Status |
|---|---|---|
| A1 (SF): O264 and O265 overrule the landing order, but the roadmap, `fire_solid.md` §0 and the plan still state the old gate | `fire_solid.md`'s status line names O264 and O265, and §0 item 2 reads "6.0b runs beside 5b's PR (3) (O264)" (5,903 words before and after); the roadmap's 6.0b row names both; the plan's gate paragraph names both, and its "you start after 5b's code" line now says 5b's answers reach the tree only as its PRs (3) and (4) merge | open |
| A2 (SF), Wire N4, Trust N1: the clash rule and the cap had copies in `paint` and `judge` | `regions.taken` (the clash under `entity_key`) and `regions.full` (the cap) are the one rule; `new_row` composes them and `judge` calls both, keeping its own wording, which `test_validation.py` pins. `paint`'s copy is gone: `_new_region` refuses before any cell or row is written, now tested by `test_validation.py::test_a_paint_naming_a_taken_region_is_refused_before_anything_changes` | open |
| A3, Wire N1, Executor N1: the known gap and plan item 6 cite grid for the id rule | `world-text-taint-is-permanent.md` cites `regions.py`'s `new_row`, `known_gaps.md` regenerated; plan item 6 names `regions.new_row` (called by `grid._new_region`) | open |
| A4, Wire N2: `Region`'s docstring cites the superseded `world_v2.md` §2.4 | It cites `world_model.md` §5's one accessor. Wire N2 named §3, but the accessor clause (line 128) is under §5's heading, "Ownership" (line 124) | open |
| A5, Wire N3: `fire_solid.md` §2's table is stamped "read at 396ae10" and named `regions.Region.solid` | The row is back to `grid.Region.solid`, true at its stamp | open |
| Executor N2: no direct test of the pure `new_row` | `test_validation.py::test_new_row_writes_nothing_and_gives_the_next_id` calls it on a read-only mapping and checks the id, `taken` and `full` | open |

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
