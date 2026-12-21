# Mass ledger, fold check: Physics and resolution

Commit checked: `4236bde1`, fix diff `455f0b3a..4236bde1`, in my own export (`<scratchpad>/check1/physics`), with
`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src`. Probe: `<scratchpad>/check1/res.py`.

**A correction of my own number comes first.** Round 1's P3 and my delta-1 report both said that dropping one cold 0.05 m cell's air fill is
"3.0e-3 J, 1.9e-11" of the total. The arithmetic is 1206 × 20 × 1.25e-4 = 3.015 J, which is 1.9e-8 of 1.568e8 J. I
had the exponent wrong by 10³, and in delta 1 I said the number "reproduces". The fold's new comment
(`tests/test_destroyed_mass.py`, above `REL`) says 1.9e-8, which is correct. The conclusion is unchanged: the defect is far above
the 1e-12 bar.

## Statuses (reviewer-set, read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| DP4 (BLOCKER): negative J refused, so the world stops at its first destruction below 0 °C | **fixed** | `debris.py`: `_heat` (finite float) for J and `_mass` (finite, non-negative float) for kg, in both `DebrisPool` and `AirFill`. The new test `test_a_strike_below_0_c_books_its_negative_heat` (0.2, 0.1 m) passes. With `_heat` reverted to `_mass` in my export, it goes red at both spacings, and the file was restored and compared clean. `test_destroyed_mass.py` plus `test_debris.py`: 28 passed, 1 skipped |
| DP1: 0.27 kg/m³ | **fixed** | Both the gap record and the generated index read 0.43–0.26 |
| DP2: the imagined gap's world and the hot-air case | **fixed** | The gap names the world (after the 500 kW fire's 150 s) and the position (2.2, 1.2, 0). Its numbers are mine: 129.60 kg, 4.40 MJ, 1.9%, plus my hot-air numbers 52 / 122 °C, 1.98 / 2.14 MJ against 1.31 MJ, and 0.68 / 0.84 MJ. Its "2.8% of a fresh scene's" re-measures: 4.40e6 / 1.568e8 J = 2.806% |
| DP3: admin `set_material` | **fixed** | The gap says that when it is built it would remove a cell's mass and heat on no line, and that its step books through Topology's destroy or adds its own line. It names only the removal direction; the solid-adding direction is covered by the same gap's imagine argument, so I don't call this a defect |

## The sub-zero test's bar

At −10 °C ambient, the whole strike books the following at both 0.2 and 0.1 m:
- the pool: −2.2032e6 J, which is −1.02e6 × 10 × 0.216 exactly;
- the air fill: −2,604.96 J;
- the booked J: residual exactly 0.0, relative to |j_before| = 7.84e7;
- the booked kg: residual exactly 0.0.

The test uses `REL`, the B30-listed bar, consistent with its siblings. It has teeth: dropping the air fill's J alone
would be 2605 / 7.84e7 = 3.3e-5, far above 1e-12. The two sign assertions (`pool.total_j < 0`, `fill.j < 0`) pin down
that negative heat is booked, not clipped. One point: `rel` is taken against a negative total, which `pytest.approx`
handles through the absolute value. Checked: the probe's residual is 0.

## New defects introduced by the fix

None found in the physics lens. The `world_model.md` §2 edit points fragment size at §7 ("Foundations for Phase 2
rubble and collapse"), which exists. The §5.4 `removed_with_mass` rewording leaves the destroyed cell's term as
Δ(debris pool), so the closure signs I checked in delta 1 still hold.
