# Step 5b PR (3b): the fold of paper round 1 on 6599d348

Every status here is **the author's** (O25): the delta round's readers set each finding's status from the tree, and
their reports follow this file. The owner accepted five amendments on 2026-12-23 ("accept the amendments"): O274
(irradiance its own unfunded term), O277 amendments 2 (the exchange), 4 (the radiative secant) and 5 (join), O278
(own fields only), and O279's amendment 4 (full-area radiation unsourced, validated against de Dear's h_r). The
records are amended in place, since none is on `main` yet (records_layout §4), and the owner accepted that ("accept
in-place amendments"); O274's and O278's slugs follow their new titles. No
design document grew against the merge base 3a6214b2 (whitespace word counts): `bodies.md` −2, `sem_stimuli.md` −4,
`tile_and_client.md` −1, `sim_core.md` −2, `boundaries.md` −3. Every cut is listed at the end.

## Architecture

| Finding | Status | Where |
|---|---|---|
| ARCH-1 BLOCKER: the bar refines a step the lag doesn't span | fixed | O277 amendment 2a: the lag is one law step; `bodies.md` §8.2 and §11 ("the exchange's one-step lag"), `sem_stimuli.md` §4.1; §11 no longer says the bar "is derived"; checklist core-node item |
| ARCH-2: `exchanges:` is not in §8.2's list | fixed | `bodies.md` §8.2's **exchanges** bullet: name, target and site set, J per landing, initial per archetype, saved and digested, one writer, landed and reset at the target's next step, sorted key sum, other targets refused, v1 has none |
| ARCH-3: the refusal blocks §8.3's cell exchange | fixed | the bullet's last clause: an exchange into cells is the reads-and-writes bullet's deposit, not `exchanges:` |
| ARCH-4: sum order | fixed | sorted key order, `bodies.md` §8.2 (O277 amendment 2d); checklist plant: three exchanges, need order reversed |
| ARCH-5: the lag isn't in §4.1 | fixed | `sem_stimuli.md` §4.1: "a body law lands their exchanges one law step late" |
| ARCH-6: the applier computes an outcome | fixed | O277 amendment 5: the applier writes the archetype's initials; tissue's first step solves the steady profile; `boundaries.md` §6.4's join row names the initials |
| ARCH-7: a module flags another's field | fixed | O278 amended; `sem_stimuli.md` §7.4 ("a module's declaration of its own field") |
| ARCH-8: one combined exchange, one accumulator per term | fixed | `bodies.md` §8.2: warmth books evaporation as it writes, and an exchange in flight counts as held (O277 C5) |
| ARCH-9: irradiance in the residual | fixed | O274 amended; `sem_stimuli.md` §3.1; `bodies.md` §11's conservation bullet; checklist |
| ARCH-10: the archetype's thermal fields; h_c in two homes | fixed | `bodies.md` §3.1 lists mass, whole-body specific heat, skin ε and ρc, initial `tissue.skin`; `sem_stimuli.md` §3.1 points to it; tile §2.1's heat store row is per archetype and its h_c row names `data/world/tissue.yaml`; §8.2 names that file's keys (T_a, h_c) |
| ARCH-11: "each within a cited range" | fixed before this fold | `sem_stimuli.md` §3.1, "cited or marked unsourced" |
| ARCH-12: tile's 80 s | fixed, by removal | recomputed to 225 s, then the sentence went: it argued for superseding a convection model `sem_stimuli.md` §3.1 already replaced |
| ARCH-13: stale checklist restatements | fixed | 84.6 kg; evaporation in warmth's exchange |
| ARCH-14: §13 stale | fixed before this fold | `bodies.md` §13 |
| ARCH-15: member 8's dtype; raw-2 | fixed in part | `bodies.md` §12 no longer names a scheme; the `<f8`-only rule is a checklist test (every digested `body_points` field is `<f8`), since `sim_core.md` §9 has two words to spare |
| ARCH-16: the projected area missing from the gap | fixed before this fold | the Known gap's title and list |

## Physics

| Finding | Status | Where |
|---|---|---|
| PHYS-1: the bar is not derived for the partitioned scheme | fixed | as ARCH-1; the derivation is a 3b build task, written before measuring |
| PHYS-2: energy in flight | fixed | O277 amendment 2c; `bodies.md` §8.2 (saved and digested, initial per archetype, held in the ledger); checklist plants: dropped from the checkpoint diverges, a zero exchange at join moves the skin |
| PHYS-3: W under cadence N | fixed | O277 amendment 2b, J per landing; checklist plant |
| PHYS-4: the residual and its gate | fixed | as ARCH-9; the checklist carries the per-body, per-scene number |
| PHYS-5: full-area radiation | fixed | O279 amendment 4; tile §2.1 ("full-area radiation unsourced"); `bodies.md` §11 validates the integrated coefficient against de Dear's 4.5 W/m²·K |
| PHYS-6: ε coverage; absorptivity 1.0 | fixed in part | tile §2.1 tags ε **S** and its absorbed figures use ε (9.1 kW; 1.0 kW, +0.24 K/min from 0.245); ε's band coverage beyond 14 μm is O279's gap's to carry |
| PHYS-7: h_c per point | open | the per-point convection validation in `bodies.md` §11 meets it at build |
| PHYS-8: linearised vs exact secant | fixed | O277 C4 now says the exact secant per point (amendment 4); `bodies.md` §8.2 states it |
| PHYS-9: lesson 99's 3× | fixed before this fold | lesson 99: 1.6× dry loss |
| PHYS-10: the top test's completeness | fixed | tile §2.3: steps, re-rests, posture changes and join placements each refuse or hold on the predicate; checklist |
| PHYS-11: "computed once" and the lag dropped | fixed | `bodies.md` §8.2 restores both |

## Bio-faithful

| Finding | Status | Where |
|---|---|---|
| BF-1: the stand-in's read set | fixed | `bodies.md` §8.2's effectors bullet: perceivable fields only, through the rows' pooling, units and rounding; checklist plant |
| BF-2: O278 | fixed | as ARCH-7 |
| BF-3: circular validation | fixed | `bodies.md` §11: validation is on outcomes, never on an input copied from its source |
| BF-4: lesson 99's figure and prediction | fixed before this fold | lesson 99 |
| BF-5: incomplete unsourced list | fixed before this fold | the Known gap lists every stand-in parameter; O279 amendment 4 says so |
| BF-6: uncapped evaporation | fixed before this fold | `known_gaps/sweat-evaporates-whatever-the-air-holds.md` |
| BF-7: full-area radiation unmarked | fixed | as PHYS-5 |
| BF-8: Gagge's form | fixed | checklist; O277 C7 |
| BF-9: "matched no source" | fixed before this fold | lesson 99 |
| BF-10: secondhand reads shown as plain | fixed in part | tile §2.1 tags ε **S**; de Dear and Xu read at the abstract stay plain citations, recorded in O279 |
| BF-11: exchanges and effectors never perceivable | fixed | `sem_stimuli.md` §7.4 |
| BF-12: `tissue.skin` perceivable before its gap | fixed | the checklist's perceivable item cites the slower-surface gap, filed at build (O201 R2) |
| BF-13: the store per archetype | fixed | as ARCH-10 |
| BF-14: 45 W/m² × 1.8 m² | fixed | the checklist's basal line |
| BF-15: Gagge in OD-C12 | open | roadmap OD-C12 gets the stand-in's form when 3b's code names it |
| BF-16: "it is derived" | fixed | as ARCH-1 |

## Cuts made to hold the budgets

Each was checked for a rule word before it went (lesson: word-budget cuts drop rules):
- `bodies.md`: the status paragraph's list of rulings (the decision records cite their sections); §10's
  "said plainly" restatement of the douse gap, now one clause naming the gap's ruling; §6.1's vocabulary-0 test
  (the checklist holds it); §6.1's stage-1 restatement of CLAUDE.md; §5.1's reading of the act order as mouse
  buttons (moved to the checklist's step 8 item, which settles it); §5.3's lesson 62 example; "the author's reading of D2"; "(roadmap row 3b)"; the pointer to the joint scheme's
  figures.
- `sem_stimuli.md`: §3.2's pooling example (the rule, pooling by maximum, stays); §6.2's history of what the
  receipt path carried.
- `tile_and_client.md`: §2.1's 1.53 kJ/K exchange-volume argument (see ARCH-12) and a date.
- `boundaries.md`: "verified" after foundations X-12; §11.1's pointer to world_model §10's rows.
