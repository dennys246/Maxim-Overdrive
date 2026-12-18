# Round 1, Physics and resolution (reader P): deferred extent (O194), at dd2ff9d

**Summary.** 1 BLOCKER, 4 SHOULD-FIX, 3 NIT. The core mechanism is sound where it claims to be: for one reaction
on one component that nothing else touches, deferred ∫k dt applied once by the exact update equals the closed form,
the mass bound ρ_s0·φ^n·X is a true upper bound for every n ≥ 0, and the heat predicate's Σ|ΔH_r|·(bound) is an upper
bound for every sign mix (cancelling endo/exothermic reactions only make it wake early). The problems are at its
edges, and one is not at an edge: the new inert regime below T_valid is a truncation with no bound at all, and it
moves the same mass the retired bound held, against the same FDS oracle.

Computations are in `<scratchpad>/dx1/physics/` (`p1_tvalid.py`, `p2_gasify.py`/`p2b.py`, `p3_kirchhoff.py`,
`p4_coupled.py`), run with the worktree's venv.

### P1 BLOCKER. deferred_extent.md::§1 and §9 (O194 R4), with §5 "Retires": the inert regime is an unbounded truncation, its overlap with the stepped regime is undefined, and §4.6's FDS oracle does not share it

**The flaw.** §1 says nothing below T_valid "is an error to bound", because it is "a statement about the material".
That is a validation statement. The verification rule (world_model §1.1, CLAUDE.md) holds our code to the equations
FDS solves in §4.6, and FDS's solid runs the fitted Arrhenius at every temperature, with no floor (from memory: FDS has
no lower kinetic cutoff). So against the oracle, the floor drops k(T)·dt for every node-step below T_valid. The design
also retires `_cuts_negligible`/`cutoff_truncates`, the only load-time bound on dropped progress, and puts no bound in
its place.

T_valid's definition makes the drop large for the design's own set. §1 sets T_valid at "the bottom of the fitting
range when no lower evidence is read", and §9 says `PMMA1`'s fit comes from data "hundreds of kelvin hotter" than room
temperature. `p1_tvalid.py`: in a 10 K/min TGA ramp, `PMMA1` (A 5.81e5 s⁻¹, E 71.3 kJ/mol) is 2.9% converted by 400
K, 33% by 450 K and 96% by 500 K, so its fitting range plausibly starts at about 400–450 K. k·1,500 s reaches ε_m =
2.87×10⁻⁵ at **276 K**, so any T_valid above that drops more than the retired bound allowed in a node held there.

**Failure scenario (crude, `p2b.py`; geometry and properties from memory, labelled there: 25 mm slab, k 0.2, ρ 1177,
c 2130, 25 kW/m², h 13, surface absorption, no regression; mass lost at 300 s 7.6% against §4.6's cited 5.74%, so it
is the right order).** Mass lost at 300 s with a `PMMA1` floor, against no floor, as a fraction of the sample:

| T_valid (K) | dropped | × ε_m | share of mass lost |
|---|---|---|---|
| 350 | 4.3×10⁻⁶ | 0.15 | 0.01% |
| 400 | 4.6×10⁻⁵ | 1.6 | 0.06% |
| 450 | 3.1×10⁻⁴ | 11 | 0.41% |
| 500 | 1.1×10⁻³ | 40 | 1.5% |
| 550 | 2.4×10⁻³ | 85 | 3.2%, past §4.6's 2.5% |

So §4.6's mass-lost case passes or fails on an uncited number the design gives no check, and between 400 and 500 K it
spends 16–60% of a tolerance that was set from FDS's spread before our solver runs.

**The regimes overlap.** If T_valid > T_cut (for `PMMA1`, T_cut may be 298.15 K and T_valid ~400 K), then for T_cut ≤ T
< T_valid both "Inert (T < T_valid)" and "Stepped (T ≥ T_cut)" apply. "A reaction with T_valid ≥ T_cut has no deferred
regime" does not say which wins. If stepped wins, the fitted rate runs below T_valid, against R4. If inert wins, the
effective cutoff of every real pyrolysis set is T_valid, deferral never runs for them, and the design has replaced a
bounded cutoff at ~298 K with an unbounded one at ~400+ K. In both readings the deferred machinery serves only
reactions cited valid near room temperature.

**Fix (unverified; the owner's call, not designed here).** State which regime wins in [T_cut, T_valid). Then either
bound the inert regime's drop against §4.6, as O190 R2 bounded the cutoff's (for example: §4.6's runs with and without
the floor, within ε_m, as a gate on each cited set), or record that the verification runs without the floor and the
floor is a validation choice with its own known gap and numbers. Until one is chosen, O194 R4 contradicts the
verification rule's "a miss never waits".

### P2 SHOULD-FIX. deferred_extent.md::§3 "Heat": w_r = |ΔH_r| is not an upper bound once heats close with Kirchhoff (O190 R4)

**The flaw.** chemistry v1 gives each heat at `heat_reference_k`, and O190 R4 closes heats with Kirchhoff: Σy·h_p(T)
− h_r(T) = ΔH at T_ref, h carrying ∫c dT. If 6.1 books the node's enthalpy, `pyrolysate_out` at the products'
temperature and the inventory at reference enthalpies (fire_solid §5.4), the heat a node actually loses per kg
consumed at T is ΔH(T) = ΔH_ref + ∫_{T_ref}^{T}(Σy c_p − c_r) dT', not ΔH_ref. The deferred band (T_valid to T_cut) is
by construction far below a pyrolysis T_ref.

**Failure scenario (`p3_kirchhoff.py`, the repo's own fixture `pyrolysis_like`: ΔH_ref 4.0e5 J/kg at 600 K, yields
and c from `tests/fixtures/fire/chemistry.yaml`, reactant RAMP clamped).** ΔH(300 K) = 5.155e5, ΔH(350 K) = 5.171e5: **1.29× |ΔH_ref|**
throughout the band below its 400 K cutoff. The predicate wakes at w·D = W, when the real pending heat is 0.0646 K,
not 0.05 K. Worse, a reaction thermoneutral at its reference (ΔH_ref = 0, legal: lo = −1e9) gets w_r = 0 and never
wakes on heat, while at 350 K the same fixture's Δc integral alone carries 1.17e5 J/kg.

A smaller, related effect: progress made at T_i is applied at T_wake, so its heat is ΔH(T_wake), not ΔH(T_i). The
ledger stays exact (it books what was applied), and the physical difference is at most Δc·(T_cut − T_valid)·ε_m of the
mass, far below ε_T. Worth one sentence in §3; not a defect.

**Fix (unverified).** Weigh each reaction by the largest |ΔH(T)| over [T_valid, T_cut), computed at load from the
same h(T) the closure uses, or state that 6.1 applies ΔH_ref at every T and say how §5.4's ledger then closes.

### P3 SHOULD-FIX. deferred_extent.md::§1 "Why one update serves" and §3 "Applying": "exactly in the mathematics" holds for one reaction on one component that nothing else changes

**The flaw.** The separability argument assumes a single reaction and a density changed only by it ("φ only falls").
chemistry v1 admits all of the following (no uniqueness on a reaction's reactant; yields may be components that are
other reactions' reactants; transitions are separate moves; t_cut_k is per reaction):
1. **Competing reactions on one component.** dφ/dt = −Σk_j φ^(n_j) is not separable when the n_j differ, and the product
   split depends on k_j/Σk over the history even when they agree. `p4_coupled.py` (n = 0.5 and 2, each deferred to ε_m,
   rate ratio varying over the interval): φ differs from the integrated truth by 2.1×10⁻¹⁰ or 1.0×10⁻⁹ depending on
   **the order of application, which §3 does not fix**; the split is off at relative 5×10⁻⁶. Second order, small, but
   not exact and order-dependent.
2. **The mass predicate is per reaction** ("for some reaction, D ≥ D_m"), so a component with R reactions can hold
   R·ε_m pending (8.6×10⁻⁵ for R = 3), against §3's "at most ε_m of mass".
3. **A product that is also a reactant** (A → B → C): B's pending extent is applied to B as it stands, so B made during
   the deferral is never consumed by it, and applying r1 before or after r2 gives different B.
4. **Composition changing while extent pends,** by routes other than its own application: a melt or evaporation
   (transitions run at t_k, not deferred; the fixture melts at 330 K, inside a 400 K cutoff's band), the §4.3 merge of
   a sub-1% surface node into the next, yield arriving from another reaction, or a sibling reaction on the same
   component **stepped** because its own t_cut_k is lower. In the last case φ can fall by orders while D pends;
   §3's refix then bounds the remainder against the *old* mass, so pending relative to what the node holds now
   exceeds ε_m. The warmth wake ("reaching T_cut") does not say whose T_cut, when cutoffs are per reaction.
5. **Regression's renormalisation** (if §4.3 restores density as thickness shrinks, as FDS's shrinking does, from
   memory): stepping resets φ between steps, deferral does not, so the two differ at O(nX²/2) for n ≠ 1.

Each error is O(ε_m²) or bounded by the per-node ε_m in mass, so none threatens a §4.6 number, but §1's claim and
§8's closed-form test (single reaction only) do not cover them, and item 2 and item 4's sibling case break the stated
bound.

**Fix (unverified).** Narrow the exactness claim to its case; fix the order in which pending reactions are applied;
apply a node's pending extent before anything else changes its composition (a transition, a merge, a stepped sibling,
a yield arriving); put the mass predicate per component (summing its reactions); add a competing-reaction and a chain
case to §8's tests with their derived bound.

### P4 SHOULD-FIX. deferred_extent.md::§3 "Mass": the threshold is undefined or zero when the reactant is absent (φ = 0)

**The flaw.** D_m = ⌈ε_m·φ^(1−n)/q⌉. §4.2's exact update returns exactly 0 past depletion, and §6 carries every
reaction "whose reactant the recipe can hold", including products not yet made. At φ = 0:
- n < 1 (and n = 0): D_m = 0, so D ≥ D_m holds with D = 0, every step. The node wakes every step, s* = 0, and its
  object never sleeps. `p4_coupled.py`: ceil gives 0 for n = 0 and 0.5.
- n > 1: φ^(1−n) is infinite. Python raises `ZeroDivisionError` (0.0 ** −1); numpy gives inf, and inf → int64 is
  undefined (this Mac saturates to 2⁶³−1; x86 gives −2⁶³, which wakes always). §2's capacity term discusses φ = 10⁻³,
  not φ = 0.
- n = 0: w_r = |ΔH|·0⁰·ρ_s0·q is non-zero for a component that is not there, so the heat term wakes on extent that
  can remove nothing.

**Failure scenario.** The design's own headline case, "a burnt-out node of pure char" (§8), carries the spent PMMA
reactions at φ = 0; with any n < 1 reaction in its recipe, every burnt-out object stays awake forever, and with n > 1
the threshold computation crashes or differs by machine.

**Fix (unverified).** At φ = 0 the pending mass is exactly zero for every n > 0 (and n = 0 removes min(φ, X) = 0):
a reaction whose reactant is absent accumulates nothing and has no mass or heat term until the reactant reappears,
when its thresholds are fixed.

### P5 SHOULD-FIX. deferred_extent.md::§3 "Between applications": "that, and only that, is the error this design admits" is false for trajectories and binary outcomes

**The flaw.** Pending heat ≤ ε_T means the node's T runs up to ε_T away from where it would be, and k(T) is
evaluated at that T. The relative rate error is E·ε_T/(RT²) (`p4_coupled.py`): 0.48% for `PMMA1` at 300 K, 0.74% for
150 kJ/mol at 350 K, 0.95% for the derived PMMA2 (252 kJ/mol) at 400 K. It persists for as long as the node is
deferred, so timing error integrates.

**Failure scenario.** Exothermic chemistry is legal (ΔH down to −1e9; char oxidation, or self-heating stock a game will
want). A self-heating node below T_cut: in truth its heat raises T continuously; deferred, its heat lands in ≤ 0.05 K
chunks, its mean T sits about ε_T/2 low, so it reaches T_cut (or runaway) later, and near Semenov's critical balance
(ΔT_crit ≈ RT²/E ≈ 10.5 K for E 71.3 kJ/mol at 300 K) a 0.025 K shift can flip the outcome. Endothermic pending
heat does the reverse. CLAUDE.md requires binary outcomes to be gated with an outcome margin; §3 claims none is needed.

**Fix (unverified).** Replace "only that" with the induced rate error and its bound, and name the binary outcomes
(reaching T_cut, ignition) that need a margin, with its derivation from ε_T and E/RT².

### P6 NIT. deferred_extent.md::§2 "The rounding's loss": "the smallest wake extent of order 10⁻⁵" is false for n < 1

The mass threshold in extent is ε_m·φ^(1−n). For n = 0 at φ = 10⁻⁶ it is 2.87×10⁻¹¹ (`p4_coupled.py`), equal to the
claimed 16-year rounding loss (2.71×10⁻¹¹), not five orders above it. The absolute mass error stays negligible
(ρ_s0·q/2 per step), so the conclusion holds; the comparison should be in mass, not against a wake extent.

### P7 NIT. deferred_extent.md::§4 "Entry": an object below T_valid cannot sleep as written

Entry requires every node part "in the deferred regime". A stored object below every T_valid is inert, not deferred,
and a node with no carried reaction is neither; read literally, the stock §1 says "holds still" never sleeps.
Probably "deferred or inert".

### P8 NIT. fire_solid.md::§4.2 "frozen-T update" against deferred_extent.md::§1

§4.2 writes ρ_new = max(0, ρ^(1−n) − (1−n)kΔt)^(1/(1−n)), which mixes kg/m³ with a dimensionless kΔt unless ρ is
ρ_s/ρ_s0. deferred_extent §1 writes it in φ, correctly. Not introduced here, but §3's "§4.2's exact update with X =
D·q" now leans on it; one of the two should say φ.

## What I checked

- The separable form: dφ/dX = −φ^n gives φ^(1−n) falling by (1−n)X over any T history for one reaction; mass removed
  ≤ ρ_s0·φ^n·X for n ≥ 0 (φ^n non-increasing); hence D_m bounds pending removal to ε_m·ρ_s0·φ. Holds.
- Heat predicate: |Σ ΔH_r·Δm_r| ≤ Σ|ΔH_r|·ρ_s0φ^nX_r for any sign mix; holds with ΔH constant (P2 for Kirchhoff).
- ε_m = 5×10⁻⁴ × 5.74% = 2.87×10⁻⁵ and ε_T = 0.05 K match O190 R2 and `fuel_catalogue.py`'s constants; per node
  per component they are stricter than the per-object source, except P3 item 2.
- q = 2⁻⁶⁴: capacity (2⁶³−1)q ≈ 0.5, loss q/2 = 2.7×10⁻²⁰ per step, 10⁹ steps ≈ 15.8 years at 0.5 s: correct.
- Inert regime against §4.6 (P1), Kirchhoff on the fixture (P2), coupled reactions and φ = 0 (P3, P4), the T lag's
  rate error (P5): computed as cited.
- Not checked: Determinism and replay of s* and the fsum order (another lens); FDS's own behaviour below the fitting
  range (from memory, no network).
