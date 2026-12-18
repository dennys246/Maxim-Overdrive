# Round 1, Bio-faithful integration (B): deferred extent

**Read at:** `<worktree>` on `phase1/exact-catchup` at dd2ff9d. Maxim: the local ref `origin/main` 3e4e9f8df
(not fetched, read with `git grep`, nothing run).

**Summary:** 1 BLOCKER, 2 SHOULD-FIX, 2 NITs. The design hands nothing to an NPC directly: D, the thresholds and the
sleep schedule are internal fuel state, and every effect reaches the world as heat into a node and gas to
`pyrolysate_out`. Deferral itself is harmless to sensing **today**. A wake moves a node by at most ε_T = 0.05 K
(PMMA1's case: 8.2×10⁻⁴ K), and Phase 1's gas goes to the outside reservoir, which no NPC can smell. The real
perception risk is the new inert regime (R4). With the only cited kinetics, it is where nearly all the behaviour
change lives, and the contract leaves its boundary with the stepped regime undefined.

### B1 BLOCKER. deferred_extent.md::§1: the inert and stepped regimes overlap when T_valid ≥ T_cut, and the contract doesn't say which one wins

§1 defines inert as T < T_valid and stepped as T ≥ T_cut. It allows T_valid ≥ T_cut ("has no deferred regime"), and
§6 says "any value is legal". For T in [T_cut, T_valid) both definitions hold. This is the expected case for the one
cited set: §9 says PMMA1's fit comes from data "hundreds of kelvin hotter", and T_valid defaults to the bottom of the
fitting range.

**Failure scenario:** a PMMA object is heated slowly from 25 °C toward ignition (a radiator, or a fire next door at
0.1 K/s). If the stepped regime wins, it pyrolyses along the fitted Arrhenius curve, R4 is a no-op above T_cut, and
§9's decay problem is untouched. If the inert regime wins, nothing happens until T_valid. I integrated the fit from
298.15 K to T_valid at a constant ramp (scratchpad `bio_faithful/r.py`):

| T_valid | ramp | extent the fit applies below T_valid | φ left (n = 1) |
|---|---|---|---|
| 473 K | 1 K/s | 0.185 | 0.83 |
| 473 K | 0.1 K/s | 1.85 | 0.16 |
| 523 K | 1 K/s | 1.26 | 0.28 |
| 523 K | 0.1 K/s | 12.6 | 3×10⁻⁶ |

Which reading is in force decides whether a slowly heated object has given off most of its component before T_valid
or none of it. That decides every pre-ignition signal an NPC can perceive: the endothermic sink in the surface
temperature (radiance and contact read surface temperature, sem_stimuli §2.2), mass loss, and, once gas reaches
cells (fire_model §2, D26), the gas. The chemistry loader (6.0b/v2), the solid (6.1) and the closed-form test in §8
all depend on this answer, so it is contract.

**Fix (unverified):** state the precedence in §1 (one rule, with T_valid and T_cut both named), and add a case at
T_cut ≤ T < T_valid to §8's tests.

### B2 SHOULD-FIX. deferred_extent.md::§1, §9: a provenance floor makes pyrolysis start at one fixed temperature with a jump, an artefact NPCs could learn

§1 calls the inert regime "a statement about the material, not an approximation". By its own definition, though,
T_valid falls back to "the bottom of the fitting range when no lower evidence is read". That is the edge of the
available data, not a measured onset. Below it k = 0; at it k jumps to the full Arrhenius value. Computed for PMMA1
(`bio_faithful/n.py`): at T_valid = 523 K, k goes from 0 to 0.044 s⁻¹, so 2.2% of the component per 0.5 s step
switches on within one step. At 473 K it is 0.4% per step.

**Failure scenario:** in real thermal decomposition the apparent onset shifts upward with heating rate. That is why
a slow cook-off smokes and chars at a lower temperature than a flash-heat. B1's table shows the fitted law does the
same. With the inert floor, every slowly heated PMMA object starts pyrolysing at exactly T_valid, whatever the
heating rate, and with a step onset. A predictive learner trained on fire precursors would learn "decomposition
begins at T_valid" as a law of the world. That regularity comes from which papers were read, and it is the kind a
continuous-physics world would never produce. A step onset is also exactly what an onset-salience detector fires on.
Maxim plans one: origin/main `docs/plans/archive/roadmap_1_1_to_1_3.md` item 18, "salience = f(onset, level)". This
is not a bug in deferral, and R4 was the owner's choice against two worse options (§9). But the design calls it
non-approximate, and no known gap records its perceptual and outcome cost.

**Fix (unverified):** have §1 and §9 call a range-bottom T_valid what it is: an assumption with a known divergence
(an ANALOG in sem_stimuli's tags). Record the numbers in the known gap
`fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics`, or in a new one. They are the extent suppressed per
heating rate (the table above) and the onset jump k(T_valid)·Δt. Add a trigger: the first stimulus row that reads a
pyrolysis-driven field (gas per breath, or a mass/char appearance channel).

### B3 SHOULD-FIX. deferred_extent.md::§3 (and deferred_extent_note.md::§5): "below any sensor's resolution" is claimed but never derived for gas, and the gas side gets periodic, synchronised pulses

Note §5 says that with thresholds derived as §3 asks, a deferred extent stays "below any sensor's resolution". But §3
derives ε_m and ε_T from §4.6's cone-calorimeter spreads, which are fuel-side measurement digits. No receptor enters
the derivation. For heat the claim holds by a wide margin: ≤ 0.05 K at a node, 8.2×10⁻⁴ K at PMMA1's mass wake. Gas
is a different scale entirely:
- A wake releases ε_m of the node's component in one step. At 25 °C (PMMA1's k, n = 1) continuous physics would
  release that over 306 steps (153 s). The pulse is 306× the per-step continuous release, and at 20 °C the factor
  is 500.
- At constant T the pulses are strictly periodic (every 306 steps). That is a clock in the world that real
  off-gassing, continuous and noisy, never offers.
- Objects that enter sleep on the same tick at the same T and φ (everything built at construction, at one ambient)
  have identical integers, so they wake on the same tick. A whole room off-gasses in lockstep.

Odour detection thresholds are in the ppb to ppm range (memory, not read), so a node-scale pulse of 2.87×10⁻⁵ of a
component in one tick into one cell's air can be orders of magnitude above the continuous concentration. Today no NPC
can sense it: fire_model §2 sends Phase 1's gas products to the outside reservoir, sem_stimuli §2.2 lists "gas per
breath" as a later row, and Maxim's SMELL modality is a stub (origin/main `src/maxim/agents/modality.py:42,116`). It
also needs a reaction with T_valid < T_cut, which no cited set has yet (see B1). The design records none of this, so
when Phase 2's per-species zones (D26) land, nothing will flag it.

**Fix (unverified):** cut "any sensor" from the claim, saying only the solid's own state is bounded. Add a trigger,
or a known gap with the numbers above, owned where gas reaches cells: the first gas or smell stimulus row must check
a wake pulse against its receptor's threshold, or the release must be spread there. The bound in §3 is per node mass,
not per receptor.

### B4 NIT. deferred_extent.md::§6: D, the thresholds and the sleep schedule aren't listed as never perceivable

`torch_pilot.md` §2, `kinematics.md` and `subcell_solids.md` §9 each name their internal state "not perceivable"
(sem_stimuli §7.4). The default (false) already holds this. But s* is an exact prediction of when an object will next
release heat and gas, so a field opened by mistake would give an NPC foreknowledge. One line in §6 makes it a
reviewed refusal.

### B5 NIT. deferred_extent.md::§4 "Wake": it doesn't say that observation never forces a wake

§4 lists contact, flux, `imagine` and actions as forcing. It doesn't say that a frame publication, a reduction or an
NPC's sensing of the object neither wakes it nor applies D. If any read path applied pending extent, the act of
looking would change the world (by up to ε_T or ε_m), and the result would depend on who observed. One sentence
closes it.

## What I checked

- `deferred_extent.md` whole; the note; O194; the fire_solid/fire_model diff; the two known gaps on the cutoff;
  `sem_stimuli.md` §0–§2.3 and §7.4; `npcs_and_sem.md` on clocks and sleep (§1, §2.4, the perceived-time table); fire_model §2 on
  where gas goes in Phase 1; the Bio-faithful lens and "Design reviews" in `code_review.md`.
- Computed, not asserted (scratchpad `bio_faithful/n.py`, `r.py`, with the repo venv): PMMA1's k at 293, 298 and
  303 K; the mass-wake period (500, 306 and 191 steps); m per step (about 10¹² quanta, so no rounding loss of note);
  heat at the mass wake (8.2×10⁻⁴ K, scaled from the known gap's 0.008 K at 2.8×10⁻⁴); k(T_valid)·Δt; the extent below
  T_valid along ramps.
- Clocks: deferral uses only the integer tick. Wake timing doesn't depend on the time dial or the wall clock, and
  sleeping NPCs (npcs_and_sem §2.4) are unaffected. The only time-related leak is B3's periodic pulse.
- The heat jump: ≤ ε_T at an object node, which reaches tissue only through the contact and tissue laws. It is well
  under warmth-detection thresholds (about 0.1 K and above; memory, not read). No finding.
- Maxim (origin/main 3e4e9f8df, read only): searched "olfact", "odor", "odour", "habituat", "onset" in `src/` and
  `docs/plans/`. SMELL is a stub, and onset salience is planned (item 18). Nothing here needs a Maxim change, and no
  Maxim assumption is contradicted. B2 and B3 are world-side defects, not pushbacks.
