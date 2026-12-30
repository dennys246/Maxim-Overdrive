# Paper round 1, 5b PR (3b) owner-section edits: Architecture lens

Scope: I read only EXPORT and DIFF. I read the charter's "Design reviews" part and my lens, CLAUDE.md, O274–O279, and these sections in full: bodies.md §2, §6.2, §8 and §11; sem_stimuli.md §3.1, §4.1 and §7.4; sim_core.md §5.1, §6 and §9; tile_and_client.md §2.1 and §2.3; boundaries.md §6.4; the checklist items the diff edits; the new Known gap; and lesson 99. I also looked at `need_files.py` and `store.py` to check how far the format claims hold.

## Findings

**ARCH-1: BLOCKER.** bodies.md §11, the core node's transient, against O277 C3.
- **Defect:** The bar refines "the law's step … apart from the 0.1 s tick through `simcore.verify`" and requires "observed order 1 under refinement". O277 makes the warmth–tissue exchange lag by one **tick**, not one law step. Refining a cadence-1 law's step below the tick leaves the 0.1 s exchange lag in place. The error then floors at the splitting error, and the observed order goes to about 0. The new sentence "It is derived for warmth's partitioned scheme" says the derivation exists. The checklist (line 168) and O279 both say it is still to be re-derived "before measuring". So the design states a bar formula for the joint scheme, claims it covers the partitioned scheme, and refines the wrong time step.
- **Failure scenario:** The 3b author builds the convergence study exactly as §11 states, refining warmth's step at a fixed tick. The error stops falling below Δt ≈ 0.1 s, the order-1 assertion fails, and the obvious "fix" is to loosen the bar or drop the order check. A verification bar is never a future bar, and the contract as written can't be met.
- **Proposed fix (unverified):** State which step is refined. Either refine the tick itself, so the lag shrinks with it, or add the lag's error term to the bar. Write the bar as "re-derived for the partitioned scheme, measured at 3b" rather than "is derived". The Physics lens should confirm the error term.

**ARCH-2: SHOULD-FIX.** bodies.md §8.2, the need-file v2 `exchanges:` contract.
- **Defect:** `exchanges:` appears once, in passing, in warmth's paragraph. §8.2's own list of what a need file holds (stores, law, effectors, plant inputs, bands) does not include it. The following are contract another module depends on (the loader at a trust boundary, the tissue law, the registry, save and digest), yet none is stated in any design:
  - what an entry declares: name, target, unit, site set;
  - the unit rule: a W exchange into a K field;
  - whether the exchange's site set must equal the target's;
  - whether the exchange field is saved and digested;
  - how a cadence-N writer pairs with a per-tick reader that resets each tick;
  - the refusal "a target that isn't a body-law field is refused" (it exists only in O277 and checklist line 174);
  - whether a v1 file is still read or migrated.
- **Failure scenario 1:** A second need declares an exchange over site set `body` into `tissue.skin`. Tissue sums every exchange registered into its field, so it broadcasts or crashes; nothing says the load refuses it.
- **Failure scenario 2:** A cadence-10 need writes its exchange once per 10 ticks. Tissue resets it every tick, so 9/10 of the energy is lost, or all of it lands at once if the value is J rather than W.
- **Failure scenario 3:** The exchange's saved status is only implied by the `contact_exchange` reference. Under a one-tick lag, `warmth.skin` holds in-flight watts at every checkpoint. If it is built as derived, a save/load drops one tick of perfusion and replay from the save diverges.
- **Proposed fix (unverified):** Add `exchanges:` to §8.2's list with these rules, or point to the section that owns them.

**ARCH-3: SHOULD-FIX.** The O277 C3 refusal contradicts bodies.md §8.2 and §8.3.
- **Defect:** §8.2 says "An exchange into cells is deposited over a declared volume in metres", and §8.3's Air need "fits" by writing exactly such an exchange. O277 C3 and the checklist refuse any `exchanges:` target that isn't a body-law field. Either cell exchanges are declared somewhere other than `exchanges:` (unstated), or the refusal the checklist will build blocks the shape §8.3 relies on.
- **Failure scenario:** The Phase 2 air need declares its CO₂ exhalation in `exchanges:` with a cell target. The v2 loader refuses it, and §8.3's "It fits" is false without anyone having edited §8.3.

**ARCH-4: SHOULD-FIX.** Sum order of exchanges into one field, against need-order bit-identity (bodies.md §8.2 and §11; sim_core §5.1).
- **Defect:** "Tissue sums every exchange registered into its field" gives no order. The registry is assembled in need order (sim_core §6), and §11 and checklist §8.2 require "need order forward and reversed is bit-identical". With three or more terms, or sinks interleaved, a float sum in registry order changes with need order. sim_core §5.1 already has the pattern for accumulated fields ("readers sum them in sorted key order"), and the new mechanism neither cites nor follows it.
- **Failure scenario:** The checklist's planted second test-only exchange, plus a third added later, are summed in registry order. The forward/reversed need-order test goes red by one ulp, or it passes only by the luck of two-term commutativity.

**ARCH-5: SHOULD-FIX.** The one-tick lag is not stated in its tick-order owner (sem_stimuli.md §4.1).
- **Defect:** bodies §2 says sem_stimuli §4.1 owns "the order of body laws, need laws and couplings and what each reads". §4.1 says only that need laws read body-law fields "as step 3 left them". It does not say that step 3's tissue reads and resets the exchanges the need laws wrote at tick T−1. The lag that §11's bar depends on lives only in O277 and in §11's parenthesis. The diff does not edit §4.1.
- **Failure scenario:** A later edit to §4.1 moves needs before tissue, consistent with everything §4.1 states. The lag silently becomes zero, and §11's bar no longer describes the scheme.

**ARCH-6: SHOULD-FIX.** A new writer of `tissue.skin` is stated outside its owner (bodies.md §8.2 against boundaries.md §6.4 and sim_core §6 and §5.1).
- **Defect:** Warmth's paragraph states `tissue.skin`'s writers: "the `tissue` law and at `join` by the applier". boundaries §6.4 says "this table is their one owner" for the body store's writers, and its join row lists "body and item rows, holds, charges, pose, effectors, `failed`, motion state", which excludes tissue. sim_core §6's writer classes do not name the applier. The value the applier writes is "the steady state for the body's initials at the ambient" (O277 C1, PH2-N3). That means the applier computes a tissue physics result, against sim_core §5.1's "the applier … writes no outcome; laws resolve".
- **Failure scenario:** The ownership scan, built from §6.4, refuses the applier's handle on `tissue.skin` at join. Or the scan is widened ad hoc, and the steady-state solver is duplicated in the applier and drifts from tissue's sinks after `data/world/tissue.yaml` changes.

**ARCH-7: SHOULD-FIX.** O278 lets one need module declare another law's field perceivable (sem_stimuli.md §7.4).
- **Defect:** §7.4 now accepts "a … need-module declaration", with no restriction to the module's own fields. O278 has warmth's module declaring `tissue.skin` (a tissue body-law field) perceivable. Perceivability is a column of the field's registry entry (sim_core §6), so this splits ownership. Whether `tissue.skin` is perceivable then depends on whether warmth is registered.
- **Failure scenario:** A test builds a `NeedRegistry` with only the test-only need, which sim_core §6 and bodies §8.2 require. The tissue stimulus row reads `tissue.skin`, which is now not perceivable, so §7.4's completeness check fails, or the test quietly differs from shipped behaviour.
- **Proposed fix (unverified):** Restrict a declaration to the module's own fields, and have tissue's own registration declare `tissue.skin`.

**ARCH-8: SHOULD-FIX.** The `bodies` ledger: one combined exchange against one accumulator per signed term (bodies.md §8.2, O277 C3/C5, sem_stimuli §3.1).
- **Defect:** `warmth.skin` carries "perfusion less the point's evaporation" as one number. §8.2's general rule books an exchange "antisymmetrically … when it lands". The ledger keeps one accumulator per signed term, with perfusion and evaporation separate (sem_stimuli §3.1). Evaporation is not antisymmetric between core and skin, since it leaves the body. Once the two are summed, tissue cannot split them at landing. Nothing says who books the evaporation term, or when relative to the lag.
- **Failure scenario:** The ledger books evaporation when warmth writes it and perfusion when tissue reads it. A one-tick in-flight difference shows as residual every tick. Or both are booked at landing under the perfusion term, so the evaporation term reads zero and the "ledger closes over one world hour" test passes while hiding a mislabelled term.
- **Related, unstated:** whether the derived ledger accumulators are digested. If they are, a restore from a checkpoint restarts them at zero and the member digest diverges.

**ARCH-9: SHOULD-FIX.** O274 books a known physical term into the ledger's error detector (sem_stimuli.md §3.1). This is a finding against an owner ruling; I report it for the owner to weigh.
- **Defect:** The `bodies` ledger's residual is what conservation tests read to catch bugs (checklist: "drop the metabolic source, and the `bodies` ledger's residual goes red"). Under O274, body irradiance is booked into that residual in every fire scene until 6.1b. In any scene with a flame, the residual stops separating a bug from the deliberate unsourced watts.
- **Failure scenario:** A perfusion double count near a fire (exactly the planted bug from checklist line 246, "compute perfusion in tissue too") lands in the residual next to irradiance's watts. Any closure check near a flame must then tolerate the irradiance amount and misses it.
- **Proposed fix (unverified):** Book irradiance's unsourced energy as its own signed term, and point the red gate at that term.

**ARCH-10: SHOULD-FIX.** Where the body's thermal data lives: the archetype format and tile §2.1 (bodies.md §3.1, tile §2.1, O277 C4).
- **Defect:** C4 moves skin ε and ρc into the archetype, "so the archetype file's format version moves". The archetype format's owner, bodies §3.1 ("declares its parts, … site sets, … postures … and its gaze range"), is not edited. The core's capacity is "the body's less theirs", but the design never says where the body's total capacity comes from: mass and whole-body specific heat, per archetype or global. Tile §2.1 now states one archetype's figure (84.6 kg × 2,980 = 252 kJ/K). sem_stimuli §3.1 points the core to "the tile's heat store". So a second archetype has no defined core capacity.
- **Failure scenario:** A child archetype at 30 kg joins. The design gives it a core of 252 kJ/K less its skin, a capacity eight times too large. Or the implementer invents a field the archetype format never declared.
- **Second defect:** The tile §2.1 convection row now carries a live h_c of 3.4 W/m²·K, although the row is "superseded by `sem_stimuli.md` §3.1" and C4 makes h_c world data in `data/world/tissue.yaml`. That is one number in two homes, and an edit to `tissue.yaml` leaves the tile row stale. The keys of `tissue.yaml` (T_a, h_c) are stated in no design either.

**ARCH-11: SHOULD-FIX.** sem_stimuli.md §3.1 still claims cited ranges that O279 says don't exist.
- **Defect:** "a metabolic source (about 80 W basal, **M**), skin blood flow …, sweat … and shivering …, each within a cited range". The new Known gap says basal 80 W, the skin-blood-flow gains and the vasoconstricted floor have no primary source. O279 says such values go in "marked as unsourced, never presented as cited". The owner section still presents them as cited.
- **Failure scenario:** A later reader or reviewer takes "within a cited range" at its word, and the unsourced values are validated against nothing.

**ARCH-12: SHOULD-FIX.** A derived figure in tile_and_client.md §2.1 was not recomputed, although O279 says the derived figures were.
- **Defect:** The text still reads "The exchange volume's air (1.53 kJ/K) reaches the body's temperature in about 80 s (DPH, derived)". 80 s is 1,534 J/K ÷ (10 W/m²·K × 1.9 m²), which uses the old values. With the cited 3.4 W/m²·K over 2.0 m² it is about 226 s. I computed both by hand.
- **Failure scenario:** The edit claims every derived figure was recomputed. A later reader trusts the 80 s, which is off by 2.8×, the same class of error lesson 99 records.

**ARCH-13: NIT.** Stale restatements in checklists.md.
- Line 274 still says "the archetype's mass beside the core store's 70 kg"; the store is now 84.6 kg and 252 kJ/K.
- Lines 165–166 list "evaporation booking `sweat_rate`'s loss" among the skin sinks. Under O277 C3 and C4, evaporation travels in warmth's exchange, and tissue's sinks are convection and radiation only.

**ARCH-14: NIT.** bodies.md §13, "Owner sections this step edits", is stale. It omits sem_stimuli §7.4 (O278) and tile §2.1 (O279), which this step now edits.

**ARCH-15: NIT.** sim_core.md §9, member 8.
- "An `<f8` array" is stated for every digested `body_points` field, regardless of the field's registry dtype. It holds today because `store.py` keeps them all as float64, but sim_core §6 lets a field declare its own dtype, and no design says `body_points` fields are float64 only.
- O275's "which rows belong to which body is member 7's" did not reach the owner section.
- Pre-existing, outside the diff: bodies §12 still says scheme `sha256/raw-2`; sim_core §9 says `raw-3`.

**ARCH-16: NIT.** The Known gap `warmth-s-unsourced-body-values` omits tile §2.1's projected area (0.5 m²), still tagged "*from memory*" in the edited table. O279 lists only four unsourced values. The gap's title, "unsourced body values", reads as complete when it is not.

## Required check: cuts and moves

- **bodies §11's worked figures, moved to `reviews/bodies_code/pr3_heat/joint_scheme_figures.md`.** The figures were explicitly "for an illustrative body", and no module reads them. The bar's formula, its order-1 requirement and the plants that must go red stay in §11 and the checklist. Moving them is fine as a move. However, the replacement sentence is not a faithful stand-in (ARCH-1): it claims a derivation that the checklist and O279 say is still to be done. Rule words in the removed text: none.
- **sim_core §9, "loads (they never outlive their record)".** The cut text contains "never". The rule itself, "No load outlives its record", is stated in its owner, sim_core §5.1 ("Strikes resolve on their own tick"). The parenthetical was a restatement, so no rule was dropped.
- **tile §2.3's fuel-bed sentence**, from "counts as solid while its remaining fuel fraction is above zero" to "is solid while any fuel remains". No rule words. The meaning is the same predicate. Minor loss: the new wording no longer names the quantity read (the remaining fuel fraction), and "is solid" drops "counts as", which scoped the solidity to the blocked predicate. Not a weakening.
- **tile §2.1's "(2026-11-21)" and "therefore".** No rule words. The supersession and the location-dependence claim both stand. Nothing dropped.
- **sem_stimuli §3.1's overdrawn-absorption sentence.** The rule word "never" is kept: "never a prorated flux, which would make A's flux depend on B" survives intact. "A ledger residual" became "a residual"; the ledger is still identifiable from the preceding sentence. Not weakened. The O274 insertion makes all absorption a residual until 6.1b; see ARCH-9.
- **sem_stimuli §3.1's "245 kJ/K"**, replaced by "the tile's heat store". No rule words. The number now has one owner, tile §2.1, at 252 kJ/K, which is correct for one-owner. The capacity's per-archetype source is not in any design; see ARCH-10.
- **sem_stimuli §3.1's "in the body law".** No rule words. The stand-in's home is now bodies §8.2 ("its module holds the stand-in controller"), consistent with aae00927's plant and stand-in split. Nothing dropped.
- **Numbers another module depends on.**
  - The core capacity (tile §2.1) and the bar's form (§11) are still in design documents.
  - These are not: `tissue.yaml`'s reservoir keys, the archetype's new thermal fields, the `stand_in` and `exchanges:` keys of the need-file format, and the exchange refusal. They exist only in O277 or the checklist (ARCH-2, ARCH-10).
  - The O274 residual's number is deferred to measurement at build in the checklist, which is acceptable as "measured at step 3b".
- **Word budgets.** I counted whitespace-separated words on the diff's removed and added lines. Net change: bodies.md −3, sem_stimuli.md −1, sim_core.md −2, tile_and_client.md 0. Every design document is at or below its earlier size.

Not found:
- an owner section stating the `exchanges:` entry schema, the exchange unit, site set, cadence and saved rules, or the non-body-law refusal;
- a design statement of exchange summation order;
- the one-tick lag in sem_stimuli §4.1;
- `tissue.skin`'s applier writer in boundaries §6.4;
- the archetype format's thermal fields, or a per-archetype heat-store source;
- `data/world/tissue.yaml`'s keys in any design;
- the `bodies` ledger accumulators' digested status;
- a design statement restricting O278 declarations to a module's own fields;
- a v1→v2 need-file migration or refusal statement;
- projected area in the unsourced-values Known gap;
- the O274 Known gap file (deferred to build per the checklist, as expected).
