# Status check (O25), 5b PR (3b) fold 2: Architecture lens

Scope: I read `fold2.diff` and, in the tree at the fold commit, `bodies.md` §2, §3.1, §8.2, §11 and §12;
`sem_stimuli.md` §2.2, §3.1, §4.1 and §11.1; `boundaries.md` §6.3 and §6.4; tile §2.1; O274, O277 and O278; and
`docs/plans/checklists.md`'s "Warmth's plant" and "The core node" items (lines 160–208) and its "The SEM stimulus laws"
section (lines 1004–1011). I set these statuses from the tree, not from `fold.md`. I ran no git and no network.

| Finding | My status | Author's status | Evidence (text read) |
|---|---|---|---|
| N1: the stand-in's tick place | **fixed** (timing); **deferred** (reading through the rows) | fixed in part (Q-B) | `bodies.md` §8.2: "reading only perceivable fields, one tick late as an agent does, through the rows' pooling, units and rounding". O277 C7: "reading rows one tick late as an agent does (amendment 6, Q-B)". With that, the two readings I gave are now one. The checklist (line 174) adds a plant: "a same-tick read goes red". The reading through the rows is deferred, and the tree names it, gives the reason and sets the trigger. The checklist (lines 175–177) makes it "a strict red gate, reason 'The SEM stimulus laws step …', `raises=` narrower than a missing module". Line 1008 holds the trigger: "when `core/stimuli/reduce.py` pools `thermo_skin` and `core_temperature` has its rounding". It also says plainly that the M20 promise "is pending, not met". One placement point is below. |
| N2: "booked when it lands" contradicts warmth's paragraph | **fixed** | fixed | The law bullet in §8.2 now reads "ledgered antisymmetrically, in flight counted as held". "Booked when it lands" is gone, so the one-step hole at a checkpoint and the double booking on landing are gone too. Warmth's paragraph says the same: "warmth books evaporation as it writes, an exchange in flight counts as held". O277 C5 matches. A residual risk about how the accumulators are labelled is a build-checklist line below. |
| N3: overdraw after 6.1b; the gate couldn't flip | **fixed** (the flip); **deferred** (overdraw after 6.1b) | fixed (Q-A) | O274, amendment 2: "World plus bodies, without that term and with two named boundary outflows (the exchange with `tissue.yaml`'s fixed reservoir and sweat's latent heat …)". It continues: "Overdraw left unfunded after 6.1b is deferred, its trigger 6.1b's χ_r split." `bodies.md` §11's Conservation bullet names both outflows. `sem_stimuli.md` §3.1 ("booked unfunded") is consistent with this. The reason for the deferral is implied, not stated: 6.1b owns the radiant share. I accept it because the trigger is written. |
| N4: the initial `tissue.skin` may be dead data | **fixed** | fixed (Q-C) | `bodies.md` §3.1's thermal fields now stop at "skin ε and ρc (O277)", with no initial skin value. O277 C1: "no saved flag, no archetype initial; the applier writes only the exchanges' initials". `boundaries.md` §6.4's row reads "the exchanges' archetype initials". §8.2: "tissue, at step 3 of the join tick, solves the steady skin profile for them". A grep of `docs/design` and `docs/plans` for "initial \`tissue.skin\`" finds it only in review reports. The seed question for the iterative solve is a build-checklist line below. |
| N5: whose step the lag counts | **deferred** | deferred to the build | Checklist line 198, under "Deferred here by the delta round": "the lag counted in the writer's or the target's steps (Architecture N5)". The trigger is the 3b build, because the item sits in PR (3b)'s warmth plant. No reason is written beyond "deferred here". I accept it as a mechanism question, which the charter sends to a build step. |
| N6: 111 kW is stale | **fixed** | fixed | Checklist line 192: "about 109 kW at ε 0.98". That matches my figure: 12 × 18.5 × 0.5 × 0.98 ≈ 108.8 kW. I did not check the new "46% of the source's radiant output", because it is outside my lens. |
| N7: the validation bullet lists inputs | **fixed** | fixed | `bodies.md` §11: "cooling and warming transients against cited human data, and per-point convection against de Dear's per-segment values". "Basal 80 W" is gone. `data/world/tissue.yaml` holds one whole-body h_c (§8.2), so the per-segment comparison checks an outcome, not a copied input. The mechanism is deferred to checklist line 199 (PHYS-7). |

Count: 5 fixed outright (N2, N4, N6, N7, and N3's flip), N1 fixed with its row reading deferred, N3's post-6.1b
overdraw deferred, and N5 deferred. 0 rejected, 0 open. I agree with every status the author set.

## Contract BLOCKERs

None.

- **Word budgets.** These are whitespace word counts on `fold2.diff`'s + and − lines, added to my delta round's running totals:
  - `bodies.md`: 0 in this fold, −2 overall.
  - `boundaries.md`: +2 in this fold, 0 overall, so it has no headroom.
  - `sem_stimuli.md`: +1 in this fold, −2 overall. `fold.md` says −3; the difference is in the safe direction.
  - `tile_and_client.md`: 0 in this fold, −1 overall.
  - `sim_core.md`: not in this diff, −2 overall.

  No design document grew. These totals match the figures in the brief.
- **Decision records** (body words, split on whitespace): O274 has 299, O277 has 400 and O278 has 200. The budget is 400, and the lint fails only when a record goes over it. O277 is exactly at its budget, so any further amendment must cut words first.
- **Two owner sections contradicting each other:** none found.
- **A contract stated twice:** none found. Records restating their owner section are allowed. The stand-in's read tick is stated only once (see the first line below).

## For the build checklist

- `bodies.md` §2 says that "what each reads" in tick placement belongs to `sem_stimuli.md` §4.1. The stand-in's read tick, however, is stated only in `bodies.md` §8.2 and O277 C7. It is stated once, so this is not a duplicate, but it sits outside its owner. Either §4.1 should take a link to it in its next edit, or §2's wording should allow it.
- N2 residual: the per-term ledger plant should assert that the perfusion accumulator equals perfusion, not the exchange's value (perfusion less evaporation). Otherwise a mislabel still passes on the total. Neither "double perfusion near a flame" nor the residual plant catches it.
- N4 residual: name the seed of tissue's iterative steady solve on the join tick, a fixed rule and not saved state. The join-tick checkpoint plant (checklist line 169) then covers it.
- N5: "The core node" item (line 206) says the lag is "refined with the step" but does not say whose step. Settle that in the same commit that resolves line 198.
- N3: the O274 red gate's reason should name, beside the χ_r split, the open question of overdraw's term after 6.1b, so the flip cannot happen silently with overdraw left in the gate.
