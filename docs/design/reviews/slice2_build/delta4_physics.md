# Slice 2 build, delta round 4: Physics and resolution

Reader: Physics and resolution lens. Diff: 6a66ca5 against ea40925, limited to `spikes/slice2/slice2_server/room.py`,
`spikes/slice2/tests/test_slice2_room.py` and `spikes/slice2/tests/test_slice2_sim_room.py` (the last is unchanged in
this range). Source: NIST's CFAST Technical Reference Guide, §3.3, read as extracted text. Experiments ran on `git
archive` exports of 6a66ca5 under `<scratchpad>` with the worktree's `.venv` and `PYTHONDONTWRITEBYTECODE=1`; each
mutant and each planted fix in its own copy. The worktree was not touched apart from this file.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT.

**A correction to delta 3 first.** The fix I proposed for DS1 and marked verified is incomplete. I checked it on one
fire (288 kW convective, whose virtual origin is 0.33 m *above* the fuel) and wrote that "one assertion below the
fuel's top (draw 0) would pin the second half". For that fire the draw below the fuel is 0; for any fire whose virtual
origin is below the fuel (z0 < 0, which is every fire of this disc under about 100 kW convective, the dumpster's whole
growth phase) it is not, and the fix I proposed reads the far-field entrainment there. The author folded my fix
exactly, so DD1 below is a defect of my proposal as much as of the fold. My verification covered one fire where it
should have covered the sign of z0.

## Fold status: delta 3's Physics findings (read from the tree at 6a66ca5)

| Finding | Status | Evidence |
|---|---|---|
| DS1 in-flame over-credit | fixed (above the fuel's top) | `_share` takes `min(flow, ṁ(z)) / ṁ(max(z, z_tip))`. Above the fuel it reproduces `Q_c · min(ṁ_fan, ṁ(L) h/L) / ṁ(L)` at every height I ran (table below); reverting `taken` to the fan's flow turns `test_inside_the_flame_the_fan_takes_the_heat_released_below_it_at_most` red. The fixture was not rebuilt and `test_the_committed_session_log_still_replays` passes at 6a66ca5 under `MAXIM_OVERDRIVE_ALL_TIERS=1`, as delta 3 predicted (the shipped intake is 1.6 m over the fuel, above the crossover). Below the fuel's top the rule is still wrong: DD1, a new finding against my own proposed fix. |
| DN1 the split presented as physics | fixed | The module docstring now marks the split gamey and names DN1. The test's docstring still reads "what one of them alone would"; a NIT, the author's call. |
| DN2 the "one ratio both shrink by" sentence | fixed | Replaced; the new text ("an intake at height z inside the flame takes at most `Q_c · z / L`") is right above the fuel and false below it (DD1). |
| PN3 one ray (round 1) | deferred, unchanged | Trigger: week 2's stall placement test. |
| PN4 splitting error (round 1) | rejected, unchanged | Argument stands. |

## SHOULD-FIX

**DD1. `room.py::_share` (through `room.py::plume_flow_kg_s`): an intake at or below a fire's fuel top draws up to a
third of a 50 kW fire and nine-tenths of a 10 kW one, 25 to 34 times what an intake 1 mm above the fuel draws. The
fold's `taken` reads `plume_flow_kg_s` at the intake's own height, and below the fuel that function returns
Heskestad's far-field entrainment at a negative height over the fuel whenever the virtual origin lies below the fuel.**

`plume_flow_kg_s` uses the in-flame linear rule only for `0 < z − base < L`; for `z − base ≤ 0` it falls through to
`_entrained`, which is positive whenever `z − base > z0`. With `z0 = D(−1.02 + 1.4 Q*^(2/5))` that is any fire with
`Q* < 0.45`. Before the fold `_share` read the mass only at `max(z, tip)`, never below the fuel when `L > 0`, so this
branch was unreached for every flaming fire; the fold's `taken` reaches it. The module docstring and the new test both
promise "at most `Q_c · z / L`", which is 0 at and below the fuel.

Measured at 6a66ca5, `_fire(q_c)` (D = 0.6 m, base 0), intake on the axis at height h over the fuel's top, fan 0.5
kg/s, draw as a share of `Q_c`:

| Fire (Q_c) | L, z0 (m) | h = −0.10 | −0.01 | 0.000 | +0.001 | +0.01 | stated rule at h ≤ 0 |
|---|---|---|---|---|---|---|---|
| 10 kW | 0.037, −0.366 | 0.682 | 0.881 | 0.905 | 0.027 | 0.268 | 0 |
| 50 kW | 0.624, −0.144 | 0.369 | 0.398 | 0.403 | 0.0016 | 0.016 | 0 |
| 100 kW | 1.019, +0.005 | 0 | 0 | 0 | 0.0010 | 0.0098 | 0 |
| 288 kW | 1.878, +0.330 | 0 | 0 | 0 | 0.0005 | 0.0053 | 0 |

A fire too small to flame (`L ≤ 0`; 2 kW on this disc, L = −0.27 m, z0 = −0.48 m) was already wrong before the fold
and stays wrong: an intake 1 cm under its fuel takes the whole fire (1.000), 0.30 m under it 0.861.

Failure scenario: any intake at or under the top of a burning object's box: a low vent, a fan beside a pallet stack
stacked above it, or the stall in a later week with goods on a shelf over its intake. The cells over the fire lose
that heat to the room; the draw jumps 25-fold as the fuel's top crosses the intake's height (a burning box's top face
is its plume's base, `sim.py::_plume`), and the books stay closed only because the error is debited from the cells.
The books themselves are sound: `0 ≤ taken ≤ whole`, so each draw is at most `Q_c`. Not on the shipped path: every
fuel's top is at 1.0 m and the intake at 2.6 m.

The tests cannot see it: `test_inside_the_flame_the_fan_takes_the_heat_released_below_it_at_most` samples only
positive heights (0.05, 0.3, 0.6, L − 0.01), and its 288 kW fire has z0 > 0, so even a below-fuel sample there would
pass. The fold's moved intake in `test_a_fan_bigger_than_the_plume_takes_the_whole_fire_and_no_more` is correct (the
old one sat 0.066 m *under* its 10 kW fire's fuel, inside this very regime).

Fix (verified): no plume below the fuel it rises from, in `_share`, before anything else:

```python
if at.z_m <= fire.base_z_m:
    return 0.0
```

Planted in an export: the table's h ≤ 0 columns all read 0, h > 0 unchanged to four places for all four fires; the 2 kW
fire reads 0 at every h ≤ 0 and 1.0 above. 34 tests across `test_slice2_room.py`, `test_slice2_sim_room.py` and
`test_slice2_room_readers.py` pass; `test_the_committed_session_log_still_replays` passes under
`MAXIM_OVERDRIVE_ALL_TIERS=1`, so no fixture rebuild. With the guard, `whole > 0` for every fire of positive power
(`L > z0` always), so `whole <= 0` is reached only by a zero-power fire (see DD2).

A fix that looks like the root and is wrong (verified wrong): returning 0 from `plume_flow_kg_s` for `z − base ≤ 0`.
It clears the 10 to 288 kW rows, but for a fire with `L ≤ 0` it makes `whole = ṁ(max(z, base + L)) = 0` below the
fuel, so `_share` returns its 1.0 and the 2 kW fire's draw becomes 1.000 at every height under the fuel, down to
−0.8 m, where today it is 0. Don't fold that one alone.

The test to add: in the in-flame test, a fire with z0 < 0 (`_fire(50e3)`) and intakes at h = 0 and h = −0.1 m, each
asserting a draw of exactly 0; and the 2 kW fire at h = −0.01 m. All three are red at 6a66ca5 (0.403, 0.369, 1.000)
and green under the plant.

## NIT

**DD2. `room.py::_share`: `min(1.0, …)` can never bind and `if whole <= 0.0: return 1.0` is reached only by a
zero-power fire, so neither is pinned by any test and neither can be.** `taken ≤ ṁ(z) ≤ ṁ(max(z, tip)) = whole`
because `_entrained` increases with height and the in-flame rule is `ṁ(L) h/L ≤ ṁ(L)`; and `whole` is 0 only when
`Q_c = 0` (shown above for every positive power). Mutants: `taken / whole` without the `min` passes all 34 tests; the
branch returning 0.0 instead of 1.0 passes all 34 too, since its result is multiplied by a zero `convective_w`. Both
are harmless; the `return 1.0` reads as a physical claim ("a plume with no mass gives the fan everything") that no live
fire can reach. Fix: say in a comment that it guards the zero-power fire only, or return 0.0, which is what the
physics would say. *Unverified beyond the two mutant runs.*

**DD3. `room.py` module docstring, "What the fan draws": "(plumes merge, which a later slice's)" is missing a word,
and the clause before it still states the share as `Q_c · min(1, ṁ_i / ṁ_plume)`, the above-the-tip form only.** The
next sentence qualifies it, so a reader gets there; the formula in `draws`'s docstring has the same shorthand. Fix:
"(plumes merge, which is a later slice's)", and write the general form once, `Q_c · min(ṁ_i, ṁ(z)) / ṁ(max(z, L))`,
with DD1's floor at the fuel. *Unverified.*

## Can the tests fail

Mutants against `_share`, each in its own export, run on the three room modules (34 pass unmutated):

| Mutation | Red |
|---|---|
| `taken = flow_kg_s` (DS1 reverted) | yes, 1 test (the in-flame test) |
| `taken = ṁ(z)` (the fan's flow cap dropped) | yes, 5 tests |
| `whole = ṁ(z)` (the tip dropped inside the flame) | yes, 3 tests |
| `min(1.0, …)` dropped | no (unreachable; DD2) |
| `whole <= 0` returns 0.0 | no (zero-power only; DD2) |
| `_share` returns 0 at or below the fuel (DD1's fix) | no: none of the shipped tests samples below the fuel (DD1) |

The in-flame test's last assertion (`low` at 0.05 m) repeats the loop's own first iteration exactly, since `ṁ(0.05) <
0.5` there; harmless, not counted.

## Checked and found sound

- **Above the fuel, the fold is DS1's rule**: in flame `min(ṁ_fan, ṁ(L) z/L)/ṁ(L)`, above the tip `min(1, ṁ_fan/ṁ(z))`,
  continuous at the tip and (with DD1's guard) at the fuel's top; measured over the four fires above.
- **The books**: `0 ≤ share ≤ 1`, each draw `≤ Q_c` and `≤` its part of the fan's sensible heat; `sim.py` debits
  each draw from the cells and feeds the same sum to the intake, unchanged by this diff.
- **The shipped path**: unchanged; the committed log replays to its end digest at 6a66ca5 under
  `MAXIM_OVERDRIVE_ALL_TIERS=1`, and the full slice 2 suite passes (356 passed, 1 skipped).
- **The moved intake** in `test_a_fan_bigger_than_the_plume_takes_the_whole_fire_and_no_more` sits 0.3 m above the
  10 kW fire's tip, where the stated rule does give the whole fire.
