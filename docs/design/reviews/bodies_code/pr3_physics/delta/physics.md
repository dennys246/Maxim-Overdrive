# Physics and resolution, delta round: 5b PR (3a) fold, 5bbb6b2c..a581d600

## What I read and ran

Read: BRIEF.md, commit.txt, the fold diff's physics-relevant hunks, my round-1 report, `fold.md`'s Physics and
Executor tables, O263 (R4 especially), O266 R1. From the tree: `body/spec.py` (`MIN_STEP_MM` and its check),
`walk.py::step_of`, `::footfall`, `::footfalls`, `::pruned`, `needs/registry.py` (the `linear` step), `needs/run.py`
(period handling), `tests/test_need_run.py` (`STEP_ERROR_G` and its three uses), `tests/test_need_laws.py`, the crate
gate's reason in `tests/test_cross_tier.py`, the two Known gaps (`burial-near-a-cell-face-depends-on-the-grid`,
`late-in-a-burn-the-coarsest-rig-lags`), the burnt-fuel gap, and B28.

Ran in `work-physics/` (`simcore` resolved to the copy):
- `test_need_run`, `test_need_laws`, `test_body_spec`, `test_walk`, `test_rest_cross_grid`: 150 passed, 11 skipped
  (the 0.05 m tier, not set).
- Measured the `linear` law's real error against the new bars, with exact rationals: six steps to 9.4 g are 9.6 ε from
  the decimal value, 8.0 ε from `float(9.4)`, against a bar of 36 ε. The joiner cases (lived 1, 2, 10) are 0 ε from
  their float references and 0.96, 1.92, 1.6 ε from the exact decimal, against 12 ε.
- `footfalls` at strides 2 and 3 over 1,200 targets: the squared distance to the target fell at every footfall in
  every walk, so the 2 mm minimum terminates by strict descent, not by the raise.
- Plant: `MIN_STEP_MM = 1`. `test_body_spec.py::test_a_step_below_two_millimetres_is_refused_since_a_diagonal_one_walks_nowhere`
  went red, 48 others stayed green. Restored, `cmp`-checked against `tree/`.

I did not re-run the crate scenario. The gap's new numbers are my round-1 measurements, and I checked them against my
report.

## Status of round-1 findings (Physics and resolution)

| id | status | reason |
|---|---|---|
| B1: a 1 mm stride never ends on a diagonal | fixed | The loader refuses `step_mm < 2` (`spec.py`, guarded: the plant went red). `footfalls` raises instead of looping. At stride ≥ 2 the major component moves ≥ 1 mm (2·10⁶ // 1,414,213 = 1), and I measured strict descent. bodies.md states it. |
| SF-1: the crate gate past 500 s measures the burnt-fuel gap | fixed | The reason and the gap now name both regimes, give the sphere-empty times (500 s, 610 s, which match my counts), assign the 0.5 times to the burnt-fuel gap, say a burnt-fuel fix may flip the gate without closing the lag, and give onset as 8.2% on `kindle`. The gap says "no gate holds" the 0.5 numbers. I accept that: their cause is the burnt-fuel gap, which has its own strict gate. |
| SF-2: burial near a cell face depends on the grid | fixed, as ruled | The gap exists with the four measured cases, B28 is the root fix, and the B28 row exists. I accept the gate `none` under O263 R4: tests stay outside the band, which is the outcome margin CLAUDE.md asks for. My round-1 suggestion of an in-band test was dropped by that ruling. |
| N1: the first and last legs aren't checked by `clear` | fixed, by narrowing (accepted) | `pruned`'s docstring and O266 R1 now say the first and last legs are the motion step's, which re-checks each footfall and replans. That matches the code. |
| N2: float floor division; any refusal counts | fixed; second half rejected (accepted) | The cell now comes from `whole_micrometres`. The reason for the rejection holds: the gap is a strike landing on the region, so any refusal closes it. |
| N3: the `linear` law's bars are round numbers | fixed | `STEP_ERROR_G` is derived per step and scaled by step count. The measured errors sit at a quarter of the bar or less. One inconsistency is left (new NIT 1). |
| N4: the gap's `ignite`-era claims read as current | open | Onset is now marked as `ignite`'s. The gap's opening sentence still says "crate integrity 0.550 at 0.2 m vs 0.370 at 0.1 m after 900 s" with no era. On `kindle` it is 0.4663 vs 0.6296, the opposite sign. |

## New findings

BLOCKER 0, SHOULD-FIX 0, NIT 2.

### NIT 1: two of the three `STEP_ERROR_G` bars leave out the reference value's own rounding, which the third counts

`tests/test_need_run.py::test_a_joined_body_s_store_drains_in_the_needs_table` (`abs=6 * STEP_ERROR_G`, against the
literal 9.4) and `tests/test_need_laws.py::test_the_linear_law_drains_at_its_rate_and_stops_at_empty`
(`abs=6 * EPS`, "STEP_ERROR_G once", against 9.9).

`test_a_body_is_charged_only_the_ticks_it_lived_of_its_first_period` adds one more `STEP_ERROR_G` for "the bar's own".
That is right: the comparison value is itself a rounded float, off its decimal by up to half an ulp of 10 g (4 ε). The
other two don't add it, so as derived they bound the error against the decimal value and then compare against a float.

The worst case the comment's own derivation allows for the one-step test is 6 ε (step) + 4 ε (reference) > 6 ε. So the
bar isn't the derivation's bound, even though the measured error passes with room (about 0 ε for one step, 8 ε of 36
for six). The per-step accounting in the comment also adds an error in seconds to errors in grams ("half an ulp of 1 s,
0.1 g and 10 g"). The dominant term is 4 ε from the subtraction; the period's error enters only times the rate (0.05 ε).
It is conservative, but not the stated derivation.

Failure scenario: a later change that legitimately moves the reference (a 9.95 g probe value, say) can turn one test
red while the law is within its derived per-step error. Then someone widens the bar by hand, which is exactly what the
derived-bar rule exists to prevent.

Fix (*unverified*): add the reference term in both (`7 * STEP_ERROR_G` and `2 * STEP_ERROR_G`, matching the joiner
test), and word the comment in grams: the subtraction's 4 ε, plus rate times the period's error.

### NIT 2: the crate gate's reason and the gap still state the mechanism over the whole burn

`tests/test_cross_tier.py::test_the_crate_is_badly_burned_at_the_same_time_at_every_rig`'s reason, and the gap's
title and first sentence: "the coarsest rig lags in the burn, because a coarse cell degrades as one block".

The fold's own text now says that past about 500 to 610 s the two grids are in another gap's regime, where the coarse
grid leads at 0.5. So "lags in the burn" holds only for the gated 0.7 crossing.

This folds with N4's remaining sentence. Restrict the first sentence to the 0.7 crossing and mark the 900 s figures as
`ignite`'s.

## Checked and found sound

- The 2 mm minimum is computed per posture from the one tick every rig shares, so it is rig-independent. Its refusal
  names `speed_m_s` with `OUT_OF_RANGE`. `test_a_two_millimetre_stride_reaches_any_target...` covers axis, diagonal,
  off-axis and tiny targets.
- The burial gap's table matches my round-1 measurements. Its `closes_at` names B28, which exists. The generated index
  carries both gaps.
- The new gate reason's crossing times sit before each grid's sphere-empty time (483.5 < 500 s, 559.5 < 610 s), as the
  text claims.
- The `linear` law reads no cell field, so the cross-grid exemption still holds.
