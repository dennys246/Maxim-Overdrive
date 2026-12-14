# A mental map of places for Maxim agents: questions to the place-map plan and the retrosplenial plan it extends (DRAFT)

**Overdrive id:** OD-C17 (`docs/roadmap.md`, Phase 3, tier C). Overdrive's side is decisions O161 and O163.
**Venue:** one Maxim issue for Maxim's owner, linked from #1967 (vision) and #1810 (person re-identification, which
the place-map plan's first condition names). The place-map plan (§2) is committed in neither repository, so the
issue is where its paper session finds Overdrive's constraints. Nothing here asks Maxim to build anything before
1.4.0 or to touch B4. Game runs never go on Maxim's ledger.
**Done when:** each of Q1 to Q6 is answered, or recorded as open with a trigger, in a committed Maxim document (the
place-map plan's `DECISIONS.md` entry or sub-plan, an amendment to the retrosplenial plan, or E2's plan). If the
place-map plan is dropped instead, the issue closes saying so, and the pushback in §3 stands against E2 and the
retrosplenial plan as written.
**Why now:** the place-map plan's paper runs before 1.4.0; constraints are cheapest before its sub-plan is written.
**Filed:** Maxim #1971 (2026-12-12), with comments on #1967 and #1810. **Maxim tree read:** `origin/main` `ccc57918a` (2026-12-12), re-checked at filing: `origin/main`
unchanged. The place-map plan is cited as "maxim-69, owner
conversation 2026-12-11/12": points relayed by that Maxim session on 2026-12-12, which it confirmed round 1's five
questions do not misread; its text was not read. Review: `docs/design/reviews/mental_map_upstream/`.

## 1. The need, in two bodies

The owner's goal (O161): an NPC knows places from its own motion, recognises them by sight, labels them with the
names people use, and relates them to each other.

- **In the game,** an NPC walks from a stall through an alley to a stairwell, out of sight of the stall. Later it is
  told "meet at the stall". It should find its way back by what it remembers of the walk and what it sees on the
  way, not because the world hands it coordinates, a route or the stall's name as a reading.
- **On the Reachy,** the body turns but does not travel, so a place is a bearing from where it sits.

## 2. What Maxim has and plans (searched)

Searched at `ccc57918a`: `docs/plans/` (active, `deferred/`, `archive/`), `docs/bugs/README.md`, `DECISIONS.md` and
`CLAUDE.md` for place, map, spatial, allocentric, navigation, retrosplenial, path integration, odometry, self-motion,
efference, grid cell, head direction, landmark, route, location, spawn, homing and descope; in `src/maxim/`,
`similarity/place_code.py`, `memory/spatial.py`, `memory/pattern_completer.py`, `memory/concept_extractor.py`,
`bridges/spatial_bridge.py`, `simulation/minecraft*.py`, `_data/components/bodies/minecraft_*.yaml`,
`scripts/minecraft_bridge/index.js`,
`agents/perception_agent.py`, `hardware/reachy/controller.py`; issues #1810 and #1967.

**Plans and recorded stances.**
- `deferred/retrosplenial_spatial_frames.md`: an ego→allo **angular** transform. §3: "Not a new bio-system with its
  own store"; "a new `ModalityChannel` (`space`) so allocentric bearings cluster in EC"; "not SLAM, not a metric map,
  not grid cells … Range/position come later, if ever". Tagged FUNCTIONAL. Triggers T1 (place memory across motion),
  T2 (multi-vantage identity), T3 (return-to-place), T4 (a second frame-confusion incident). §5's re-validation
  registry exists because "Adding a `space` modality changes **EC cluster assignment**". An open question: "The
  retained-axes invariant says commanded, not read-back; a *memory* key may want achieved instead."
- `roadmap_1_4.md`: E2, the air-pocket rung (relief keyed to a place), is MECHANISM-GATED on Phase 5's relief store;
  the retrosplenial "T3 trigger IS E2's question verbatim and fires at E2's DESIGN". E2 ships in 1.4.0 only under
  its conditional T5, else 1.4.x. Phase 0 item (4): `recommend_action` returns `"params": {}`, so a parameterised
  motor verb cannot be selected.
- `archive/roadmap_1_1_to_1_3.md`, "Spatial — descoped, deliberately": "landmark-anchored symbolic location" via
  `SpatialContext(room/zone)`, and "Minecraft supplies coordinates directly". D45's status line: "Do NOT build
  allocentric mapping: the Reachy Mini cannot translate."
- `thalamic_relay.md` §5.2 dropped `efference` from the receptor kinds until a producer exists.
- `bio_faithful_roadmap.md` defines ANALOG as "implementing the biology is NOT a goal" and OPEN as "undecided";
  row 42 has place/grid coding OPEN, row 87 ANALOG.

**Code.**
- `similarity/place_code.py`: Gaussian population place coding, FUNCTIONAL (Exp 46). Its header names the bar for a
  head-direction ring attractor, with path integration "from commanded yaw, and landmark correction, each measured".
- Two dead spatial memories: `memory/spatial.py` "Dormant since 2026-12-05", and `SpatialMemoryBridge`, which
  restores zero (D45) because it reads `observations["position"]` and nothing writes it. `ConceptExtractor` reads
  `observations.get("location")` (`concept_extractor.py:190`), also unwritten.
- Position is already an oracle in Minecraft. The bench57 body's world channel is "the bot's SIGNED horizontal
  position from spawn (offset_x, offset_z)"; `minecraft_bench` senses `distance_from_spawn`, the home vector's
  length, which animals get from path integration, not a sensor. On the player body, `move_to {x, z}` is walked by
  mineflayer's pathfinder over the server's blocks, `flee` is a pathfinder walk to the spawn anchor
  (`index.js`, `GoalNearXZ(anchor.x, anchor.z, 2)`), and `mine_block` and `place_block` take absolute coordinates.
  The harness has `look_pitch` and no yaw. Situation recall already ranks by
  place: `pattern_completer.py` `SITUATION_RANK_ORDER = ("world", "audio")`, keyed by the `world` EC cluster, which
  on bench57 is that position.
- On the Reachy, `PerceptionAgent._on_captured_frame` stamps no head pose, and `controller.last_clamped_axes` records
  a commanded motion the hardware did not carry out.

**Planned: the place-map plan** (relayed).
- A 1.5 candidate after 1.4.0, paper and offline until then. Conditions: perception first (place re-identification
  is person re-identification); oracle-free worlds only, coordinates for scoring alone; enters as `[engineering]`
  and must earn `[behavioral]`.
- Extends the retrosplenial plan: T1 and T3 are this feature. Reuses recall by place, NAc, ATL typed relations
  (name↔place, place↔place) and Default Network replay; route habits are `hybrid_arbitration.md` applied to routes.
  Fixes D45 and the `location` key in its first build PR.
- A hub-owned **place graph**, not a grid, and no new EC channel. Nodes are multimodal signatures keyed by stable
  hash; edges carry an action or exit, a rough heading, a distance and a traversal count; aliased places get clone
  nodes. A what stream (identity) and a where/how stream (optic flow, ego-motion). Path integration from self-motion
  plus the where/how stream, held as a persisted pose and heading. Grid-cell networks, theta phase precession and
  preplay are skipped.
- Experiments scored on ground truth: E0 offline separation, E1 new-viewpoint recognition, E2 (lead) pointing to an
  unseen landmark, E3 shortcut, E4 place→habit shift, E5 cue conflict, E6 navigation by a heard name, E7 LLM calls per
  familiar trip. Worlds: a scripted tick world, live Minecraft with `move_to` and offsets removed, then Overdrive.
  Kill criteria include failing to beat "the Q-learner" at E2 (by our reading, `baseline_floors.md`'s `tabular_q`).
- Open for the owner: on the Reachy, is "map" bearings rather than positions; the system's name.

## 3. The pushback, and the questions

**The pushback (lesson 66, O163), narrowed.** A body's pathfinder over the true map and a position from the world
hand the agent routes and a place it never learned, so a return-to-place result measures the oracle, not memory. The
place-map plan's oracle-free condition agrees, but as relayed it binds only that plan's own worlds, from 1.5. It
does not bind E2, whose design fires T3 in 1.4, nor recall by place, which on bench57 is keyed by position from
spawn. Ask: record oracle-free as a condition on T3 wherever it fires, E2 included, and on any place-keyed recall
cited as evidence; and say whether T3 fires at E2's design in 1.4 or waits for the place-map plan.

1. **The stances the plan departs from (Maxim's owner).** Two are reversals: no `space` channel against §3's
   channel, and allocentric mapping against D45's "Do NOT build allocentric mapping" and the 1.2 descope to
   symbolic location. Two go beyond §3 without contradicting it: a place graph against "not a new bio-system with
   its own store", and a pose with position where §3 left position "later, if ever". Will the first `DECISIONS.md`
   entry record each against its source, so no two documents govern? With no channel added, §5's stated reason
   lapses: which of its rows still bind? And since D45's listed fix writes `position` into percepts and
   `SpatialContext` takes coordinates "from robot odometry or SEM position sensors" and room and zone names, will the first build PR fix those carriers without filling them from
   the world?
2. **Self-motion: its carrier, its accumulation and its error (the retrosplenial open question; `thalamic_relay.md` §5.2).**
   Animals integrate both the commanded motion (efference copy) and the felt one (vestibular and proprioceptive
   reafference); their mismatch is how a blocked move is noticed. Maxim has three candidate carriers: an afferent
   sensor, the action's outcome (item 4's param-free verbs are to report "DISPLACEMENT not elapsed time"), or an efference copy, which `thalamic_relay.md` dropped until a producer exists.
   Which carries self-motion? A declared sensor today is a level, read latest-wins; increments read that way lose
   motion between the agent's passes or count it twice. Does self-motion cross as a level (a pose) or as events,
   and what sums them between passes? And who owns the error: an exact increment integrates to a perfect odometer,
   a GPS by another name, and makes E5's cue conflict and any landmark correction untestable. Is drift the
   receptor's (Maxim's transduction) or the body's (the world's)?
3. **Bearings or positions (the place-map plan's owner question).** If the Reachy's answer is bearings, does it
   scope that body only, with pose and edge types able to carry translation for bodies that travel?
4. **What the map hands the body.** An exit the world validates needs a world-minted exit id, and that id is the
   place identity the plan must earn: the oracle moves from routes to names. Egocentric steps with a distance or an
   angle are parameters, which `recommend_action` cannot select today (`roadmap_1_4.md` item 4); param-free verbs
   (turn left, step forward) can be. The body standard's R2 names a third shape: the body's planner, restricted to
   places the agent knows, fed either by a world-side mask of what the NPC perceived or by a channel from Maxim's
   place graph. Which does the plan's output take, and if the third, which feeds the restriction; and is the plan's E2 pointing response a turn scored
   by heading, a parameterised act or speech?
5. **The skipped parts, in Maxim's tags.** Will the reconciled rows 42 and 87 list each skipped part with its tag
   and reason? Grid-cell networks: whether animal path integration needs them is debated; OPEN and ANALOG make
   different claims about what a later rung may earn. Heading: the relayed plan does not say how it is represented,
   and `place_code.py` already states the ring-attractor bar.
6. **The where/how stream's cadence.** Optic flow needs frames at some rate; that rate sets the render budget of
   Overdrive's NPC eye (OD-C18, #1967). What does the plan assume?

## 4. What Overdrive brings, and what it won't do

**Brings, when the plan reaches its third world (its order of worlds):**
- **A body without a route oracle.** The body standard's R2 says route choice is not spinal and names the true-grid
  planner an ANALOG divergence; O163's end state restricts the planner to the NPC's own map. Step 5b chooses OD-C11's move
  surface before Q4 can be answered, and must weigh item 4: OD-C11's parameterised `move {forward, turn}` cannot be
  selected by Maxim today.
- **Self-motion from the physical body:** the achieved motion (a refused step moves nothing), and its error where Q2
  puts it. If the error is the world's, it is a data file with a size taken from measured path-integration error,
  tagged ANALOG, drawn from the world's seeded generator in a stream per NPC, so adding an NPC shifts no other's.
- **Ground truth for scoring only:** place ids, true poses and routes on the evaluation side; never a record written
  into the agent, never a training target, never credit.
- **Scenes with several places,** aliased ones among them, for clone nodes and E1.
- **Landmarks through OD-C18's renderer,** occluded by geometry, not a declared landmark list.
- **Spoken place names** from players and from NPCs who learned them, never scripted from region ids, which score E6.

**Won't do:**
- hand an NPC coordinates, a heading, a route or a place label as perception. Today Overdrive's SEM readings carry
  the region's authored name (`entity_name`) and the `structure` modulator targets a region by it; for a place-map
  NPC that is a place label, and withholding it is Overdrive's item;
- build any of this before the vision receptor exists, or ahead of the plan's order of worlds;
- patch Maxim, or count a game run as evidence outside Maxim's process (joint plan, link JP1);
- treat this draft or the relayed plan as Maxim's decision.

**Overdrive's side of the contract** is the body's motion and self-motion surface and the action surface Q4
decides, designed with step 5b's body standard (`docs/plans/body_standard_note.md`). It amends `sem_stimuli.md` and
`boundaries.md` §8.1 when it lands, as OD-C18's renderer does.
