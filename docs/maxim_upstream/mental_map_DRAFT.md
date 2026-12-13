# A mental map of places for Maxim agents: questions to the place-map plan and the retrosplenial plan it extends (DRAFT)

**Overdrive id:** OD-C17 (`docs/roadmap.md`, Phase 3, tier C). Overdrive's side is decisions O161 and O163.
**Venue:** one Maxim issue for Maxim's owner, linked from #1967, holding questions for the place-map plan's paper
session. That plan (§2) is not yet committed in either repository, so the issue is where its paper session finds
Overdrive's constraints; once its `DECISIONS.md` entry or sub-plan exists, the answers go there. Nothing here asks
Maxim to build anything before 1.4.0 or to touch B4. Game runs never go on Maxim's ledger.
**Done when:** each of Q1 to Q5 is answered in the place-map plan's first `DECISIONS.md` entry or its sub-plan, or
is recorded there as open with a trigger.
**Why now:** the place-map plan's paper runs now to 1.3.8, after the vision plan. Overdrive's constraints are
cheapest to take in before the sub-plan is written.
**Maxim tree read:** `origin/main` `ccc57918a` (2026-12-12). The place-map plan is cited as "maxim-69, owner
conversation 2026-12-11/12": key points relayed by that Maxim session to this one on 2026-12-12, checked where they
name code (below). Review: `docs/design/reviews/mental_map_upstream/`.

## 1. The need, in two bodies

The owner's goal (O161): an NPC knows places from its own motion, recognises them by sight, labels them with the
names people use, and relates them to each other.

- **In the game,** an NPC walks from a stall through an alley to a stairwell, out of sight of the stall. Later it is
  told "meet at the stall". It should find its way back by what it remembers of the walk and what it sees on the
  way, not because the world hands it coordinates and a route.
- **On the Reachy,** the body turns but does not travel, so a place is a bearing from where it sits.

Both need place memory that survives motion, which the retrosplenial plan's T1 names. The game body translates; the
Reachy only rotates.

## 2. What Maxim has and plans (searched)

Searched at `ccc57918a`: `docs/plans/` (active, `deferred/`, `archive/`) for place, map, spatial, navigation,
retrosplenial, path integration, grid cell, head direction, landmark and route; `DECISIONS.md`;
`src/maxim/similarity/place_code.py`, `memory/spatial.py`, `bridges/spatial_bridge.py`,
`memory/concept_extractor.py`, `simulation/minecraft.py`, `simulation/minecraft_harness.py`,
`agents/perception_agent.py`; `docs/bugs/README.md`; issues #1810 and #1967.

**What exists.**
- `deferred/retrosplenial_spatial_frames.md`: an ego→allo **angular** transform. §3: "Not a new bio-system with its
  own store"; "a new `ModalityChannel` (`space`) so allocentric bearings cluster in EC"; "not SLAM, not a metric map,
  not grid cells … Range/position come later, if ever". Tagged FUNCTIONAL. Triggers: T1 (place memory across
  motion), T2 (multi-vantage identity), T3 (return-to-place), T4 (a second frame-confusion incident). §5 lists the
  experiments to re-run before it lands, because "changing azimuth encoding changes cluster assignment". Its open
  questions include whose pose is authoritative (commanded or achieved) and whether a world anchor is needed.
- `roadmap_1_4.md` Phase 3 E2, the air-pocket rung (relief keyed to a place), is MECHANISM-GATED on Phase 5's
  cluster-keyed relief store, and says the retrosplenial "T3 trigger IS E2's question".
- `similarity/place_code.py`: Gaussian population place coding, FUNCTIONAL (Exp 46).
- Two dead spatial memories. `memory/spatial.py` is "Dormant since 2026-12-05: no module imports it" (#1856).
  `SpatialMemoryBridge` restores zero, always (`docs/bugs/README.md` D45): it reads `observations["position"]`, which
  nothing writes. `ConceptExtractor` likewise reads `observations.get("location")` (`concept_extractor.py:190`).
- No pose on percepts. `PerceptionAgent._on_captured_frame` stamps no head pose. The Minecraft harness carries
  `look_pitch` and no yaw; the Minecraft body's `move_to {x, z}` is walked by mineflayer's pathfinder over the
  server's blocks.
- `bio_faithful_roadmap.md` disagrees with itself: row 42 has place/grid coding OPEN, row 87 has it ANALOG.

**What is planned: the place-map plan** (maxim-69, owner conversation 2026-12-11/12; owner decisions 2026-12-12).
- **Verdict:** a 1.5 candidate after 1.4.0; paper and offline only until then. Three conditions: perception first
  (place re-identification is person re-identification, #1810, GL3); **oracle-free worlds only**, with coordinates
  for scoring alone; it enters as `[engineering]` and must earn `[behavioral]`.
- **Rides on** the retrosplenial plan, extending it: T1 and T3 are this feature, and the first `DECISIONS.md` entry
  cites T1. It reuses episodic recall by place, NAc, ATL typed relations (name↔place, place↔place) and Default Network
  replay; route habits are `hybrid_arbitration.md` applied to routes. The D45 bridge and the dead `location` key are
  fixed in the first build PR.
- **Architecture:** a hub-owned **place graph**, not a grid, and **no new EC channel**, since one would re-cluster
  earned rows. Nodes are multimodal signatures keyed by stable hash; edges carry an action or exit, a rough heading,
  a distance and a traversal count; aliased places get clone nodes. Two visual streams: what (identity) and
  where/how (optic flow, ego-motion: heading and position). RSC does the ego↔allo transform. A body-centred surround
  buffer answers "what's behind me".
- **Path integration** from self-motion plus the where/how stream, held as a persisted pose and heading: with
  place↔place relations, the genuinely new state. Heading is a functional estimate, not a head-direction attractor.
  Grid-cell networks, theta phase precession, preplay and strict landmark→route→survey stages are skipped.
- **Experiments,** scored on ground truth with no LLM judge: E0 offline separation, E1 new-viewpoint recognition, E2
  (lead) pointing to an unseen landmark, E3 shortcut, E4 place→habit shift, E5 cue conflict, E6 navigation by a heard
  name, E7 LLM calls per familiar trip. Worlds in order: a scripted tick world, live Minecraft with `move_to` and
  offsets removed, then Overdrive from mid-2027.
- **Kill criteria:** LLM calls per familiar trip drop under ~30% at equal success, it fails to beat a plain macro
  cache, or E2 fails to beat the Q-learner.
- **Open for the owner:** on the Reachy, is "map" bearings rather than positions (their Q5); and the system's name.

Checked against the tree: D45, the `location` key, the dormant `spatial.py`, the pitch-only harness and the capture
hook are as relayed. The plan's own text was not read; it is committed nowhere.

## 3. What converged, and the questions

**Converged: the pathfinder.** Overdrive's planned pushback was that a body's pathfinder over the true map, with a
`move_to {x, z}` target in world coordinates, hands the agent routes and a position it never learned, so a
return-to-place bar measures the pathfinder and the GPS (lesson 66, O163). The place-map plan's second condition
states the same rule and removes `move_to` and offsets in its Minecraft stage. No pushback is left on that point;
Overdrive's NPC bodies keep their A\* as a named ANALOG until the game builds an oracle-free body (§4).

The place-map plan answers three of OD-C17's five asks: T1 is fired by the plan itself; it takes the map scope the
retrosplenial plan excluded; and Overdrive is its third world. The rest, and what the extension changes, are
these questions.

1. **The stances the extension reverses (Maxim's owner; the retrosplenial plan §3, §5).** The place-map plan departs
   from three of §3's stances: a hub-owned place graph against "not a new bio-system with its own store"; no new EC
   channel against "a new `ModalityChannel` (`space`)"; a persisted pose with position against "not a metric map …
   Range/position come later, if ever". Will the first `DECISIONS.md` entry record each as an amendment of the
   deferred plan, so the two plans cannot be read as both governing? §5's re-validation registry exists because a new
   channel changes cluster assignment: with no channel added, which of its rows still bind?
2. **Self-motion: where it enters, and which pose (the retrosplenial open questions; the place-map plan's path
   integration).** Path integration in animals runs largely on idiothetic signals (vestibular, proprioceptive, motor
   efference), and drifts until a landmark corrects it. The place-map plan names self-motion plus the where/how
   visual stream. With no new EC channel and no pose on percepts today, through which surface does a self-motion
   signal cross into Maxim? Is it a body's declared sensor, delivered as increments (turned, moved) rather than an
   absolute pose? And is it the achieved motion or the commanded one? The retrosplenial plan's retained-axes
   invariant says commanded; a game body's move can be refused (a closed door, a blocked step), and an NPC that
   integrated the commanded move would believe it stood beyond the door.
3. **Bearings or positions (the place-map plan's owner question 5).** On the Reachy a map is bearings; in Minecraft
   and Overdrive bodies translate, and the plan's own E3 (a shortcut through ground never walked) needs distance as well as heading. If the answer is "bearings",
   does it scope the Reachy body only, with the pose and edge types able to carry translation for bodies that
   travel?
4. **What the map hands the body (the place-map plan's edges; Overdrive OD-C11).** In an oracle-free world something
   must turn "go to the stall" into motion. A graph edge carries an action or exit. Is the agent's output an exit to
   take (an action the world validates, as Overdrive validates every intent), or egocentric motor steps (turn, walk,
   stop), or both at different levels? Overdrive's body contract depends on the answer: an exit needs the world to
   name exits the NPC has perceived; motor steps need nothing named.
5. **The skipped parts, tagged (`bio_faithful_roadmap.md` rows 42, 87).** The plan already reconciles the two rows.
   Will the reconciled rows also list what the plan skips, each with its tag and reason: the heading estimate against
   head-direction attractors (ANALOG), and grid-cell networks? On grid cells the reason matters: their existence is
   established; what is debated is whether path integration needs them. "Skipped as decoration" and "ANALOG pending
   that debate" make different claims about what a later rung can earn.

## 4. What Overdrive brings, and what it won't do

**Brings, when the plan reaches its third world (mid-2027 or later):**
- **An oracle-free body.** NPCs that move by egocentric steps or validated exits (OD-C11, per Q4), with the A\*
  over the true walk grid kept for scoring and for NPCs outside the experiment.
- **A self-motion percept** from the physical body: achieved increments with the body's own noise, never an absolute
  pose or heading (Q2).
- **Ground truth for scoring only:** region and place ids, true poses and routes on the evaluation side, outside the
  agent; never a record written into it, never a training target, never credit.
- **Scenes with several places,** aliased ones among them (two alleys alike), for the clone-node case and E1.
- **Landmarks seen through the renderer** of OD-C18 (#1967), occluded by geometry, so recognition rides on the
  vision plan and not on a declared landmark list.
- **Spoken place names** from players and other NPCs, for ATL's name↔place relations and E6.

**Won't do:**
- hand an NPC coordinates, a compass bearing, a route or a landmark label as perception;
- build any of the above before the vision receptor exists, or ahead of the plan's order of worlds;
- patch Maxim, or count a game run as evidence outside Maxim's process (Overdrive's joint plan, link JP1);
- treat this draft or the place-map plan's relayed points as Maxim's decision: they are its owner's.

**Overdrive's side of the contract** is the body's motion and self-motion surface and the action surface Q4 decides,
designed with step 5b's body standard (`docs/plans/body_standard_note.md`, whose R2 files the pathfinder as the
spinal role). It amends `sem_stimuli.md` and `boundaries.md` §8.1 when it lands, as OD-C18's renderer does.
