# Mass ledger, fold check: Wire integrity

**Checked:** `455f0b3a..4236bde1` (the fix's diff), against the export at `<scratchpad>/check1/wire`. This is a check only, not a
new round. **Run:** `tests/test_debris.py`, `tests/test_destroyed_mass.py`, `tests/test_tick_digest.py` and `tests/test_fields.py`
(`-n 8`): 56 passed, 1 skipped, 1 failed. The failure is the expected one-tick golden (O251). The new
`test_a_strike_below_0_c_books_its_negative_heat[0.2, 0.1]` passes.

## Statuses (reviewer-set, read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| F1 BLOCKER: the pool refuses sub-zero J | **fixed** | `debris.py`: `_heat` requires a finite float of either sign and `_mass` a finite float that isn't negative. `DebrisPool`'s and `AirFill`'s checks use them, and their docstrings say "relative to 0 °C". The new test runs the −10 °C scene with a `WHOLE` strike and requires negative J in the pool and the fill, with both books closed to `REL`. It passes. Refusal cases `inf` and `fill-negative` were added. |
| F2 SHOULD-FIX: `removed_with_mass` wording | **fixed** | §5.4 now reads "heat leaving as gas (`fire_solid.md` §1.1); a destroyed cell's is Δ(debris pool)". §1.1 ("The store and its tables") resolves and defines `removed_kg` as "mass gone as gas … for `removed_with_mass`". `destroy` can't book that term. The test module's docstring cites §5.4's Δ(debris pool). |
| F3 NIT: 1.9e-11 | **fixed** | The comment reads 1.9e-8, which matches my measurement (3.015 J of 1.568e8 J). |
| F4 NIT: 1.9% denominator | **fixed** | The gap names the scenario ("after a 500 kW fire's 150 s") and adds "2.8% of a fresh scene's", which matches my measurement. |
| F5 NIT: 0.27 kg/m³ | **fixed** | Both the gap file and the generated `known_gaps.md` read 0.43–0.26. |
| W8 NIT: `UNITS["-"]` | **fixed** | It now reads "no unit: a table or record whose rows or members carry their own", which is true of `air_fill`. `docs/generated/fields.md` is regenerated and `test_fields` passes. |

**Round-1 statuses quoted in `delta1_fold.md`:** all of mine are quoted correctly: W1 deferred, W2 fixed, W3 open and narrowed to F2, W4 rejection accepted, W5 fixed, W6 fixed, W7 fixed with the sign-rule BLOCKER noted, W8 rejection not accepted, W9 fixed.

## New citations

- `fire_solid.md` §1.1 resolves, and it holds `removed_kg`.
- `boundaries.md` §6.1 (lines 349–382) resolves and names the admin `set_material` as a host command.
- `delta1_physics.md` exists in `docs/design/reviews/mass_ledger/`.
- world_model §2's "(fragment size: §7)" resolves: §7 says "Fragment size is a length in metres from the start".
- `tile_and_client.md` §5.4 still names the ledger's lines, which `debris.py`'s docstring now points to.

I did not re-measure the hot-air numbers (0.68 and 0.84 MJ). They are Physics DP2's.

## New findings from the fix's diff

None.
