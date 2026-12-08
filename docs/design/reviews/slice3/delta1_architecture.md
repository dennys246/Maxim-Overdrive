# Slice 3 plan: Architecture lens, delta round 1

Reviewed: the fold `git diff 04ae842..c9aef60` (`docs/plans/slice3.md`, `docs/design/reviews/slice3/fold.md`),
against my round-1 report (`architecture.md`), CLAUDE.md, `docs/code_review.md`, `docs/roadmap.md` (premise section,
Phase 1 table rows 5a, 5b and 10, Phase 5 lines 420–432), O116, O118, O139, `docs/design/world_v2.md` §0, §5 and
§10, `docs/design/sem_stimuli.md` §3.1–§3.3, `docs/design/kinematics.md` §7.1, `reviews/slice2/rulings.md` and
`docs/plans/next_steps/slice2.md`. The owner's three rulings of 2026-12-07 are taken as given; the findings below are
about how the plan states or applies them. Statuses are mine, read from the tree (O25). Every fix is unverified
unless marked.

Plan length: 2,490 words by `len(text.split())`, under its 2,500 budget, so every fold below must cut as much as it
adds.

## Status of round 1

| Id | Status | Evidence |
|---|---|---|
| A1 | fixed | S3-2 now starts after K1 (`kinematics.md` §7.1), §3.5 opens "Once K1 lets the player in"; burn-through is gone and the only R3 left is "Smoke stays out (ruling R3)", which matches `rulings.md` R3. No ruling is reversed and no `src/` change is asked of the spike. |
| A2 | open | Parts 1, 3 and 4 are done: §3.9 lists divergences, "the core" is now "a held core", and §3.2's books draw strike energy and heat from `M`. Part 2 is not: §8 still asks "what Phase 5's body should take from the slice", while §3.9 says "Step 5b's design reads nothing from this slice". These now contradict each other, and the glycogen row of my table is in neither list (see AD1, AD3). |
| A3 | open | "One variable" is gone and §1 lists the changes, but the list omits the K1 door, which the owner's ruling 2 added. The door opens the room, the vending machine and the room fire to the player, and that bears on N3 directly. A one-line fix. |
| A4 | fixed | Owner ruling 1 removed store scaling (S3-4: "nothing scaled"). The size-is-rate and unscaled-inflow defects no longer exist. Whether the plan applies the fast-forward correctly is a new finding (AD2). |
| A5 | open | §1 now says "The third planning session (O118) briefs slice 3". But O118 (1) starts that session when 6c merges and gives it the SEM 5a half, 5b's code, step 7 and K1. Slice 3 starts only after K1 *merges*, which comes after 5b's code. So the session named would brief slice 3 long before either entry trigger, against a slice 2 that has not been folded or played. The recheck of §3's numbers against slice 2 as folded, the core of my fix, is absent. Adding slice 3 to O118's list also needs the owner, not a plan line. |
| A6 | fixed | The header's citation key separates "ruling R*n*" from "physics R*n*"/"C*n*", and the uses now match: physics R1, R2 and R4, ruling R1 and R3. The two uses of "ruling R7" are a new NIT (AD6). |
| A7 | deferred | Reason: S3-1's decision record needs an owner-assigned id (O116). Trigger: the owner assigns it, and then the record and the premise-section line land together (fold.md, A7 row). The S3-6 half is fixed: it now cites "the roadmap's Phase 5 economy of needs". Note that the trigger is recorded only in fold.md, and the plan doesn't say the premise section gets the line. |
| A8 | fixed | §3.1: "The AI reads only the player's logged request record ... the stock and the rack's heat, never the player's body", decided in the step. This meets ruling R1's listing rule. |

NITs A9–A12: A9 is fixed (§3.6: "No energy store: energy is felt"). A10's §3.6 half is fixed by §3.9 ("This slice
is evidence, never that model"). Its §9 half, linking `sem_stimuli.md` §3.3/§4.4 as the delivery path's owner, is
not done. A11 is fixed (§6). A12 is fixed (2,490 words).

## New findings

### SHOULD-FIX

#### AD1. §3.9, §8, S3-2: once K1 gates entry, slice 3 runs after step 5b's body is in `src/`, and the plan builds a second body model beside it without saying so

**Location:** `docs/plans/slice3.md::§3.9`, `::§3.4`, `::§8`, `::§1` (S3-2).

**Defect.** Owner ruling 2 makes slice 3 start after K1 merges. `kinematics.md` §7.1 says "K1 lands after step 5b,
which brings bodies to collide with", and roadmap row 5b puts 5b's code after 6c and the SEM 5a half. So when slice 3
starts:
- `core/body` exists, holding the player's and NPCs' skin points (17 regions, 58 points);
- `sem_stimuli.md` §3.1's plant runs under its ANALOG stand-in controller: basal metabolism, skin blood flow as the
  skin–core conductance, sweat and shivering;
- "Tissue has one home: `body/store.py`" (§3.1).

The fold's text was written as if slice 3 ran before 5b:
- §3.9's "Step 5b's design reads nothing from this slice" is vacuous, because 5b's design and code have both merged
  by then.
- §8's "what Phase 5's body should take" asks a merged contract to take a spike's findings.
- §3.4 adds a skin node and a hand node, with a held core and a fixed conductance, to a player whose body may already
  carry the real skin model through K1's collision bodies.

The plan doesn't say whether the slice's player is a 5b body. If it is, skin temperature has two homes in one
running scene: the spike's node and `body_points`. If it isn't, the plan should say why the slice tests warmth on a
stand-in when the real plant is there to read.

**Failure scenario.** The builder copies slice 2's spike, which by then runs on a `Simulation` with 5b's bodies (as
slice 1 runs on 5a's, roadmap row 10), and adds §3.4's nodes. Two cases follow:
- The skin points warm by the fire's radiation through `core/body` while the spike's skin node warms by its own
  linearised law. The cold cue (from the node) and anything reading the body (an inspector, a later NPC sensor)
  disagree for the same player at the same tick.
- Or the builder tries to keep one home and wires the node to read `body_points`. That couples a spike to a core
  container through a path no design reviewed, which the lane forbids ("nothing graduates by copy",
  `vertical_slice.md` §2).

Either way, warmth's N2 reading is taken on a model §3.9 itself calls a divergence, while the faithful one is
in-process. "Was warmth read" then answers a question about the stand-in.

**Fix (unverified).** Say in §3.4 or §3.9 which model warmth uses once 5b has merged. Either the slice reads 5b's
plant for skin and hand (and §3.9 drops the warmth divergences it would no longer have), or it states why a
stand-in still runs and that the spike's player carries no 5b skin. Replace §3.9's last sentence and §8's "should
take" with one consistent route: a finding for the body goes to whichever step then owns `sem_stimuli.md` §3.1, as a
proposed contract edit through that step's review (round 1 A2, part 2).

#### AD2. S3-4, §3.8: a player-chosen rest is the time dial's fast-forward, which `world_v2.md` §0 owns and makes host-only; the plan re-states it as a new rule without citing its owner

**Location:** `docs/plans/slice3.md::§1` (S3-4), `::§3.8`, `::§2` (relief acts, N5, N6).

**Defect.** S3-4 states "One clock, nothing scaled", and §3.8 has `rest` step "the world unpaced ... hours later".
That is the time scale changed by an act of the player. The contract for it already exists in two decisions:
- `world_v2.md` §0, decisions 2 and 8: the time scale is a dial, "with fast-forward presets for waiting and
  sleeping";
- decision 4: "Time control is host-only, behind a policy a vote can replace".

The plan cites neither. It presents fast-forward as the owner's 2026-12-07 rule and puts `rest` among the player's
acts (the fold's W7 row lists it with `eat`, `drink` and `dispense`). So the slice tests "a rest is a player act that
fast-forwards the shared world", which is the one shape decision 4 rules out once there is more than one actor. And
S3-4's wording, "nothing scaled" beside "stepped faster than real time", invites the reading that a dial at
fast-forward isn't scaling. The dial is the time scale. The owner's ruling concerns store sizes and rates, which is
what A4 was about.

**Failure scenario.** The slice passes N5 ("waking thirsty felt earned"). Phase 5's design, or the planning session
briefing NPC needs (S3-6), cites S3-4 and §3.8 as the ruled mechanism for rests: the resting actor fast-forwards the
world. In Phase 4's world with scripted or Maxim NPCs, one player's rest then advances every NPC's hours. That
contradicts decision 4, and decision 11 too (an NPC never waits in world time). It surfaces as a design conflict
whose evidence came from a slice that never named the decision it bypassed. The other path: the spike implements
`rest` as an intent that changes pacing inside the server, and B47's `_no_real_pacing` guard is the only thing
standing between the test path and that pacing logic. That case is checkable, but the plan doesn't ask for the
check.

**Fix (unverified).** In S3-4 or §3.8, cite `world_v2.md` §0 items 2, 4 and 8 as the owner. Say the rest is the
dial's sleep preset, which a single-player slice's host takes on the player's request, logged as a host act, not an
intent kind. Narrow S3-4's "nothing scaled" to stores and rates. If the owner means rests to be a player act that
overrides decision 4, that is a new ruling to record, not a plan line.

#### AD3. §3.2, §3.9: Overdrive paid from muscle glycogen and refused when it is empty reverses the roadmap's "Overdrive is spending past it", and §3.9 doesn't list it

**Location:** `docs/plans/slice3.md::§3.2`, `::§3.9`.

**Defect.** The fold's BF1 change makes `M` pay "everything Overdrive spends", and "at empty, Overdrive won't start
and walking slows". The premise for Phase 5 that the roadmap owns says the opposite (roadmap lines 425–426): "A
bodily action (a strike, a lift) draws on a metabolic store that feeds Maxim's drives (fatigue, hunger) ...
Overdrive is spending past it." `world_v2.md` §10 likewise has Overdrive's cost as heat debt and pain "beside the
body's energy store". So in the owner's fiction, Overdrive is what lets a body go past an empty store, at a heat
cost. In the slice, Overdrive is gated off by an empty store. That is a contract and fiction question, the same one
my round-1 A2 table raised ("not ruled"). §3.9's divergence list, which the fold added for exactly this purpose,
omits it.

**Failure scenario.** Players in week 4 learn "don't Overdrive when fatigued, it won't start". N3 falls because the
store gates Overdrive, not because heat debt is felt. The verdict reports "needs suppress Overdrive", and per §8
Phase 5 "should take" that. The finding rests on a coupling that the roadmap's premise rejects. No reader of §3.9
learns that the gate was a slice-only fiction, so the confound in N3 is invisible. It matters most because N3 is
the one bar about the core mechanic.

**Fix (unverified).** Either add "Overdrive paid from, and refused by, muscle glycogen (the roadmap's Phase 5 has
it spend past the store)" to §3.9 and name it as a confound of N3 in §1. Or ask the owner whether Overdrive should
instead run past an empty `M` at extra heat or pain cost, which matches the premise, and record the answer.

#### AD4. §3.3, §3.9: the world sets the "sweat rate" from `D`, where `sem_stimuli.md` §3.1 makes `sweat_rate` a controller command; the divergence list names only the venting

**Location:** `docs/plans/slice3.md::§3.3`, `::§3.9`.

**Defect.** §3.3 couples dehydration to "the coolant refill rate (sweat rate falls)". In the body's contract,
`sweat_rate` (g/min) is an effector command, per body, that Maxim is to drive (M20, OD-C12), with an ANALOG
stand-in controller until then. The slice makes the same quantity a fixed function of a world-side store. §3.9
lists "coolant venting in place of sweat" (where the water goes) but not "the refill (sweat) rate set by the world
from `D`, not commanded" (who decides it). That second line is the architectural one, because it moves an effector
across the membrane.

**Failure scenario.** The verdict reports that dehydration tripping the cyberware sooner was read (N2). A later
reader takes "sweat rate falls with dehydration" as a world law to add to the plant, when §3.1 reserves that
decision for the controller. The contract then gets a second writer for `sweat_rate`, against sim_core §5.1's
declared-writers rule.

**Fix (unverified).** Add that line to §3.9, or rename the slice's quantity "coolant refill rate" throughout and
drop "(sweat rate falls)", so the slice doesn't name a contract field it doesn't implement.

### NIT

#### AD5. §2 N6: "a rest's wall time as measured in week 1" is a bar that cannot fail

`docs/plans/slice3.md::§2` (N6). The bar is whatever week 1 measures, so it holds by construction. Either state
the wall-time budget a rest must meet (derived from §3.8's 36 s per world hour and the rest length in data), or
move it to "reported, no bar".

#### AD6. §4, §10: "ruling R7" is cited for slice 3's fresh player, but R7 rules slice 2's

`docs/plans/slice3.md::§4`, `::§10`. `rulings.md` R7 says "The first fresh player plays slice 2, not slice 1". It
doesn't require a fresh player in slice 3. Cite it as precedent ("as ruling R7 did for slice 2"), or mark the
requirement proposed.

#### AD7. §6: O139 is slice 1's ruling

`docs/plans/slice3.md::§6`. O139 rules slice 1's logs. Applying it to slice 3 is reasonable, but it is an
extension, and slice 2's brief carries its own version. Say "as O139 for slice 1", or note that the owner extends
it.

#### AD8. §3.5: the door's gas exchange is a new exchange path in the zone

`docs/plans/slice3.md::§3.5`. "Exchanged through the fan and the open door" adds a door-flow term that physics R1's
zone didn't have, and that K1 (kinematics, not gases) doesn't supply. It is spike state, which is fine. Name it as
the slice's own, uncited law, so the Physics lens and §5's closed forms cover it. Today §5 tests only "fan on and
off".

## Checked, nothing found

- **Owner ruling 3.** Slice 3's own names (`slice3_server`, `slice3-log-1`, its own data version, own-package
  tests) are in §3.7 and §5. Nothing in the plan edits slice 2's brief.
- **Lane rules.** The two energy stores, the water deficit, the room gases and the hand node are all spike state.
  No `src/` change is asked; K1 is cited as a trigger, not as work.
- **Vending machine.** `dispense` is decided in the step, from logged records. The AI never reads the body, and the
  cost is charged at the decision. This is consistent with ruling R1 and the determinism rules.
- **Restatement.** Apart from AD2's fast-forward, the plan links rather than restates: zone (physics R1), line of
  sight (physics R2), extinction ramp (`states_of_matter/physics.md`), body contract (`sem_stimuli.md` §3.1).

## Counts

Round 1: A1, A4, A6 and A8 fixed; A7 deferred; A2, A3 and A5 open. New: 0 BLOCKER, 4 SHOULD-FIX (AD1–AD4), 4 NIT
(AD5–AD8).
