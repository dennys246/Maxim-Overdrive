## Executor: delta round 2 on the fold at 865ebe0a (diff e5e884b..865ebe0a)

I read the fold's whole diff: `fire_solid.md`, `6_0b_fuel_objects.md`, `6_1_solid.md`, `sim_core.md` §5.1,
`torch_pilot.md` §3, `subcell_solids.md`, `checklists.md`, `roadmap.md`, and O217 as amended. I also read the
amendment's "Fold of delta round 1" table and my round-1 report (`delta1_executor.md`). I treated the table's "Where"
column as a pointer, never as evidence. I checked the fold's claims about the tree at 865ebe0a:
- `fields.py` l. 87–97: `fuel_pending` is reserved, saved and digested.
- `tests/test_fields.py` l. 65 and l. 84: the two pins.
- `docs/generated/fields.md` l. 18.
- `frames.Frame.reading` and `_region` l. 154–170: one exception type, `ValueError`.
- `imagination._within_world_rules` l. 209–227: a box-footprint test over every `solid` region.
- `data/materials/core.yaml`: concrete k 1.7, ρ 2,400, c 880; steel k 50, ρ 7,850, c 490.

I ran four checks:
- **The skin depths.** 3√(α·1,500 s) gives 104.2 mm for concrete and 418.9 mm for steel, as §3.2 and O217 state.
- **The exit test.** I extracted 6.1's "Exit test" section from its heading to the end of the file at 82452e6 and at
  865ebe0a, then diffed the two. They are identical.
- **§4.2's new clamp rule** (`delta2_executor/clamp.py`, `clampm1.py`, kept in `_durable/fire_solid_delta2/`; outputs quoted below). I checked
  it against a 60-digit `decimal` reference, under `warnings.simplefilter("error")`, as the suite runs.
- **Physics's flame and energy probe.** I reran `_durable/fire_solid_delta1/delta_physics/flame.py` unchanged and it
  reproduced its output: the flame-path row is blind to convection (3.865×10⁻¹² K either way). The energy check gives
  1.000000 correct and 0.880316 with convection left on. A surface deposit gives 25.5 K on the row.

No solver exists, so nothing here was run on the shipped path.

### Status table

| Id | Status | Evidence |
|---|---|---|
| EX-B4 (with Executor 1: the heater can't catch centre sampling) | **deferred** (trigger: 6.1's code, `6_1_solid.md` item 7) | The false claim is gone from the design. `fire_solid.md` §6 l. 428 now lists "indexing, area transfer; centre sampling only on the profile 6.1 picks for it", and its bar is "from segment quantisation", no longer max(1 s, 5%). The deferral is real, because the plan carries the item. `6_1_solid.md` item 7 (l. 41–46) states my measured ℓ²/12 finding: 0.04% for a 0.3 m quadratic, which matches my 3.7×10⁻⁴. It gives two concrete tests, either of which can fail on centre sampling: a profile whose centre error, computed before the run, exceeds the bar, or a direct test of each segment's average against ∫q. It adds a remainder segment and an index permutation, and names the bar's source (ℓ·\|dt_ig/dx\|, NF-D3). Item 7 l. 50 puts the heater bar on the derive-before-measurement list, or on B30. The residual is NIT 4 below. |
| P-B3, with my round-1 new 1 (convection left on passes) | **deferred** (trigger: 6.1's code, `6_1_solid.md` item 4) | The row is fixed in the design. §6 l. 429 is now "inert, losses off", against the Beer–Lambert closed form, so superposition holds. Its failure column claims only the surface deposit, and Physics's probe shows that turning red (25.5 K against 3.9×10⁻¹² K). Convection moves to `6_1_solid.md` item 4 (l. 26–30) as a separate energy check: constant h before the flash, then stored gain equal to absorbed input, red with convection left on. I reran Physics's probe: 1.000000 correct, 0.880316 with the defect planted, so the check can fail. Item 7 l. 50 lists the flame-path and energy-check bars to derive. The residual is SHOULD-FIX 3 below: the energy check's conditions are unstated. |
| My round-1 new 2 (log1p NaN past depletion) | **fixed** | `fire_solid.md` §4.2 l. 211–212 gives the result as exactly 0 at ρ = 0 or x ≤ −1. I implemented that rule as a scalar branch with the ρ = 0 test first (`clamp.py`). With warnings as errors, n = 0 at kΔt 0.3 and n = 0.5 at kΔt 0.5 deplete to 0 and stay at 0 for four more steps without raising. Exactly at the depletion time the result is 0.0. The worst relative error against the reference was 8.7×10⁻¹⁶ over n ∈ {0, 0.25, 0.5, 1 ± 10⁻¹², 1.5, 2, 10}, three ρ values and three kΔt values. The test can fail. §6 l. 421 ("n = 0 and 0.5 nodes deplete to exactly 0 and stay there two steps on") and `6_1_solid.md` item 2 (l. 20) carry it. A vectorised `np.where` version, which computes ρ^(n−1) on the zero rows, raises "divide by zero encountered in power", so that test turns it red. See NIT 1 for item 2's wording. |
| My round-1 new 3 (6.1's exit test reflowed) | **fixed** | The exit test is restored. From the `## Exit test` heading to the end of the file, `6_1_solid.md` at 865ebe0a is byte-identical to 82452e6: `diff` gave no output. |
| My round-1 new 4 (`pending` elsewhere) | **fixed** | I grepped for `pending` in `torch_pilot.md`, `subcell_solids.md`, `sim_core.md`, `checklists.md` and `fire_solid.md`, and none of the hits is the fuel table. `torch_pilot.md` §3 l. 98–99 now cites O216, and checklists l. 277 includes an object `imagine`d earlier in the tick, which is O216's rule. `subcell_solids.md` l. 91 cites O216, and `sim_core.md` §5.1 now says "keyed-table rows and the id counter". The code half is carried: `6_0b_fuel_objects.md` item 1 (l. 28–29) retires `fuel_pending` in `fields.py`, its two pins in `tests/test_fields.py` and `generated/fields.md`. I counted two pins, at l. 65 and l. 84, and 6.0b's file list (l. 92–96) names `fields.py`, `tests/` and `docs/generated/fields.md`. 6.0b's start gate holds until then, and the retirement falls inside O219's named digest break, since the reserved table is digested today. |

### New findings

1. **NIT, `6_1_solid.md::item 2` (l. 20): "its argument clamped at −1" contradicts §4.2's "0 at x ≤ −1", and a
   literal clamp raises.**
   - Clamping x to −1 and then evaluating log1p gives log1p(−1). `math.log1p(-1.0)` raises "expected argument value
     > -1". `np.log1p` warns "divide by zero encountered in log1p", which is an error under the suite (`clampm1.py`).
   - *Scenario:* a builder follows item 2's wording rather than §4.2's, and the two-steps-past test goes red. It is
     caught, not silent. The builder must then either branch, as §4.2 says, or silence it with `errstate`, which the
     no-silent-swallow rule forbids.
   - Proposed fix (verified by `clamp.py`): item 2 cites §4.2's branch ("0 at ρ = 0 or x ≤ −1") instead of "clamped".

2. **NIT, `fire_solid.md::§4.2` (l. 211): at n = 0, a subnormal ρ makes ρ^(n−1) overflow before the x ≤ −1 test.**
   - Measured: at ρ = 10⁻³¹⁰ or 5×10⁻³²⁴ with n = 0, Python's `**` raises OverflowError, and numpy's power warns
     "overflow", an error under the suite.
   - Unguarded production numpy gives x = −inf, and so the correct 0. But a zero-rate node (kΔt = 0) gives
     x = 0·inf = NaN, which passes the x ≤ −1 test and writes NaN.
   - Reachability is low and I didn't measure it. A step shrinks ρ by at most about 10⁻¹⁶ (1 + x is at least the
     spacing of doubles near −1), so it takes repeated near-exact depletions. §6's zero-rate positivity test covers
     n = 0.5 and 1.5, not n = 0.
   - Proposed fix (unverified beyond the arithmetic): test depletion as ρ^(1−n) ≤ (1−n)kΔt, the depletion time §4.2
     already writes, so no negative power is taken. Add n = 0 to the zero-rate test.

3. **SHOULD-FIX, `6_1_solid.md::item 4` (l. 27–30): the energy check doesn't state its conditions, and under the
   shipped model a correct build fails it.**
   - "Stored-energy gain equals the absorbed input" after the flash holds only for an inert solid with re-radiation off
     and an insulated back face. That is the configuration Physics's probe ran (`flame.py`: no εσT⁴, no reaction,
     zero-flux back).
   - The shipped model keeps re-radiation while flaming (`fire_solid.md` §4.4 l. 232, "Re-radiation stays"), and an
     active solid has a pyrolysis heat sink. On my rough estimate, at a 600 K surface εσ(T⁴ − T∞⁴) is about
     6 kW/m², against the probe's 40 kW/m² input. That is about 15%, the same size as the 12% the check exists to see.
     The estimate is unverified.
   - *Scenario:* the 6.1 builder runs the check on the shipped configuration and gets less than 1 with a correct
     build. They then "derive" a bar wide enough to pass, and that bar also passes convection left on (0.880). The
     gate stays green on the defect it was added for. This is the defect my round-1 new 1 named, reached by another
     route.
   - Proposed fix (unverified): item 4 states the check as inert, re-radiation off (ε = 0) and back face insulated,
     or books re-radiation and the reaction sink as outputs computed independently of the code under test.

4. **NIT, `fire_solid.md::§6` heater row (l. 428): "indexing" on the failure list, against a bar of about one
   segment's quantisation.**
   - The bar is "about ℓ·|dt_ig/dx|" (item 7). A one-segment index shift moves t_ig by about the same amount, so the
     halved-segment comparison isn't guaranteed to turn red on an off-by-one.
   - This is unverified: it needs a solver. Item 7's index permutation test catches indexing directly, so the gap is in
     the row's claim, not in 6.1's coverage.
   - Proposed fix (unverified): the row credits indexing to the permutation and remainder tests, or 6.1 shows a
     planted off-by-one exceeding the derived bar.

**No open BLOCKER.** Every row I hold is fixed or deferred to a plan item that carries it. SHOULD-FIX 3 is a mechanism
in 6.1's plan text. It doesn't block 6.0b, but the owner should know it before 6.1 starts, because it can reopen
P-B3's defect.
