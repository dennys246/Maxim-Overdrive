# Bio-faithful integration: delta round on `docs/design/bodies.md` (folds 1 and 2)

Reader: the Bio-faithful integration lens (`docs/code_review.md`). Subject: `git diff origin/main..HEAD` at `953b0b7`
(fold 1 and fold 2 together, as `README.md` says). Read: the diff, the touched sections at HEAD, O172, O173, lesson 62,
the new Known gap, and OD-C20 with the zero-drift lesson OD-C20's branch adds from `phase3/vital-drift-upstream` (`7e788ff`). Maxim read through `git show 5a041bf02:` only
(`src/maxim/embodiment/sem.py::drift_step`, lines 435-451); nothing run. This is the last paper round (stop rule,
`README.md`).

**Counts:** 0 BLOCKER, 3 SHOULD-FIX, 2 NIT. Statuses set: 11 fixed, 1 deferred, and one part of BF-B1 deferred.

## Status of round 1 findings

Set by this reader from the tree, not from `fold.md` or `fold2.md`.

| Finding | Status | Evidence in the tree, or reason and trigger |
|---|---|---|
| BF-B1 | **fixed** in the design; lesson 62's part **deferred** | `bodies.md` §8.2: "It writes plant inputs only, never an effector or anything that scales one", shivering is `metabolic_rate`, the example is now sweat capped by dehydration. Lesson 62 still lists "cold raising hunger" as a coupling and has `amended: []`. Deferred: lessons were outside both rulings' files. Trigger: OD-C20's branch (the zero-drift lesson OD-C20's branch adds already qualifies 62) or 5b's code branch, whichever commits first |
| BF-B2 | **fixed** | O172 R3; `sem_stimuli.md` §6.2 lists `hands_full`, `empty_handed`, `act_not_offered` and `item_spent` as kinds checked before any target; `bodies.md` §7.2, §10. What is left over is new: D-BF1 (`kindle`) and D-BF2 (sequences) |
| BF-S1 | **deferred** to OD-C20 | The defect is Maxim's writer and tables; OD-C20 asks Maxim to skip world-set sensors and asks §3.3 about rising drives and `thirst`. 5b binds only warmth, which isn't affected: `drift_step` on a homeostatic spec at rate 0 returns the value unchanged (`sem.py:443-446` at `5a041bf02`). Trigger: OD-C20's answer, or the first non-homeostatic need row bound to a Maxim drive, whichever comes first. **Condition:** OD-C20 and its interim rule ("5b binds no rising need in natural units") exist only on `phase3/vital-drift-upstream`. If that branch doesn't merge, nothing in this tree stops slice 3 binding `water_deficit_l`, and the status goes back to open |
| BF-S2 | **fixed** | `bodies.md` §5.2 guards the trigger: no bridge `pick_up`, `drop` or `use` carries `target` or `object`. Checklist step 5b holds the scan (line 345) |
| BF-S3 | **fixed** | §3.3: gaze is yaw and pitch from `facing`, "an NPC's adapter passes it unreduced". §5.3: an NPC aims by percept id and its adapter reduces that to `point_mm` |
| BF-S4 | **fixed** | §5.3 names the owner (the agent line's NPC builder, `fire_model.md` §5.4), says it decides whether a tool shows only while held, and requires a check against the affinity words, with the `fire` inversion as the example |
| BF-S5 | **fixed** | §8.1: "Bounds are physical impossibility only, so the core is free … viability … is a later law's outcome, never a bound." §8.2: a law owns what happens at a bound |
| BF-S6 | **fixed** | §5.1: "no NPC sense perceives it … until OD-C18's renderer also reads the item table", entered as a Known gap with the code. §7.2 names the item table as the renderer's input |
| BF-S7 | **fixed** | §8.3: "Breathing is autonomic: a default rhythm for every body that an agent's command only overrides, ANALOG until Maxim has a respiratory drive." `sem_stimuli.md` §4.5 links to it |
| BF-N1 | **fixed** | §8.1: `dose` is a store that is not a need |
| BF-N2 | **fixed** | "plant inputs" in §8.2. A grep of `docs/design/` finds no "modulator input" |
| BF-N3 | **fixed** | §3.2 marks reach from the axis segment ANALOG; §7.2 says "the hand's skin points" |

## New findings

### D-BF1. SHOULD-FIX, CONTRACT. `kindle`'s self-state refusals still reach an NPC as `accepted`, and two sections disagree on it

**Anchor:** `sem_stimuli.md::§6.2` (the `receipt.kinds` marker and its list) against `bodies.md::§5.3` ("`kindle`
keeps … `no_igniter` for both of the first two") and `bodies.md::§10` ("the self-state refusals of §5 are receipt
kinds"); A-N2, which was not folded.

**Defect.** For `kindle`, an empty hand and a held item that doesn't offer the act are both refused `no_igniter`.
`no_igniter` isn't in §6.2's closed list, so it maps to `accepted`. `bodies.md` §10 says the self-state refusals of §5
are receipt kinds, and §5.3 defines `kindle`'s two as `no_igniter`. One section says the NPC is told, the other says
it isn't. The owner section wins, so the NPC isn't told. BF-B2's failure, closed for `douse`, stays open for `kindle`. Fold 2 declined A-N2 because "unifying leaves an append-only code
with no producer". That reason applies to refusal codes, not to receipts: §6.2 says "`intents` keeps its refusal codes
and layer 6 maps them to kinds", so a mapping line adds no code and orphans none. One part remains that only the owner
or author can settle. `no_igniter` merges two states, so mapping it to one kind misreports the other: mapped to
`empty_handed`, an NPC holding an extinguisher is told its hand is empty.

**Failure scenario.** A Phase 4 NPC drops its torch to grab an extinguisher (or a grab fails), then tries `kindle`
against a crate. The receipt is `accepted`, and Maxim books the tool as a success. No fire follows. The same empty hand gets `empty_handed` from `douse` and `accepted` from `kindle`.

**What the contract lacks.** A line in `sem_stimuli.md` §6.2 saying how layer 6 maps `no_igniter`. Either `kindle`
produces `empty_handed` and `act_not_offered` at stage 2 like every held act, with `no_igniter` left for the case it
alone names (if one exists; otherwise this is A-N2's question again), or `no_igniter` maps to a named self-state kind
with its conflation recorded. Also align §10's sentence with the list. Unverified.

### D-BF2. SHOULD-FIX, CONTRACT. Over a sequence, self-state kinds carry a grab's target-dependent outcome, which §6.2 calls target-independent

**Anchor:** `sem_stimuli.md::§6.2` ("v1 kinds are target-independent (D15)", and T11 "sweeping every target-dependent
refusal … per affordance"); O172 R3's author's reading ("self-state only if its outcome depends on nothing the actor
has not already sensed"); `bodies.md::§5.2` (`grab`'s `no_item`, `out_of_reach`, `ambiguous_point`), §5.3 (tool
surface "only while held").

**Defect.** `grab {point}` returns `accepted` whether it took an item or was refused `no_item`, `out_of_reach` or
`ambiguous_point`. That is D15 working as intended. But the hand's state afterwards depends on that target outcome,
and the next self-state receipt reports it: `empty_handed` on a `douse` or `drop`, `hands_full` on a second `grab`,
and `act_not_offered` or `accepted` (which item type was there). Under R3's own reading, those codes stop being
self-state after a grab whose result the NPC hasn't sensed. No row tells the NPC (the hand-contact row is a "later row",
§7.2) and items are imperceptible (§5.1). If the builder shows held acts only while held (§5.3), the tool surface
carries the same bit even sooner.

**Bio-faithful judgement.** The information is legitimate: a hand that closes on nothing knows it at once, by touch,
within reach. It is touch, delayed to the next act and delivered as a receipt. The defect is in the
contract's statement and its gate, not in what the NPC learns. §6.2 states an invariant ("target-independent") that is
false over two receipts. T11 sweeps single receipts per affordance, so it either misses the channel or, if it is
written over a grab-then-act scenario, goes red on designed behaviour.

**Failure scenario.** `phase1/agents` builds T11 as "receipt bytes are identical across target variants" over a
scripted NPC session that grabs at an empty point or at an extinguisher, then douses. The bytes differ (`empty_handed`
against `accepted`). Someone narrows T11 to make it pass, with no record of the channel.

**What the contract lacks.** One of these, the owner's choice: (a) §6.2 says that the self-state kinds carry the
outcome of the actor's own earlier `grab` and `drop`, as an ANALOG stand-in for hand touch, bounded by reach, until
the hand-contact row exists, and T11's scope says it sweeps single receipts and this two-step channel is the named
exception; or (b) no NPC tool surface offers `grab` or `drop` until the hand-contact row exists. Unverified.

### D-BF3. NIT, CONTRACT. R3's working test admits `no_regulation`, and the design gives no reason for keeping it `accepted`

**Anchor:** `bodies.md::§6.1` ("An NPC's receipt for it is `accepted`"); O172 R3's author's reading; `sem_stimuli.md::§3.1`.

**Defect.** `no_regulation` depends only on the actor's own body declaration, so it passes the author's
"depends on nothing unsensed" test. It stays `accepted` with no reason given. I judge the outcome right and the stated
criterion wrong. A person who tries to will their sweat gets no sensation of refusal, only an absent effect, and that
absence arrives as stimuli. The four codes in R3 are different: each is what a body feels of its own hand and what it
holds (grip, weight, a trigger that gives no spray). That is the faithful criterion, and `no_regulation` fails it. As
the test is written, it invites adding `no_regulation` by analogy.

**Failure scenario.** `phase1/agents` reads R3's test, finds `no_regulation` qualifies, and adds it as a kind. Maxim's
M20 controller is told "refused" for a pathway no body feels.

**What the contract lacks.** One clause, in `sem_stimuli.md` §6.2 or as an amendment to O172's reading: self-state
kinds are what the body feels of its own hand and what it holds. `no_regulation` is excluded for that reason, and the
NPC builder offers no `regulate` tool on a body that doesn't declare agent regulation. Unverified.

### D-BF4. SHOULD-FIX, MECHANISM. Nothing says what drives a regulated body's effectors when its agent is inert or fails

**Anchor:** `sem_stimuli.md::§3.1` (the stand-in sets effectors "until Maxim drives them"; the regulation flag),
`§4.5` (the lifecycle table); `bodies.md::§6.2` (the flag carried inline in `join`), §8.2 ("Until an agent drives
them, the need's ANALOG stand-in controller sets them").

**Defect.** Breathing now follows BF-S7's pattern: a default for every body that an agent only overrides. Regulation
does not. It switches per body with a flag at `join`. §4.5's table says what tissue does when an agent is inert or
failed ("tissue goes on") but not who sets `metabolic_rate`, `sweat_rate` and `skin_blood_flow` for a body that
declared agent regulation. Real thermoregulation keeps running when deliberation stops.

**Failure scenario.** At M20 a body declares agent regulation, and its worker fails with `sweat_rate` at its maximum
in a cold room. Its effectors stay where the last `regulate` left them, the core falls, and the NPC dies of hypothermia
caused by a software failure.

**Trigger:** the first body that declares agent regulation (M20, OD-C12). The rule to write then is either that the
stand-in resumes on `agent_failed` and on inert, or the reason it doesn't, with its test. 5b ships no such body.

### D-BF5. NIT, MECHANISM. The `douse` Known gap names only the player

**Anchor:** `docs/known_gaps/a-player-cannot-put-a-fire-out-from-6-1b-to-phase-2.md`; `bodies.md::§10`.

**Defect and scenario.** From 6.1b until the water sink, an NPC's `douse` is also applied and fruitless, with receipt
`accepted`. NPCs run in that window learn that `douse` does nothing, which turns false at 6.2. **Trigger:**
`phase1/agents`' design. One sentence in the gap: NPCs are affected as well, and runs inside the window don't seed
lived NPC memory.

## Checked, and agreed

- **`item_spent` is the honest feel.** For an item someone else spent, the holder feels the trigger give no spray,
  as a thumb feels a lighter click with no flame. It is checked before any target, depends only on the held item's
  `charge`, and doesn't say who spent it. It is no leak.
- **`act_not_offered`** is checked against the held item's type only (§5.3), so the author's reading holds.
- **Need modules (D2):** Maxim reads bound rows only (§7.2). The stand-in controller is ANALOG in warmth's module,
  labelled to move into Maxim (`sem_stimuli.md` §3.1). `core_temperature` is homeostatic, so OD-C20 doesn't reach it.
- **`breathe` out of v1, and O173 R1(c):** both right. No air law means no world effect. Without a place map
  (OD-C17) or perceivable items, `move_to` would be a position oracle.
- **Frozen types:** no field is added. **Search before proposing:** nothing new goes upstream here.
