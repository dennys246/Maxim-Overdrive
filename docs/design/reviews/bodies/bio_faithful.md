# Bio-faithful integration: round 1 on `docs/design/bodies.md` (step 5b)

Reader: the Bio-faithful integration lens (`docs/code_review.md`). Diff: `91120b1..e875376` (the draft's index tree,
uncommitted). Read: `bodies.md` whole; the in-place edits to `tile_and_client.md`, `sem_stimuli.md`, `fire_model.md`,
`checklists.md` and `roadmap.md`; `sem_stimuli.md` §0–§6.2, §7.4, §9; the 5b brief; O171 and lesson 71 read-only from
`phase3/affordance-lifecycle` (`91ef7b5`); lessons 24, 46, 62, 66.

**Maxim, read through GitHub at `origin/main` `20230c2273524b43d8f054461f849c2e4c52ba03` (2026-12-13), read only, nothing
run:** `src/maxim/embodiment/sem.py` (the frozen dataclasses, `drift_step`, `corrective_need_intensity`),
`src/maxim/embodiment/body.py::tick_vital_drift`, `src/maxim/embodiment/tool_bridge.py` (`self_effect`,
`live_world_set_sensors`, Mechanism B), `src/maxim/runtime/executor.py::_handle_entity_acquisition`,
`src/maxim/runtime/substrate_proposal.py::_read_drive_states`, `src/maxim/decisions/nac.py`
(`_DRIVE_TOOL_AFFINITIES`, the drive score), `docs/bugs/README.md` (D77, D79, D86); issues #1969 and #1970 (both open).
No claim below about Maxim's runtime behaviour was run; each is marked "read, not run". B44 asks for a run where a design
depends on Maxim's behaviour: BF-S1 and BF-S2 should get one before the fold verifies them.

**Counts:** 2 BLOCKER, 7 SHOULD-FIX, 3 NIT.

## BLOCKER

### BF-B1. A coupling may write what the NPC's controller owns, and the interface's own example does

**Anchor:** `bodies.md::§8.2` ("A coupling", "modulator inputs"); against `sem_stimuli.md::§3.1` (PH2-S2 (c)).

**Defect.** `sem_stimuli.md` §3.1 rules the world the plant and the NPC the controller: shivering is raised
metabolism, an effector command (`metabolic_rate`), which a marked ANALOG stand-in sets until Maxim drives it (M20,
OD-C12). §8.2 lets a coupling file write any law's "modulator input", and gives "cold raising the metabolic draw" as
the example. Cold raising metabolic heat production is shivering and non-shivering thermogenesis, which is a
controller response. A world coupling that does it is a second controller. It isn't marked ANALOG, and nothing moves
it into Maxim at M20. The interface puts no limit on what a coupling may scale. The case that is plain plant physics
falls out without any coupling: the energy store drains at whatever `metabolic_rate` the controller commanded, so cold
raises hunger through the controller's own output. Lesson 62's wording ("cold raising hunger" as a coupling the world
computes) is the source of the conflation. Its consequence holds for real plant couplings (dehydration capping sweat
output, a plasma-volume limit) but not for this one.

**Failure scenario.** Slice 3 adds `energy` with a coupling `cold_metabolism.yaml` that multiplies the energy law's
draw when `core_temperature` falls. Before M20, the stand-in controller raises `metabolic_rate` in the cold and the
coupling multiplies the draw again, so the energy store drains about twice as fast as the ledger's watts say. The
`bodies` ledger books the commanded watts, and the energy store spends more than that. After M20, Maxim's controller
learns to shiver, but the world shivers for it whatever it decides, so Maxim's thermoregulation never does its real
job (the charter's first question). The coupling carries no marker, so nobody removes it.

**What the contract lacks** (not a design): a rule on what a coupling may write. It may write modulator inputs of plant
laws only, never anything an effector command sets or scales. The example has to change with it. Lesson 62's
consequence needs the same distinction, amended in the fold's commit. Unverified.

### BF-B2. For an NPC, holding and its refusals have no perception path, and nothing tracks the gap

**Anchor:** `bodies.md::§10` (finding 2, "the world's half is here"), `§7.2`, `§6.3`; against `sem_stimuli.md::§6.2`
(D15), lesson 46's consequence, and lesson 71 ("the world … tells the agent as a fact").

**Defect.** The design makes holding a fact the world owns. That's right (below), and lesson 71's consequence is that
the world then *tells the agent*. In the draft no channel does. Under D15 the receipt is `accepted` for every stage-2
result, and no row reports what the hand holds or what a held thing has left: §10 defers it to "a later row with the
agent line", which names no row, no site set, no owner section and no trigger. D15 strips stage-2 results because
`applied` against `unavailable` would be an existence and footprint oracle about *targets*. Four of 5b's five new
codes aren't about targets: `hands_full`, `empty_handed`, `act_not_offered` and `item_spent` are about the actor's
own hand and what it holds, which a body feels through grip and the weight in its hand. The draft applies D15's
blanket to them without asking whether D15's reason covers them. So §10's "the world's half is here" holds for a
player (who gets `intent_result`) and not for an NPC.

**Failure scenario.** Slice 1's vendor (lesson 46), at engine level. A Phase 4 NPC holds an extinguisher with
charge 0. Each `douse` returns `accepted` (D15) and no row changes. In Maxim the tool succeeds, so credit is booked
positive (`executor.py:645-650` books success with valence defaulting to positive; read, not run). The NPC learns that `douse` works while the fire grows. Its voice can only narrate attempts, because
nothing tells it the hand is empty, which is exactly the failure lesson 46 recorded. And the NPC can't tell whether it
holds anything after a `grab` that was refused `no_item`.

**What the contract lacks.** One of these, ruled by the owner: (a) a receipt-vocabulary decision that self-state
refusals are, or are not, target-independent (a `sem_stimuli.md` §6.2 contract question this design raises and doesn't
ask; it could be a §14 Q6); or (b) a named held-thing row (contact load at the hand's skin sites, in newtons, a
`sem_stimuli.md` §2.2 "later row") with its owner step and trigger, plus a Known gap with the agent line as its
owner. Without either, the gap is untracked. Unverified.

## SHOULD-FIX

### BF-S1. The needs interface was checked against two cut needs but not against Maxim's drive contract

**Anchor:** `bodies.md::§8.1`, `§8.2` ("rows"), `§8.3`.

**Defect.** §8.1 gives "a water deficit in litres" as a store and has its row feed Maxim, with "feeling it is Maxim's
transduction". Read, not run:
- `Embodiment.tick_vital_drift` (`body.py:634-666`) runs `drift_step` on every drive-spec sensor, world-owned or
  not. For an entropic drive with `drift_direction: up`, `drift_step` returns `min(1.0, value + drift_rate·dt)`
  (`sem.py:446-450`), which clamps to [0, 1] even at `drift_rate: 0`. A rising deficit in litres binds only as a
  value in [0, 1].
- `corrective_need_intensity` returns `None` for every "up" entropic drive (`sem.py:290-313`). The derived needs
  are mapped by substring of the sensor name: `temp` and `thermal` to `cold`, `food` to `hunger`, `health` to `threat`
  (`substrate_proposal.py:61-66`). No `water` or `thirst` mapping exists. The NAc drive score skips any value above 1
  ("a raw sensor", `nac.py:2376`).
So a rising-deficit store reaches NAc's steering only if its value is already a [0, 1] intensity and its sensor's name
contains `thirst`. A draining store in physical units (glycogen in grams, direction down) works only if its sensor's
name contains `food`. Warmth is unaffected: `core_temperature` is homeostatic, in celsius, and matches `temp`. The
interface states no unit, polarity or naming rule for a row bound to a Maxim drive, and no check that a bound need
sensor has `drift_rate: 0` and no `coupled_to` (lesson 62's invariant; `sem_stimuli.md` §3.2's worker checks don't
list it).

**Failure scenario.** Slice 3's water need ships as `water_deficit_l`, rising, bound to Maxim sensor `thirst`. At
2.4 L the next body poll writes 1.0, every value above 1 L reads the same, and NAc's score never sees a corrective
need. The NPC dies of thirst while lesson 62's "steers without any change to Maxim" is still on record. Lesson 62
overclaims here as well: its steering needs [0, 1] intensities, which it doesn't say.

**Proposed** (unverified; verify by running Maxim's `tick_vital_drift` and `_read_drive_states` on a fixture body
with a litres-valued up drive): state in §8.2 the units and polarity a row bound to a Maxim drive may take. A fill
fraction of a declared physical capacity passes lesson 24's leak test, since an instrument can measure it and it
involves no threshold. Add the `drift_rate: 0` and no-coupling check to the worker's list. File the substring tables
(`_DRIVE_CORRECTIVE_NEEDS` has no thirst) as a Phase 3 question to `autonomic_layer.md`, after searching it.

### BF-S2. "No entity is `acquirable`" closes acquisition but not Maxim's release half

**Anchor:** `bodies.md::§5.2` ("No entity the SEM bridge builds is marked `acquirable`"); checklist §5.2's scan.

**Defect.** Read, not run, at `20230c2`. In `tool_bridge.py:972-990`, `pick_up` emits `entity_acquired` only for a
target whose `metadata["acquirable"]` is true. `drop` (or `use` with `action` `drop`, `release` or `put_down`) emits
`entity_released` for **any** `target` or `object` keyword, with no acquirable check. `executor.py:801-816` then
reparents the named entity to the scene and deregisters every tool prefixed with its name, provided
`entity_map.is_self(entity)`, which holds for the agent's own body parts. Today D86 keeps it dormant: no production
caller passes `entity_map`. The bug that would fix D86, #1969, is open. The design's scan guards the flag, not the
trigger.

**Failure scenario.** After #1969 lands, the agent line exposes `drop` to an NPC with a target-by-percept-id
parameter named `target` (OD-C11's proposal). An NPC calls `drop(target="hands")`, and Maxim detaches its own hand
entity and deregisters `hands_*` tools, a body change the world never decided.

**Proposed** (unverified): guard the trigger as well: no bridge affordance named `pick_up` or `drop`, and no `use`,
carries a `target` or `object` parameter. The release half is new evidence for #1969 (OD-I14 lists "a drop leaves
`read_*` tools behind", not this).

### BF-S3. Gaze and every held act's point are world-axis commands, with no egocentric reduction for NPCs

**Anchor:** `bodies.md::§3.3`, `§5.2`, `§5.3`, `§14` Q1(a).

**Defect.** Gaze is "a unit vector in world axes", canonicalised in three components. `grab`, `drop` and every held
act take `point_mm`, a world coordinate. For a player that's the cursor, which is fine. An NPC can produce neither
without a compass and a position oracle, the objection OD-C11 and lesson 66 raise against `move_to {x, z}`.
`tile_and_client.md` §2.3 states, for `move`, that Phase 4's adapter reduces an egocentric command to the
allocentric wire. The draft states nothing like that for gaze or for the act's point, and Q1(a) recommends
`point_mm` without the NPC side.

**Failure scenario.** The agent line builds `gaze(x, y, z)` and `kindle(point_mm)` as NPC tools, copying the wire.
An NPC then aims by world coordinates it reads from somewhere, and a planner or prompt hands it a position oracle
again. That is lesson 66's map never learned, now for gaze and hands.

**Proposed** (unverified): one sentence in §3.3 and §5.3, citing OD-C11: the NPC's command is egocentric (gaze
relative to the head, an act's target by percept id), and the adapter reduces it, as for `move`.

### BF-S4. The NPC side of held acts (tool names and tool surface) has no owner, against lesson 62

**Anchor:** `bodies.md::§5.3`, `§6.1`; lesson 62's consequence; `fire_model.md::§5.4` (the NPC builder).

**Defect.** Lesson 62's consequence is to name the world's acts after NAc's affinity words. At `20230c2`
(`nac.py:676-682`) cold steers to `warm`, `fire`, `blanket` or `huddle`, hunger to `eat`, `pick_up`, `food`,
`consume` or `feed`. v1's `kindle`, `grab` and `douse` match none. The draft says neither whether the NPC builder
renames intent kinds for Maxim nor who decides. It also doesn't say whether a held act appears on an NPC's tool
surface only while held, which would be the host telling the agent a fact, lesson 71's consequence. If acts are always
present instead, every NPC is born knowing `douse`, which O171 R2 puts in the learner.

**Failure scenario.** A cold Phase 4 NPC holding a torch gets no drive push toward `kindle`. Or a builder names the
douse tool `extinguish_fire`: `fire` is in cold's affinity list (`nac.py:681`), so a freezing NPC is steered to put
fires out.

**Proposed** (unverified): name the owner (the agent line's NPC builder, `fire_model.md` §5.4's golden tool surface)
and a trigger, and add a rule that tool names are checked against the affinity table for inversions.

### BF-S5. "Outside bounds fails loudly" mixes physical impossibility with physiological death

**Anchor:** `bodies.md::§8.2` ("physical bounds (a value outside them fails loudly, never clamps)"); the
`sem_stimuli.md::§3.1` edit.

**Defect.** For glycogen, a negative mass is impossible, and failing loudly on it is right. The warmth need's store,
though, is the core node, and a body in a fire or in the cold can leave any viable range. That is an outcome to
simulate (hyperthermia, damage, death), not an engine error. The draft doesn't separate the two kinds of bound. The
same diff deletes from §3.1 the only sentence saying the core is free ("rises beside a fire and falls in the cold until
shivering saturates"), which leaves an author nothing to tell them which bound to write.

**Failure scenario.** `warmth.yaml` declares the core's bounds as 30 to 45 °C. A player pushes an NPC into a burning
doorway, the core passes 45 °C, and the server raises mid-session. The replay of that log then fails the same way.

**Proposed** (unverified): a store declares physical bounds only (impossibility); viability is a body outcome with
its law. Restore the deleted sentence, or move it to §8.1.

### BF-S6. Items aren't cells, so an NPC can't perceive one, and the Known gap leaves that out

**Anchor:** `bodies.md::§5.1` (ANALOG Known gap), `§7.2`.

**Defect.** A resting item "occupies no cell … conducts and burns nothing". The world's sight (OD-C18, O159) renders
from the physical spec, and touch reads cells and contact. Unless the renderer also draws the items table, a resting
extinguisher is invisible and intangible to every NPC, while the client draws it for the player. The draft's Known gap
gives only the physics divergence.

**Failure scenario.** In Phase 4 the extinguisher lies in the alley. The player sees it; the NPC cannot perceive it,
so it can never learn to fetch it (OD-C19 L1, "what an agent may act toward is what its senses delivered"). A fix
then lands as a scene list for NPCs, which is the oracle lesson 71 rejects.

**Proposed** (unverified): the Known gap states the perception consequence, and §7.2 names the items table as an
input the server-side renderer must read when OD-C18's renderer is designed.

### BF-S7. The air need's fit rests on breathing as an agent command

**Anchor:** `bodies.md::§8.3` ("Air … It fits, given … `breathe`"; "the inert agent's default breathing becomes that
law's default effector"); `sem_stimuli.md::§4.5`'s remaining sentence.

**Defect.** Breathing is autonomic: brainstem rhythm, with voluntary override (holding the breath). §8.3 keeps the
default schedule as the *inert or failed* agent's fallback, so a live NPC breathes only when it sends `breathe`.
Maxim has no respiration controller: a search for `breathe` and `respiration` at `20230c2` finds only `breathe_fire`
fixtures and Exp 60's air-breather framing. And an LLM-paced cognition loop can't command each breath (D14 runs
delivery at the cognition rate). Moving `breathe` out of v1 is right. The fit claim isn't, and §4.5's surviving
sentence ("an inert or failed agent breathes on a default schedule") now describes a default for a kind that doesn't
exist.

**Failure scenario.** The air need lands with a per-tick gas law. Live NPCs breathe only at their cognition interval
(seconds apart), and their blood oxygen falls in clean air. A tuning fix then follows, and it hides the cause.

**Proposed** (unverified): §8.3's fit check states that the rhythm is the world's default for every body and an
agent's command only overrides it (an ANALOG until Maxim has a respiratory drive), and §4.5's sentence follows.

## NIT

- **BF-N1** `tile_and_client.md::§2.2`, `bodies.md::§7.1`: `dose` is filed as a need. A toxic or radiation burden is a
  store with sinks and fits the registry, but it isn't a need: it has no corrective consumption, and if its Maxim
  sensor is named after a need it would match NAc's substring tables. Call the registry "body stores" or say that
  `dose` is a store that is not a need.
- **BF-N2** `bodies.md::§8.2`: "modulator inputs" clashes with Maxim's `Modulator` (the SEM body-part role the bridge
  builds). A reader of the bridge will take one for the other.
- **BF-N3** `bodies.md::§3.2`, `§5.2`: reach measured from the whole axis segment (feet to height) means a standing
  body reaches the floor as easily as its chest. That is a divergence with no ANALOG tag. And no site set names the
  hand that holds, though §7.2 cites "mass felt in the hand" (`sem_stimuli.md` §3.1's site sets have no `hands`;
  skin regions do).

## Checked, and agreed (with evidence)

- **The world owns holding: right.** At `20230c2`, `tool_bridge.py:972-990` decides acquisition on the tool's
  successful return, before any world settle. Under `sem_stimuli.md` §6.2's `pending` return, that would hold a thing
  the world hasn't granted. `executor.py:566` and `:654` run the handler only on the credit path (OD-I14). D86 is
  still OPEN in `docs/bugs/README.md`, and #1969 and #1970 are open. The applier as the only writer of `held`
  matches OD-C19 L2. "Maxim's pick-up is unreachable" holds at this commit for acquisition; BF-S2 covers release.
- **Frozen types: nothing added.** The draft adds no field to `SensorReading`, `ModulatorResult`, `AffordanceSchema`
  or `Entity`. `acquirable` is a `metadata` key, not a field (`sem.py` `Entity.__init__`). The design doesn't use
  `AffordanceSchema.self_effect` for needs. If a later `eat` declared it, `tool_bridge.py:627-642` filters
  live-owned sensors, and `bootstrap.py` unions a backend's `world_owned_sensors` into them, so binding a need's row
  keeps Maxim from writing the store, provided the row is bound (`sem_stimuli.md` §3.3).
- **Appearance:** not perceivable until Maxim's visual receptor exists (O162), and leak-scanned; scars come only from
  the damage law's record (O94); skin tone is drawn by the cradle or a writer, never by the world (O95). Faithful.
- **Postures and gaze as world state:** chosen by the agent, held to the archetype's range (`out_of_range`, never a
  clamp), with the `eyes` site set turning with gaze. Faithful, BF-S3 aside.
- **Needs as world stores, couplings in the world, cues for the player only:** consistent with lesson 62 and
  `CouplingSpec` being parsed and never read (`sem.py:146`), apart from BF-B1's controller case. "An NPC gets no cue:
  its thresholds are Maxim's": right.
- **Flee hysteresis declined:** right. Maxim already has hysteresis on its drives: `satisfaction_threshold` clears the
  breach latch (`sem.py` `EntropicDriveSpec`), so the threshold, and its hysteresis, belong to Maxim.
- **Q1(c), no NPC `move_to` until it plans over known places:** agreed (lesson 66, OD-C17).
- **Search before proposing:** the draft makes no new upstream ask. Its Maxim claims (D86, OD-I14, OD-C19) match
  `20230c2`. BF-S1 and BF-S2 would add one question and one piece of evidence to existing items, each after the
  search the rule asks for.
