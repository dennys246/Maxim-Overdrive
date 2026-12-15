# Review of `docs/design/bodies.md` (step 5b's design)

The design review the 5b design brief requires (`docs/plans/next_steps/5b_bodies_design.md`, "Review"), run under
`docs/code_review.md`, "Design reviews".

## Stop rule (written before round 1)

Round 1 runs, then its fold, then one delta round on the fold's diff. If the delta round finds new BLOCKERs in text
the fold added, the rounds stop. With the owner's acceptance, mechanism findings move to checklist "Step 5b", each
recorded `deferred` by a reviewer with 5b's code step as its trigger. Contract BLOCKERs fold, or the owner overrules
them with a recorded reason. No third round (B33).

## Round 1

Lenses: Executor, Architecture, Wire integrity, Physics and resolution, Determinism and replay, Client and
rendering, Bio-faithful integration. Each lens's report is kept verbatim as `<lens>.md` in this folder.

Round 1 read the draft before it was committed. Signing failed while the owner was away, so the draft is the index
tree `e87537639327b9aa76667bcf4e1d69b44b520fe1` (`git write-tree`), on main `91120b1`. The rule is to commit before
review, and that wasn't possible. The tree id stands in for the commit, so the delta round can diff against it.

### Round 1 result

| Lens | BLOCKER | SHOULD-FIX | NIT | Report |
|---|---|---|---|---|
| Executor | 0 | 10 | 9 | `executor.md` |
| Architecture | 3 | 13 | 7 | `architecture.md` (its count line says 12 and 6; it lists 13 and 7) |
| Wire integrity | 2 | 10 | 7 | `wire_integrity.md` |
| Physics and resolution | 2 | 11 | 5 | `physics.md` (its count line says 10 SHOULD-FIX; it lists 11) |
| Determinism and replay | 3 | 9 | 6 | `determinism.md` |
| Client and rendering | 2 | 7 | 5 | `client.md` |
| Bio-faithful integration | 2 | 7 | 3 | `bio_faithful.md` |

C-B2 and Wire B1 are one defect (the bodies tables have no carrier), and so are A-B3 and Wire B2 (contracts stated
here while their owner sections, outside the brief's file list, stay stale). Three lenses found the needs
interface failing its own test from different sides (A-B1, P-B2, BF-B1).

### Questions for the owner (asked by the author, 2026-12-12; ruled in O172, 2026-12-14, folded in `fold2.md`, with O173)

The fold leaves these findings `open`, because each needs a ruling. The recommendations are the author's.

1. **Scope** (A-B3, Wire B2). The brief's file list leaves out the sections that own contracts 5b changes:
   `boundaries.md` §6.3 and §6.4, `sim_core.md` §2, §9 and §14, `client_rendering.md` §4.1, `tile_and_client.md`
   §1.3 and §6.2, and `sem_stimuli.md` §4.1 and §11.1. Recommendation: widen the brief to those sections, in place
   and without growth. The other way is to state the contracts in `bodies.md` and move them at the code branch,
   which breaks "one owner per contract".
2. **Need stores and D2** (A-B2). D2 puts the field registry in code. Recommendation: keep D2. Each need is a
   registered code module with data-file parameters, so "a test-only need registered from data" becomes "a
   test-only need module registered in the test". The other way is to amend D2.
3. **What an NPC perceives of its own hands** (BF-B2). D15 strips self-state refusals along with target refusals.
   Recommendation: self-state refusals (`hands_full`, `empty_handed`, `act_not_offered`, `item_spent`) reach the
   NPC as receipts, because D15's reason covers targets only. The other way is a named row plus a Known gap with
   its trigger.
4. **The bodies tables' carrier** (C-B2, Wire B1). Recommendation: a per-tick binary `bodies` message that 5b
   builds, in the one protocol bump that adds `i16` and `i32`, with its Godot decoder (C-B1) in the same branch.
   The other way is to wait for step 7's `tick` and drop TP11's typed tables.

## Fold 1 (author, in the working tree, unsigned)

`fold.md` lists all 123 findings and what the fold did with each. It sets no statuses; the delta round's readers
set them.
- 110 folded.
- 9 wait wholly on the four questions above.
- 13 are folded with one part waiting on a question.
- 3 are not folded for other reasons: BF-S1 needs a Maxim run (B44); E-N3 and A-N7 don't fit `sem_stimuli.md`'s
  budget; BF-B1's amendment to lesson 62 is outside the brief's files.

**The delta round waits for the owner's rulings,** so its one round reads the fold and the rulings together.

**The lesson-70 citations, resolved.** The round 1 reports cited #133's lesson on holding as lesson 70. #134
merged first and took 70, so #133 renumbered its lesson to 71 before merging (f6b2e62). This branch merged main
(c9dc43b), and `scripts/records.py renumber 70=71` moved the reports' seven citations. Those are the only edits to
the round 1 reports. Each line was read by hand. The fold had silenced these citations with a `freeze.sha256`; the
author removed it, because frozen reports would have kept pointing at #134's lesson 70 with nothing to catch it.

## BF-S1, verified by a Maxim run (B44; run by maxim-overdrive-f0, 2026-12-12)

Run on pymaxim 1.3.5 (Overdrive's lock) and on Maxim origin/main `20230c22` (a fresh clone, still 1.3.5 in its
pyproject), each in its own venv. Every model endpoint pointed at a closed local port. Every probe calls Maxim's own
function. Both versions printed identical output. The probe itself isn't committed.

| Claim | Result | Evidence |
|---|---|---|
| C1: `drift_step` clamps a rising drive to [0, 1] at `drift_rate` 0 | confirmed | `drift_step(spec, 2.4, 1.0)` gives 1.0. Through `Embodiment.tick_vital_drift`, an `Entity`'s `water_deficit_l` of 2.4 is rewritten to 1.0 (applied −1.4) |
| C2: `corrective_need_intensity` gives None for a rising drive | confirmed | up at 0.3, 0.9 and 2.4 gives None. Controls: down gives 0.8, homeostatic gives 1.0 |
| C3: corrective needs match by substring, with no thirst | confirmed | `_DRIVE_CORRECTIVE_NEEDS` holds temp, thermal, food and health. `thirst`, `water_deficit_l` and `hydration` give None |
| C4: NAc skips any drive value above 1 | confirmed | `recommend_action` with `thirst` at 0.9 and at 1.0 picks `drink_thirst`; at 1.01 and at 2.4 it picks nothing |

**More than the review claimed.** C1 isn't only a clamp on reading the drive. Maxim's body tick writes the
clamped value back into the entity's metric, so it overwrites a value the world owns. A raw drive named `thirst`
in (0.5, 1] does steer, through NAc's name match with a `*thirst*` tool, without the corrective path. A
deficit measured in litres therefore gives a saturated signal whose effect depends on read order: before the tick,
NAc skips the 2.4; after it, NAc reads Maxim's own 1.0. BF-S1's sentence "never steers" should become "steers
saturated and order-dependent, and the world's value is overwritten". The finding stands.

The overwrite of a world-owned value contradicts "the world owns the body's state" (lesson 62). The author
proposes it as a Phase 3 pushback to Maxim, filed after searching Maxim's plans (B22), and leaves it to the
owner whether to file it.
