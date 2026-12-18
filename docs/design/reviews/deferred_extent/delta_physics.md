# Delta round 1, Physics and resolution (reader P): the validity floor fold, af7c00a..51f0861

**Summary.** Round 1: 1 fixed (P1), 1 open (P2, moved onto the floor's heat bound), 1 deferred (P8), 5 rejected as
superseded (P3–P7). New on the fold: 1 BLOCKER, 1 SHOULD-FIX, 2 NIT. The floor's bound is sound as a bound: it is a
true worst case, and when met it controls every §4.6 graded feature, not only mass lost, by two orders or more. The
defect is what the bound does to the design's own material: no honestly cited PMMA floor can load. Computations:
`<scratchpad>/dx2/physics/d1_floor.py`, plus round 1's `<scratchpad>/dx1/physics/p2b.py`. Both ran on the
worktree's venv.

## Round-1 status

| Id | Was | Status | Why, from the tree |
|---|---|---|---|
| P1 | BLOCKER | fixed | validity_floor §1 has one temperature per reaction, so the band where both rules applied is gone. §2 bounds what the floor leaves out against §4.6 and refuses a recipe past the bound at load. This is the verification bound P1 asked for. Its consequence is D1 below. |
| P2 | SHOULD-FIX | open (moved) | The w_r weight it targeted is gone, but the same weight, \|ΔH\| at `heat_reference_k`, is §2's heat bound (`fuel_catalogue.py::_cuts_negligible`, `abs(r.heat_of_reaction_j_kg)`). Below T_valid, ΔH(T) under O190 R4's Kirchhoff closure is 1.29× \|ΔH_ref\| on the repo fixture, and a reaction with ΔH_ref = 0 gets no heat term at all. The fold restates this bound as the floor's contract without fixing it. |
| P3 | SHOULD-FIX | rejected | Superseded. Nothing pends, so there are no competing pending extents to order, no per-reaction pending mass and no composition change while extent pends. Above the floor every reaction steps each step, as 6.1 steps it. |
| P4 | SHOULD-FIX | rejected | Superseded. The φ^(1−n) threshold no longer exists. |
| P5 | SHOULD-FIX | rejected | Superseded. No heat pends, so there is no temperature lag. A reaction that is off below T_valid can still move a binary outcome, but that case is D1/D2's validation question, not a lag. |
| P6 | NIT | rejected | Superseded: there is no wake extent. |
| P7 | NIT | rejected | Superseded. Sleep entry is back to fire_model's main text. "Below every floor and with no forcing, it sleeps" covers the stock case. |
| P8 | NIT | deferred | fire_solid §4.2's frozen-T update is still written in ρ, not φ. The fold doesn't touch it, and the φ version left with deferred_extent.md. Trigger: 6.1's rate-law build, whose closed-form depletion test must use ρ/ρ_s0. |

## New findings

### DP1 BLOCKER. validity_floor.md::§1 and §2 (with O194 R5): §2's bound refuses every honestly cited PMMA floor, so the design's own material can load only with a floor no kinetics source supports

**The flaw.** §1 defines T_valid as "the lowest temperature its kinetics are claimed for… where the authors' data
stop being evidence". It cites `PMMA1`'s fit as coming "from data hundreds of kelvin hotter". §2 then requires
w·k(T_valid)·1,500 s ≤ 2.87×10⁻⁵. In `d1_floor.py`, with `PMMA1` at A 5.81×10⁵ s⁻¹, E 71.3 kJ/mol and w = 0.035
(the share in the known gap), and the heat bound scaled from the gap's 0.008 K at 298.15 K:

| T_valid (K) | w·k·t | × ε_m | heat | verdict |
|---|---|---|---|---|
| 298.15 | 9.8×10⁻⁶ | 0.34 | 0.008 K | loads |
| 303.15 | 1.6×10⁻⁵ | 0.55 | 0.013 K | loads |
| **309.67** | 2.87×10⁻⁵ | 1.00 | 0.023 K | **the largest that loads** |
| 350 | 7.0×10⁻⁴ | 24 | 0.57 K | refused |
| 400 | 1.5×10⁻² | 520 | 12 K | refused |
| 450 | 0.16 | 5,600 | 131 K | refused |

Round 1's TGA estimate put `PMMA1`'s fitting range at 400–450 K. A floor there is refused by 520 to 5,600 times.
`PMMA2` (round 1's derived A 8.98×10²¹, E 252 kJ/mol, w 0.965) loads only up to 444 K, below where its own mass
loss starts. So the only `PMMA1` floor that loads lies in the 11.5 K just above the 298.15 K minimum. Cited
kinetics give no such number: it is the retired T_cut under a new name, entered as `engineering` or `derived`.

The mechanism the reviewer brief asked about does stop a high floor: it is refused at load. That is the trouble. The
design does not say which outcome is intended:
(a) the floor is cited from the start of the TGA run (about 300 K), where the data show only that loss is below
detection, a weaker reading of "claimed for" than §1's prose; or
(b) `PMMA1` cannot ship, and §4.6, whose verification is required now and never waits, has no material.

O194 R5's rationale ("for real data T_valid sits above where the deferred band would run") assumes high floors, and
§2 forbids exactly those. Under (a), the band between the floor (≤ 309.7 K) and the fitting range (about 400 K) runs
the extrapolated fit, which is what O194 R4 was given to stop. At 310 K `PMMA1` loses 4.7% a day, at 320 K 10.9% a
day, and at 330 K 22.9% a day (`d1_floor.py`). An object held warm near a fire therefore still decays on uncited
kinetics. At the ambient cap it rests below the floor and is safe.

**Failure scenario.** The Floor build writes chemistry v2 for the §4.6 runs, with `PMMA1`'s `t_valid_k` cited from
its paper's fitting range. `FuelCatalogue` refuses the recipe `cutoff_truncates` (14 K of heat against 0.05 K), and
6.1's FDS verification cannot start. The author then enters 305 K as `engineering`, and the known gap
`fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics` closes on its own condition ("each shipped reaction
cites its validity floor") with no source for stability below 305 K.

**Fix (unverified; the owner's call).** Either define T_valid as the low end of the data the fit was compared
against, and say what such a citation shows, or accept that §4.6's PMMA uses an `engineering` floor near 300 K.
In both cases §1 must name `PMMA1`'s expected floor and its provenance kind. The extrapolated band [T_valid, fitting
range) needs to be recorded as a validation gap with the decay numbers above.

### DP2 SHOULD-FIX. known_gaps/fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics.md::closes_at, and validity_floor.md::§3: the gap closes on a citation existing, not on the claim being supported

§3 says whether the material is stable below its floor "is validation… asked of each citation". The gap's new
`closes_at` is "when each shipped reaction cites its validity floor". By DP1 the only floors that load sit at or
below 309.7 K for `PMMA1`, and provenance allows `engineering`. An `engineering` floor therefore closes a gap that
is about the kinetics being unvalidated near room temperature. **Fix (unverified):** close it only on a `primary`
or `secondhand` source for stability at or below T_valid, and keep it open, with the decay numbers, for the band
between T_valid and the fit's range.

### DP3 NIT. validity_floor.md::§2: "per object, because §4.6 grades … surface temperature per sample": surface temperature is a node quantity; the bound holds there for a different reason

**Checked by computation: the bound is adequate for every graded feature.** Each node's dropped fraction is at most
w^min(n,1)·k(T_valid)·t of that node's initial mass, the same bound as the object's, because composition is uniform
and the bound is per kilogram of initial mass. So the local surface ΔT is at most 0.05 K too, for an intact node.

When the bound is met, the largest dropped mass flux is ρL·ε_m/t = 5.6×10⁻⁴ g/m²s (25 mm, ρ 1177, from memory, as
in round 1). That is 5.6×10⁻⁵ of the 10 g/m²s peak against a 2.5% tolerance. It moves the time to 1 g/m²s by about
0.03 s against 3 s, assuming an onset slope of about 0.02 g/m²s², an order taken from memory. Peak time and
half-peak time move by less.

The per-object measure is right. The stated reason should be "per kilogram of each node's initial mass". The
burnt-out node, per kilogram of what remains (O190 R5), lies outside any graded run, because a node above its floor
drops nothing.

### DP4 NIT. validity_floor.md::§2 "heat": c̄ is taken at T∞,max + δ, but the dropped heat lands at any T in [T∞, T_valid)

"The least specific heat the object can hold at T∞,max + δ" is a lower bound on c over the band only if every RAMP
is non-decreasing there. Nothing in chemistry v1 refuses a falling c(T). **Fix (unverified):** take the least c over
[the lowest T∞, T_valid] from the RAMPs at load.

## What I checked

- "At most k(T_valid)·t": k = A·e^(−E/RT) is non-decreasing in T, since the schema has E ≥ 0. A graded run lasts
  ≤ 1,500 s, so time below the floor is ≤ t. Each node's removal is ≤ w^n·k·t ≤ w^min(n,1)·k·t of its initial mass.
  The bound holds, and it is very conservative: round 1's crude run (`p2b.py`) dropped 4.6×10⁻⁵ at a 400 K floor
  over 300 s, against the bound's 1.5×10⁻² over 1,500 s, about 300× less. Second-order feedback (density,
  conduction) is O(ε).
- The bound's effect on mass lost, peak m'', onset and half-peak timing, and surface T (DP3): within tolerance by
  two or more orders when met.
- The largest loadable floors for `PMMA1` and `PMMA2` (DP1). `PMMA2`'s A and E are round 1's derivation, not cited
  values. w = 0.965 for `PMMA2` is my assumption.
- "Nothing accumulates": true below the floor (rate exactly zero, `np.where`). Above it, between the floor and the
  fit's range, the extrapolated fit accumulates over game time (DP1).
- The cooling-equilibrium claim: T_valid ≥ T∞,max + δ, so a cooling node crosses the floor in finite time and
  reaches a state with zero rates. It holds.
- Not checked: FDS's behaviour below a fitting range (no network). The TGA fitting-range estimate is round 1's, not
  read from the paper.
