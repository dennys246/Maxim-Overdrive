# Delta 1, Physics and resolution: the fold 510c65b9..778fa66a

Reader: Physics and resolution. Tree: a `git archive` of 778fa66a at `<scratchpad>/del-physics`. `simcore` imports from it (checked). Probes are in `<scratchpad>/del-physics/probe/`: d1 (numbers, ledgers, who destroys), d2
and d3 (when the fire loses mass), and `plant.py` (a pytest plugin that books destroyed cells per cell or at the
region's mean).

## Status of my round-1 findings

| Finding | Status | Read from the tree |
|---|---|---|
| P1 partial strike | fixed | `PARTIAL` (1 MJ, σ 0.2 m) is a case in both gates. It takes 7/27 cells at 0.2 m and 56/216 at 0.1 m. Planted region-mean heat booking: the two partial heat cases stay XFAIL and every other case XPASSes. The rim precondition I proposed was not added (see D1) |
| P2 thermal path ungated | fixed for mass; heat half open | The `fire` case of `test_destroying_keeps_the_mass_on_the_books` destroys through `damage.thermal` alone (traced: no `loads` requests) and is red at both spacings. The heat gate still covers strikes only. Nothing in the fold, the heat gap or the roadmap row says the thermal path's heat is ungated. Answer it in writing: defer it to the mass ledger step, which adds a fire case to the heat gate |
| P3 mass gate at 0.2 m only | fixed | Parametrized over 0.2 and 0.1 m, all three causes |
| P4 REL argued, not derived | fixed | The comment cites world_model §4 and the measured 1.6e-16. NIT D2 covers the citation's scope |
| P5 0 °C reference hides severity | fixed | The heat reason, the gap and `_booked_j` state the 0 °C reference and the 29.96 / 4.40 MJ split. Re-measured below |
| P6 1.2 MJ comment | fixed | Gone |
| P7 isolation precondition | fixed | `np.array_equal` on `temperature` across the strike's tick raises RuntimeError. It holds at both spacings for both strikes |
| P8 single-ratio spread | fixed | The gap says 2.4× at 180 s, 1.6× at 150 s, nothing by 120 s, and that the owning gate holds until 6.1b |

## What I measured (all match the fold's numbers)

- Mass. Total solid is 8,769.6 kg. The whole strike loses 129.600 kg (27 cells at 0.2 m, 216 at 0.1 m). The partial
  strike loses 33.600 kg at both spacings (7 × 4.8 and 56 × 0.6 kg). Fire, 180 s: 33.6 kg at 0.2 m, 81.6 kg at 0.1 m. No wall cell is destroyed in any case. An exact
  per-cell mass ledger closes every case to 0.
- When the fire loses mass (d3, every 0.5 s step). At 0.2 m it loses 7 cells at once, at 121.5 s. At 0.1 m it loses
  33.6 kg at 120.5 s, 38.4 at 126.5 s, 52.8 at 132 s and 81.6 at 167 s. So "1.6× at 150 s" (52.8 / 33.6 = 1.57),
  "2.4× at 180 s" (2.43) and "nothing by 120 s" all hold. The last holds by 0.5 s.
- Heat, after the 60 s fire. The fire added 30.0000 MJ. The whole strike loses 34.3645 MJ at 0.2 m and 34.3644 MJ at
  0.1 m: 29.963 MJ above 20 °C plus 4.401 MJ at 20 °C. The partial strike loses 15.8574 MJ at 0.2 m and 16.0369 MJ at
  0.1 m. - Ledgers. The exact per-cell heat booking closes to 0 to 1.6e-16. A region-mean booking is off by 1.6e-16 on the
  whole strike and by 3.7e-2 (0.2 m) and 3.8e-2 (0.1 m) on the partial one.
- Gate plants through the real test functions. With exact per-cell mass and heat bookings, all 10 cases are strict
  XPASS (the fold's claim holds). With a region-mean heat booking (exact mass), 8 are XPASS and the 2 partial heat
  cases stay XFAIL. Unplanted, `--runxfail` reproduces every kg figure above.
- The fire case. Over its 180 s, only `ThermalLaw.step` produced `Destroy` requests (both wrapped;
  no other `Destroy` in `src/`). There is about 58 s of margin past the first loss at either
  spacing. If a later law (6.0b's burning rate) pushes the first loss past 180 s, `_require_destroyed` raises
  RuntimeError, which `raises=AssertionError` reports as a failure.
- O226 and the gaps. B4 (no fines in the gas; an inert debris pool with mass, enthalpy and fragment size) is quoted
  correctly. "Becomes air at air's heat capacity" matches `MaterialGrid.destroy`. "`damage/thermal.py` thresholds
  cell-mean temperatures" matches `ThermalLaw.step`.

## New findings

### D1 SHOULD-FIX: `tests/test_destroyed_mass.py::_require_destroyed`, the partial cases don't require a rim

The comment says the partial strike leaves a rim, so a region-mean ledger can't pass. Nothing checks that. `_require_destroyed` refuses only no loss or a
gain. Failure scenario: 6.0b changes `damage/` (its plan does), and a 1 MJ strike then takes the whole crate. The
partial case silently becomes a second whole case, and a region-mean heat booking flips every heat case green. P1's hole returns
silently. Fix: for `partial` (and `fire`), require that at least one crate
cell was destroyed and not all. Today that is 7/27 and 56/216 for the strike, and 7/27 and 136/216 for the fire, so
the precondition holds now (*verified*, d1). Raise RuntimeError otherwise, as the other preconditions do.

### D2 NIT: `tests/test_destroyed_mass.py::REL`, the citation's scope

§4's bar is for energy, relative to the tile's total, per substep. The comment applies it as "a ledger's" bar to mass
too, and the fire case checks it once at the end of a 360-step run rather than per substep. The bar is reachable
(measured 0 for mass, 1.6e-16 for heat), so nothing fails. But the comment should say that the mass bar borrows §4's
energy tolerance, or the mass ledger step's brief should set its own.

### D3 NIT: `docs/known_gaps/destroyed-solid-mass-leaves-the-books.md`, "nothing is lost by 120 s"

True, but by 0.5 s (first loss 120.5 s at 0.1 m, 121.5 s at 0.2 m). "First loss at about 121 s at both spacings" is safer.

No BLOCKER.
