# OD-C17 mental-map draft, round 1: Architecture lens

**Reviewed:** `docs/maxim_upstream/mental_map_DRAFT.md` and the rest of commit `0ffed4c` (branch
`phase3/mental-map-upstream`: lesson 70, the upstream README row, the OD-C17 roadmap row), with CLAUDE.md,
`docs/code_review.md` (Architecture lens, "Design reviews"), `boundaries.md` §8.1, `sem_stimuli.md` §1, §2.1, §4.1–§4.4,
`body_standard_note.md` R2, lesson 66, O161, O163, and the OD-C11 and OD-C18 rows. **Maxim read at `ccc57918a` only**
(`git show`): `docs/plans/deferred/retrosplenial_spatial_frames.md` (whole), `docs/plans/roadmap_1_4.md` (Phase 0
instrument item 4, Phase 3, the spatial-frames line), `docs/plans/thalamic_relay.md` (§1, §5.2, §5.3, §5.4),
`docs/plans/hybrid_arbitration.md` (header and front-gate).

**Verdict.** The draft gets the main boundary right: the world keeps ground truth for scoring and hands the agent no
coordinates or routes, and the pathfinder point is correctly recorded as converged rather than restated as a
pushback. But Q2 and Q4 each offer Maxim an option that the draft's own §4 forbids, or that both sides' sensor
semantics break. Neither question cites Maxim's own evidence on the exact point: the 1.4 roadmap's param-free motor
verbs that report displacement, and GL3's decision to drop `efference`. §4 also puts receptor noise on the world side
of a split that `sem_stimuli.md` §1 owns. Several missing questions would block Overdrive's step 5b before the place-map
plan can answer.

Counts: **2 BLOCKER, 6 SHOULD-FIX, 3 NIT.**

---

## AR1 (BLOCKER): Q2's proposed crossing, "a declared sensor delivered as increments", contradicts how both sides read a sensor

**Location:** draft §3 Q2 ("Is it a body's declared sensor, delivered as increments (turned, moved) rather than an
absolute pose?"), §4 "A self-motion percept"; Maxim `thalamic_relay.md` §5.2 (`ReceptorSpec`, `AfferentTrackSpec.coalesce`),
§5.3 (`registry_for` derives receptors from the root entity tree's declared sensors), §5.4 (only two tracks built);
Overdrive `sem_stimuli.md` §4.2 (`BoundFrame.value`: "one per binding, in binding order, this tick"), §4.4 (the push is
`world_set_axis` per binding), §2.1 (`world_set_axis` clamps and returns `True`).

**Defect.** A declared SEM sensor is a *level*: a clamped scalar in `vital_metrics`, read by pull, latest value wins.
An increment is an *event*: it must be summed, never overwritten, and never read twice. On Overdrive's side
`BoundFrame.value` carries only the current tick's value; only `events` and `receipts` are concatenated across
undelivered ticks (§4.2). On Maxim's side the registry derives receptors from declared sensors read by pull, and the
only place `coalesce: "sum"` exists is `AfferentTrackSpec`, a track type of which only `nociceptive_fast` and
`affective_slow` are built. So the draft offers a shape that fits neither side's sensor semantics. It never asks the
question that decides the format: is self-motion a level (a velocity, or a pose relative to some reset) or an event
stream, and what is its accumulation rule across agent passes?

**Failure scenario.** Maxim answers "yes, a declared sensor, increments". Overdrive binds `moved` as a `BoundFrame`
value. With a cognition divisor of 10, the agent sees one tick's displacement in ten and integrates a tenth of the
walk, and nothing is refused (T9's divisor-invariance gate covers events and receipts, not a value's meaning). The
other branch: Maxim pulls twice in one delivery window and integrates the same increment twice. A turn larger than the
declared range is silently clamped by `world_set_axis`. Path integration is wrong by a factor that depends on the dial,
which is the cadence-dependence `sem_stimuli.md` exists to rule out.

**Fix (unverified):** reword Q2 to ask whether self-motion crosses as a level sensor (with its reset rule) or as an
event stream (a `StimulusEvent` kind on Overdrive's side; a `sum`-coalesced track or another receptor shape on
Maxim's), and which accumulation rule holds across agent passes. Drop "declared sensor" as the offered answer.

## AR2 (BLOCKER): Q4's exit option presumes a world-minted exit identity, which is the place oracle §4 forbids

**Location:** draft §3 Q4 ("an exit needs the world to name exits the NPC has perceived"), §4 "Won't do" ("hand an
NPC … a landmark label as perception") and "Ground truth for scoring only: region and place ids … never a record
written into it"; the place-map plan's oracle-free condition and its E1 (new-viewpoint recognition), as relayed in §2.

**Defect.** For an exit to be "taken", the world has to give it an id the agent can name in an intent, and the id
must be stable across visits or the agent's edge can't use it. A stable world id on a doorway *is* the
re-identification the plan must earn: it tells the NPC "this doorway is the one you took last time". The draft lists
place and region ids as scoring-only, but an exit id is the same kind of identity, made by the same world
segmentation. "Exits the NPC has perceived" doesn't rescue it: perceiving a doorway is OD-C18's pixels, and O162 says
nothing stands in for appearance until Maxim's visual receptor exists. Q4 states the exit option's cost as a naming
cost, not as the oracle it is. That reads to Maxim's paper session as an option Overdrive can supply.

**Failure scenario.** The sub-plan designs edges as `(exit_id, heading, distance)` with the exit id taken from the
body's affordance. Overdrive then either refuses (and the sub-plan is re-opened in mid-2027), or ships it, and E1/E2
in Overdrive measure the world's door ids, which is lesson 66's confound moved from routes to identities. A game run
scored that way would then be offered as evidence under JP1.

**Fix (unverified):** state in Q4 that any action naming a world-held id (exit, door, percept) must have its
identity formed on Maxim's side (an EC cluster, per #1810), with the world validating only the physical act. Ask
which option survives the plan's own oracle-free condition, rather than offering the exit as one Overdrive can supply.

## AR3 (SHOULD-FIX): Q4 doesn't cite Maxim's own finding that a parameterized move can't be selected or learned

**Location:** draft §3 Q4, §4 "An oracle-free body … egocentric steps or validated exits (OD-C11)"; Maxim
`roadmap_1_4.md` Phase 0, E1's instrument item (4); roadmap OD-C11 (`move {forward, turn}`).

**Defect.** Maxim has already decided the motor-step half of Q4 for its own bodies. Item (4): "`recommend_action`
returns `"params": {}` for every substrate proposal, and `build_tool_signature` keys `tool:<name>` only — a
parameterized `move(direction, duration)` is neither selectable nor learnable". It ships param-free, fixed-duration
verbs (`swim_forward`, `turn_left`, `turn_right`, `stop`) that report displacement. That bears directly on Q4: an exit
target is a parameter, so the substrate can't choose it, only the LLM can, and that touches the plan's own kill
criterion (LLM calls per familiar trip). It also contradicts OD-C11's parameterized `move {forward, turn}`. The draft
searched Maxim's plans but missed this (CLAUDE.md "Search Maxim before proposing").

**Failure scenario.** Overdrive's step 5b designs `move {forward, turn}` per OD-C11 while Maxim's E1 bodies use
param-free verbs. The game's NPCs then can't move under the substrate at all, and route habits
(`hybrid_arbitration.md` applied to routes) can't form in Overdrive's world.

**Fix (unverified):** cite item (4) in Q4 and ask whether the place-map plan's motor level is item (4)'s verb set,
and if so how an edge's "action" (a sequence of param-free verbs, or a target) is selected without parameters.

## AR4 (SHOULD-FIX): Q2's commanded-or-achieved question misses that Maxim dropped `efference`, and that its verbs already report achieved displacement as the outcome

**Location:** draft §3 Q2 ("The retrosplenial plan's retained-axes invariant says commanded"); Maxim
`thalamic_relay.md` §5.2 `ReceptorClass` comment (`"efference" (corollary discharge, not afferent) is dropped until a
producer exists`); `roadmap_1_4.md` item (4) ("reporting DISPLACEMENT not elapsed time (`ok` means displaced)");
Overdrive `sem_stimuli.md` §4.4 (`execute` returns a fixed `pending`, no metadata; credit flows through settle).

**Defect.** The two places the answer will come from are both absent. (a) A commanded-motion input is an efference
copy, a receptor class GL3 removed by name until a producer exists, so "commanded" requires reopening a GL3 decision.
(b) Maxim's verbs already carry achieved motion as the action's *outcome*, not as a sensor. That is a third crossing
the draft doesn't offer. Overdrive's membrane can't carry it today: its `ModulatorResult` is a fixed `pending` with no
metadata. So the boundary question is really three-way (afferent sensor, outcome, efference), and only Maxim's answer
tells Overdrive whether `sem_stimuli.md` or the settle path changes.

**Failure scenario.** Maxim's sub-plan routes self-motion through the verb outcome, as its Minecraft body already does.
Overdrive's design has assumed a percept (§4), so the settle-path contract (M18, OD-C6's reserved metadata keys) has to
change late, and the "reserved keys" collision class recurs.

**Fix (unverified):** ask Q2 as the three-way choice, citing both Maxim sources. Name Overdrive's `pending`-only result
as the constraint on the outcome route.

## AR5 (SHOULD-FIX): §4 puts the self-motion receptor's noise on the world side, against `sem_stimuli.md` §1's split, and unmoored from the determinism rule

**Location:** draft §4 "A self-motion percept from the physical body: achieved increments with the body's own noise";
`sem_stimuli.md` §1 (the leak tests: a threshold, gain, adaptation, pooling or latency is the receptor's); CLAUDE.md
"Determinism" (randomness only from `World`'s seeded `numpy.random.Generator`); `boundaries.md` §8.1 (per-agent RNG
injection into agents).

**Defect.** By Overdrive's own leak test, an instrument can measure the achieved displacement without a nervous system,
so the world sends that; sensor noise and drift are the receptor's, like a nociceptor's threshold. The draft promises
Maxim that the world adds noise. That moves a receptor property across the membrane in the wrong direction. It would
also make self-motion noise the world's first consumer of randomness without saying so, and the draw order per NPC
per tick then becomes part of the world's determinism contract.

**Failure scenario.** Maxim's path integrator models its own drift, as the place-map plan's functional heading estimate
implies. Overdrive also adds noise, so drift is doubled and E5 (cue conflict) is miscalibrated. Or Overdrive draws noise
per NPC from the one `World` generator, and adding an NPC to a scene changes every other NPC's self-motion stream,
breaking scenario A/B comparisons that replay alone can't detect.

**Fix (unverified):** say the world sends true achieved motion at the body's declared sites, and ask Maxim whether its
receptor owns noise, seeded through its per-agent RNG injection. Leave noise in the world only if Maxim answers that it
can't, and then name the `World` generator and a per-NPC stream.

## AR6 (SHOULD-FIX): two removal conditions for the A\* ANALOG, and R2's own end state is in none of Q4's options

**Location:** draft §3 "Converged" ("keep their A\* as a named ANALOG until the game builds an oracle-free body");
`body_standard_note.md` R2 ("It stays until place memory lands (OD-C17), then plans only over places the agent
knows"); O163 (3) ("the planner is restricted to the NPC's own map once place memory lands"); the OD-C17 row's original
ask ("a game-side mask of what the NPC perceived or … a channel from Maxim's memory").

**Defect.** O163 and R2 keep the planner and restrict it to the agent's map. The draft replaces the planner with
egocentric steps or exits. The same divergence's exit condition is now stated two ways in two documents (one owner
per contract). Worse, R2's option, a game-side planner restricted to known places, needs either the world to track
what the NPC knows (a game-side oracle of the agent's memory) or a channel from Maxim's memory to the body. That was
the original ask, and it has disappeared from Q4 without being answered or rejected.

**Failure scenario.** Step 5b implements R2 as written: a mask built from what the NPC saw, maintained by the world.
That is the world deciding what the agent remembers, which no Maxim answer to Q4 sanctions. Or the owner reads O163 as
still governing and the upstream issue as abandoning it.

**Fix (unverified):** add R2/O163's option to Q4 as the third shape ("or a body planner restricted by a channel from
Maxim's place graph"), and leave the ANALOG's exit condition in R2, its owner, with the draft linking it.

## AR7 (SHOULD-FIX): missing questions that block Overdrive's action and render surfaces before mid-2027

**Location:** draft §3 (no question), §4 "Brings"; the plan's E2 (pointing to an unseen landmark), E6 (navigation by a
heard name), the where/how stream (optic flow); OD-C11's trigger (step 5b's movement vocabulary); OD-C18's renderer.

**Defect.** Three of the plan's choices fix Overdrive contracts, and the draft asks none of them.
- **E2's response.** "Pointing" is an act. Is it a body affordance carrying a bearing (a parameter, see AR3), a turn
  scored by achieved heading, or a verbal report? This sets an affordance on Overdrive's body surface.
- **The where/how stream's cadence.** Optic flow needs consecutive frames close in time. If OD-C18's renderer draws
  once per cognition tick, N ticks of motion fall between frames. The frame cadence is Overdrive's render budget (B5).
- **Timing.** OD-C11 fires at step 5b, which comes long before the plan's 1.5 paper answers Q4. The draft doesn't say
  what 5b does meanwhile, so the vocabulary gets chosen without the answer.

**Failure scenario.** Step 5b freezes a movement and affordance vocabulary and OD-C18 freezes a render cadence. Then
the 1.5 sub-plan needs a pointing act and per-tick frames, and both frozen contracts need a version bump and migration.

**Fix (unverified):** add a question on E2's response modality and the where/how stream's frame cadence. In §4, say
what 5b adopts in the meantime (for instance item (4)'s verb shape), so the answer amends a vocabulary instead of
replacing one.

## AR8 (SHOULD-FIX): the OD-C17 roadmap row now contradicts the draft

**Location:** `docs/roadmap.md` OD-C17 row, as changed by this commit.

**Defect.** The row's head still reads "as questions to Maxim's `deferred/retrosplenial_spatial_frames.md`" and still
lists the original five asks and the pushback as live. Its new Status clause says three asks are answered, the
pushback has converged, and the questions now go to the place-map plan. The row also restates the draft's five
questions and the plan's relayed points. That is a second copy that will go stale the first time the draft is folded.
The README row and lesson 70 are consistent with the draft.

**Failure scenario.** A later session, or the owner reading the roadmap, takes the head as current and re-drafts the
pathfinder pushback, or files a question to the deferred plan alone.

**Fix (unverified):** rewrite the row's head to the current target. Reduce the asks and game-side list to a link to the
draft's §3 and §4, keeping only status, owner and trigger, as OD-C18's row does.

## AR9 (NIT): Q2 quotes only half of the retrosplenial open question

**Location:** draft §3 Q2; Maxim `retrosplenial_spatial_frames.md`, "Open questions" first bullet.

The source reads: "The retained-axes invariant says commanded, not read-back; a *memory* key may want achieved
instead." The draft quotes only the first clause, so it presents the deferred plan as favouring commanded when it
already leans to achieved for memory. The invariant there is about IK actuation (Exp 45's head-frame class), not
about memory. Quote both clauses.

## AR10 (NIT): the "Done when" has no branch for the plan being killed or never committed

**Location:** draft header "Done when"; the plan's kill criteria (§2); R2's ANALOG ("stays until place memory lands").

If the place-map plan is killed by its own criteria, or never committed, Q1–Q5 have no `DECISIONS.md` entry to land in,
and R2's ANALOG has no end. Add "or the plan is killed or closed", with Overdrive's fallback (the retrosplenial plan's
T1/T3 as the target again) named in the OD-C17 row.

## AR11 (NIT): venue: link the issue from #1810 as well as #1967

**Location:** draft header "Venue".

An issue holding questions for an uncommitted plan is sound: it is where the paper session will look, and the draft
says answers move to `DECISIONS.md`. But the plan's first condition is place re-identification as person
re-identification (#1810, GL3), and AR2's identity question belongs there as much as with vision. Linking only from
#1967 leaves #1810's thread unaware. Separately, §2 restates the relayed plan at length. That is acceptable as a dated
snapshot, which the draft marks, but Q1–Q5 should cite the plan's section names once it is committed, not §2.

---

**Checked and sound.** Ground truth is held outside the agent and never credited (§4). Lesson 66's confound is
recorded as converged, not re-argued. "Won't do" keeps Maxim untouched and routes evidence through JP1. Overdrive's
contract amendments (`sem_stimuli.md`, `boundaries.md` §8.1) are named but not written here, which is correct
for an upstream draft. Q1 (record the three reversals as amendments) correctly names the one-owner problem on Maxim's
side, and its question about §5's registry rows is the right one. Q3 scopes "bearings" to a body type instead of to
the plan. Q5 is the Bio-faithful lens's to judge; it has no boundary defect.
