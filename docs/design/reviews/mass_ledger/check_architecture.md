# Mass ledger, fold check: Architecture

Commit checked: `4236bde1` (fix diff `455f0b3a..4236bde1`). Date: 2026-12-20. Export at
`<scratchpad>/check1/architecture`, run with `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:.` and the mass-ledger venv.
The planted mutation was restored afterwards and checked by grep.

All four of my delta-1 findings are fixed. The fix's diff introduced no new defect.

## Statuses (reviewer-set, from the tree)

| Finding | Status | Evidence |
|---|---|---|
| AD-B1 (shared with Determinism X0, Wire F1, Physics DP4): the pool and the air fill refused negative J | **fixed** | `debris.py` now separates `_mass` (finite, ≥ 0) from `_heat` (finite, either sign). `DebrisPool` applies `_heat` to J and `AirFill` applies it to `j`. The new `test_a_strike_below_0_c_books_its_negative_heat` (0.2 and 0.1 m) strikes the wall at an ambient of −10 °C. It requires negative J in both the pool and the fill, and both books closed to `REL`. I proved the guard by planting the old rule (`map(_mass, self.j)`): both cases went red. Restored, green. `test_debris` and `test_destroyed_mass` (fire and property cases deselected): 24 passed, 1 skipped. The refusals gained `inf` J and `fill-negative` kg. |
| AD-S1 (shared with Wire F2): `removed_with_mass` named a burned-away cell | **fixed** | §5.4 now reads "`removed_with_mass`: heat leaving as gas (`fire_solid.md` §1.1); a destroyed cell's is Δ(debris pool)". That agrees with fire_solid §1.1's `removed_kg` and with the O250 gate, so a fire-destroyed cell now has one destination. `test_destroyed_mass.py`'s docstring now cites Δ(debris pool). |
| AD-N1: `debris.py` restated the closure identity | **fixed** | The module docstring now says "the ledger's lines are `tile_and_client.md` §5.4's" and no longer restates the identity. |
| AD-N2: fragment size was reserved in both §2 and §7 | **fixed** | `world_model.md` §2 now reserves only the aerosol fraction and points to §7 for fragment size, which §7 still reserves ("Fragment size is a length in metres from the start"). Each reservation now has one owning section. §7's "laid now" list still doesn't name the aerosol fraction, but §2 owns that reservation, so nothing is stated twice. |

## Round-1 statuses quoted in `delta1_fold.md`

My round-1 statuses are quoted correctly in the rows for A-B2, A-B1, A-S1, A-S2, A-N1, A-N2, A-N3, A-N4, A-N5 and
A-N6. The A-N3 row says 6.0b's kickoff carries both the `grid.py` split and the new `removed_with_mass` wording. That
kickoff is not in the tree, so I can't check it; the row's claim rests on the coordinator's note.

## Word budgets (`wc -w`, against main)

| Document | main | now |
|---|---|---|
| world_model.md | 3663 | 3662 |
| tile_and_client.md | 5223 | 5222 |
| subcell_solids.md | 5993 | 5990 |
| sim_core.md | 3755 | 3755 |

None of the four grows against main.

## New findings from the fix's diff

None.

The other changes in the diff carry no new contract:

- The `fields.py` `UNITS["-"]` gloss ("a table or record whose rows or members carry their own") is the code side of
  the generated `fields.md`, and `fields.md` was regenerated in step.
- The checkpoint test's new `rows, got` restore case exercises `checked` on the restore path.
- The comment change in `test_destroyed_mass.py` (1.9e-11 to 1.9e-8) is a number for Physics to judge, not an
  architecture question.
