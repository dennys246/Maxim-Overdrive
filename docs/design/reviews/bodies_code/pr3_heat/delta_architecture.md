# Delta round, 5b PR (3b) fold of paper round 1: Architecture lens

Scope: I read `fold.diff` (the only text under review) and, in the tree at the fold commit, `bodies.md` §3.1, §8.2, §8.3, §11–§13;
`sem_stimuli.md` §3.1, §4.1, §6.2, §7.4; `tile_and_client.md` §2.1, §2.3; `boundaries.md` §6.4's writer table;
`sim_core.md` §5.1 (`contact_exchange`) and §9 (members 7–8); O274, O277, O278, O279; the Known gaps
`warmth-s-unsourced-body-values` and `sweat-evaporates-whatever-the-air-holds`; lesson 99; and the checklist's
step-5b items at lines 160–195, 255–260 and 328–340. Statuses below are mine (O25), read from the tree.

## Status of round 1's findings

| Finding | Status | Evidence (text read) |
|---|---|---|
| ARCH-1 BLOCKER: the bar refines a step the lag doesn't span | **fixed** | O277 amendment 2a makes the lag one law step, so it shrinks with the refined step. `bodies.md` §11 no longer claims the bar "is derived": "a higher-order or partitioned scheme (the exchange's one-step lag, §8.2) states its own term before measuring". §8.2 says "the coupling lags one law step (`sem_stimuli.md` §4.1)". The checklist's core-node item says "the one-law-step lag refined with the step and its own term derived before measuring". A residual ambiguity is N5 (NIT). |
| ARCH-2: `exchanges:` missing from §8.2's list | **fixed** | §8.2's new **exchanges** bullet covers name, target body-law field and its site set, J per writer step, initial per archetype, saved and digested, one writer, landing and reset by the target's law, sorted key order, refusal of any other target, and "a v1 file has none". |
| ARCH-3: the refusal blocks §8.3's cell exchange | **fixed** | The bullet ends "an exchange into cells is the write above", which points to the law bullet's "deposited over a declared volume". §8.3's Air need ("writing a declared exchange deposited over a declared volume") no longer collides with the refusal. Where a cell exchange is *declared*, now that it isn't in `exchanges:`, is unnamed. That is the air need's question: **deferred** to the air need's design (Phase 2, gas fields), which is the trigger. |
| ARCH-4: sum order | **fixed** | §8.2: "sums a field's exchanges in sorted key order". O277 C3(d). Checklist plant: three exchanges, need order reversed, bit-identical. |
| ARCH-5: the lag isn't in §4.1 | **fixed** | `sem_stimuli.md` §4.1: "a body law lands their exchanges one law step late". |
| ARCH-6: the applier computes an outcome; writer outside its owner | **fixed** | `boundaries.md` §6.4's join row now lists "archetype initials (`tissue.skin`, exchanges)". §8.2 and O277 C1 (amendment 5): the applier writes data initials, and tissue's first step solves the steady profile, so a law resolves (sim_core §5.1). A residual question about the initial skin value is N4 (NIT). |
| ARCH-7: one module flags another's field | **fixed** | §7.4: "a module's declaration of its own field". O278 amended: "tissue's own registration declares `tissue.skin`". The checklist at line 333 matches. |
| ARCH-8: one combined exchange, one accumulator per term | **fixed** (substance) | §8.2: "warmth books evaporation as it writes, and an exchange in flight counts as held". O277 C5 matches. With held = core + skin + in flight, the ledger closes, and the evaporation term is booked once. The general Writes bullet was not updated to match; that is N2. |
| ARCH-9: irradiance in the residual | **fixed** | O274 amended to "its own named, unfunded signed term, so … its residual stays a bug detector". `sem_stimuli.md` §3.1 and `bodies.md` §11's Conservation bullet match. Checklist line 194 still reads the residual for the metabolic plant, which is now correct. One related gap, overdraw after 6.1b, is N3. |
| ARCH-10: the archetype's thermal fields; h_c in two homes | **fixed** | `bodies.md` §3.1 lists mass, whole-body specific heat ("the core's capacity is their product less the skin columns'"), skin ε and ρc, and an initial `tissue.skin`. `sem_stimuli.md` §3.1 points to `bodies.md` §3.1. Tile §2.1's heat store row reads "per archetype". §8.2 names `tissue.yaml`'s keys (T_a, h_c). Tile's convection row still prints 3.4 W/m²·K, but it is O279's cited-value table and now names the data file as the value's home. I accept that as a citation, not a second owner. |
| ARCH-11: "each within a cited range" | **fixed** | `sem_stimuli.md` §3.1: "each within a range, cited or marked unsourced". |
| ARCH-12: tile's 80 s | **fixed** (by removal) | The sentence is gone. The removed text carried no rule word. The supersession it argued for stands ("Convection is superseded by `sem_stimuli.md` §3.1"). |
| ARCH-13: stale checklist restatements | **fixed** | Checklist line 285 reads "84.6 kg (O279)". Line 166 reads "evaporation is booked by warmth's exchange (O277)". |
| ARCH-14: §13 stale | **fixed** | §13 now lists `sem_stimuli.md` §7.4 and "tile §2.1 (O279)". |
| ARCH-15: member 8's dtype; raw-2 | **fixed** (scheme name); **deferred** (dtype) | `bodies.md` §12 now reads "the tick digest's new members (`sim_core.md` §9)", so the stale raw-2 is gone. The `<f8`-only rule is a checklist test at line 335 ("every digested `body_points` field is `<f8` (ARCH-15)"). That is a mechanism check, so I accept the deferral. Trigger: the 3b build. O275's "which rows belong to which body is member 7's" clause is not carried. Member 8's "bodies by `actor_id`, points in site-set order (O275)" makes the mapping recoverable, so I don't reopen it. |
| ARCH-16: projected area missing from the gap | **fixed** | The Known gap's title now names "radiating area", and its list includes "tile §2.1's projected area toward a source (0.5 m²) is from memory too". |

Count: 15 fixed (one of them, ARCH-15, fixed in part with its remainder deferred), 1 deferred (ARCH-3's declaration site), 0 rejected, 0 open.

## New findings in the fold's text

**N1: SHOULD-FIX.** `bodies.md` §8.2 (the effectors bullet) against `sem_stimuli.md` §4.1: the stand-in's tick place is unstated.
- **Defect:** The fold added that the stand-in reads "only perceivable fields through the rows' pooling, units and rounding". The rows are built, reduced and digested at §4.1 step 4, after the need laws at step 3. §4.1 owns "the order of body laws, need laws and couplings and what each reads" (`bodies.md` §2), but it does not place the stand-in. Two readings are possible:
  - it runs in warmth's law at step 3 and pools `tissue.skin` itself, with zero lag;
  - it reads tick T−1's rows, a one-tick lag like an agent's on `BoundFrame` at step 5, with effectors applied as records next tick.

  The two give different loops and different replays. The checklist's "moves into Maxim unchanged (M20)" holds only for the second reading.
- **Failure scenario:** The 3b author builds the first reading. At M20 the controller moves to Maxim on the agent's clock and gains a tick of delay plus the merge. The closed-loop transient and the `v2/` golden both change, although the design promised "unchanged".
- **Fix:** state the stand-in's read tick in §4.1, one clause. Unverified. `sem_stimuli.md` must cut words to make room.

**N2: SHOULD-FIX.** `bodies.md` §8.2: the law bullet's general exchange rule contradicts warmth's paragraph in the same section.
- **Defect:** The law bullet still says each exchange is "ledgered antisymmetrically and booked when it lands (`sim_core.md` §5.1's `contact_exchange`)". Warmth's exchange carries a term that leaves the body (evaporation), which the new text books "as it writes". The new text also counts an exchange "in flight … as held", where the general rule books it only on landing. A generic exchange ledger built from the law bullet books the landed `warmth.skin` (perfusion less evaporation) as one antisymmetric internal pair.
- **Failure scenario:**
  - The perfusion accumulator reads perfusion − evaporation.
  - The evaporation term is booked twice: once at the write and once inside the landed pair.
  - Or, under "booked when it lands", one step of energy is missing from held at every checkpoint.

  The per-term ledger test passes on the total and hides the mislabel, which is ARCH-8's failure mode returning through the general rule.
- **Fix:** amend the law bullet so that a term leaving the body is booked at write and an exchange in flight is held. Alternatively, restrict "antisymmetric, booked on landing" to cell and contact exchanges. Unverified.

**N3: SHOULD-FIX, deferrable to 6.1b.** `sem_stimuli.md` §3.1 against O274: the ledger term for overdraw after 6.1b is undefined.
- **Defect:** The fold changed "Overdrawn absorption is a residual" to "is booked unfunded". O274's unfunded term exists only "until 6.1b". Overdraw (bodies absorbing more than the flame's unreceived share, since bodies don't shade) persists after 6.1b, and the text doesn't say which term books it then.
- **Failure scenario:** At 6.1b the strict red gate "world plus bodies without that term" flips. A named fire scene with a ring of bodies (PHYS-4's 12-body ring) overdraws. Either the flipped gate stays red, or the χ_r work widens its tolerance, which is a loosened band.
- **Trigger, if deferred:** 6.1b's χ_r split, which must name overdraw's term before the gate flips.

**N4: NIT, defer to the 3b build.** `bodies.md` §3.1 and §8.2: the archetype's initial `tissue.skin` may be dead data.
- **Defect:** The archetype declares an initial `tissue.skin`, and the applier writes it at join. Tissue's first step then "solves the steady skin profile for the initial exchange" (§8.2; checklist line 167), and nothing reads skin before step 3. The initial is therefore either unread (an archetype-format field with no reader) or the seed of an iterative solve: the radiative secant is non-linear, so the solve is iterative and its result can depend on the seed bit for bit.
- **Trigger:** the 3b build. Name which, and drop the field if it is unread.

**N5: NIT, defer to the 3b build.** `bodies.md` §8.2 and `sem_stimuli.md` §4.1: "one law step" doesn't say whose step.
- **Defect:** Warmth (the writer) has cadence one tick, and tissue (the target) substeps over (T−1, T]. The energy lands at tissue's next step, so the lag is the writer's step. When the study refines tissue's substep but not warmth's step, the lag does not shrink.
- **Trigger:** the core-node convergence test, whose bar term must name the refined step.

**N6: NIT.** `docs/plans/checklists.md` line 183 is stale.
- **Defect:** "12 bodies on a 1 m ring create about 111 kW" uses absorptivity 1.0 (12 × 9.25 kW). With the fold's ε (tile §2.1's 9.1 kW), it is 12 × 18.5 × 0.5 × 0.98 ≈ 109 kW. I computed this by hand.
- **Failure scenario:** The Known gap's expected number is quoted off by 2%, and the measured number looks like a discrepancy.

**N7: NIT, for the Physics and Bio-faithful readers to weigh.** `bodies.md` §11's Validation bullet contradicts itself.
- **Defect:** The bullet says validation is "on outcomes, never on an input copied from its source", then lists "per-point convection and basal 80 W against cited human data". Basal 80 W is an input, and an unsourced one (its Known gap). Per-point convection reads h_c, which is copied from de Dear 1997. As written, two of the listed validations are the circular kind BF-3 banned.

## Budgets, contracts and layering

**Word budgets.** I can't check against 3a6214b2 without git. On the fold diff alone, whitespace words on the + and − lines net:
- bodies.md +1
- boundaries.md −2
- sem_stimuli.md −2
- tile_and_client.md −1
- sim_core.md is not in this diff

Adding my round-1 diff counts (bodies −3, sem_stimuli −1, sim_core −2, tile 0, boundaries untouched) gives bodies −2, sim_core −2 and tile −1, which match the fold's claims. It also gives sem_stimuli −3 (the fold claims −4) and boundaries −2 (the fold claims −3). Both differences are one word in the safe direction, likely from a different tokenisation or a base difference. On what I can see, no design document grew, but bodies.md grew in this fold by +1 and relies on round 1's cuts. N1 and N2's fixes add words, so the author must cut to match.

**Decision records.** I counted body words, front matter excluded, as `lint_records.py` counts them:

| Record | Words | Budget |
|---|---|---|
| O274 | 233 | 400 |
| O277 | 395 | 400 (5 words of headroom, so any further amendment to O277 needs a cut) |
| O278 | 136 | 400 |
| O279 | 271 | 400 |

The Known gaps are at 274 and 118 (budget 400), and lesson 99 at 245 (budget 500).

**One owner per contract.**
- **The exchange contract.** It is stated in `bodies.md` §8.2. O277 (a record) and the checklist (tests) restate it, which records and tests are allowed to do. The lag is stated in `sem_stimuli.md` §4.1, its tick owner; §8.2 and §11 cite it with a link. There is one small double statement, which is acceptable.
- **Old slugs.** The O274 and O278 slugs are gone from the tree, and nothing cites them.
- **Contradictions found:** N2, within `bodies.md` §8.2, and N3, between `sem_stimuli.md` §3.1 and O274. I found none between owner sections beyond these.

**Layering and one-way flow (sim_core §5.1).** The fold improves the flow and violates nothing:
- The applier now writes data initials only, and tissue (a law) resolves the steady profile.
- Exchanges keep one writer and one resetting reader.
- The need law reaches the body law only through declared fields.
- The stand-in reads only perceivable fields.
- No new writer was added outside `boundaries.md` §6.4.
