# Planning 3, round 1: Physics and resolution

**Tree:** `65502c6811b37c3f0844f3c8daa49abcef87c280` (staged snapshot on base `origin/main` `91120b1`). **Date:**
2026-12-12. **Scope:** owner question 1 (Physics D2) in `README.md`; the briefs `chemistry_v1.md`,
`6_0b_fuel_objects.md`, `6_1_solid.md`, `6_1b_torch_pilot.md`, `k1_shift.md`, `k2_poses.md`; the roadmap rows they
touch (step 6, K1/K2, S1 and the build-order rows).

**Read:** `docs/code_review.md`, CLAUDE.md (the verification rule; "Reconstruct, decide at the point"), `world_model.md`
§1.1 and §3, `fire_model.md` §3.1, §6 and §9.1, `fire_solid.md` §3, §4.2, §4.6, §5.1 and §6, `torch_pilot.md` §9.2 and
§9.4, `kinematics.md` §2 and §5, the 6.0a records (`fire_data/README.md`, `delta_physics.md` D2),
`src/simcore/core/chemistry.py` (the `n` field) and `src/simcore/core/scene.py` (`ambient_c`).

**Ran:** small Python calculations of k(T) = A·e^(−E/RT) for `PMMA1` (A 5.81e5 s⁻¹, E 71.3 kJ/mol, R 8.314462618), shown
under the findings. Nothing in the tree was run.

**Arithmetic checked and right:** T_cut by the definition is 252.25 K ("at most 252 K" is correct); k(293.15 K) =
1.148e-7 s⁻¹; × 3,600 s = 4.13e-4 ("about 4e-4 per hour" is correct). The bound "loss ≤ k(T_cut)·t" holds as a fraction
of the component's initial density for every n the loader admits: d(ρ/ρ₀)/dt = −k(T)(ρ/ρ₀)^n, and with n ≥ 0
(`chemistry.py`: `Real(lo=0.0, hi=10.0)`), ρ ≤ ρ₀ and E > 0, |d(ρ/ρ₀)/dt| ≤ k(T) ≤ k(T_cut) whenever T ≤ T_cut. So the
inequality is right. What's wrong is the temperature it's evaluated at and the window it's evaluated over (P-B1, P-S2).

## Findings

### P-B1 (BLOCKER). `README.md::Questions for the owner, 1`: option (c)'s example sets T_cut at the ambient, where a cooling profile never gets below it, so the number the owner is asked to rule on gives no quiescence

**Defect.** The worked figure for (c), 1.15e-7 s⁻¹ (4e-4 per hour), is k at 293.15 K. That is the scene's default ambient
(`scene.py`: `ambient_c` defaults to 20.0), so the example puts T_cut at T∞. Fire_solid §3.1's ambient rule cools every
exposed surface by h_c(T_s − T∞) + εσ(T_s⁴ − T∞⁴). That loss goes to zero as T_s → T∞, so a profile approaches T∞
geometrically and never falls strictly below it in finite time. In floating point it can settle exactly on T∞ or
an ulp above it. Whether a node that sits on T_cut counts as cut off then depends on whether the `np.where` test is
`<` or `≤`. That is not a physics rule, and it's the opposite of the "exactly quiescent" property (c) is recommended
to keep. A second coupling is missing too. The ambient is a per-scene value, anywhere in (−273.15, 3000] °C
(`MAX_AMBIENT_C`), while T_cut is a per-reaction material constant. With no rule between them, any scene authored
warmer than a reaction's T_cut has that reaction active at rest forever.

**Failure scenario.** The owner rules (c) on the strength of "4e-4 per hour". Chemistry v1 writes `PMMA1`'s T_cut at
293.15 K and the loader holds k(T_cut)·t. In 6.2, a slab heated to 60 °C cools back toward a 20 °C ambient, never
reaches T < T_cut, and never sleeps. Fire_model §6's "sleep on against sleep off, with identical bits" passes only
because nothing ever sleeps. The same happens in any scene at 25 °C. What actually ships is (a), behind a ruling that
says (c).

**Numbers for an honest (c).** T_cut must sit above the warmest ambient a shipped scene may use, by a margin δ that
cooling crosses in finite time. The bound is then k(T∞,max + δ)·t, for `PMMA1`:

| T_cut | k (s⁻¹) | per hour | per day |
|---|---|---|---|
| 20 °C (the README's figure) | 1.15e-7 | 4.1e-4 | 0.99% |
| 25 °C | 1.87e-7 | 6.7e-4 | 1.6% |
| 30 °C | 3.01e-7 | 1.1e-3 | 2.6% |
| 40 °C | 7.44e-7 | 2.7e-3 | 6.4% |

These are fractions of `PMMA1`'s own initial density. `PMMA1` is 3.5% of the object's mass.

**Proposed fix** (verified as arithmetic: the table above came from the Python k(T) run; the cooling argument is
analytic, not run). Restate (c) as: "each reaction's T_cut ≥ T∞,max + δ, where T∞,max is a declared cap on the scene's
`ambient_c` (or the scene loader refuses an ambient within δ of the lowest T_cut in the chemistry it loads). The
bound is k(T_cut)·t at that T_cut." Quote the bound at the T_cut the recommendation actually implies, and add to (c)'s
cost: "a scene warmer than T∞,max is refused, or its objects never sleep". This touches `scene.py`'s format, which
belongs to whichever step owns scenes (6.0b bumps it), so the question should name that step too.

### P-B2 (BLOCKER). `6_1_solid.md::Scope 7` and its exit test: no step owns the solid's convergence study through `simcore.verify` with nodes and dt refined apart. Each document points at another one for it

**Defect.** CLAUDE.md's verification rule says new physics ships with a closed-form test through `simcore.verify`,
with space and time refined apart. `torch_pilot.md` §9.2 checks that the solid's times converge in time
(|t(dt/2) − t(dt/4)| < |t(dt) − t(dt/2)|), then hands off: "the scheme's order is fire_solid §6's to verify".
Fire_solid §6 doesn't verify an order anywhere:
- "dt, dt/2, dt/4 on t_ig and peak m''" fails only on "error past §4.6's tolerance", which is a comparison against
  FDS;
- "Nodes halved" fails on class and times;
- the thick/thin t_ig closed forms state no refinement at all.

The 6.1 brief lists those rows ("the closed forms, … dt halving, nodes halved") and never names `simcore.verify`, an
observed order, or nodes and dt refined separately. Its exit test selects `-k 'solid or cone or fds or
gasification'`, which a set of tests with no convergence study passes.

**Failure scenario.** 6.1 ships a node-sizing error that is O(1) in Δx_node, for example a surface node with half
the volume weighting wrong. It passes the closed form at one node spacing with a hand-picked tolerance. It passes
"nodes halved" because the class doesn't change. It passes the FDS comparison because §4.6's 2.5% tolerance absorbs
it at the shipped spacing. 6.1b then measures e_dt against a scheme whose spatial order nobody has checked, and its
s_floor inherits the error.

**Proposed fix** (unverified). Add to 6.1's scope: "Thick- and thin-slab t_ig and §6's erfc profile at 60 s, through
`simcore.verify`. Refine node spacing at a dt fine enough to hold time error below a tenth of the spatial error.
Refine dt (0.5, 0.25, 0.125 s) at the finest node spacing. Gate the observed order (1 in time for backward Euler;
in space, the order the node scheme claims) and the error at the shipped spacing and step. Derive each bar from that
error before measuring it." Have the exit test's `-k` select those tests by name. Ask the same of 6.0b's contact
closed form (scope 2): fire_solid §6 runs it "each dx" only. Its skin (25 mm, its own nodes) and its 0.5 s step
against 0.05 s substeps are the time and skin-space axes, and 6.0b's brief names neither as a convergence study.

### P-S1 (SHOULD-FIX). `README.md::Questions for the owner, 1`: (b) and (c) are described as different in kind, but as written they are the same mechanism with the same closed-form error

**Defect.** The README says (c)'s error "comes from a closed form" and (b)'s is "measured", and that (b) "gives one
number to every reaction whatever its kinetics". Under (b), a raised floor r_f also gives a truncated rate of at most
r_f, so the loss is at most r_f·t. That is the same closed form, and nothing needs to be measured. Under (c), as
chemistry v1's scope 1 writes it, "the loader holds the derived bound k(T_cut)·t" over "a stated window". With one
window and one tolerance ε, that check is k(T_cut) ≤ ε/t for every reaction, which is (b) with r_f = ε/t. The two
options differ only if (c)'s tolerance is per reaction, for example ε scaled by the component's mass fraction and |ΔH|
(the error that reaches the ledger is |ΔH|·ρ₀·k·t per unit volume). The README doesn't say that.

**Failure scenario.** The owner chooses (c) over (b) for a reason (derived versus measured) that doesn't separate
them. Chemistry v1 then builds a single-ε loader check, which is (b) under another name. The decision record states a
rationale the code doesn't carry.

**Proposed fix** (unverified). State that both have the closed-form bound. Say that (c) is (b) unless its tolerance is
weighted per reaction, and say what the weight is and which source error derives ε (P-S2).

### P-S2 (SHOULD-FIX). `README.md::Questions for the owner, 1` and `chemistry_v1.md::Scope 1`: the window t is undefined, and the "truth" the bound measures against is an extrapolation with no data at room temperature

**Defect.** k·t grows without limit. A persistent world's sleep has no length cap, and at 20 °C, 1/k = 8.7e6 s (101
days), after which the bound is above 1 and says nothing. "A stated window" doesn't say which window. The two
candidates give different answers:
- §4.6's validation windows (≤ 1,500 s) give k·t = 1.7e-4 at 20 °C, two orders below the 2.5% mass-lost tolerance;
- a sleep window is unbounded.

The README also calls §4.2's claim "false for real data". The kinetics come from fits to elevated-temperature
gasification and TGA data (`pmma_25R1.fds`), and 1.15e-7 s⁻¹ at 20 °C is the Arrhenius fit extrapolated far below
its range. It implies `PMMA1` loses half its mass every 70 days on a shelf. Whether real PMMA does is a validation
question, and the answer is a cited room-temperature stability figure. As far as I recall, PMMA is stable at room
temperature for years (memory, not checked against a source). If so, the truncation isn't an error against reality.
It moves the model closer to reality, and the k·t bound only measures the gap between two models.

**Failure scenario.** Chemistry v1 writes "t = 1,500 s" because that's the only window anything grades. The loader
check passes at any plausible T_cut. 6.2 then lets objects sleep for hours, beyond the bound it cites. Or chemistry
v1 picks a game-session window, can't derive ε from any source error, and writes a round number, which CLAUDE.md
forbids.

**Proposed fix** (unverified). In the question, name the window: §4.6's graded windows for the verification bar, and
the sleep cap 6.2 will set for the game. Add a validation line: cite a room-temperature stability figure for PMMA, and
put T_cut at or below the lowest temperature in the kinetics' fitted range. Chemistry v1's scope 1 then writes
"t = …" and "ε from …" explicitly.

### P-S3 (SHOULD-FIX). `6_1_solid.md::Scope 7`, `6_0b_fuel_objects.md::Scope 2 and 7`, `6_1b_torch_pilot.md::Scope 2`: round-number bars from fire_solid §6 are carried forward with no derivation and no B30 row

**Defect.** Fire_solid §6 (dated 2026-11-20, before the 2026-11-21 rule) sets several bars:
- contact closed form "within 3%";
- straddle floor heat "within 5% of 0.05 m";
- coupling frequency "within 1 K" and "> 10%";
- flash at two steps "max(0.5 s, 3%)";
- the non-uniform heater "max(1 s, 5%)".

None is derived from a source's error, and none is on B30's list of older round-number bars. The briefs pass them on
as "§6's tests". `torch_pilot.md` §9.2 goes further. Its s_floor is "the contact closed form's verified bound
(fire_solid §6, 3%)", so a round number becomes an input to a gate that claims to be derived.

**Failure scenario.** 6.0b measures the contact error at 0.4%. It keeps 3%, so a later regression to 2.9%, seven
times worse, stays green. 6.1b's s_floor is then about seven times wider than the scheme's real error, and a flash
time that drifts between grids passes the cross-grid gate.

**Proposed fix** (unverified). Each brief requires its §6 bars to be derived before measurement from the scheme's
error at the spacing, never wider than today's number unless the owner rules. Any bar left underived goes on B30 in
that step's commit. Name 6.0b's contact bar as the s_floor input 6.1b reads.

### P-S4 (SHOULD-FIX). `6_1_solid.md::Scope`: the new law has no cross-grid test, and no binary outcome is gated with an outcome margin

**Defect.** The cone tests are grid-free (fire_solid §3.2: "dx enters 6.0–6.1 only through contact rows, the skin's
far boundary and the straddle test"). 6.0b's straddle runs a fixed-temperature slab with no reactions. So 6.1 merges a
law that reacts, regresses, flashes and goes out, and never runs it at 0.2, 0.1 and 0.05 m. Torch_pilot §9.2 is the
first place that does, at 6.1b. CLAUDE.md says new physics ships with a cross-grid test. World_model §3 says binary
outcomes (flash, out) are gated with an outcome margin. The 6.1 brief names neither. Its "flash at 0.5 s and 0.25 s"
row doesn't require the test heater to be held away from the critical flux by the measured band, so it could pick a
flux where the class flips between steps, or one so far from critical that it can't fail.

**Failure scenario.** The solid's contact loss to the floor, under reaction and regression, is grid-dependent (a
regressing surface node read against a skin built for a fixed slab, say). 6.1 merges green. 6.1b's §9.2 then finds
the flash class differs at 0.2 m, and the fix is in 6.1's law, after 6.1 has closed.

**Proposed fix** (unverified). Add a 6.1 scope item: a slab on concrete under a heater at 0.2, 0.1 and 0.05 m. Flash
and out classes must agree. Each beat time must lie within a band derived from e_dt and the contact bound (torch_pilot
§9.2's rule, applied one step early), with the heater's flux held from the critical flux by the measured band. Or the
brief says plainly that 6.1's cross-grid test is 6.1b's §9.2, and asks the owner to accept that order.

### P-S5 (SHOULD-FIX). `chemistry_v1.md::Files you may touch` and `6_1_solid.md::Scope 2`: two of fire_solid §6's rows depend on the D2 ruling, but neither brief may edit them

**Defect.** Fire_solid §6 has the rows "Ambient rates exactly zero" and "Delta-form equilibrium, 200 steps at ambient,
no drift". Under (a), the first row is false and the second can't tell chemical loss from numerical drift. Under (c),
both hold only if the test's ambient is below T_cut − δ (P-B1). Chemistry v1, which writes the ruling into §4.2, may
edit §4.2 and §5.1, not §6. 6.1 may edit §6 "in place, measured numbers only where it says 'measured at 6.1'". So
nobody may fix those rows.

**Failure scenario.** The owner rules (a). §4.2 drops "exactly quiescent" while §6 still requires "ambient rates
exactly zero". 6.1 has to either write a test that contradicts the law or edit a row its brief forbids it to touch.

**Proposed fix** (unverified). Add `fire_solid.md` §6's cutoff and equilibrium rows to chemistry v1's file list, and
add to its scope: "§6's rows restated for the ruling: under (a), the equilibrium row measures drift with the
reaction's closed-form loss subtracted; under (c), at an ambient T_cut − δ or colder."

### P-N1 (NIT). `README.md::Questions for the owner, 1`: "mass fraction lost" doesn't say which mass

The bound is on the reacting component's own initial density (it holds for every admitted n ≥ 0, as derived in the
header). As a fraction of the object it is 0.035× that for `PMMA1`, and the heat-sink error is |ΔH|·ρ₀·k·t. Say
"of the component's initial mass". Verified (the derivation in the header).

### P-N2 (NIT). `k2_poses.md::Scope 1–2`: the design brief doesn't ask for a coupling bar at off-lattice poses and rotations

K2 moves objects, fuel parts and thin parts to any pose. Coupling to cells is by overlap in metres (fire_solid §3.2's
skin, torch_pilot §4.3), and K1 tests only whole-step moves. The brief should require the K2 design to carry the
straddle bar (contact area and floor heat agreeing at 0.2, 0.1 and 0.05 m) at off-lattice translations and at
rotations whose edges cut cells obliquely. It should also restate that fuel parts are exempt from the thin-feature
rule, while a structural part under 0.4 m is an S1 object (world_model §1.1; kinematics §2.2). Unverified.

### P-N3 (NIT, outside this lens, for Executor). `k2_poses.md::Exit test`: the `until K2` grep and the growth loop

`grep -qn 'until K2' docs/design/subcell_solids.md` checks that the phrase is present. Today it is absent; S1 adds it
(kinematics §10). K2's revision of those sections is what should resolve it, so the check may point the wrong way.
In the loop, a new design file that isn't on `origin/main` gets `git show … | wc -w` = 0, not 6,000, because the
pipe's status is `wc`'s, so a new K2 note fails "grew". Unverified (read, not run).

## What holds

- **K1** (`k1_shift.md`). The bars come from kinematics §5: a bit-identical permutation at all three grids, a
  cross-grid outcome and refusal sequence, and the 0.4 m minimum (two cells at 0.2 m). Nothing thresholds a cell
  mean. The plant that resamples one cell is a correct deletion proof.
- **6.1b** (`6_1b_torch_pilot.md`). Torch_pilot §9.2 holds every binary beat with an outcome margin derived from the
  spread across three grids and three steps. The red gates close by deleting their subject, as §9.4 already rules,
  and nothing is loosened. The one gap is P-S3's 3% input.
- **6.0b.** Contact goes through a skin sized in metres, not the cell mean. Deposits use overlap in metres, and
  bounds are refused in metres.
- **The step order.** Chemistry v1 waits on D2 and comes before 6.1, which matches 6.0a's D2 trigger
  ("6.1 or chemistry v1's first cited set").
- **(a)'s cost.** "No object can sleep" is correct as stated. Fire_model §6 requires sleep on and off to give
  identical bits, which rules out an exact deferred catch-up for a sleeping object, so (a) does mean stepping every
  node.

## Counts

BLOCKER 2 (P-B1, P-B2), SHOULD-FIX 5 (P-S1 to P-S5), NIT 3 (P-N1 to P-N3).
