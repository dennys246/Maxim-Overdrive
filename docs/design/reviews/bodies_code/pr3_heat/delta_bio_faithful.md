# Delta round, 5b PR (3b) paper fold: Bio-faithful integration

Read: `fold.diff`, `fold.md`, my round-1 report, and these at the fold commit: `bodies.md` §3.1, §8.2, §11;
`sem_stimuli.md` §2.2, §3.1–§3.3, §4.1, §4.6, §7.4; tile §2.1; O274, O277, O278, O279; both Known gaps; lesson 99;
`checklists.md`, at "Warmth's plant", the PR (3b) deferrals and the SEM stimulus laws entry. I checked by `grep`
that `core/stimuli/reduce.py`, any `tissue` law module and any `thermo_skin` binding are absent from `src/`. I
recomputed the lesson's and the radiation figures with Python. I ran no tests and made no network calls.

## Status of round-1 findings (reviewer-set, O25)

| Finding | Status | Evidence read |
|---|---|---|
| BF-1 stand-in read set | **fixed** (residuals N1, N4) | `bodies.md` §8.2 effectors bullet: "reading only perceivable fields through the rows' pooling, units and rounding". Checklist "Warmth's plant" has the plant: "a non-perceivable read handed to `ControlStep` goes red". The rule is contract now. The pooling and rounding half can't be met at 3b (N1), and the cadence difference I asked to have named as ANALOG isn't (N4). |
| BF-2 foreign perceivable flag | **fixed** | O278 is retitled and its text reads "warmth's module declares `warmth.core` … tissue's own registration declares `tissue.skin`". §7.4 reads "a module's declaration of its own field". Checklist :333–334 matches. |
| BF-3 circular validation | **fixed** (residual N7) | §11: "on outcomes, never on an input copied from its source: walk speed; the integrated radiative coefficient against de Dear 1997's whole-body 4.5 W/m²·K; cooling and warming transients …". The emissivity and heat-store input checks are gone. |
| BF-4 lesson 99's 3× | **fixed** (residual N8) | The lesson reads "2.9× the convective loss … the dry loss … was 1.6× (566 W against 353 W, derived)". I reproduced 566.3 W (h 10, ε 0.95, 1.9 m²) and 353.4 W (h 3.4, ε 0.98, 2.007 m²) at 34 °C skin in 15 °C air. The Maxim consequence is now "a prediction, since no NPC regulates yet (M20)". |
| BF-5 incomplete unsourced list | **fixed** | The gap's bullet "Every stand-in parameter": set points, sweat and shiver gains, basal skin blood flow, vasoconstriction coefficient. O279 amendment 4 says the same. |
| BF-6 uncapped evaporation | **fixed** (residual N3) | `known_gaps/sweat-evaporates-whatever-the-air-holds.md` is filed, with "the commanded latent loss against E_max at 100% relative humidity" as its number-to-be. |
| BF-7 full-area radiation unmarked | **fixed** (residual N2) | Tile §2.1: "(derived; full-area radiation unsourced, O279)". The gap's "radiating area" bullet. O279 amendment 4. §11 validates against de Dear's h_r. |
| BF-8 Gagge's form | **fixed** (residual N5) | O277 C7 reads "two-node control on the core and area-mean skin signals". The checklist reads "skin blood flow a ratio of the warm core and cold skin signals, shivering their product". This matches Gagge's form as I know it (from memory). |
| BF-9 "matched no source" | **fixed** | The lesson reads "matched neither source found (120 and 50)". The gap reads "which neither gave". |
| BF-10 secondhand reads shown plain | **fixed** (residual N6) | Tile shows ε as "Steketee 1973 (**S**)". The lesson marks de Dear and Xu "abstract". O279 records the depth of each read. An abstract is a primary read, if a partial one, so a plain citation in the table is defensible. |
| BF-11 exchanges and effectors | **fixed** | §7.4: "exchanges and effectors never are". O278 says it too. Checking it is a build mechanism: a registry test fails if an `exchanges:` field or an effector carries the flag. Deferred to the 3b build, trigger: registration of `warmth.skin`. |
| BF-12 `tissue.skin` before its gap | **fixed** | Checklist :334: "`tissue.skin` through tissue's registration, citing the slower-surface Known gap (BF-12)". Checklist :162: "that surface's slowness a Known gap with its number". The gap itself is filed at build, and that is its trigger. |
| BF-13 store per archetype | **fixed** | `bodies.md` §3.1 lists mass and whole-body specific heat, and says "the core's capacity is their product less the skin columns'". Tile's row reads "per archetype". |
| BF-14 45 W/m² × 1.8 m² | **fixed** | Checklist :976: "about 80 W (unsourced; 45 W/m² over tile §2.1's 2.0 m² would be 90 W)". |
| BF-15 Gagge in OD-C12 | **deferred** | OD-C12 (roadmap :387) still doesn't name the stand-in's form. Reason accepted: it is a NIT, and the row is roadmap text, not contract. The form is already ruled (O277 C7), so the author's reason "when 3b's code names it" is weaker than it needs to be, and the row could take it now. Trigger: 3b's build PR that lands `warmth.py`'s stand-in. |
| BF-16 "it is derived" | **fixed** | §11: "a higher-order or partitioned scheme (the exchange's one-step lag, §8.2) states its own term before measuring". |

Counts: 15 fixed, 1 deferred, 0 rejected, 0 open.

## New findings in the fold's text

**SHOULD-FIX N1: `bodies.md` §8.2 (effectors bullet) and checklist "Warmth's plant". The stand-in must read "through the rows' pooling, units and rounding", and none of the three exists at 3b.**
- **Defect.**
  - The pooling is `core/stimuli/reduce.py` (sem_stimuli §3.2). It doesn't exist in `src/`, and the checklist builds it in "The SEM stimulus laws" step (checklists :954ff, :1062), after 3b.
  - The rows' rounding isn't frozen: sem_stimuli §2.2 says `tissue_temperature`'s "`valid` range and rounding freeze with the tissue law's PR". No 3b checklist item freezes it, and `core_temperature`'s rounding is unstated too.
  - The stand-in's skin input is "the area-mean skin node", a mean over every skin point weighted by area. A binding table can declare such a binding, since the grammar allows one. But Phase 4's first body (sem_stimuli §3.3) has regional root sensors such as `skin_hand_left_temp`. The area weights are body geometry, which no stimulus row carries. So at M20, Maxim gets regional means without the weights needed to rebuild the stand-in's input unless a whole-body `thermo_skin` binding is in the agent's table. No text requires that binding.
- **Failure scenario.**
  - 3b hand-rolls an area mean of `tissue.skin` in float64 K inside `ControlStep`. That is a second pooling, against "one owner".
  - The only plant (a non-perceivable read goes red) passes, because both fields are perceivable. Nothing tests pooling, units or rounding.
  - Later `reduce.py` lands with its own summation order and a rounding quantum. The stand-in's input then differs from any row Maxim receives, so "moves into Maxim unchanged" is false.
  - T17 would then be judged against a controller whose input Maxim never sees.
- **Fix (unverified), either of:**
  - (a) 3b lands the `thermo_skin` area-mean helper where `reduce.py` will live and the stand-in calls it. sem_stimuli §2.2 freezes both rows' units and rounding in 3b. The stand-in's skin input is named as a whole-body `thermo_skin` binding, which an agent's table must carry at M20.
  - (b) §8.2 says that until the SEM stimulus laws step, the stand-in reads the perceivable fields in K with its own area mean, and that this is ANALOG. The checklist adds, at that step, a planted equality test: the stand-in's inputs equal the bound rows, bit for bit.
- **Which part is contract.** The rounding freeze and the binding the stand-in names are contract and fold here. The equality test is a mechanism and may go to the build with the trigger "`ControlStep`'s inputs coded".

**SHOULD-FIX N2: the Known gap `warmth-s-unsourced-body-values` ("The radiating area") and `bodies.md` §11. The design's own numbers already predict the radiation miss, and the gap carries no number.**
- **Defect.**
  - Full-area radiation at ε 0.98 gives an integrated coefficient of 5.86 W/m²·K linearised, or 5.87 by the exact secant, at 34 °C skin and 15 °C air. I computed both.
  - That is 1.30× de Dear's 4.5 W/m²·K, about 52 W too much loss over 2.007 m² at those temperatures.
  - The gap says what radiation is validated against but not by how much it is expected to miss. CLAUDE.md requires Known gaps "with numbers". Lesson 99's thesis is that a number is checked before it becomes contract, and this one can be checked today.
  - The validation bar against 4.5 also needs a tolerance derived from de Dear's scatter and written before measuring (CLAUDE.md, B30). That is a build mechanism, deferred to the 3b build with the trigger "the radiation validation test written".
- **Failure scenario.** 3b ships a plant whose radiative loss is knowingly about 30% high. The size appears only if someone runs the validation and reads its output. Meanwhile the lesson and tile §2.1 ("about 260 W") present the full-area figures as the corrected ones.
- **Fix (unverified).** Put the predicted ratio (about 1.3× at 34/15 °C) in the gap's bullet. The build replaces it with the measured number.

**SHOULD-FIX N3: `known_gaps/sweat-evaporates-whatever-the-air-holds.md`. Its number has no checklist line, and two claims are unmarked.**
- **The number.**
  - The gap says "The size is measured when the plant is built". Its `closes_at` points at checklist "Warmth's plant".
  - That item (:160–186) has no line that measures commanded latent loss against E_max at 100% RH. The measurement is tracked nowhere a builder reads, so the gap stays numberless after 3b.
  - Fix (unverified): one clause in "Warmth's plant": "the sweat gap's number, commanded latent loss against E_max at 100% RH at the stand-in's set points".
- **"Gagge's own two-node model caps evaporation at E_max".** This came from my round-1 recollection, from memory, and is uncited. Mark it **M**, or cite it.
- **"a controller that learns from it learns that sweating always works".** This is a Maxim-facing prediction with no NPC behind it (M20). Word it as lesson 99 now does ("a prediction").

**NIT N4: `bodies.md` §8.2 (effectors bullet) and the checklist. BF-1's cadence residual isn't named.**
- Rows are cadence `tick` (sem_stimuli §2.2). Under D14, though, Maxim's body step and push run at the cognition rate (§4.6), and the stand-in acts every tick.
- A controller moved into Maxim unchanged would sample more slowly. Since the shipped default is D14, "moves into Maxim unchanged" overclaims until a pain path lifts D14.
- Fix (unverified): name the tick-rate sampling ANALOG next to the read rule.

**NIT N5: `checklists.md` :985 (SEM stimulus laws, "The core and thermoregulation").**
- It still says "set points, proportional effector commands within those ranges", the form BF-8 corrected in O277 C7 and in 3b's item.
- Two statements of the stand-in's form now disagree.
- Fix: point to O277 C7.

**NIT N6: tile §2.1, the radiation row's "(**S**)".**
- Tile's numbers legend (tile :9) is *measured*, *derived*, *from memory, to verify* and `[engineering]`. **S** is sem_stimuli's tag (sem_stimuli :8), undefined in tile.
- A reader of tile alone can't decode it.
- Fix: write "secondhand (two reviews)", or cite sem_stimuli's legend.

**NIT N7: `bodies.md` §11, Validation, "per-point convection … against cited human data".**
- Every point uses one h_c, 3.4, copied from de Dear's whole-body value. Its area integral reproduces 3.4 by construction.
- Checked against de Dear's whole-body figure, this is the copied-input check the same sentence forbids. It is an outcome check only against regional (segmental) data, which the text doesn't name.
- This overlaps PHYS-7 (open). Fix (unverified): name the regional dataset, or drop "per-point" until one is read.

**NIT N8: lesson 99, "1.6× (566 W against 353 W, derived)".**
- The arithmetic is right. But 353 W uses the full-area radiation that O279 amendment 4 now marks unsourced.
- Against de Dear's h_r the dry loss is about 301 W, and the old design was about 1.9× (Physics' figure).
- The lesson presents 353 W as the corrected loss. Fix: "against the corrected design's numbers (themselves full-area radiation, unsourced)".

## Checked, no defect

- O278 and §7.4 now state the own-field rule. Exchanges and effectors are never perceivable. `warmth.skin` isn't flagged anywhere, and neither is any effector.
- O274's own unfunded term feeds no percept. Irradiance enters `tissue.skin` as physics, not as a read.
- The §4.1 lag sentence changes when a row's value moves, by one law step, not what a row may carry.
- The fold names no Maxim plan or behaviour without evidence beyond N3's prediction. The one Maxim-facing change, lesson 99's consequence, is now worded as a prediction.
- The lesson's and the gap's figures match the design text: 566/353 W, the 120/50/200 gain, 2.007 m², 84.6 kg and 252 kJ/K, recomputed.

New findings: 0 BLOCKER, 3 SHOULD-FIX (N1–N3), 5 NIT (N4–N8).
