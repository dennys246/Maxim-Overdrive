## Physics: delta round 2 on the fold at 865ebe0a (diff e5e884b..865ebe0a)

I read `git diff e5e884b 865ebe0a` in full: `fire_solid.md`, O217's record and index line, `sim_core.md` §5.1,
`subcell_solids.md`, `torch_pilot.md`, `checklists.md`, the 6.0b and 6.1 plans and the roadmap row. I also read
`amendment.md`'s "Fold of delta round 1", my round-1 report (`delta1_physics.md`), `world_model.md` §1.1 and §3,
`sim_core.md` §5.1 in context, and `data/materials/core.yaml`. Every status below is read from the tree, not from the fold's
"Where" column. I ran three things with the worktree's venv (numpy 2.5, scipy 1.18); the methods are under "To rerun".
(1) The author's `_durable/fire_solid_amend/nfd1/options.py`, copied to scratch and run unchanged. Its output is
byte-identical to `options_out.txt`. Its exact-mean column and its (b) column equal my round-1 `skin_out.txt` (the "true"
and "O217" rows) to every printed digit. (2) `probe.py`, which reuses `options.py`'s option-(a) column: a 50 mm skin under
(a); (a) plus heat's own vertical conduction across cell faces inside the skin; and (a) plus a lateral loss to a cold
neighbour, with three ways of spreading it over the profile. (3) The skin depths from `core.yaml`.

### Status table

| Id | Status | Evidence |
|---|---|---|
| NF-D1 | fixed | The defect I named is closed in the contract and gated. The cells under a contact were cold, and no row read them. `fire_solid.md` §3.2 lines 173–176 now say the skin "is the overlapped cells' sub-cell profile: each cell's field is the volume integral of the skin and its part below". §5.4 line 379 moves the skin into Δ(cells) (no double capacity). §6 line 431 grades "the cells' means under it against the erfc profile's cell averages", with "a skin outside its cells (NF-D1)" as its named failure. `6_0b_fuel_objects.md` item 2 (lines 42–48) carries that test, a test per other writer, a bit-identical rerun in another key order, a cost bar and the fallback to the owner. O217 says the same. **Reproduced:** (a)'s top cell is 0.114/0.228/0.438 at 600 s and 0.180/0.358/0.601 at 1,500 s against exact means of 0.114/0.228/0.437 and 0.180/0.356/0.598 (P-S9 concrete, 0.2/0.1/0.05 m). The shipped concrete gives 0.196/0.387/0.627 against 0.196/0.384/0.626 at 1,500 s. The flux is 0.9998–1.0001 and E/E_cf is 1.0000 to 1,500 s. O217's "within 0.003 to 1,500 s at every spacing" holds (the largest gap is 0.003). In 1D, (a) conserves energy (by construction) and is grid-independent to 1,500 s. **This doesn't establish (a) as the design states it.** `options.py` solves one monolithic implicit column: skin, remainder and cells to 1.5 m together. The design splits that work between the contact cluster's solve and heat's law and never says how. That gap is ND2-1 below, a new finding in the fold's own text, not a reopening of NF-D1. |
| P-B2 (with NF1) | deferred | The plan carries the work. `6_1_solid.md` item 7 (lines 41–46) states the ℓ²/12 finding ("0.04% for a 0.3 m quadratic"). It names two tests that can fail: a profile with structure at segment scale whose centre error, computed before the run, exceeds the bar; or each segment's average against ∫q directly. It adds a remainder segment and an index permutation. The bar is derived from segment quantisation. The trigger is 6.1's code. §6 line 428 no longer claims that the quadratic catches centre sampling ("centre sampling only on the profile 6.1 picks for it"). One residue for 6.1, unverified: with equal-area strips, an index permutation leaves the area-quantile times unchanged (round 1, measured cyclic shift). So the permutation turns the row red only through the direct per-segment test or the remainder segment's unequal area. Whoever builds item 7 should plant it and watch it go red. |
| P-B3 | deferred | The plan carries the work. `6_1_solid.md` item 4 (lines 26–30) adds the energy check as a second gate: a constant h before the flash, then stored-energy gain equal to the absorbed input. It turns red with convection left on while flaming. It cites my verified numbers (1.000000 against 0.880) and says why the flame-path row alone can't see the defect. Item 7 (line 50) derives its bar before measurement. The trigger is 6.1's code. NIT for the builder: §4.4 line 232 keeps re-radiation on while flaming, and my verified check ran with radiation off. The check's "stored gain = absorbed input" holds only with re-radiation off or booked as an output. |
| NF-D2 | fixed | §6 line 429: "inert, losses off, constant k and c … against the Beer–Lambert closed form superposed and shifted". `6_1_solid.md` item 4 says the same. The closed form is named, and "inert" is stated. O220's record still reads "the heater solution". Records don't change, and §6 owns the row. My round-1 caveat stays unverified: whether FDS's two-flux model carries in-depth emission, which "losses off" would also have to switch off. |
| NF-D3 | fixed | `6_1_solid.md` item 7, line 45: "The bar comes from segment quantisation, about ℓ·\|dt_ig/dx\| at each quantile". §6 line 428 says "within a bar from segment quantisation". |
| NF-D4 | open (NIT) | **I don't accept `rejected`, because the reason rests on a measurement the tree doesn't carry.** The fold says the drift past t_h "is the cell scheme's; 6.0b's contact study measures it". But `6_0b_fuel_objects.md` line 39 runs the study "at 600 and 1,500 s" only, and §6 line 431 grades 600 and 1,500 s only. Under (a), past t_h, the error is real and depends on dx. On the shipped concrete at 3,600 s, the flux is 0.9836/0.9836/0.9940 of the closed form and the top cell is 0.302/0.554/0.750 against 0.303/0.540/0.747 (`options_out.txt`, reproduced). The +0.014 at 0.1 m is in a cell lying wholly inside the skin, so it comes from the coarse remainder below the skin. It is 1–3%, far below the cell-mean error the skin replaced, so the physics argument is reasonable. The fix is one line either way: add the longest world contact (or 3,600 s) to item 2's study with its derived bar, or record the past-t_h error as a Known gap with these numbers. |
| NF-D5 | open (NIT) | Half fixed. I checked the depths: 3√(α·1,500 s) is **104.2 mm** for `core.yaml`'s concrete (k 1.7, ρ 2,400, c 880, α 8.05×10⁻⁷) and **418.9 mm** for its steel (k 50, ρ 7,850, c 490, α 1.30×10⁻⁵). §3.2 line 173 (104 mm) and O217 (0.42 m) are right. **Left:** §3.2's "Why" (line 171) still gives 14·ΔT, 56·ΔT and 39·ΔT. Those are k 1.4 values; the shipped concrete gives 17·ΔT, 68·ΔT and 43.6·ΔT. NF-D5 named that line. The fold's new 6.0b item 2 (line 43) also quotes 0.180/0.358/0.601 against 0.180/0.356/0.598, which are the k 1.4 concrete's. A builder grading `core.yaml`'s concrete gets 0.196/0.387/0.627 against 0.196/0.384/0.626. The steel point (0.42 m against a 0.4 m feature) now matters more under (a); see ND2-2. |

**Counts:** 3 fixed (NF-D1, NF-D2, NF-D3), 2 deferred (P-B2 with NF1, P-B3), 0 rejected, 2 open (NF-D4, NF-D5, both NIT).

### New findings

**ND2-1. SHOULD-FIX. `fire_solid.md::§3.2` "It is the overlapped cells' sub-cell profile … every other writer … updates
the profile, not the mean alone" (lines 173–176) and line 185 ("the skin's far boundary"); O217's rule. The rule says who
must update the profile, not how. Three interfaces between the contact law and heat's law are undefined, and the plan's
writer tests can't fail for a wrong choice in two of them.**
1. **Depth conduction inside the skin.** At 0.1 and 0.05 m, cell faces lie inside the 104 mm skin (at 0.10 m, and at 0.05
   and 0.10 m). The contact solve already conducts there. Nothing says heat's law must skip those faces, and today's heat
   law conducts across every solid face. Measured (`probe.py` P2): (a) plus heat's vertical conduction by cell means
   across faces inside the skin, the update spread over each cell's nodes. Energy is conserved to round-off. At 1,500 s
   the flux is 0.9999/**1.0664/1.2473** of the closed form and the top cell is 0.196/0.369/0.592 against
   0.196/0.384/0.626 (shipped concrete, 0.2/0.1/0.05 m). This is a cross-grid difference that appears only on the finer
   grids.
2. **The far boundary.** The old text "its far node couples to the cell mean" was deleted. Under (a), nothing now says
   what the skin's last node exchanges with (the cell's remainder below the skin, whose temperature is only implied by
   mean minus skin), or which law owns that flux. Line 185 still names "the skin's far boundary" as where dx enters.
3. **How a writer's change is spread over the profile.** Lateral conduction, deposits and damage change a cell's energy;
   nothing says how that change is distributed over depth. Measured (P3): a lateral loss to an ambient neighbour, by
   cell means. Spread as a uniform shift, it breaks the maximum principle: nodes fall to −0.0037·ΔT below ambient at
   0.1 m, 600 s (about −1.9 K for a 500 K contact). The top cell at 0.05 m, 1,500 s reads 0.548. Spread in proportion
   to each node's excess, or per node, it reads 0.558, with no undershoot. The uniform shift moves 2% of ΔT and
   undershoots by under 0.4% of it. That is small, but it is the spread the damage law then thresholds (§3's "decide at
   the point").

**What the plan catches.** 6.0b item 2's writer test ("the cell's field stays the profile's integral and energy is
conserved") passes all three readings: each conserves energy and keeps the integral. §6's contact row (line 431) catches
reading 1 (25% flux at 0.05 m) and probably a wrong far boundary, since both show in a 1D column. It cannot catch reading
3: in the 1D closed-form scene there is no lateral flux. **Failure scenario:** 6.0b spreads heat's lateral exchange as a
uniform shift over the profile. Every named test is green. Near a contact patch's edge, the deep nodes sit a few kelvin
below ambient, the hot top stays hotter than it should, and damage's point evaluation on the profile overstates the
depth above `degrade_above_c`. No row measures that against a reference.

Why it is SHOULD-FIX, not BLOCKER: the largest error (reading 1) has a gate that goes red, and the ungated one is a few
percent of ΔT. It is still contract by the design rule, because heat's law depends on it. Two pieces would close it
(unverified as a design; the numbers are measured): §3.2 naming which law owns depth conduction within and at the bottom
of the skin, and 6.0b item 2 adding a test that can fail for the spread. That test could be a bounds check (no profile
node outside the range of its boundary and initial temperatures; P3's uniform shift turns it red) plus a 2D reference
for a patch edge.

**ND2-2. SHOULD-FIX. `fire_solid.md::§3.2` and O217: under (a) the skin is counted in the cells it overlaps, but its
depth isn't bounded by the face material's own thickness.** Under the first ruling the skin sat on top, so a deep skin
was only extra capacity (`finite.py`, round 1: flux unaffected to 1,500 s on a 0.4 m steel plate). Now it overlaps
cells. Steel's 418.9 mm skin on a minimal 0.4 m steel feature (the thin-feature floor of two 0.2 m cells) reaches
18.9 mm into whatever lies behind. **Failure scenario:** a slab rests on a 0.4 m steel plate over air. Either the skin's
last 18.9 mm counts in air cells and §3.1's "no law heats air cells" guard goes red, which is loud; or it overlaps
another solid and runs steel's α through that material, which is silent. The design says neither "clip at the material's
extent" nor what happens at a material change inside the skin's depth. Concrete's 104 mm skin is unaffected by any
feature ≥ 0.2 m.

**ND2-3. NIT. O217's evidence line cites `options.py` for "0.88, 0.92, 0.96 at 1,500 s for a 50 mm skin".** `options.py`
runs no 50 mm skin. Those are my round-1 `skin.py` numbers with the skin on top (P-S9 concrete: 0.8795/0.9162/0.9588).
Under the ruled placement (a), a 50 mm skin gives 0.893/0.959/0.959 (P-S9 concrete) and 0.856/0.952/0.952 (shipped),
and at 3,600 s 0.76–0.98 (`probe.py` P1). The conclusion that 50 mm misses at 1,500 s stands, so the ruling is
unaffected; the citation and placement are wrong in a record. The fix goes in amendment.md's fold notes, since records
don't change after merge.

**Out of my lens, for Determinism and Wire.** Where the skin covers a whole cell (0.05 m: cells 0 and 1), the cell's
field and the skin's nodes are two stored copies of one quantity: §5.4 digests both and §5.5 saves both. Nothing in
§5.5's load checks requires them to agree, or says which one is derived.

### To rerun

The scripts are in `_durable/fire_solid_delta2/delta2_physics/` ( `options.py` copied unchanged, `probe.py`,
`rerun_out.txt`, `probe_out.txt`, `probe_ps9_out.txt`). They are not durable, so the method is below.
- **options.py:** run unchanged with `python -I`. `diff` against `_durable/fire_solid_amend/nfd1/options_out.txt` is
  empty.
- **probe.py:** uses `options.column_in` (skin nodes of about 0.5 mm over the top S; each cell's remainder below S as one
  node; cells of dx to 1.5 m), backward Euler with dt 0.05 s, the surface held at ΔT = 1, and concrete k 1.7 with α
  from `core.yaml` (or `K=1.4 A=6.8e-7` for P-S9's).
  - **P1:** S = 50 mm.
  - **P2:** after each implicit step, heat's explicit vertical flux k(T̄_c − T̄_c+1)/dx·dt across each cell face strictly
    above S, added to the receiving cell's nodes and taken from the giving cell's as a uniform temperature shift.
  - **P3:** after each step, each cell holding skin nodes loses k·T̄_c/dx·dt (one lateral face, neighbour held at 0),
    spread three ways: a uniform shift; in proportion to each node's T; per node, k·T_i/dx²·dt/ρc.
  - The reported quantities are q over k/√(παt), the cell means against the exact mean of erfc over the cell, and the
    minimum node temperature.
- **Depths:** 3√(α·1,500 s) with α = k/(ρc) from `core.yaml`: concrete 0.1042 m, steel 0.4189 m.
