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

## The delta round, and Wire's first reading (on 1ead7f4a and the branch)

Round-1 statuses in the delta reports (`delta_architecture.md`, `delta_physics.md`, `delta_bio_faithful.md`) are the
readers' own (O25) and stand as they set them. Wire integrity had no round-1 reader, so `round1_wire.md` is its first
reading of the whole branch against main. Every status below is **the author's**, on the fold after them; this is the
last paper round, so no reader reviews it, and the build's code round reads it as the tree. The owner agreed with the
coordinator's recommendations on three questions, "agreed with your recommendations on Q-A, Q-B and Q-C"
(2026-12-24, relayed); O274 (amendment 2) and O277 (amendment 6) record them.

| Finding | Status | Where |
|---|---|---|
| Wire W-1 BLOCKER: `tissue.yaml` not in the header | fixed | `boundaries.md` §6.3's content digests and versions name the tissue reservoir |
| Wire W-2, Arch N4: the join's first step | fixed (Q-C) | tissue solves the steady profile at step 3 of the join tick, no saved flag; §3.1 drops the initial `tissue.skin`; O277 C1; `boundaries.md` §6.4; checklist: a join-tick checkpoint restores bit-identical |
| Wire W-3: the initial's unit | fixed | §8.2: J per m² of each point's area |
| Wire W-4: two writes before landing | fixed in part | §8.2: a second write adds; where a landing enters the step is deferred with Physics N6 |
| Wire W-5: "one writer" | fixed | §8.2: its law, the applier at `join` and a restore; the law bullet says "one writing law" |
| Wire W-6: the old `v2/` golden | fixed | checklist: kept, renamed, as a refusal fixture |
| Wire W-7, W-8 | deferred to the build | checklist PR (3b) item; trigger: the archetype format's change, member 8's code |
| Wire W-9 | no change | 6.0b settled the order (3b first, raw-4 after) |
| Arch N1, Bio N1: the stand-in's timing and rows | fixed in part (Q-B) | one tick late is contract (§8.2, O277 C7); the read through the rows is a strict red gate until "The SEM stimulus laws" step, its row in that checklist section; 3b freezes `tissue_temperature`'s range and rounding (§2.2), derived and with a cited depth; `core_temperature`'s likewise: "at the prompt for 3b, 3b freezes core_temperature too" (owner, 2026-12-24), O278 amendment 2 |
| Arch N2: booked when it lands | fixed | §8.2's law bullet: in flight counted as held, as warmth's paragraph |
| Arch N3, Phys N2: the gate can't flip | fixed (Q-A) | O274 amendment 2; §11: the reservoir exchange and latent heat are boundary outflows; post-6.1b overdraw deferred, trigger 6.1b's χ_r split |
| Arch N5, Phys N4/N6, Bio N4, PHYS-7 | deferred to the build | checklist "Warmth's plant", each named |
| Arch N6, Phys N5: 111 kW | fixed | 109 kW, 46% |
| Arch N7, Bio N7: validating inputs | fixed | §11: basal 80 W dropped; per-point convection against de Dear's per-segment values |
| Phys N1: the join's energy | fixed | §8.2 and O277 C5: a join term; checklist plant |
| Phys N3, Bio N2: h_r's number | fixed | the gap: 5.87–6.16 W/m²·K, 1.30–1.37× (recomputed); checklist: tolerance from de Dear's scatter, at its conditions and area basis |
| PHYS-6 remainder | fixed | the gap's emissivity-band bullet: 47% of skin emission beyond 14 μm, 10–18% of a flame's below 2 μm (Planck, computed) |
| Bio N3: sweat gap | fixed | E_max marked **M**; the Maxim claim worded as a prediction; checklist line for its number |
| Bio N5, N6, N8 | fixed | checklist "two-node effector commands"; tile "(secondhand)"; lesson 99 notes full-area radiation |

Word deltas against `main` f6783644: `bodies.md` −2, `boundaries.md` 0, `sem_stimuli.md` −2 (−3 here at first; corrected, Architecture status check), `tile_and_client.md`
−1, `sim_core.md` −2. Cuts: `bodies.md`'s status history (fold 3, fold 4), the data-test clause (checklist), the
restated golden rule (`sim_core.md` §12), §14's sentence (to its records); `boundaries.md`'s "foundations Wire S7".
O277 is at 400 words.

## O25's status check on e555d998

One reader per lens set the statuses above from the committed tree (`status_wire.md`, `status_architecture.md`,
`status_physics.md`, `status_bio_faithful.md`); theirs stand where they differ from the author's. Architecture agreed
with every one. Physics marks N4's first half fixed (Q-C made it contract). Bio-faithful marks N1 fixed in part,
the pooled read deferred to its red gate and row, which keep M20 visibly pending; its residual, a whole-body
`thermo_skin` binding at M20, is a build-checklist line. Wire marks W-5 fixed in part, W-8 open and W-9 rejected
(not 3b's), and found **WS-1 (BLOCKER, from the fold):** the checklist ordered member 8 by code point where
`sim_core.md` §9 says registry order. Folded by the author after it (status the author's): the checklist now cites §9's
registry order, `bodies.md` §8.2 states its exchange sum in code-point order of the keys (W-8), and its writer list
names the target's reset (W-5). `bodies.md` is at 0 against main. Each reader's build-checklist lines go to the
checklist's PR (3b) item.
