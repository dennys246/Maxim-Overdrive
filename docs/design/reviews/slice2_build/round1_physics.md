# Slice 2 build, round 1: Physics and resolution

Reader: Physics and resolution lens. Tree: `phase1/slice2` at 23f0bd1 (base `origin/main` f6b2e62). Scope: d44ed7a
(`room.py`), dc9f7a4 (room wiring, alley, config), 8a34f1c (`rack.py`, `los.py`, `fire.py` sight, `sim.py`), and the
commit messages as claims. Experiments ran on an export of 23f0bd1 under the scratchpad, with the worktree's
interpreter. The worktree was not touched apart from this file.

Lane rules applied: `vertical_slice.md` §2 relaxes cross-tier tests and allows gamey constants commented where used;
it keeps the closed-form tests the plan lists. Slice 2's plan §5 adds: the room against its closed form, the plume
"against Heskestad's published correlation (validation, cited)", line of sight, and (review R1) "the books".

Source checked: NIST's CFAST Technical Reference Guide (`cfast_tr.pdf` in `.worktrees/_tools/papers/`), §3.3 to
§3.4, eqs. 3.17 to 3.24, which quote Heskestad's SFPE correlations. The author and the design review (C7) both quoted
the correlation from memory. This document was available locally and neither of them read it.

Counts: 0 BLOCKER, 5 SHOULD-FIX, 4 NIT.

## SHOULD-FIX

**PH1. `room.py::WIDTH` and `plume_excess_k`: the Gaussian uses the half-value radius as if it were the 1/e radius.**
Heskestad's `b_ΔT = 0.12 (T0/T∞)^½ (z − z0)` is the radius where the excess has fallen to *half* the centreline
value. The profile `exp(−(r/σ)²)` needs the 1/e radius, which CFAST TR eq. 3.24 gives as
`σ_ΔT = 0.14 (T0/T∞)^½ (z − z0)`. That is 0.12/√ln2 ≈ 0.144, so the two statements agree with each other. The code
pairs 0.12 with `exp(−(r/b)²)`, so at r = b it reads 1/e (0.37) where the source says 0.5.

Failure scenario, measured: a dumpster at peak (428.5 kW total, D = 0.78 m) with the intake at r = 0.30 m reads a
225.6 K excess. With 0.14 it reads 291.7 K, so the code under-reads by 23%, and the error grows off-axis.
`test_the_excess_falls_off_sideways_as_a_gaussian_of_its_half_width` restates the code's formula (it hardcodes 0.12
and asserts `centre / e`), so it pins the error in place. The commit message's "the half-width's 1/e" claims as
verified a property the source contradicts.

Fix: `WIDTH = 0.14`, cited to CFAST TR eq. 3.24, and a test value taken from that equation, not from the code.
*Verified in part:* with `WIDTH = 0.14`, only that one test goes red (19 of 20 in `test_slice2_room.py` and
`test_slice2_sim_room.py` still pass). The tuned numbers move, so the measured values in dc9f7a4 and 8a34f1c have to
be measured again.

**PH2. The dumpster sits against the wall, but the plume is modelled as a free plume.** (`alley.py::DUMPSTER_MIN_M`,
`DUMPSTER_MAX_M`, `INTAKE_M`; `sim.py::_plume_fire`) The dumpster's contents span y 3.0–3.6 m, and the wall's face is
at y = 3.6 m, so the fire touches the wall. CFAST TR §3.3.2 (after Heskestad) treats a fire against a wall by its
mirror image: double `Q_c`, multiply D by √2, and the plume's axis then lies on the wall, where the intake sits. The
code treats it as an axisymmetric free plume whose axis is 0.3 m from the wall, and reads the intake 0.3 m off that
axis.

Failure scenario, measured: at peak, the mirror image gives an excess of 911 K at the intake (r = 0, before the cap).
The code gives 226 K, about 4× less. The flame-temperature cap would bind under the mirror model, so the room's
heating rate, the rack's trip time (436 s measured) and the whole fan dilemma are tuned against a plume that the
geometry doesn't produce. The room's docstring doesn't name this simplification.

Fix: either (a) move the dumpster off the wall (its plume then really is free) and say how far, or (b) apply the
mirror image with its citation. In both cases, re-measure the numbers that the week-1 exit and the commit messages
quote. *Unverified as a design choice. The 911 K is measured with the code's own `plume_excess_k` on the mirror
inputs.*

**PH3. The intake is inside the flame, and the docstring claims a guard the code doesn't have.**
(`room.py::plume_excess_k`, module docstring) The docstring says: "Below the virtual origin, or inside the flames,
the correlation doesn't apply: the excess is capped". The code never computes a flame height. It only clamps the
number at `max_excess_k`. CFAST TR eqs. 3.17 to 3.19 recommend the far-field correlation only above the mean flame
height `L = 0.235 Q^0.4 − 1.02 D`.

Measured over a lit-dumpster run: L above the contents' top is 1.81 m at 90 s and 1.60 m at 240 s. The intake is
1.6 m above that top, so it sits inside the mean flame for about the first 75–240 s of the fire, which is the peak of
the dilemma, and reads the far-field value (594 K on axis) uncapped. The cap itself, 800 K, is "gamey". CFAST TR
p. 15 cites Heskestad's suggested maximum of 900 K, so a cited number is available.

Fix: compute L and say what happens inside it (the cap, or the flame-height continuation), or correct the docstring
to say that the cap is the only guard. Cite the 900 K. *Unverified.*

**PH4. `room.py::plume_excess_k`: a point at or below a fire's virtual origin gets the cap, however far away it is.**
The branch `if height <= 0.0: return max_excess_k` returns before the radial term. A point under a raised fire, or
level with its origin, reads the flame temperature from anywhere in the world.

Measured: a fire 38 m away whose base is at z = 5 m gives the intake 800 K. No fuel in today's scene reaches this
branch, because every top is at 1.0 m and z0 < 0.2 m. But the stall becomes a fuel object in week 2 and its height
isn't fixed yet. `test_inside_the_flames_or_below_the_origin_the_excess_is_the_cap` enshrines the behaviour at
r = 0 only.

Fix: below the origin, return 0 when the point is below the fire's base, and otherwise keep a lateral bound (for
example, the cap only within the fire's radius). Test it with a point far off the axis. *Unverified.*

**PH5. The energy books: the room draws plume enthalpy that the fire also deposits into the cells, and nothing
bounds the draw.** (`sim.py::_ventilate`, `room.py` docstring, `fire.py` "The books") `fire.py` states that the cells
get the whole convective share `(1 − χ_r) P` as the heat source. In the measured run, the dumpster's own cells reach
150–169 °C.

The room's fan separately takes `ṁ c_p (T_in − T_room)` from the plume closed form, and no term debits that from the
fire's books. Measured at peak, the fan takes about 113 kW of a convective 300 kW: about 38% of the convective power
is counted twice. Under PH2's wall plume, or with several fires summed up to the cap, `0.5 × 1005 × 800 ≈ 402 kW`
would exceed the fire's convective power. The fan would then draw more heat than the fire releases.

The design review's P6 asked for exactly this: "Slice 1's coupling is one-way ... say so, or close the books". The
plan's R1 test list includes "the books". The rack-to-room books are closed, exactly (see "Checked" below). The
fire-to-room books are neither closed nor stated.

Fix: say so in `room.py` and in `fire.py`'s "The books", with the measured share. Ideally also cap the draw at the
plume's local enthalpy flux, or at least at `Q_c`. *Unverified.*

## NIT

**PN1. `room.py::virtual_origin_m` hardcodes the convective share 0.7.** `sim.py::_plume_fire` computes the
convective power with the configured `radiant_fraction`. `virtual_origin_m` divides by 0.7 to get the total power
back. The two agree only while `fuel.yaml` holds 0.3. Fix: pass the total power (or χ_r) into `room.Fire`.

**PN2. `room.py::intake_c` sums the excesses of separate plumes.** Superposing temperature excesses isn't a plume law:
merged plumes superpose roughly as `Q^(2/3)` of the summed power, not as summed excesses. The cap hides this, and the
test treats it as intended. Mark it gamey in the docstring.

**PN3. `los.py` and `fire.py::_flux_on`: one centroid ray makes an extended flame into a pinhole.** The plan rules
"one ray per source and target", so this is by design. The consequence still needs stating where it bites: a target
behind a waist-high obstacle gets zero flux, although the flames above the obstacle are visible.
`test_in_the_alley_a_target_behind_the_dumpster_gets_nothing...` is exactly this case: the dumpster is 0.6 m tall,
and the crate's flames reach about 2 m. The 0-or-full switch happens at cell scale. When week 2 places the stall,
check that the dumpster-to-stall ray clears by a margin of at least a cell rather than grazing a corner, because the
stall's ignition (the C5 band) depends on that one ray. Fix: a sentence in `los.py` and a margin check in the stall's
placement test.

**PN4. The coupled rack and room are verified only node by node.** Each node is stepped exactly with the other one
held. The coupled two-node system is advanced by operator splitting, with an O(dt) coupling error.
`test_the_room_in_the_sim_is_the_rack_and_room_closed_forms_chained_over_the_ticks` chains the same functions, so it
can't see a splitting error. The error is negligible at dt = 0.1 s against τ of about 360–400 s (estimated, not
measured). A test against the coupled system's eigen-solution at dt and dt/2 would make the claim checked instead of
argued.

## Checked and found sound

- **The centreline coefficient.** The code computes `9.1 (T∞/(g c_p² ρ∞²))^(1/3)` in SI units. At 293.15 K it gives
  0.2492, which is 24.92 for `Q_c` in kW, matching the handbook's 25. This agrees with CFAST TR eq. 3.22. C7's
  390 K at 350 kW and 2 m recomputes to 391 K.
- **The virtual origin.** `0.083 Q^0.4 − 1.02 D` is equivalent to CFAST TR eq. 3.18 for standard air.
- **The room node.** `T_eq` and `τ` are correct for `C dT/dt = P + ṁc_p(T_in − T) + UA(T_out − T)`. The exact step is
  right, and the sealed branch is right. The closed-form tests across the fan's switches are independent of the
  code's helper, and the Euler test is an independent integration.
- **The rack and room books.** `shed = P − C ΔT/dt`, and the room's exact step with power held integrates to exactly
  `shed·dt`. The test holds it to 1e-12. Negative shed (a tripped rack warmed by hotter air) is still conserved.
- **The Amanatides and Woo walk.** Stepping exactly `Σ|Δcell|` face steps guarantees that the walk ends in the end
  cell, and a 6-connected path of that length is the set of cells the segment passes through in general position.
  The tie rule is deterministic. The property tests cover start and end, face adjacency, and dense-sample coverage.
- **What line of sight decides.** It decides on a categorical material per cell, not on a thresholded cell mean.
  Today's boxes are cell-aligned at 0.2 m, so the material is exact.
- **Thin features.** The wood wall is 0.4 m thick, which is two cells.
- **Determinism.** The room, the fan and the rack are in the digest, and the tests show that a 1e-9 perturbation
  changes it.
- **Commit claims.** Reproduced: intake 223.1 °C and room 49.2 °C at 120 s; room 105.3 °C at 420 s; trip between 420
  and 450 s (claimed 436 s); τ_envelope = 4000 s, about 67 min. Peak 428.5 kW from 0.016 × 2.16 m² × 12.4 MJ/kg.
- **The wall.** Its cells stay at 20 °C through 600 s, with integrity 1.0, so the barrier holds as the plan says. C1's
  "conduction never reaches the room" stands.

## The verification's honesty

The room and rack closed forms are real verification. The plume test is not the validation the plan promised
("cited"). It reproduces a from-memory formula, and its sideways half is self-referential and wrong (PH1). A cited
source sat in the tools directory. Nothing compares against measured data, which is acceptable for a spike if it is
said; the test file's header says so honestly. The scene's geometry (PH2, PH3) puts the intake where the correlation
isn't valid. So the numbers quoted as the week-1 exit measure the spike's model, not Heskestad's plume.
