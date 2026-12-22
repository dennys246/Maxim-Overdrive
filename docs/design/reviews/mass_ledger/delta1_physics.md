# Mass ledger, delta 1: Physics and resolution

Diff reviewed: `dfc76eea..455f0b3a` (`<scratchpad>/delta1/fold.diff`), in my own export of `455f0b3a`
(`<scratchpad>/delta1/physics`), run with `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src` on the mass-ledger venv. Probes
are in `<scratchpad>/delta1/physprobe/` (not in the tree). Date: 2026-12-19. Reader: Physics and resolution lens.

**Correction of my own round-1 number, first.** Round 1's P5 said air at 542–1,065 °C holds "0.43–0.27 kg/m³". At
1,065 °C ideal-gas air at 1 atm holds 0.264 kg/m³ (101325 / (287.05 × 1338.15)); scaling the table's 1.2 kg/m³ from
20 °C gives 0.263. The fold copied my 0.27 into both gap files. It should read 0.43–0.26 (new NIT DP1 below).

**Counts (new):** BLOCKER 1 (DP4, a regression the fold introduced), SHOULD-FIX 0, NIT 3.

## What I ran

- `MAXIM_OVERDRIVE_ALL_TIERS=1 pytest tests/test_destroyed_mass.py tests/test_debris.py tests/test_laws.py
  tests/test_tick_digest.py tests/test_determinism.py`: 227 passed, 1 failed, the expected golden
  (`test_the_digest_of_one_tick_is_its_golden_bytes`, O251). The property ran 0.74, 1.05 and 7.10 s at 0.2, 0.1 and
  0.05 m.
- `physprobe/fire.py` (500 kW, 180 s, determinism scene) on `455f0b3a`:

  | dx | cells destroyed | pool kg | pool J | fill kg | fill J | fill/pool J | J residual |
  |---|---|---|---|---|---|---|---|
  | 0.2 | 7 | 33.600 | 3.0972e7 | 0.0672 | 3.6620e4 | 0.00118 | −2.4e-16 |
  | 0.1 | 136 | 81.600 | 8.1939e7 | 0.1632 | 9.6881e4 | 0.00118 | 0 |
  | 0.05 | 1064 | 79.800 | 8.8737e7 | 0.1596 | 1.0492e5 | 0.00118 | +4.8e-16 |

  Identical to round 1 on `dfc76eea`, as it must be: the fold's `src/` changes are validation (`DebrisPool`,
  `AirFill.__post_init__`, `debris.checked`), the required `debris` argument and the read gate; none touches
  `booked` or `destroy`'s arithmetic.
- `physprobe/hot.py`: the hot-air imagine case the new gap leaves unmeasured (DP2).
- `physprobe/cold.py`: the determinism scene at `ambient_c = -20.0`, the whole strike on the crate (DP4).

## Conservation at 0.2, 0.1 and 0.05 m

Exact as claimed. J residuals −2.4e-16, 0, +4.8e-16 for the fire alone; the property passes at all three spacings
under the tier variable; mass residuals are 0. The fold changed no booking code, so round 1's guard proofs (the 20 °C
reference mutation turning eight tests red) still apply. The fold's new validators, though, break destruction in any world below 0 °C (DP4, BLOCKER).

## The bar and its comment (`tests/test_destroyed_mass.py::REL`)

The comment now says the residual is 4.8e-16 at most, measured at all three spacings, and that one cold 0.05 m cell's
air fill dropped is 1.9e-11. Both reproduce (above, and round 1's arithmetic: 1206 × 20 × 1.25e-4 J = 3.0e-3 J over
1.57e8 J). It names the bar as a round number listed in B30. Honest.

## The known gaps' numbers

- `a-destroyed-cell-fills-with-air-at-the-solid-s-temperature`: 104.9 kJ, 0.160 kg, 1,064 cells, 1,065 °C (1064.6),
  88.74 MJ, "about 0.12%" (0.118% at every spacing, the ρc_air/ρc_wood ratio, since only wood burns): all reproduce
  on `455f0b3a`. The density range is wrong at its upper end (DP1).
- `the-debris-pool-never-cools`: 542, 660, 1,065 °C at 0.2, 0.1, 0.05 m: reproduce.
- `an-imagined-object-enters-the-books-on-no-input-line`: 129.60 kg and 4.40 MJ are round 1's (my probe, not in the
  tree). 4.40 MJ / 0.216 m³ = 20.4 MJ/m³ = (ρc_wood − ρc_air) × 20 °C, so it is the net rise of the booked total with
  the crate at ambient, consistent. The context is missing (DP2).

## Is the imagined-object gap correctly scoped?

For the shipped code, yes. I checked every material write: `MaterialGrid.paint` (via `topology.Paint`) has two
callers, `scene.py` (construction, before the run's books start) and `imagination.requests`; `destroy` is the only
other. `imagination._materials` refuses air, and `_occupies` refuses solid overlap, so an imagine only ever adds solid
over air and can never delete mass. The narrowed `debris.py` docstring ("destruction moves the books, never empties
them"; the world books no input) is now true; no other text in `docs/` or `src/` outside the review reports claims the
world's books close. One planned path is outside the gap's scope (DP3).

## Fold status of round-1 findings (Physics lens)

| Finding | Severity | Status (reviewer-set) | Read from the tree |
|---|---|---|---|
| P1: `debris.py` claims the world's books close; an imagine adds mass and heat on no line | SHOULD-FIX | **fixed** | `debris.py`'s docstring narrowed to destruction; new gap with the measured numbers, kind `physics`. Of round 1's two proposed fixes, the author took the second; the property extension I asked for "either way" is no longer needed, since the narrowed claim covers only destruction, which the property exercises. Scope checked above. Residual wording issues are DP2, DP3 |
| P2: bar comment says 1.6e-16 | NIT | **fixed** | Says "4.8e-16 at most (measured at 0.2, 0.1 and 0.05 m)"; reproduced |
| P3: `REL = 1e-12` round bar, not derived, not in B30 | NIT | **fixed** (one of the two fixes proposed) | Listed in B30 with its measured residuals; the test comment says so. The derivation itself now waits on B30, which has no trigger. Caveat for the owner: CLAUDE.md lists *older* round bars in B30 and asks bars written from now on to be derived; this one is world_model §4's older bar reused on new quantities, which is why I accept the listing |
| P4: gaps give no 0.05 m numbers | NIT | **fixed** | Both gaps carry the 0.05 m row; every number reproduces on `455f0b3a` |
| P5: the air fill's kg is nominal at room-temperature density | NIT | **fixed** | The gap says the kg is nominal at 1.2 kg/m³. Its quoted hot-air range carries my round-1 error (DP1) |
| P6: "2.6x" names no quantity | NIT | **fixed** | "19x the cells, 2.43x the mass, 2.65x the heat lost": 136/7 = 19.4, 81.6/33.6 = 2.43, 81.84/30.94 = 2.645. O250's own "2.6×" stays, as a decision record does |

Shared physics content I checked, status left to its lenses: Architecture A-B1 / Wire W3's §5.4 equation. Its signs
are right: from the invariant Δcells + Δpool = inputs + Δair_fill, `air_fill` belongs on the inputs side and
Δ(debris pool) in storage, as written. `subcell_solids.md` §7.2 ("remaining mass and heat go to the debris pool")
matches `booked`.

## New findings

### NIT DP1. Both air-fill gap files (and the generated `docs/known_gaps.md`): "air at 542–1,065 °C holds 0.43–0.27 kg/m³"

The upper end is 0.26 kg/m³ (0.2638 ideal gas at 1 atm; 0.2629 scaled from the table's 1.2 at 20 °C). My round-1
error, copied in by the fold. Failure scenario: a reader checking the nominal-mass overstatement gets 4.4× where it is
4.6×; small, but a number in a gap should reproduce. Fix (*verified* by the arithmetic in this report): "0.43–0.26".

### NIT DP2. `docs/known_gaps/an-imagined-object-enters-the-books-on-no-input-line.md`: the measurement lacks its scene, and "1.9% of the world's heat" is of a post-fire world; the hot-air case is cheap to measure

Round 1's 4.40 MJ came from the determinism scene after a 500 kW fire for 150 s, the crate imagined at (2.2, 1.2, 0),
and 1.9% is of that world's 2.3e8 J. The gap says only "imagined at ambient ... (1.9% of the world's heat)"; without
the fire the same world holds about 1.6e8 J and the share would be 2.8%. Failure scenario: someone re-measures on the
cold scene, gets 2.8%, and concludes the gap's number is wrong.

The gap also says "The hot-air case is not measured." I measured it (`physprobe/hot.py`, *verified*): after the same
150 s fire, a 0.4 m wood cube imagined on top of the burning crate at (1.2, 1.2, 0.6) lands on air up to 52 °C (mean
30 °C) at 0.2 m and 122 °C (mean 33 °C) at 0.1 m, adding 38.40 kg and 1.98 MJ / 2.14 MJ, against 1.31 MJ for the same
cube at 20 °C: 0.68 and 0.84 MJ from no source. The numbers differ across spacings because the hot air layer next to a
hot solid is thinner than a 0.2 m cell. Fix (*unverified* as wording): name the scene and position, and either carry
these numbers or keep "not measured" (it is honest as is).

### NIT DP3. `debris.py` docstring and the imagine gap's scope: the planned admin `set_material` is a third material path, unbooked

`boundaries.md` §6.1 lists admin `set_material` as a host command, and `tile_and_client.md` §3 names it beside
`imagine` as a Phase 1 path that changes cells. It is not built. When it is, a solid→air `set_material` deletes mass
and heat on no line, the exact thing world_model §2 ("Mass is never silently deleted") forbids, and air→solid adds them
as an imagine does. Neither the new gap nor the docstring mentions it. Failure scenario: the host step that builds
`set_material` writes cells through `paint`, the ledger property never runs it, and mass leaves the books with nothing
red. Fix (*unverified*): a one-line trigger in the gap ("and admin `set_material`, when built"), or a backlog row whose
trigger is that host command.

### BLOCKER DP4. `simcore/core/debris.py::DebrisPool.__post_init__` and `AirFill.__post_init__`: J must be non-negative, but the pool books ρc·T·V above 0 °C, so any destruction below 0 °C now raises out of `Simulation.step`

The fold's validators (round 1, Wire W7) refuse a negative J. `booked` books J relative to 0 °C, a bookkeeping origin
(`heat.heat_energy_j`'s reference), not a physical floor, so a solid destroyed below 0 °C books negative J, legitimately.
The scene format accepts it: `scene.py` reads `ambient_c` as `Real(lo=-273.15, lo_open=True, hi=MAX_AMBIENT_C)`.

Measured (`physprobe/cold.py`, *verified*): `dataclasses.replace(SCENE, ambient_c=-20.0)` at 0.2 m, the whole strike on
the crate: `sim.step` raises `ValueError: a debris pool is one finite, non-negative float of kg and of J per material id`,
and the tick never advances (still 1). On `dfc76eea` it booked: `DebrisPool` and `AirFill` had no `__post_init__` there (read from the diff, not run). Failure scenario: a winter or cold-storage
scene, a legal document today, and the first strike or fire that destroys a cell raises from `Simulation.step` on every
retry; the world is wedged at that tick. No test runs a world below 0 °C, so nothing is red. It is wrong on the shipped
path (charter: BLOCKER), and the fold introduced it.

Fix (*verified*): keep kg finite, float and non-negative, and hold J to finite floats only (pool and air fill). With that
change in my export, the cold strike succeeds and books pool J = −4.4064e6 (= −1.02e6 × 20 × 0.216) and air fill
J = −5,209.92; `tests/test_debris.py` and `tests/test_destroyed_mass.py` pass (24 passed, 1 skipped); file restored and
compared clean. The refusal case "negative" in `test_a_pool_that_cant_be_one_is_refused` tests kg, so it stands; a test
of a destruction below 0 °C would be the reproducing test.

## Checked, no finding

- The fold changes no booking arithmetic; the 0.05 m tier reproduces round 1's numbers bit for bit.
- `MaterialGrid.debris` now requires `air_fill` too. `destroy` reads `self._debris` directly under
  `_require_edit(..., "debris_pool", "air_fill")`, so no law's read changes; `test_laws` passes.
- `test_determinism.digest` hashing `repr(g.debris)`: `repr` of a float tuple is exact (shortest round-trip), so it
  hashes the pool's bits.
- `checked` compares row counts only; ids beyond the table cannot occur, since `booked` indexes `rho_cp` by material id.
