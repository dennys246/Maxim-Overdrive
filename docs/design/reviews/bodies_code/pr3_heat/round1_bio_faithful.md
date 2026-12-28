# Paper round 1, 5b PR (3b) owner-section edits: Bio-faithful integration

I read the charter's lens and its Design reviews part, O274–O279, every owner section named in the brief (bodies §8.1–§8.2 and §11, sem_stimuli §0–§3.3, §4.1, §4.6 and §7.4, sim_core §9, tile §2.1 and §2.3), the edited checklist items, sem_stimuli's checklist entry for the core (checklists.md around line 965), the new Known gap, lesson 99, PR (3a)'s bio_faithful.md N1, and the code the edits describe (`core/body/needs/registry.py::PlantStep`/`ControlStep` and `needs/run.py::_step_body`), read but not run. All design files shrank or stayed the same size (whitespace word delta: bodies −3, sem_stimuli −1, sim_core −2, tile 0).

## Findings

**SHOULD-FIX BF-1: bodies.md §8.2 (warmth paragraph) and sem_stimuli §3.1. The stand-in's read set is not contract, so "moves into Maxim unchanged" isn't held.**
- **Defect.** No design section says what the stand-in may read.
  - §8.2 says what the *law* reads ("its core and `tissue.skin`") and that "its module holds the stand-in controller".
  - The rule "the stand-in reads what rows will carry" exists only in a checklist sentence.
  - In code, `run.py::_step_body` passes the stand-in the plant's own `reads` dict and every store. These are float64 K, every tick. Nothing checks them against `perceivable`.
- **What Maxim's controller would get at M20.** `core_temperature` and the `thermo_skin`-pooled `tissue_temperature` rows, in celsius, rounded, and at the cognition rate under D14 (§4.6).
- **Failure scenario.** A later edit adds a plant read that is not perceivable. Two examples: a cell reduction of ambient air at a site (§8.2 allows one), or the reservoir's T_a. Today warmth's two reads are both perceivable, so there is no live leak.
  - The stand-in receives that read silently. It can use it, for example by feeding forward on T_a.
  - That makes a controller that cannot move into Maxim unchanged.
  - T17 would then flip on a controller Maxim can't reproduce.
- **Proposed fix (unverified).**
  - State in §8.2, or sem_stimuli §3.1, that the stand-in reads only perceivable fields through the rows' path: the same pooling (`core/stimuli/reduce.py`), and the rows' units and rounding.
  - Name the remaining difference as ANALOG: it runs at tick cadence, not cognition cadence.
  - Move the checklist's "reads what rows will carry" into the test list as a planted test: a non-perceivable read handed to `ControlStep` goes red.

**SHOULD-FIX BF-2: O278 and sem_stimuli §7.4. A need module declares another module's field perceivable.**
- **Defect.** O278 has warmth's module declare `tissue.skin` perceivable.
  - That field is the `tissue` law's (O277 C1: written by `tissue` and the applier).
  - PR (3a) Bio-faithful N1 asked for a *need's own* field (`core_temperature`), not a body-law field.
  - This puts the perceivable flag on `tissue.skin` with a module that does not own it, against "one owner" and "adding a need edits no other need".
- **Failure scenario.** Warmth is replaced or versioned, or a second need also reads `tissue.skin`.
  - In the first case the flag disappears or moves, and the `tissue_temperature` row's `reads` fails completeness for a reason unrelated to tissue.
  - In the second case, two modules disagree on one field's flag.
- **Proposed fix (unverified).** §7.4 says a need-module declaration covers only that need's own fields. `tissue.skin`'s flag is declared where the tissue field is registered.

**SHOULD-FIX BF-3: bodies.md §11, Validation. After O279 it is circular for the values O279 made inputs.**
- **Defect.** §11 still validates "tile §2.1's walk speed, emissivity and heat store … against cited data at build".
  - O279 made ε (0.98) and the heat store (252 kJ/K) *the cited values themselves*.
  - Comparing a parameter with the source it was copied from cannot fail. CLAUDE.md calls a test that cannot fail a BLOCKER.
- **Lesson 99's own thesis.** "Only validation against cited data catches them" now points at a check that catches nothing for these values.
- **What still validates.** An outcome against published data: the checklist's "validation against published two-node data", or the Known gap's whole-body two-node dataset. Neither is in §11.
- **Failure scenario.** A validation test asserts `data.epsilon == 0.98` with a citation and passes forever. A wrong combination, such as h_c with the wrong area or a wrong skin ρc, is never caught.
- **Proposed fix (unverified).** §11 says validation is on outcomes (a cooling or warming transient against a cited human dataset), not on inputs copied from sources.

**SHOULD-FIX BF-4: lesson 99. The cooling-rate claim, and the Maxim consequence that rests on it, is false as written.**
- **Defect.** The lesson says still-air convection at 10 against 3.4 W/m²·K is "2.9× too fast a cooling", and that "a body cooling 3× too fast would teach it a physics that isn't real".
  - 10/3.4 is the ratio of the *convective coefficient*, not of the cooling.
  - Dry heat loss is convection plus radiation. The linearised h_r at 37/15 °C is 4εσT̄³ ≈ 5.9 W/m²·K. I computed this here.
  - (10 + h_r)/(3.4 + h_r) ≈ 1.7× with the full area radiating, and ≈ 1.8× with an effective radiating fraction of 0.73.
  - Evaporation and metabolism lower the ratio further.
- **Failure scenario.** The lesson is "the evidence base for pushbacks to Maxim" (CLAUDE.md). It would carry a 3× figure into a Maxim argument when the measured effect is under 2×. That is the overstated-number pattern the lesson warns against.
- **The Maxim consequence is also unevidenced.**
  - No NPC regulates yet (M20, T17 future bar), so nothing has learned from the old numbers.
  - The consequence is a reasoned expectation and should be worded as one.
- **Proposed fix (unverified, number checked by calculation).**
  - Say "convective loss 2.9× too fast; dry loss about 1.7×".
  - Phrase the Maxim consequence as a prediction, not an observation.

**SHOULD-FIX BF-5: the Known gap `warmth-s-unsourced-body-values` and O279. The unsourced list is incomplete, so some stand-in values would enter as if cited.**
- **Defect.** The gap lists basal 80 W, the skin-blood-flow gains, the layer depths and the vasoconstricted floor, and says "these have none".
- **Unlisted values.** C7 puts these other Gagge stand-in values in `warmth.yaml`'s `stand_in`, all from the same secondhand reading of Gagge 1971 (sem_stimuli checklist: "Gagge, Stolwijk & Nishi 1971, **M**"):
  - the core and skin set points;
  - the sweat and shivering gains;
  - the basal skin blood flow term (6.3 L/m²·h in Gagge's form);
  - the vasoconstriction coefficient.
- **Failure scenario.** The author fills `stand_in` with those values. Only the listed four carry "unsourced" marks, so the set points and the sweat and shiver gains appear sourced by omission. O279 forbids exactly that ("never presented as cited").
- **Proposed fix (unverified).** List every `stand_in` parameter, or say "every stand-in parameter".

**SHOULD-FIX BF-6: bodies.md §8.2 (`warmth.skin`: "perfusion less the point's evaporation") and sem_stimuli §3.1. Evaporation is uncapped, and that divergence is unnamed.**
- **Defect.** Evaporation books the whole `sweat_rate` command as latent loss (checklist: "evaporation booking `sweat_rate`'s loss").
  - The new §8.2 text fixes this in contract: the warmth exchange carries "the point's evaporation".
  - No limit from the environment's evaporative capacity (skin wettedness ≤ 1, ambient vapour pressure, dripping) is stated or named as ANALOG.
  - Gagge's own model caps sweat evaporation at E_max.
  - The world has no humidity field, so the cap is unmodelled, but it is nowhere recorded.
- **Failure scenario.** An NPC sweats in a hot, saturated room and cools as if the air were dry.
  - At M20 Maxim's controller learns that sweating always works.
  - This is the "physics that isn't real" lesson 99 warns about, and it is larger than the ε correction.
- **Proposed fix (unverified).** Name it ANALOG in §3.1, or record it as a Known gap with a number (for example, latent loss at 100% RH against the commanded loss).

**SHOULD-FIX BF-7: tile §2.1, radiation bullet ("about 260 W … (derived)"). A recomputed figure rests on an unmarked assumption.**
- **Defect.** 260 W equals 0.98·σ·(310.15⁴ − 288.15⁴)·2.0 m² (I checked: 262 W). That is the whole DuBois area radiating.
  - A standing body's effective radiating area is a fraction of its surface, because limbs and torso see each other.
  - The plant per skin point does the same: it radiates every point to ambient with no self-view (sem_stimuli §3.1: "Bodies don't shade in v1").
  - The assumption is neither cited nor marked, while O279's edit presents the row's derived figures as recomputed from cited values.
- **Failure scenario.** Radiative loss is about 35% high (with a fraction of 0.73). That is the same size of error lesson 99 corrected for ε, but it is invisible in the table.
- **Proposed fix (unverified).** Mark the full-area radiation as an assumption (ANALOG, or *from memory*) or add it to the Known gap.

**NIT BF-8: the checklist (O277 mechanisms) and O277 C7. "Gagge 1971's proportional laws" misdescribes the form.**
- In Gagge's two-node model, skin blood flow is a ratio of the warm core signal to the cold skin signal, and shivering is a *product* of the cold core and cold skin signals. Neither is a proportional law on each error separately.
- A build that implements independent proportional terms "per the checklist" would not be Gagge.
- The Known gap's "coefficient on the core error" is a coefficient inside that ratio.
- Proposed fix (unverified): write the form, for example "Gagge 1971's two-node control equations: rectified signals from set points, combined as he combines them". ANALOG stays as the tag.

**NIT BF-9: lesson 99 and the Known gap. "Quoted from memory as 200, matched no source" overstates a search of two sources.**
- Only two implementations were found (pythermalcomfort's 120 and an ASHRAE statement's 50). Neither is the primary paper.
- I can't check, with no network, whether Gagge's original papers use 200. My recollection is uncertain, and this proposal is unverified.
- Proposed wording: "matched neither source found".

**NIT BF-10: tile §2.1 table and lesson 99. Secondary reads are shown as plain citations.**
- O279 records these reads:
  - Steketee was read "through two reviews";
  - de Dear and Xu were read "at the abstract".
- The table cell says only "Steketee 1973" and "de Dear 1997", and the lesson states "never having been measured (Xu …)" as fact.
- sem_stimuli has a **V/S/M** tag vocabulary for this. Mark ε as **S**, for example.

**NIT BF-11: O278 and §7.4. The code path to perceivable has no named exclusions for exchange and effector fields.**
- §7.4 names never-perceivable classes (material ids, table constants). The new route lets a module flag its own fields.
  - `warmth.skin` (W, an internal tissue flux, §1: "incident flux … internal to the tissue law") would fail the leak test.
  - So would an effector, which is the controller's own command fed back as a stimulus.
- Default-false and review hold them today. Naming them never-perceivable would make the rule checkable.

**NIT BF-12: O278 makes `tissue.skin` perceivable before its fidelity gap exists.**
- `tissue.skin` is one node over [0, 12.1 mm].
- A `tissue_temperature` row "at each declared depth" reading it hands Maxim a 12 mm column mean as the receptor temperature, which §1 places at 20–570 µm. That is averaging before a threshold.
- O201 R2 requires the "slower surface" Known gap with its number, and it isn't filed yet.
- Proposed fix (unverified): the perceivable declaration's planted test, or §7.4's change, cites that gap so the perceivable flag doesn't ship ahead of it.

**NIT BF-13: tile §2.1 heat store row and sem_stimuli §3.1 ("the tile's heat store"). Is the store a constant or per archetype?**
- O279 computes it as "the archetype's 84.6 kg" × 2,980 J/kg·K. sem_stimuli now names "the tile's heat store" as one value.
- If a second archetype has another mass, the contract doesn't say whether the core capacity follows the mass (faithful) or stays at 252 kJ/K.

**NIT BF-14: sem_stimuli's checklist entry for the core says basal "about 45 W/m² over 1.8 m²".**
- Tile §2.1 now says 2.0 m² (DuBois). 45 × 2.0 = 90 W, not "about 80 W". This is minor drift beside the new area.

**NIT BF-15: roadmap OD-C12 / M20. The stand-in's form (Gagge) isn't recorded where Maxim's controller is asked for.**
- "To move into Maxim" says nothing about what moves.
- Maxim's §3.3 question would benefit from knowing the world-side stand-in is Gagge's two-node control.

**NIT BF-16 (for Physics): bodies.md §11. "It is derived for warmth's partitioned scheme" claims a derivation that hasn't been done.**
- The joint backward-Euler bound (Δt/2)∫|T″| does not obviously cover the one-tick lag's splitting term.
- O279 and the checklist say "re-derived … before measuring". §11 should say the same, and say the partitioned scheme states its own error term, as §11 requires of "a higher-order scheme".

## The plant/controller split, as written

- The split is held in code: `PlantStep` has no `stand_in` or band, and `ControlStep` has no writable store.
- In design text it lives only in the decision O263 R3 and the checklist. bodies §8.2 says only "its module holds the stand-in controller", and no owner section states the split's contract (what each half is given). Together with BF-1, this is the gap.

## The sem_stimuli §1 leak tests against the new edits

- `warmth.core` and `tissue.skin` both pass §1's instrument test: a thermometer at the core or at the skin column.
- `warmth.skin` (W) and the `bodies` accumulators would fail the test. They are not declared perceivable, which is correct, but they are not named as never perceivable (BF-11).
- O274's residual doesn't leak: the flux a body receives is computed per point whatever the ledger books.
- The new O276 predicate is world geometry and feeds no percept.

## Required check (the coordinator's)

**The §11 worked figures moved to `reviews/bodies_code/pr3_heat/joint_scheme_figures.md`.**
- They were labelled "*Derived* for an illustrative body". No other module depends on them.
- The contract the bar depends on (the formula, observed order 1, the two plants that must go red) stays in §11 and the checklist.
- The move is fine. The only loss is that §11 now asserts a derivation for the partitioned scheme that doesn't exist yet (BF-16).

**Each trimmed sentence:**

1. **sim_core §9, "loads (they never outlive their record)".**
   - The removed text has "never". The same rule is stated in sim_core §8 at line 149: "No load outlives its record." No rule was dropped.
   - The parenthesis was the reason loads aren't members. That reason is now implicit, but the rule it rests on survives. No number is involved.
2. **tile §2.3, the fuel-bed sentence.**
   - "counts as solid while its remaining fuel fraction is above zero" became "is solid while any fuel remains". No rule word was lost.
   - Two NITs:
     - "Is solid" reads as a cell property, where "counts as solid" scoped it to the predicate. A reader could take it as a material state other laws see.
     - "Any fuel" no longer names the quantity tested (the remaining fuel fraction > 0, against a fuel-mass ledger after 6.0b). Equivalent today, ambiguous later. Not my lens; for Wire integrity or Physics.
3. **tile §2.1, "(2026-11-21)" and "therefore".**
   - No rule words. The date on the Tests bullet's supersession is still carried by the Convection bullet and sem_stimuli §3.1.
   - "Therefore" was only a logical link. Nothing dropped.
4. **sem_stimuli §3.1, the overdrawn-absorption sentence.**
   - "Never a prorated flux" is kept. "A flame's share" and "ledger" were removed.
   - The rule is intact. "A residual" now relies on the preceding sentence for "of the `bodies` ledger".
   - Until 6.1b (O274) there is no share to overdraw, so the sentence is inert, not weakened. NIT: restore "ledger" for an unambiguous referent.
5. **sem_stimuli §3.1, "245 kJ/K" became "heat store".**
   - No rule word. The number moved to its owner, tile §2.1 (252 kJ/K, cited). It is still in a design document. Fine, apart from BF-13.
6. **sem_stimuli §3.1, "in the body law".**
   - No rule word. Removing it matches the split (aae00927): the stand-in is no longer in the body law.
   - No design section now states where the stand-in lives beyond §8.2's "its module holds", or what it is given (BF-1).

**Numbers other modules depend on:**
- Still in design documents:
  - the heat store, h_c, ε and areas (tile §2.1);
  - basal 80 W (§3.1, **M**);
  - the effector units (§3.1);
  - member 8's dtype and order (sim_core §9);
  - the blocked predicate's top (tile §2.3).
- None was pushed to reviews/.
- The 13.3 kJ/K skin and 231.7 kJ/K core figures were illustrative and are cited in the checklist as "to re-derive". That is acceptable.

Not found:
- A design statement of the stand-in's read set or the plant/stand-in split contract.
- A never-perceivable rule for exchange or effector fields.
- An E_max or humidity cap on evaporation, or its ANALOG tag.
- An effective-radiating-area assumption or gap.
- The "slower surface" Known gap required by O201 R2.
- Gagge's set points and sweat and shiver gains in the unsourced list.
- A Gagge mention in OD-C12.
- Any word-budget growth in a design document.
- Any rule dropped by the six trims.
