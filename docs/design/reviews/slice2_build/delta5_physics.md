# Slice 2 build, delta round 5: Physics and resolution

Reader: Physics and resolution lens. Diff: the staged fold on 6a66ca5 (not yet committed; signing waits on the owner),
limited to `spikes/slice2/slice2_server/room.py` and `spikes/slice2/tests/test_slice2_room.py`. Source: NIST's CFAST
Technical Reference Guide, §3.3 (Heskestad: eqs. 3.17, 3.18, 3.19, 3.22). Experiments ran on an index export of the
worktree (`git checkout-index`, so the staged fold) and on a `git archive` export of 6a66ca5 under `<scratchpad>`,
with the worktree's `.venv` and `PYTHONDONTWRITEBYTECODE=1`; each mutant and each planted fix in its own copy. The
worktree was not touched apart from this file.

This is the last round (O135): BLOCKERs fold; each smaller finding carries a proposed trigger for its backlog row or
known gap.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 1 NIT.

**A correction to an earlier round first.** Round 1's PH4 proposed two halves: "below the origin, return 0 when the
point is below the fire's base, and otherwise keep a lateral bound". Delta 1 (this lens) marked PH4 fixed on the
lateral half alone. The vertical half was never folded, and it is DV1 below. The fold status was overstated by this
lens, not by the author.

## Fold status: delta 4's Physics findings, and Executor's DZ2 and DZ3 (reviewer's, read from the staged tree)

| Finding | Status | Evidence |
|---|---|---|
| DD1 intake at or below the fuel draws far-field mass | fixed | `_share` returns 0 when `at.z_m <= fire.base_z_m`, before anything else. The new `test_at_or_below_the_fuel_the_fan_takes_nothing` is red at 6a66ca5 (50 kW at h = 0 draws 20,124 W, expected 0) and green on the fold. Mutants: guard removed, red; `<=` weakened to `<`, red (the h = 0 case). For the four fires of delta 4's table every h ≤ 0 cell now reads 0 and h > 0 is unchanged. |
| DD2 `min(1.0, …)` unreachable, `whole <= 0` returns 1.0 | fixed | `min(1.0, …)` removed; re-adding it leaves the 36 room tests green, as it must, since `taken ≤ whole` (proved in delta 4). The branch now returns 0.0. |
| DD3 docstring wording and the above-the-tip-only formula | fixed | "(plumes merge, which is a later slice's work)"; the general form `Q_c · min(ṁ_i, ṁ(z)) / ṁ(max(z, L))` is written once in the module docstring with the floor at the fuel, and `draws` points at `_share`. |
| DZ2 (Executor) jumpy, non-monotone share below the fuel | fixed (same defect as DD1) | Executor's 10 kW fire with its top at 1.0 m, intakes at 0.5, 0.9, 0.99, 1.0, 1.001, 1.05 m: 0, 6,817, 8,805, 9,050, 268, 10,000 W at 6a66ca5; 0, 0, 0, 0, 268, 10,000 W on the fold. Monotone in height up to the tip, and continuous at the fuel's top for a flaming fire. |
| DZ3 (Executor) `whole <= 0` untested | fixed | `test_a_fire_with_no_power_beside_a_burning_one_gives_the_fan_nothing` reaches the branch; deleting the branch makes it red with `ZeroDivisionError`. The branch's *value* still cannot be pinned (DV2). |
| PN3 one ray (round 1) | deferred, unchanged | Trigger: week 2's stall placement test. |
| PN4 splitting error (round 1) | rejected, unchanged | Argument stands. |
| PH4 below origin (round 1) | reopened as DV1 | Lateral half fixed in delta 1; vertical half never folded (the correction above). |

Delta 4 warned that returning 0 from `plume_flow_kg_s` below the fuel (instead of the guard in `_share`) was a wrong
fix, because for a fire with `L ≤ 0` it made `whole` 0 and the old branch returned 1.0. With DD2's change the branch
returns 0.0, so that variant is now also correct: planted alone and with the guard, the room tests pass (21 of 21 in
`test_slice2_room.py`; 36 of 36 across the three room modules with the guard). The warning no longer applies; not a
finding.

## SHOULD-FIX

**DV1. `room.py::plume_excess_k`: a point below a fire's fuel, anywhere under its disc, reads the 900 K cap however
far below it is; that excess claims a share of the fan's flow in `room.py::draws` which `_share` (now, by DD1) says
takes nothing, so a fire above the intake cuts the draw from a fire burning under it by a factor of seven.**

`plume_excess_k` returns `MAX_EXCESS_K` for `height ≤ 0` (below the virtual origin) whenever `r ≤ D/2`, with no lower
bound in z. Its own docstring says "no plume reaches below where it starts". `draws` splits the fan's flow by the
excesses and caps the sensible heat at `min(MAX_EXCESS_K, Σ excess)`, so a phantom 900 K from a fire above dilutes
every real plume at the intake. `sim.py::_ventilate` sets the intake's temperature from `Σ draws`, so the room reads it.

Measured on the fold (and identically at 6a66ca5 for the last three rows): a 200 kW convective fire on a 0.6 m disc
with its fuel at z = 0, intake on its axis at 3.0 m, fan 0.5 kg/s; alone it gives the fan 37,052 W. A second fire of
20 kW convective is added with its fuel top above the intake, offset `dx` from the axis:

| Second fire | its excess at the intake | draws (lit, second) |
|---|---|---|
| top 3.01 m, dx 0 (intake inside its fuel) | 900 K | 5,397 W, 0 |
| top 4.0 m, dx 0.2 m | 900 K | 5,397 W, 0 |
| top 10 m, dx 0.25 m | 900 K | 5,397 W, 0 |
| top 50 m, dx 0.29 m | 900 K | 5,397 W, 0 |

A fire 47 m above the intake takes 85% of the burning dumpster's draw away from the room. At 6a66ca5 the first row
drew 11,570 W from the second fire (an intake inside a burning box); the fold made that 0 (DD1), so the fold removed
one symptom and left the weight that causes the other.

Failure scenario: any fuel directly over the intake's footprint: a burning awning, a shelf of goods over the duct, a
fire on a floor above in a later slice's building. The room then stays cool while the dumpster under the intake
burns, the dilemma's threat disappears, and the books stay closed only because the missing draw stays in the cells.
Not on the shipped path: there is one fuel, its top at 1.0 m, the intake at 2.6 m (`alley.py::INTAKE_M`).

Fix (verified): PH4's vertical half, at the top of `plume_excess_k` after the power check,

```python
if at.z_m <= fire.base_z_m:
    return 0.0
```

Planted in its own export: every row above reads `excess [153.5, 0.0]`, draws `[37052, 0]`, equal to the fire alone.
The 36 tests of the three room modules pass, and `test_the_committed_session_log_still_replays` passes under
`MAXIM_OVERDRIVE_ALL_TIERS=1` (37 passed), so no fixture rebuild. It leaves the cap inside the flame below a positive
virtual origin (fuel top < z < base + z0), which is the existing, tested PH4 behaviour. The test to add: the table's
second row, asserting the lit fire's draw equals its draw alone; red on the fold (5,397 against 37,052 W).

Proposed trigger (known gap, with this table): the first scene with a fuel whose top is above an intake's height, which
is at the latest week 2's stall placement (PN3's trigger: the stall becomes a fuel object, its height not fixed), or
slice 3's entry re-check, whichever comes first. Given that the fix is two lines, verified and fixture-neutral, the
owner may prefer to fold it now; under O135 that is the owner's call, not this lens's.

## NIT

**DV2. `room.py::_share`: the `whole <= 0.0` branch's value cannot be observed, so its test pins its existence and
not its answer.** `whole` is 0 only when `convective_w` is 0 (delta 4 showed `whole > 0` for every positive
convective power above the fuel), and `draws` multiplies the share by `convective_w`. Mutants: the branch returning
1.0 or 7.0 leaves all 36 room tests green; deleting the branch is red (`ZeroDivisionError`). The test is still worth
having (it is the only thing that reaches the branch, and it fails if the branch goes), so this is not "a test that
cannot fail". The value 0.0 is the physically right one and the comment says what reaches it. Proposed trigger: the next
change to `_share` or `draws` that uses the share for anything but a product with `convective_w` (a backlog row, or
nothing if the owner prefers; no defect today).

## Can the tests fail

Mutants against the staged `room.py`, each in its own export, run on `test_slice2_room.py`,
`test_slice2_sim_room.py` and `test_slice2_room_readers.py` (36 pass unmutated):

| Mutation | Red |
|---|---|
| The new tests on 6a66ca5's `room.py` | yes, `test_at_or_below_the_fuel_the_fan_takes_nothing` (20,124 W, expected 0) |
| DD1 guard removed | yes, 1 test |
| DD1 guard `<=` to `<` | yes, 1 test (h = 0) |
| `whole <= 0` branch removed | yes, 1 test (`ZeroDivisionError`) |
| `whole <= 0` returns 1.0 or 7.0 | no (DV2: the value is multiplied by zero) |
| `min(1.0, …)` restored | no (unreachable, as intended by DD2) |
| `whole = ṁ(z)` (tip dropped) | yes, 3 tests |
| share `= min(1, flow / whole)` (DS1 reverted) | yes, 1 test |
| DD1's guard moved into `plume_flow_kg_s` | no, and correctly so: now an equivalent fix (above) |

## Checked and found sound

- **The rule above the fuel is unchanged** by the fold: in flame `min(ṁ_fan, ṁ(L) h/L)/ṁ(L)`, above the tip
  `min(1, ṁ_fan/ṁ(h))`; continuous at the tip and, for a flaming fire, at the fuel's top (the draw goes to 0
  linearly).
- **A fire too small to flame** (`L ≤ 0`, 2 kW and 5 kW here) gives 0 at its fuel's top and the whole fire 1 µm above
  it, a step in intake height. That is the stated model (all its heat is released at the surface, and the fan
  outdraws its plume), not a defect; as power grows past `L = h` the share is continuous (both sides equal
  `min(ṁ_fan, ṁ(h))/ṁ(h)` at `L = h`).
- **The books**: `0 ≤ share ≤ 1` still holds without the `min`, so each draw is at most `Q_c`; `sim.py` is unchanged.
- **The shipped path**: unchanged; the full slice 2 suite passes on the fold under `MAXIM_OVERDRIVE_ALL_TIERS=1`
  (441 passed, none skipped), the committed log replaying to its end digest.
