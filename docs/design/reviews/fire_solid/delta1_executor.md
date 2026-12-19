## Executor: delta round 1 on the amendment at 4f9dfe0b (diff 82452e6..4f9dfe0b)

I read the whole diff (`fire_solid.md`, the plans `6_0b_fuel_objects.md`, `6_1_solid.md` and `9_save_v0.md`,
`checklists.md`, `subcell_solids.md`, `roadmap.md`, and O215–O220), the amendment's fold table, and my prior round
(`status_executor.md`). I did not use the table's "Where" column as evidence. In the code at 4f9dfe0b I checked the
claims the diff and its records make: `applier.apply` and `_check_region` (l. 80–125: every act except `imagine` goes
through `_check_region`), `bridge.region_parts` (l. 222–231), `frames.Frame.reading` (l. 154–161), `tick_digest.combine`
(l. 94–100: it hashes each member's name, dtype and shape even when the member has no rows, so O219's premise holds),
`simulation._run` (l. 313–338: records, then physics, in one window, so O216's premise holds) and `chemistry.py`
(l. 66–74, n in [0, 10]). For the `kindle` target rules I read `tile_and_client.md` §3.2 and `torch_pilot.md` §3. I
reran the author's §4.2 measurement in plain Python against a 60-digit `decimal` reference (`n1.py`, `n1b.py`,
`power.py`). I also computed, by quadrature, how far centre sampling is from the exact strip mean under a quadratic
heater (`heater.py`). Scripts and outputs are in `_durable/fire_solid_delta1/delta_executor/`. I ran no FDS and no
solver: neither exists yet.

**Author's measurements, checked:**
- **The log1p form is accurate.** Its worst relative error was 8.7×10⁻¹⁶ against the reference. I ran ρ = 1180, 3.7
  and 10⁻³; kΔt = 0.01, 10⁻⁶ and 0.3; n = 0, 0.5, 1 ± 10⁻¹², 1, 1 + 10⁻¹⁴, 1.5, 2 and 10. This confirms the header's
  1.4×10⁻¹⁵ bound.
- **The power form is as the header says.** At 1 + 10⁻¹⁴ and kΔt = 0.01 it is off by 1.0×10⁻² relative.
- **One defect the header doesn't show:** past depletion and at ρ = 0, the log1p form raises (New finding 2).

### Status table

| Id | Status | Evidence |
|---|---|---|
| EX-B4 | **open** | Half answered. `fire_solid.md` §6 l. 431 now runs the gradient "along the strips' length", the axis my prior round asked to have pinned. With that, an indexing or area-transfer error moves strips onto a different flux, so the row can fail on them. What still fails: the row and `6_1_solid.md` item 7 (l. 35–36: "so indexing, area transfer and centre sampling each turn it red") claim centre sampling is caught, and it is not. Centre sampling differs from the exact strip mean only by the profile's curvature times ℓ²/12. For a quadratic 25 → 50 kW/m² profile over 0.3 m I measured that at ≤ 3.7×10⁻⁴ relative at ℓ = 0.02 m and ≤ 9×10⁻⁵ at 0.01 m (`heater.py`, both curvature signs). A thick-solid t_ig ∝ (q − q_c)⁻² amplifies this 3–5× for q_c = 10–15 kW/m², so t_ig moves about 0.2% at most, against a max(1 s, 5%) bar. A builder who replaces exact averaging with centre sampling keeps the gate green. A test that cannot fail on a failure it names is the original defect. A secondary gap: "quadratic 25 → 50" doesn't fix the curvature's sign. With q = 50 − 25(1 − x/L)², the gradient is zero at the hot end, where the front starts. My rough independent-segment estimate puts an off-by-one strip shift there at about 2% in t_ig between ℓ and ℓ/2, under the 5% bar. That estimate is unverified: it isn't a solver run. |
| EX-B5 | fixed | O215 and §2 (l. 125–127, table l. 136 and l. 140) refuse an act or a reading on an object-only region with `object_only_region`, and widening waits for S3. In the code every act but `imagine` passes `_check_region` before it is applied (`applier.py` l. 88–90), so a `strike` on a plank is refused before `damage/strike.py` runs. The floor-crater scenario is closed. Only 6.1b's `kindle` is exempt (§2 l. 125–126, `torch_pilot.md` TP1). 5b's interim sphere `kindle` falls under the rule. `6_0b_fuel_objects.md` item 2 requires "a test per act and per reading", so a 5b `kindle` whose derived target is an object-only region must be refused under test. `region_parts` is listed in 6.0b's files (`sem/bridge.py`). Today it builds sensors for every quantity regardless (l. 227), so the change is real work, and 6.0b carries it. `subcell_solids.md` §12's S0 row and checklist S3 agree. |
| Executor 1 (linear heater can't catch centre sampling) | **open** | The profile is now quadratic, but the quadrature above shows a quadratic over 0.3 m can't expose centre sampling at 2 cm strips under the stated bar. The added text in `6_1_solid.md` item 7 now asserts the false claim outright. Failure scenario: centre sampling is substituted for the exact average, and the gate passes. Proposed fix (unverified): take "centre sampling" off this row's failure list and catch it with a direct test of the per-segment average against ∫q over the strip, on a profile with structure at the strip's scale. Or give the row a profile whose centre-versus-mean error, computed before the run, exceeds its bar. |
| Executor 2 (nodes halved has no bar) | fixed | §6 l. 426 now reads "within a bar derived before the run". `6_1_solid.md` item 7 (l. 37–40) lists "the nodes-halved bar §6 leaves unset" among the bars to derive from the scheme's error before measurement. |
| Executor 3 (step 9 doesn't cite §5.5) | fixed | `9_save_v0.md` item 4 now carries the fuel store as §5.5 says it: tables and counter, `contact` rebuilt, name maps, the offset, node-count and node-rule checks, and conservation "never 'sums to the recipe's mass'", with each refusal tested. `checklists.md` "Step 9, save v0" (heading at l. 503; bullet at l. 513) carries the same. |
| Executor 4 (n = 1 divides by zero) | fixed | §4.2 l. 211 gives the log1p form with an explicit ρ·e^(−kΔt) at n = 1. I reran it as accurate to 8.7×10⁻¹⁶ (above). §6's rates row and `6_1_solid.md` item 2 add n = 1 and 1 ± 10⁻¹² to the test. The power form raises at n = 1, so the test can fail. The new form has its own defect past depletion: New finding 2. |

### New findings

1. **BLOCKER, `fire_solid.md::§6` "Flame path" row (l. 432) and `6_1_solid.md` item 4: "convection left on" cannot
   turn the gate red.**
   - The row runs "losses off". Item 4 calls it a gate, "red with convection left on while flaming or with the flux
     put at the surface".
   - With losses off the convective coefficient is zero (the same "losses off" as the closed-form row at l. 421). A
     build that leaves h·(T − T∞) on while flaming adds zero, so the test passes either way.
   - The convection half of O220's "Why" ("convection left on … would be fitted away into q''_fl") therefore has no
     test that can fail.
   - The row also states no bar. This is Executor 2's defect again, in a row the amendment added. `6_1_solid.md`
     item 7's list of bars to derive doesn't name it.
   - Superposition needs a linear problem. The row says constant k and c, but it doesn't say the kinetics and
     regression are off, and with them on, a correct solver could fail against the superposed reference.

   *Scenario:* the builder implements "convective loss off while flaming" as a no-op, and the flame-path gate stays
   green. q''_fl is then fitted to the cone data with a convective loss of about h·ΔT still in place, and TP2 reuses
   it on every flaming part. The surface-deposit half can fail: by my estimate the steady surface offset q/(kκ) is
   about 38 K for 20 kW/m² on PMMA (k ≈ 0.2, κ = 2,620 m⁻¹). That estimate is unverified.

   Proposed fix (unverified): either test convection-off-while-flaming separately, with h > 0 and a reference that
   switches it, or drop it from this row's failure list. State the bar, and state inert, no regression.

2. **SHOULD-FIX, `fire_solid.md::§4.2` (l. 211): the log1p form drops the power form's clamp, so it raises past
   depletion and at ρ = 0 when n < 1.**
   - The text keeps "exactly 0 past the depletion time", but ρ·exp(log1p(−(1−n)kΔt·ρ^(n−1))/(1−n)) has no max(0, ·).
   - Measured (`n1.py`):
     - n = 0.5, ρ = 1, kΔt = 3: `math.log1p` raises ValueError, and numpy warns "invalid value in log1p", which is
       an error under the test suite.
     - kΔt = 2 (exactly at depletion): numpy warns "divide by zero".
     - ρ = 0 with n = 0.5 or n = 0: 0^(n−1) raises ZeroDivisionError, and numpy warns "divide by zero in scalar
       power".
     - Unguarded production numpy would give NaN.
   - n = 0 and n = 0.5 are both admitted (`chemistry.py` l. 74).
   - §6's "an n = 0.5 node depletes to exactly 0" catches the first step past depletion. Nothing names the next step
     on a node that is already at 0 and still above T_valid.

   *Scenario:* a hot n = 0.5 component reaches 0. On the following physics step the update computes 0^(−0.5) and the
   step raises, or in production writes NaN into a density the tick digest hashes.

   Proposed fix (verified as arithmetic only, by the reference in `n1.py`): return 0 when ρ = 0 or when
   (1−n)kΔt·ρ^(n−1) ≥ 1, and add a two-steps-past-depletion case to §6's row.

3. **SHOULD-FIX, `6_1_solid.md::Exit test`: the amendment reflowed the bash block into prose, so it cannot run.**
   - At 82452e6 the block was seven lines. At 4f9dfe0b it opens with ```` ```bash set -e test -f
     src/simcore/core/solid.py grep … # ````. Under CommonMark that whole first line is the info string, so the
     block's first command is "the law is in the laws-independent contract .venv/bin/pytest …", which fails
     with command not found.
   - The `#` comments now swallow commands, among them "`MAXIM_OVERDRIVE_ALL_TIERS=1 …`" and the `lint_standards`
     line on its tail.
   - This is a text change the fold table doesn't list, so a reflow script probably touched it.

   *Scenario:* 6.1's builder pastes the exit test. It fails at its first command, or, if retyped by hand, runs
   without the all-tiers solid tests. The step's gate is lost.

   Proposed fix (verified by `git show 82452e6:docs/plans/next_steps/6_1_solid.md`): restore the block as it stood
   at 82452e6.

4. **NIT, `pending` is gone from `fire_solid.md` (O216), but three documents still cite it.**
   - `torch_pilot.md` §3 says "`pending` is excluded, `fire_solid.md` §1.4" (l. 96–97).
   - `subcell_solids.md` §3.1 (l. 91) says "`pending` and the counter are unchanged".
   - `checklists.md` l. 68 says "`fire_solid.md` §1.4's `pending`, the id counter".

   *Scenario:* a builder of 6.1b or S1 looks for a `pending` table to exclude or carry, and finds none. The
   torch_pilot rule should now read as O216 states it ("a `kindle` later in the same tick sees the object").
