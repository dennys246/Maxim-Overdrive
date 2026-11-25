# Kinematic poses: Bio-faithful integration lens (2026-11-25)

Reviewed: `docs/design/kinematics.md` at `b5cf8e0`, with weight on §4.1, §8 and §10 Q4, against the bridge
(`src/simcore/adapters/sem/bridge.py`), `frames.py`, `reductions.py`, `grid.py`, `topology.py`, `intents.py`,
`sem_stimuli.md` §6, `subcell_solids.md` §7.3 and §9, and slice 2's rulings and Bio-faithful report (read from
`phase1/slice2-design`). Maxim read at `origin/main` `27825b0c` only, with `git show` and `git grep`; nothing was run.
Every suggested fix below is unverified unless it says otherwise.

Counts: **1 BLOCKER, 6 SHOULD-FIX, 4 NIT.**

## Summary

**A correction to the brief's premise comes first.** Maxim's `environmental` archetype has no door part. It lists names
only, with no numeric deltas: `structure` (sensor `structural_integrity`, no affordances), `mechanism` (sensor
`mechanism_state`, affordances `activate`, `deactivate`), and the optional parts `lock` (`lock_state`; `lock`, `unlock`)
and `container` (`fill_level`; `open`, `close`, `store`, `retrieve`). `self_effect` and `target_effect` are
`AffordanceSchema` fields that a component's YAML fills in, not part of the archetype.

The design keeps the NPC surface mostly where it should be. A region keeps its name, so its Entity, its instruments and
its modulator stay the same objects after a move. `Observation` exposes no pose. In K1 a door's opening reaches the
world only through cells, which is the honest channel. The design is also right not to give NPCs `shift` in K1.

It has four problems:
- **A shift heals damage.** §4.1 repaints the region from its authored primitives, so a door with a hole through it
  slides and comes out whole (B1). An NPC could learn that this is a repair.
- **§8 says "nothing else in the membrane changes", and three things do.** `parse_action` would accept `shift`, so the
  bridge's `execute` takes it without any declared affordance (S1). The new target-dependent refusals bypass the
  receipt rule (S2). Air regions lose cells to a move and never get them back (S3).
- **The NPC question is filed on the wrong dependency.** §8 says `AffordanceSchema` carries affordance discovery. Q4
  offers "never without D32". In Maxim, what an act teaches comes from the sensors the agent reads (or from D53's
  "mechanical success is positive" default), not from the schema. What blocks an NPC `shift` is perception rows and
  receipts, not dynamics (S4).
- **No leak rule is written for the new state** (pose, named poses, travel). The obvious Maxim mapping (`mechanism` and
  `mechanism_state`) would hand NPCs that state as an oracle (S5).

## What Maxim has (at 27825b0c)

- **Frozen carriers, no place in them.** `SensorReading` (`src/maxim/embodiment/sem.py:39`), `ModulatorResult`,
  `AffordanceSchema` (`:82`, with `requires`, `self_effect` and `target_effect` at `:123-125`) and `Entity` (`:819`,
  slots `name, entity_type, sensors, modulators, parent, children, metadata, ...`). None of them has a position, a pose
  or a state field. An entity's identity is its `name`.
- **Archetypes are a vocabulary, not machinery.** `src/maxim/embodiment/archetype.py` is "read-only". It is used to
  scaffold imagination specs, by `validate_component_archetype` (`:159`, which warns, never fails, and checks only
  modulator names) and in LLM design prompts. `environmental.yaml` is as quoted above. Our modulator name `structure`
  already falls inside that vocabulary. A `shift` affordance would fall outside it: the archetype's `structure` part
  has no affordances.
- **Effects told by YAML.** Maxim's actor tool (`src/maxim/simulation/tools.py:842-893`) looks up the affordance among
  the entity's declared `mod.affordances` and refuses any it can't find. It then builds a `ModulatorAffordanceTool`
  that writes the YAML's `self_effect` and `target_effect` deltas into sensors. `cradle_false_hearth.yaml:10` states
  the principle: a harm is "discoverable by acting — NEVER in the description text".
- **Discovery is text-driven.** Latent affordances (`docs/plans/archive/proprioceptive_discovery.md`, mechanism A,
  shipped; `src/maxim/embodiment/spec.py:75`) appear when percept text is embedded near an affordance's context
  keywords. The outcome is learned afterwards, by NAc and the cerebellum, from what the agent reads.
- **Credit without measured effect is positive.** `src/maxim/runtime/tool_dispatch.py:88-111`: "A tool that reports
  nothing yields ... mechanical success means POSITIVE"; D53's `outcome_valence` `"neutral"` is the tool's own report
  of an unverifiable effect.
- **Value keyed by told name.** `src/maxim/proprioception/pain_bus.py:559` keys percept valence on
  `context["entity_name"]`. `CauseRef.entity` (`sem.py:482-490`) is "the YAML noun of the causing entity".
- **No allocentric map.** `docs/plans/deferred/retrosplenial_spatial_frames.md` (DEFERRED) says Maxim lacks both the
  egocentric and the allocentric frame. `src/maxim/similarity/place_code.py` tiles a scalar (azimuth), not space.
- **Searched, nothing found** for a door or a movable-structure mechanism: `git grep -i -E '\bdoors?\b'` over `src`,
  `docs/plans` and `DECISIONS.md` (only figurative uses, plus archive examples of "old iron door" resolving to a
  component by embedding); `affordance discovery|discoverable by acting` (the two hits above); `mechanism_state|lock_state`
  (only the archetype; no sensor that produces either).

## Findings

### B1. BLOCKER: a shift repaints the region from its authored primitives, so it heals damage and leaves a ghost behind

*Where:* §4.1 ("its cells at the new pose are painted from its authored primitives translated by the pose"), §4.2 (only
temperature and integrity are remapped), §5 (no bar on material).

*Defect:* `grid.paint` sets `material`, `original_material` and full integrity on every cell in the mask
(`grid.py:399-402`). A region that has been struck has destroyed cells inside it (material air, integrity 0). Painted
at the new pose from the authored box, those cells come back solid. §4.2's integrity remap then gives them a partial
value averaged with their neighbours. So a hole through a door doesn't move with the door: it disappears.
`region_breached` goes from 1 to 0, and the region's mean integrity rises.

In the other direction, `grid.destroy` sets only `material` and `integrity` (`grid.py:430-438`). The vacated cells
keep `original_material` set to the door's material, which every reduction reads as "a solid cell that was destroyed".
§4.6 refuses carves on a movable region at scene build, but a strike carves one during play, and the design never says
what a move does with it.

*Failure scenario:* an NPC (or the slice's AI) strikes the dumpster until it is breached and smoke and heat get through
the hole. It then pulls the dumpster away from the wall. The hole is gone, and the integrity instrument shows the
dumpster stronger than before. Lesson 3 ("conserve everything an agent might learn from") is broken in a way that can
be learned: strike, then shift, is a repair. The "there and back is bit-identical" bar wouldn't catch it, because it
moves an undamaged region by whole cells.

*Fix (unverified):* make the material state (which cells are destroyed) part of what §4 says a move carries, alongside
temperature and integrity. Give it a bar: a breached region stays breached after a shift, at all three grids. Have §4.1
say what the vacated cells' `original_material` becomes.

### S1. SHOULD-FIX: `shift` enters the bridge's `execute` the moment `parse_action` knows it, contradicting §8

*Where:* §3.1 ("Stage 1 (`intents.parse_action`) checks the shape"), §8 ("No new affordance in K1").

*Defect:* `StructureModulator.execute` passes any affordance string to `parse_action` (`bridge.py`, `execute`), which
accepts every key in `_ALLOWED_PARAMS` (`intents.py:96-129`). Once `shift` is added there, `execute("shift", {...})` on
any region's modulator parses, checks the target and submits through the port, though `affordances` doesn't declare it.
Maxim's own two paths would filter it: the generated tools and the actor tool both read `mod.affordances`
(`tools.py:845-857`). The membrane's gate doesn't. I verified this by reading the code, not by running it.

*Failure scenario:* `phase1/agents`' outbox path ("execute only parses, checks the bound actor and appends the intent")
or a host test calls `execute` directly with `"shift"`. An NPC moves a door through an affordance that no design
review approved, and T10's pinned sensor sets don't notice, because affordances aren't sensors.

*Fix (unverified):* §8 states that the membrane refuses any kind its modulator doesn't declare, and K1 tests that
refusal for `shift`.

### S2. SHOULD-FIX: the new target-dependent refusals aren't routed through the receipt rule or T11

*Where:* §3.1 (`not_movable`, `out_of_travel`, `out_of_range`, `space_taken`), §7 (refusal codes).

*Defect:* under `sem_stimuli.md` §6.2, v1 receipts don't depend on the target, because a target-dependent result is an
oracle about existence and footprint when there is no vision or touch row. T11 sweeps "every target-dependent refusal
the applier returns". `subcell_solids.md` §9 states this for each refusal it adds ("T11's sweep gains ..."). This
design adds four refusals that depend on the target and says nothing. The worst is `space_taken` from §3.3's body check:
it reports that a body stands on the other side of a closed door. `out_of_travel` gives away the travel box by
bisection. Today's bridge returns `outcome.agent_text` as it is (`bridge.py:200-202`, the `TEMPORARY(phase1/agents)`
port).

*Failure scenario:* when an NPC `shift` arrives (S4), the NPC learns there is someone behind the door from a refusal
code, not from anything it perceives. That is lesson 24's oracle, through the receipt channel.

*Fix (unverified):* one line in §7 or §8: every stage-2 shift refusal goes through §6.2's receipts and joins T11's
sweep. A body moving out of sight, and a door moving out of sight, are already T11 categories ("motion and joining out
of sight").

### S3. SHOULD-FIX: a move changes what air regions contain, so readings keyed by region name drift

*Where:* §4.1, §4.2 ("The cells the region leaves become air"), §8 ("Nothing else in the membrane changes").

*Defect:* a paint takes cells from every earlier region (`grid._take_cells`). Painting the door at its open pose takes
those cells from the room or alley air region. The cells it vacates become air that belongs to no region: nothing
gives them back to the doorway or the room. Each open-and-close cycle leaves the air regions short of the door's
volume, and the regions' footprints don't change, so footprint and cells disagree. Separately, §8's "every reading
built from a region in metres follows it (`frames.Frame.reading`)" is wrong: `Frame.reading` reduces over the region's
**cells** and reports no position. Readings "follow" a move only in that they stay the same, which is the right
behaviour but not what the text says.

*Failure scenario:* the slice's room instrument (`temperature_mean` over the room) averages over a different set of
cells after the first time the door opens, so a step in the reading lines up with the door's motion and not with any
heat. A scripted AI or a lab measurement that reads it sees the room "change temperature" when the door opens.

*Fix (unverified):* §4 states which region owns the vacated cells (the region they came from at construction, or the
enclosing air region) and adds a bar: the air regions' cell sets return to the same state after a there-and-back move.
§8's sentence describes cells, not metres.

### S4. SHOULD-FIX: §8 and Q4 put the NPC `shift` on the wrong dependency

*Where:* §8 ("what an agent learns from a door that opens when it pushes is a real learning question (affordance
discovery), and Maxim's `AffordanceSchema` carries it"), §10 Q4 ("in K1, later, or never without D32?").

*Defect:* `AffordanceSchema` carries a declared name, a description, parameters and YAML deltas. It doesn't carry
discovery. Maxim surfaces an affordance through text similarity and learns its outcome from the sensors the agent
reads, or by default books success as positive (`tool_dispatch.py:111`). In K1, opening a door changes nothing in any
NPC's own sensors: there is no NPC body until 5b, and no vision, contact or flow row (`sem_stimuli.md` M11, M12). So a
successful `shift` teaches "shift works" whether or not anything useful happened. `npcs_and_sem.md`'s "Valence per
D53" row already names that hazard for a strike ("striking steel doors works", BF2-3). D32 is not the dependency:
kinematics is perceivable without dynamics. A door sliding into view changes radiance along a line of sight and lets
heat conduct through the doorway, both from cells.

*Failure scenario:* Q4 is answered "never without D32". The NPC door then waits on a research line with no date, while
the things it actually needs (a perception row, target-independent receipts, a neutral `outcome_valence` from the
adapter when nothing was sensed) are never named as its trigger. Or Q4 is answered "in K1", and NPCs learn that
opening doors is always positive.

*Fix (unverified):* Q4 names its trigger as the first perception row that can carry a door's change (vision or
contact) plus S2's receipts and the D53 self-report, not D32.

### S5. SHOULD-FIX: no never-perceivable list for the new state; the obvious Maxim mapping is an oracle

*Where:* §2.1 (`pose_um`, `poses`, `travel_m`, `max_step_m`), §7 (snapshot carries the pose), §8.

*Defect:* `subcell_solids.md` §9 lists what is never perceivable for the state it adds. This design adds a pose, named
poses ("open", "closed"), a travel box and a step limit, and lists none of them. The client gets the pose in mm, which
is correct for the player but is now an engine-side channel. Maxim's archetype gives the natural, and wrong, mapping: a
`mechanism` part with a `mechanism_state` sensor, and `activate` or `deactivate`, or `container`'s `open` and `close`.
A `mechanism_state` sensor on the door entity can be read from anywhere: it tells every NPC the door's state without a
line of sight. A YAML `target_effect` on it would make Maxim write that state itself (`tools.py:876-893`), so the
"effect" would be learned from our numbers and not from the world. That is lesson 24's failure. Named poses in a
`to` parameter would put the author's labels for the state into the NPC's tool vocabulary.

*Failure scenario:* the follow-up that adds an NPC `shift` copies the archetype "to match Maxim", adds `mechanism_state
= pose == open` as a region quantity, and passes review because Maxim itself declares that sensor. NPCs then "know" a
door is open from behind a wall. T10 would show the diff, but no rule says it should be refused.

*Fix (unverified):* §8 lists pose, named-pose names, `travel_m` and `max_step_m` as never perceivable, in the class of
`subcell_solids.md` §9. It states that a door's state reaches an NPC only through a stimulus row at a receptor site, and
that the archetype's `mechanism_state` is an ANALOG we don't adopt.

### S6. SHOULD-FIX: K1 fires `subcell_solids.md` §9's trigger for a motion or contact row without saying so

*Where:* §1.3 and §8 ("What NPCs sense of motion ... is `sem_stimuli.md`'s, with D32's research").

*Defect:* `subcell_solids.md` §9 says weight, contact force and motion have no row yet, "triggered by the first act or
state that puts a body's weight on an object or lets it push or lift one". The slice's `use` pulls a dumpster, which is
a body moving a solid. Q6 (a body standing on a moving cart) is "a body's weight on" one. Both arrive with K1. §8
moves the question to D32 instead of recording that the trigger has fired, and that the gap is now a named perception
gap with a row to freeze.

*Failure scenario:* the trigger passes with nobody noticing. When the first NPC body lands at 5b, NPCs can be inside a
sweep, or on a cart, with no cue at their receptors. That is lesson 5's "cue before harm" gap, and nobody owns it.

*Fix (unverified):* §8 records that the §9 trigger has fired, as a deferral with K1 as its trigger and `sem_stimuli.md`
as its owner.

### N1. NIT: the owner's "AI acting through a door's motor" is a different direction from an affordance on the door

*Where:* §8. Slice 2's AI "opens or locks the door" from a closed set (`rulings.md` R1). Lesson 8 says "done to" and
"done by" are different affordances. A person sliding a door acts *on* the door. An AI driving the door's motor acts
*through its own effector*, which is Maxim's body-part path (`entity_map.transfer_to_self`, mechanism B). It is not
the scene-entity path. §8 frames only the first. *Failure scenario:* the follow-up designs `shift` only as a structure
affordance, and the AI ends up "pushing" a door it controls through wiring, which teaches the wrong action.

### N2. NIT: Q5's answer decides whether motion is perceivable

*Where:* §10 Q5. A door that moves its full travel in one tick has no intermediate frames, so a future motion or sound
row sees a step, not a motion. The cue is no longer than one tick, which is lesson 33's class. *Failure scenario:* a
motion row lands and finds that doors teleport. Q5's answer belongs in the motion row's inputs.

### N3. NIT: identity holds through K1 but not through K2

*Where:* §6.1 and §6.2. In K1, the name, the Entity, its instruments and the `fire:<region>` source all stay with the
region, which is correct. At K2, a door that becomes an object is an object-only region. `subcell_solids.md` §7.3
refuses its readings ("reports it as unavailable"), so an NPC keeps the name its memories are keyed on
(`pain_bus.py:559`) but loses that name's sensors. *Failure scenario:* an NPC whose valence for "door" came from a hot
door finds the door's sensors unavailable after K2's migration. Lesson 10 covers renames; this is the same failure
without a rename. Worth one line in §6.2.

### N4. NIT: a moving named landmark is a future question for Maxim, not an ask now

Maxim has no allocentric map (the retrosplenial plan is DEFERRED), so a region that moves under a stable name breaks
nothing there today. When that plan lands, movable regions are its natural test case: a named object whose place
changes. This is evidence to bring to that plan's trigger, not a Phase 3 item. Searched, nothing found for
`object permanence|landmark` in `bio_faithful_roadmap.md`.
