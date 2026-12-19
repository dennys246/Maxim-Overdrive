# Round 1, Physics and resolution: 510c65b9 (phase1/destroy-mass)

Reader: Physics and resolution. Tree: a `git archive` of 510c65b9 at `<scratchpad>/rev-physics`; `simcore` imported
from the export (checked). Probe scripts are in `<scratchpad>/physrev/` (m1 to m4).

## What I checked and measured

- `tests/test_destroyed_mass.py`: 3 xfailed (strict). With `--runxfail`: mass "129.600 kg left the books" (the
  explicit example, energy 1e9 J, sigma 0.2 m); heat "34.36 of 186.81 MJ lost" at 0.2 and at 0.1 m.
- Definitions. Mass is solid cells × density × cell volume, from the published frame, with air excluded. That matches
  world_model §2 (no gas in cells). Heat is `heat.heat_energy_j`, Σ ρc_p·V·(T − 0 °C) over every cell, air included.
  That is right, because air cells conduct and so hold heat in the grid. `MaterialGrid.destroy` sets only
  `material` and `integrity`, so the cell keeps its temperature at air's ρc_p. The record's mechanism is right.
- Scenario (m1). At 0.2 / 0.1 / 0.05 m the strike tick has `report.physics == False`, and the temperature array is
  bit-identical across that tick. The only laws are heat and thermal (per substep) and loads (per record), so nothing
  else moves heat. The max strike destroys every crate cell at each spacing: 27 / 216 / 1728 cells. The crate is
  still whole at 60 s (no thermal losses yet; Tmax 278 / 281 / 280 °C).
- The numbers in the reasons and records are true. 129.6 kg is lost at 0.2 and 0.1 m (and at 0.05 m). Heat lost:
  34.3645 / 34.3644 / 34.3645 MJ of 186.8125 MJ. Fire alone, 180 s: 33.6 kg at 0.2 m and 81.6 kg at 0.1 m (m4).
  The ratio is 2.43×.
- Achievable but discriminating (m1). A correct per-cell ledger (mass ρ·V per destroyed cell; heat (ρc_p,solid −
  ρc_p,air)·V·T per destroyed cell) closes both books to 0 to 1.6e-16 relative at all three spacings. A ledger that
  books the solid's full heat and forgets what the air cell keeps misses by 2.18e-4, so the gate catches it.
- O226's physics claims: B4 refuses fines in the gas and proposes an inert debris pool with mass, enthalpy and
  fragment size, and says that pool would close the heat gap. That matches `reviews/world_model/physics.md` B4. B4
  is named open in O203: correct. "No zone, fines species or mass ledger in `src/`": grep agrees. Topology destroys
  for both requesters (`loads`, `thermal`): correct.

## Findings

### P1 SHOULD-FIX: `tests/test_destroyed_mass.py::test_a_strike_keeps_the_heat_it_destroys_on_the_books` can't tell a per-cell heat ledger from a region-mean one

The gate destroys the whole crate, and the crate is one material. So Σ T_i over the destroyed cells equals N × the
region's mean T. A ledger that books destroyed heat at the region's (or the target's) mean temperature passes the
gate. That is the "decide on a mean" pattern world_model §3 forbids. On a partial strike the same ledger is wrong
by percent (m2, after the 60 s fire):

| dx | strike | destroyed | per-cell ledger | region-mean-T ledger |
|---|---|---|---|---|
| 0.2 | 1e9 J | 27/27 | 1.6e-16 | 1.6e-16 |
| 0.2 | 1e6 J, σ 0.2 | 7/27 | 1.6e-16 | **3.7e-2** |
| 0.1 | 3e6 J | 184/216 | 0 | **2.4e-2** |
| 0.1 | 1e6 J | 56/216 | 1.6e-16 | **3.8e-2** |

Failure scenario: the mass-ledger step books "the target's mean temperature × destroyed volume" and both gates flip
green, while every partial strike on a hot object creates or destroys heat at the percent level.

Fix: add a partial strike (1 MJ, σ 0.2 m, which takes 7/27 and 56/216 cells) next to the max strike. For that case,
the "left part of the crate standing" precondition becomes "destroyed at least one cell and not all". *Verified*
(m2) that the case separates the two ledgers at both spacings and that a correct ledger meets 1e-12.

### P2 SHOULD-FIX: both gates exercise only the strike path; thermal destruction is never gated

Both gates destroy through `damage.loads`. Thermal destruction (`damage.thermal` → `Destroy` → Topology) loses
mass the same way: 33.6 kg at 0.2 m and 81.6 kg at 0.1 m over the 180 s fire (measured). Failure scenario: a ledger
fed from `LoadsLaw.step`'s `LoadEffect`s, not from Topology's destroy, flips both gates while every fire still
deletes mass and heat. The gap record says the loss happens for both requesters, but only one has a gate.

Fix: a mass gate over the 180 s fire run: solid + booked mass is constant at every physics tick. For heat on that
path, compare the books on the substep where thermal destroys a cell (heat law excluded), or gate the ledger's
entry against the destroyed cells' ρc_p·V·T. *Unverified* (it needs the ledger in order to go green).

### P3 SHOULD-FIX: `tests/test_destroyed_mass.py::test_a_strike_keeps_the_mass_it_destroys_on_the_books` runs only at 0.2 m, but its reason claims 0.1 m

The xfail reason says the crate "loses all 129.6 kg at 0.2 and 0.1 m". The test is fixed at `dx_m=0.2`. The 0.1 m
figure is true (m1, m3), but nothing gates it. A ledger that miscounts at 0.1 m (216 cells of 0.6 kg each; a
per-cell volume taken from the wrong grid, say) would flip this gate green. At 0.1 m the strike also takes wall
cells. For example (5e8 J, σ 1.0 m) loses 139.2 kg, 9.6 kg of it concrete (m3), which is a case worth having.

Fix: parametrize over [0.2, 0.1], as the heat gate does. If 100 Hypothesis examples at 0.1 m cost too much, run the
explicit example at both spacings. *Unverified* for cost.

### P4 SHOULD-FIX: `tests/test_destroyed_mass.py::REL` (1e-12) is argued, not derived, and the argument as written doesn't hold

CLAUDE.md requires a bar written from now on to be derived from its source's error. The comment says the books agree
"to f64 rounding over the grid's terms" and that 1e-12 "leaves headroom over that". The textbook bound for a sum of
N positive terms is γ_N ≈ N·u. That is 2.0e-12 at 0.1 m (18,000 cells) and 1.6e-11 at 0.05 m (144,000 cells),
above the bar, so the stated reason doesn't support the number. What actually holds is NumPy's pairwise summation,
≈ u·(128 + log₂N) ≈ 1.6e-14, and measured errors of 0 to 1.6e-16 (m1, m2). The design already has an owner for this
number: world_model §4, "the ledger's tolerance is relative … changes close to 1e-12 of the tile's total energy, per
substep". Fix: cite §4 as the bar's source. If a derivation is wanted, state the pairwise bound and the cell count
it is evaluated at. *Verified* that the bar is achievable (1.6e-16 at most, measured at 0.2, 0.1 and 0.05 m).

### P5 SHOULD-FIX: `docs/known_gaps/destroying-a-cell-removes-its-heat.md` and the heat gate's reason understate the loss through their reference

"34.36 of 186.81 MJ above 0 °C" reads as an 18% loss. Of that 186.81 MJ, 156.8 MJ is the whole scene's 20 °C
starting state measured from 0 °C. Measured from the scene's 20 °C start, the strike removes **29.96 of the 30.00 MJ
the fire put in** (99.9%) at both spacings (m1). Using 0 °C as the reference is sound for the conservation check:
any fixed reference works if the ledger books enthalpy at the same one. But the number the record quotes depends
on that reference and hides the severity. Fix: add the reference-independent figure. Also state in the record or
the roadmap row that the ledger's enthalpy is booked at `heat_energy_j`'s reference (0 °C), so a debris pool that
books "above ambient" doesn't fail the gate for a bookkeeping reason. *Verified* numbers (m1).

### P6 NIT: `tests/test_destroyed_mass.py` (the comment above `REL`)

"Its heat at 100 °C is about 1.2 MJ" is wrong: 0.008 m³ × 600 kg/m³ × 1700 J/(kg·K) × 100 K = 0.82 MJ. The
1.2 MJ figure is the heat at 150 °C. *Verified* by arithmetic against `data/materials/core.yaml`.

### P7 NIT: `tests/test_destroyed_mass.py::test_a_strike_keeps_the_heat_it_destroys_on_the_books`, the isolation precondition

`report.physics` stands in for "only the strike moves heat on its tick". A future per-tick or per-record law that
writes temperature (O195's per-tick laws are planned) would pass this precondition. Checking that the temperature
array is unchanged across the tick is the direct test. It holds today (m1). *Verified* that the stronger check
passes now.

### P8 NIT: `docs/known_gaps/destroyed-solid-mass-leaves-the-books.md`, the second finding

The record hands the 2.4× cross-grid spread to `fires-diverge-across-rigs-mid-burn-so-fire-outcomes-don-t`. That
gap does cover the same scenario and cause. But its `closes_at` deletes its gate at 6.1b rather than flipping it,
so after 6.1b nothing gates destroyed-mass agreement across grids. Also, "2.4×" is a single-time ratio of a step
function. At 0.2 m the 180 s loss is 7 coarse cells. At 150 s the losses are 33.6 vs 52.8 kg (1.6×), and at 120 s
nothing is lost at either spacing (m4). Quote the time series or "1.6× at 150 s, 2.4× at 180 s", not one ratio.
*Verified* numbers (m4).

## Not findings

Everything listed under "What I checked and measured" holds.
