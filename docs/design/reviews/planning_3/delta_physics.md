# Planning 3, delta round: Physics and resolution

**Trees:** round 1 read `65502c6811b37c3f0844f3c8daa49abcef87c280`; this round reads the fold's tree
`b62f33bf4f92f9fe9d45a7c8ede8e9168d477ba9` (uncommitted, on `origin/main` `91120b1`). **Date:** 2026-12-12. **Scope:**
the fold's diff (`git diff 65502c68 b62f33bf -- . ':!docs/design/reviews/planning_3/round1_*'`) in this lens:
question 1 in `README.md`, `chemistry_v1.md`, `6_0b_fuel_objects.md`, `6_1_solid.md`, `6_1b_torch_pilot.md`,
`k1_shift.md`, `k2_poses.md` and the roadmap rows they touch. Statuses are read from the tree, not from `fold1.md`
(O25). Under the README's stop rule this is the last round: any BLOCKER here goes to the owner.

**Correction first.** PD-S2 below is a defect in text the fold took from my own round-1 proposal for P-B2. I asked
for the thin-slab t_ig and 6.0b's contact closed form to be convergence studies with an observed order gated. As
written, neither study can converge to its closed form. That was my error, not the author's.

**Ran:**
- Python, k(T) = A·e^(−E/RT) for `PMMA1` (A 5.81e5 s⁻¹, E 71.3 kJ/mol, R 8.314462618) at 20 to 40 °C, with k·86,400,
  k·1,500, 1/k and ln 2/k, and the T_cut definition at 10⁻⁹ s⁻¹.
- Python, the effusivity that 39·ΔT W/m² at 600 s implies for concrete, and the semi-infinite erfc profile at the
  skin's 25 mm depth, for k = 1.0, 1.4 and 1.8 W/m·K.
- Read `src/simcore/core/chemistry.py` (`RATE_FLOOR_PER_S`, the `t_cut_k` check) and `scene.py` (`ambient_c`,
  `MAX_AMBIENT_C`) at the fold's tree.

Nothing else was run.

## Round-1 findings: status

| Id | Status | Evidence (tree `b62f33bf`) |
|---|---|---|
| P-B1 | fixed | README question 1 now says "a cutoff at or below the ambient never fires". (c) is now T_cut ≥ T∞,max + δ, with a declared ambient cap and a scene refusal (carried by `6_0b_fuel_objects.md` item 5), and the 4e-4/h figure is withdrawn in the question's own text. All the numbers check (below). It is still incomplete on one cost, which is new text, so it is filed as PD-S1 |
| P-B2 | fixed | `6_1_solid.md` item 8 runs a convergence study through `simcore.verify`, with nodes refined at a fine dt and dt refined (0.5, 0.25, 0.125 s) at the finest nodes. It gates observed orders and the error at the shipped spacing, with bars derived first. `6_0b_fuel_objects.md` item 2 does the same for contact, and the exit tests name new files. Two of the study's references can't converge as written: PD-S2 |
| P-S1 | fixed | Question 1 now says (b) and (c) share k·t, and (c) is (b) with r_f = ε/t unless ε is weighted per reaction. The weight and ε's source are part of the ruling |
| P-S2 | fixed | Question 1 names t (§4.6's graded windows ≤ 1,500 s; 6.2's sleep cap, unset, past 100% at about 62 days) and gives the extrapolation caveat. `chemistry_v1.md` item 1 writes t and ε explicitly. The residual is PD-N3: the brief doesn't carry the validation line. The "T_cut at or below the fitted range" half of my proposal is moot under (c), which puts T_cut above the ambient by design |
| P-S3 | fixed | `6_0b_fuel_objects.md` item 2, `6_1_solid.md` item 7 and `6_1b_torch_pilot.md` item 2 derive §6's older bars before measuring, never wider without a ruling, and otherwise put them on B30. `docs/standards_backlog/` is in all three files lists. 6.1b's s_floor reads 6.0b's committed contact bound, not the round 3% |
| P-S4 | fixed | `6_1_solid.md` item 9: slab on concrete at 0.2, 0.1 and 0.05 m. Classes must agree, times fall within §9.2's band, and the heater is held off the critical flux by the measured band. The exit test runs `tests/test_solid.py tests/fire/` under `MAXIM_OVERDRIVE_ALL_TIERS=1`. **Ruling on the author's choice:** I agree with keeping it in 6.1 and not asking the owner. CLAUDE.md requires a cross-grid test of new physics, so deferring it to 6.1b would have needed an owner's exception, and nothing argues for one. The one gap is the cap margin on "out": PD-N1 |
| P-S5 | fixed | `fire_solid.md` §6's cutoff and equilibrium rows are in chemistry v1's files list. Item 1 restates them under (a) (drift less the closed-form loss) and under (c) (ambient ≤ T_cut − δ). Under (b) they aren't restated: PD-N2 |
| P-N1 | fixed | "of its own initial mass", with `PMMA1`'s 3.5% share and the ledger error \|ΔH\|·ρ₀·k·t |
| P-N2 | fixed | `k2_poses.md` item 1 carries the straddle bar at off-lattice translations and oblique rotations, the fuel-part exemption and the 0.4 m S1 rule |
| P-N3 | fixed | `k2_poses.md` exit test: `! grep -qn 'until K2' … \|\| exit 1`. The loop takes its limit from `git cat-file -e`, and 6,000 for a new note |

**Counts:** fixed 10, deferred 0, rejected 0, open 0.

### Question 1, rechecked

**Correct:** every number in it.

| Claim in question 1 | Computed | Verdict |
|---|---|---|
| T_cut at 10⁻⁹ s⁻¹: 252 K | 252.25 K | right |
| k(20 °C) = 1.15e-7 s⁻¹ | 1.148e-7 | right |
| T_cut 25/30/35/40 °C → 1.6%, 2.6%, 4.1%, 6.4% per day | 1.62%, 2.60%, 4.12%, 6.42% | right |
| 1,500 s at T_cut 25 °C: 2.8e-4 | 2.81e-4 | right |
| 1/k at 25 °C ≈ 62 days | 61.7 days | right |
| Shelf half-life ≈ 43 days at 25 °C | ln 2/k = 42.8 days, for n = 1 (MaCFP's set has no `N_S`, and FDS defaults to 1: `fire_data/delta_physics.md`) | right |
| k(298.15 K) = 1.87e-7 with R 8.3145 | 1.875e-7 | right |
| "two orders under §4.6's 2.5%" | 0.025 / 2.81e-4 = 89, about 1.95 orders | right, loosely. Conservative, since the bound is a fraction of the component's own mass, which is at most the sample's |
| Default ambient 20 °C; admitted up to `MAX_AMBIENT_C` | `scene.py`: default 20.0; `Real(lo=-273.15, hi=MAX_AMBIENT_C)`, 3000.0 | right |

The bound's derivation holds as in round 1: for any n ≥ 0, |d(ρ/ρ₀)/dt| ≤ k(T) ≤ k(T_cut).

**Complete:** not quite. (c)'s added cost leaves out that it overturns the cutoff rule the loader enforces today (PD-S1).
(b) doesn't carry the ambient rule that the question's own framing says governs every option (PD-N2). With those two
lines added, the question is complete in this lens.

## New findings

### PD-S1 (SHOULD-FIX). `README.md::Questions for the owner, 1` ((c)'s added cost) and `chemistry_v1.md::Scope 1`: (c) contradicts the cutoff check the loader enforces today, and neither text says that check goes

**Defect.** `fire_solid.md` §4.2 defines T_cut as the temperature where A·e^(−E/RT_cut) = 10⁻⁹ s⁻¹. The shipped v0 loader
holds every reaction to it from one side: `chemistry.py` refuses a `t_cut_k` at which the rate is above
`RATE_FLOOR_PER_S` ("each cutoff no hotter than its definition", `out_of_range`). 6.0a's delta round records the
consequence: "`PMMA1` with T_cut 300 K is now refused". Under (c), `PMMA1`'s T_cut must be ≥ T∞,max + δ, at least
298 K at the smallest cap the question tabulates, where the rate is 1.87e-7 s⁻¹. That is 190 times the floor. So the
loader's two conditions, T_cut ≤ 252.25 K and T_cut ≥ 298.15 K, are disjoint, and every `PMMA1` set (the design's
own validation set) is refused.

Round 1's text in `chemistry_v1.md` item 1 said "each reaction's T_cut may sit above its definition". The fold removed
that sentence and put nothing in its place. Question 1's "(c)'s added cost" lists T∞,max, δ and the scene refusal, but
not the retirement of the 10⁻⁹ definition, of `RATE_FLOOR_PER_S`'s check, or of its existing refusal test. That
refusal test inverts under (c).

**Failure scenario.** The owner rules (c) from the question as written. Chemistry v1 adds the T_cut ≥ T∞,max + δ check
and leaves the shipped one in place, because nothing in its brief removes it. Its first cited `PMMA1` fixture is then
refused by one check or the other at every T_cut. Either the builder weakens a loader check, a trust-boundary change
the ruling never covered, or the step stops for a second ruling. The decision record would also hold a §4.2
definition that the ruling silently replaced.

**Proposed fix** (unverified as text; the contradiction is verified from `chemistry.py` and the arithmetic above). Add
to (c)'s added cost: "§4.2's 10⁻⁹ s⁻¹ definition and the v0 loader's 'no hotter than its definition' check
(`RATE_FLOOR_PER_S`) are replaced by the bound k(T_cut)·t ≤ ε, weighted per reaction. The existing refusal test is
rewritten to the new rule. That is a `CHEMISTRY` format rule change, carried by the v1 bump." Put the same sentence in
`chemistry_v1.md` item 1 under (c). Under (b), only the constant moves and the check's shape stays.

### PD-S2 (SHOULD-FIX). `6_1_solid.md::Scope 8` (the thin slab) and `6_0b_fuel_objects.md::Scope 2` (the contact closed form): two convergence studies are gated on an observed order against closed forms the refined model doesn't converge to

**Defect, thin slab.** §6's thin t_ig closed form is the lumped one, t_ig = ρcL(T_ig − T₀)/q″. §6 doesn't spell it out, but
"thin" with losses off means that form. Refining the 1D conduction nodes converges to the conducting slab, not to
the lumped answer. With constant flux and an insulated back, the surface leads the mean by q″L/(3k) once the profile
is established (the long-time term of the constant-flux finite-slab solution, Carslaw and Jaeger). That gap is model
error, so refinement doesn't shrink it, and the observed spatial order tends to zero.

**Defect, contact.** The 39·ΔT W/m² closed form at 600 s is semi-infinite conduction (the effusivity it implies is
1,693 W·s^½/m²K). The skin is 25 mm deep, and its far node couples to the cell mean (`fire_solid.md` §3.2). At 600 s
the semi-infinite profile at 25 mm is still 22%, 38% or 50% of ΔT for concrete k = 1.0, 1.4 or 1.8 W/m·K (run above).
So the far-boundary coupling carries an error that depends on dx and doesn't vanish as the skin's nodes or the step
are refined. The fold's "skin node spacing and time step refined apart, each observed order gated" would plateau at
that error at 0.2 m.

**Failure scenario.** 6.1 or 6.0b writes its order bars before measuring, as the briefs require. The thin-slab or
0.2 m contact study plateaus, and the order gate fails on a correct scheme. The builder then faces the two moves
CLAUDE.md forbids, loosening the bar or tuning to pass. Or they quietly drop the order gate from that case, and the
study that P-B2 asked for no longer covers it.

**Proposed fix** (verified analytically from the cited solutions and the erfc run above; not run on any solver).
- **In `6_1_solid.md` item 8:** run the refinement study only against references exact in the continuum limit of the
  discretised equations. Use the thick-slab t_ig and the erfc profile, with the slab deep enough that its back face
  stays at T₀ within the window. For a finite slab, use the constant-flux finite-slab series solution, not the lumped
  form. Keep §6's lumped thin row as a model check with a bar derived from q″L/(3k) at the test's L and k.
- **In `6_0b_fuel_objects.md` item 2:** refine skin nodes and step against a reference that has the same 25 mm
  far-boundary condition (the finite-skin series, or a Richardson-extrapolated skin run). Check the semi-infinite
  39·ΔT separately per dx with a bar derived from the far-boundary error.

### PD-N1 (NIT). `6_1_solid.md::Scope 9`: "out" is named as a binary beat, but only the flash has a stated margin

Item 9 holds "the heater's flux … off the critical flux by the measured band", which is flash's margin. `torch_pilot.md`
§9.2's rule, which item 9 cites, also puts the run's cap past the latest `t_out` by its margin. Item 9 should name
that second margin, or the "out" class can flip on the cap and not on the physics. Unverified.

### PD-N2 (NIT). `README.md::Questions for the owner, 1` (b) and `chemistry_v1.md::Scope 1`: (b) leaves out the ambient rule the question says frames every option

With one floor r_f, each reaction's T_cut = E/(R·ln(A/r_f)) lands wherever its kinetics put it. A reaction whose T_cut
falls at or below the ambient never sleeps, which is the first of the question's two framing facts. (b)'s line names no
ambient cap, and chemistry v1 item 1 restates §6's two rows under (a) and (c) but not (b). Add to (b): "each T_cut so
derived must clear T∞,max + δ too, or the set is refused". Restate the rows under (b) as under (c). Unverified.

### PD-N3 (NIT). `chemistry_v1.md::Scope 1`: the validation line is in the README's recommendation only

Question 1 says "the validation line (chemistry v1 cites a figure or records a Known gap) stays open under any answer",
but the brief that builds the ruling doesn't say it. Add to item 1: "cite a room-temperature stability figure for the
truncated component, or record a Known gap with k(T∞,max)·t". Unverified.

## Counts

**Round-1 statuses:** fixed 10 (P-B1, P-B2, P-S1 to P-S5, P-N1 to P-N3); deferred 0; rejected 0; open 0.

**New findings:** BLOCKER 0; SHOULD-FIX 2 (PD-S1, PD-S2); NIT 3 (PD-N1 to PD-N3).

Neither SHOULD-FIX needs another round. PD-S1 is one sentence in question 1 and one in `chemistry_v1.md` item 1, and
the owner should see it before ruling D2. PD-S2 is mechanism. If it isn't folded, I defer it to 6.0b's and 6.1's
round-1 Physics lens, triggered when each step writes its convergence study's references, before any bar is written.
