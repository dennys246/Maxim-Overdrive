# Kinematics delta 1: Wire integrity and Bio-faithful integration

Reviewed: the staged fold of `kinematics.md` (`git diff --cached 4e855b8`), with `rulings.md` and `fold1.md` (the
author's claims, not taken as status). Every status below is read from the staged tree. Code read at the branch head:
`grid.py`, `fields.py`, `frames.py`, `applier.py`, `intents.py`, `refusals.py`, `scene.py`, `schema.py`,
`limits.py`, `simulation.py`, `adapters/sem/bridge.py`, and the slice's `sim.py`, `alley.py` and `reach.py`. Designs read:
`tile_and_client.md` §3.2–§3.4, `client_rendering.md` §4.1–§4.2, `sim_core.md` §9, `sem_stimuli.md` §6.2,
`subcell_solids.md` §11.2–§11.3, `boundaries.md` §7.2, `npcs_and_sem.md` ("Valence per D53"), `torch_pilot.md` §10.
Maxim read at `origin/main` `b7380ee7` with `git show` and `git grep` only; nothing was fetched or run.

Counts of new findings: **1 BLOCKER, 4 SHOULD-FIX, 5 NIT.** Every proposed fix is unverified; none is proposed beyond
naming what is missing.

## Maxim claims checked

- **Archetype.** `src/maxim/_data/components/archetypes/environmental.yaml`: description "Doors, gates, bridges,
  levers, ..."; part `mechanism` with sensor `mechanism_state` and affordances `activate`, `deactivate`; optional
  `container` with `open`, `close`, `store`, `retrieve`. §8's "a `mechanism_state` sensor, `activate`, `open`" is
  accurate (`open` is the container's).
- **Undeclared affordances.** The actor tool looks the name up in `mod.affordances` and fails with "has no
  affordance" otherwise (`src/maxim/simulation/tools.py`, about lines 844–858). Our membrane has no such check today:
  `StructureModulator.execute` passes any string to `parse_action` (`bridge.py::StructureModulator.execute`).
- **How a success is booked.** `src/maxim/runtime/tool_dispatch.py::read_learning_side_effects`: "A tool that reports
  nothing yields the all-default value ... mechanical success means POSITIVE." `outcome_valence` is read from
  `side_effects`. `src/maxim/embodiment/tool_bridge.py` (the D53 block near line 964) promotes
  `ModulatorResult.metadata["outcome_valence"]` into `side_effects`, and `embodiment/backends/minecraft.py:159` uses it.
  So §8's "an outcome valence that is neutral when nothing was sensed" can be met from our side through
  `ModulatorResult.metadata` with no Maxim change. Today `bridge.py::StructureModulator._from` passes no metadata, so
  every applied act books POSITIVE. That is the existing `npcs_and_sem.md` row, not new here.

## Status of round 1's findings

### Wire integrity (`wire_integrity.md`)

| Finding | Status | Read from the tree |
|---|---|---|
| W1 vocabulary and log version | fixed | §3.4: v2, header bumped, a pre-K1 build refuses by version; §7.1 lands K1 after 5b |
| W2 no carrier scene → applier | fixed | §2.3: block carried into the region table at construction. `Scene.build` returns the `MaterialGrid` whose `_regions` hold `Region`s (`grid.py:135`), and the slice builds `World(scene.build(...))` (`sim.py:52`), so the slice gets it too. `Scene` is a dataclass validated in `__post_init__` (`scene.py:291-304`), so the slice's programmatic `alley.scene()` can carry it. The rollback restores the region table (`grid.py:296`), and `regions`' writers are Topology and construction (`fields.py:59`), as §2.3 says |
| W3 per-cell state lost | fixed | §4.1: a cyclic permutation; every per-cell field moves verbatim; craters move |
| W4 snapshot pose carrier | **open** | §6 now says the carrier and version are "the snapshot owner's, decided at K1", but §10 lists no `client_rendering.md` revision, and whether the client draws cells or the pose (the double translation) is still unanswered. KR1's ruling ("the client smooths") has no carrier. The µm point is moot (pose is in µm) |
| W5 quantization of `by_m` | fixed | §3.1: integer `steps`, integer arithmetic |
| W6 refusal codes vs tile §3.4 | **open** | §3.2 still produces `out_of_range` at stage 2, and now `busy` at stage 2 too. Tile §3.4 classes both as unlogged (`busy` at decode with an `error` reply, `out_of_range` at stage 1). `space_taken` isn't in tile §3.4's marker (`tile_and_client.md:246`), though it is in `refusals.py:61`. §10 gives tile §3.4 only "the three new codes' rows". §6's "world outcome in `subcell_solids.md` §11.3's classes" is the other owner's classification (spec fault or world outcome), not tile §3.4's (stage, reply, logged) |
| W7 membrane takes `shift` | fixed for `StructureModulator` (§8 gate before `parse_action`, tested in K1); see new **B-K1** for the NPC path K1 actually lands on. The `Frame.reading` "in metres" text is fixed |
| W8 slice readers | fixed | §9: the dumpster doesn't move (KR2); "a refused shift is an outcome it shows, never a crash" replaces `sim.py:124`'s `RuntimeError` as a stated requirement. See new **S-K3** for the slice's strike reader |
| W9 digest member | fixed | §6: `pose_um` in the region member's movable rows; no change without a movable region; the authored footprint stays |
| W10 shapes | fixed | §2.2: one lattice-aligned box; no cylinders, no unions |
| W11 format versions | **open** | Three of the four defects remain. (1) The scene row says "its migrated value gains no field", but `SCENE` is repo-only and `Format` raises on a migration for it (`schema.py:425-426`; `scene.py:270`; `subcell_solids.md` §11.2 says the same). (2) Whether `movable` sits on the primitive (shared with imagined specs through `primitives_from_data`) or at the top level is still not said. (3) "`actions.yaml`: version bump" names no number, and `torch_pilot.md` §10 already claims "a version bump over 5b's v1" for 6.1b. K1 and 6.1b both follow 5b, in an order nobody has set. The section convention (`limits.py::SECTIONS`) is unaddressed for the three new names |
| W12 save default | fixed | §6: required, refused when inconsistent |
| W13 sources not in tree | fixed | §0 names the branch `phase1/slice2-design` |
| W14 `to` is a string | fixed | §2.2 and §3.1: `grid.REGION_NAME`; §6: the record holds "integers or a name" |
| W15 pilots not moved | fixed | §3.2 step 5 refuses a move under a live pilot |
| W16 docstrings | deferred (by this reviewer) | code-level; the trigger is K1's build. `applier.py::_centroid_m` and `grid.py::Region` docstrings must change with the accessor. Bound up with S-K3 |
| W17 `to` vs `max_step_m` | fixed | §3.1: `to` moves by the smaller of `max_step_m` and the distance left |

### Bio-faithful (`bio_faithful.md`)

| Finding | Status | Read from the tree |
|---|---|---|
| B1 shift heals damage | fixed | §4.1: destroyed cells keep their material and original and move; §5 row 4 bars it |
| S1 `shift` reaches `execute` | fixed for `StructureModulator`; see new **B-K1** |
| S2 refusals not receipts | fixed | §8: every stage-2 shift refusal goes through `sem_stimuli.md` §6.2 and joins T11; `space_taken` doesn't say what is in the way |
| S3 air regions lose cells | fixed for the cell count (§4.1, §5 row 3) and for §8's wording. The labels now move in space instead: see new **S-K1** |
| S4 wrong dependency for an NPC `shift` | fixed | §8 names perception rows, target-independent receipts and the D53 neutral report, not D32. Reachable from our side (see "Maxim claims") |
| S5 no never-perceivable list | fixed | §8 lists `pose_um`, pose names, `travel_m`, `axis`, `max_step_m`, and rejects the archetype mapping as an analog. `Observation` (`frames.py:94-111`) exposes no pose or footprint, so the list holds at the protocol. See NIT N-K4 for strike refusals |
| S6 §9 trigger fires | fixed | §8 and §10: recorded in `subcell_solids.md` §9 in K1's branch. See NIT N-K3 on its trigger |
| N1 effector vs on-door | fixed | §8, last sentence of the trigger bullet |
| N2 motion stepped | fixed | §3.1 `to` steps one bounded act at a time, at most one move per tick |
| N3 identity through K2 | **open** | §6.1 and §7.2 still don't say that a door which becomes an object at K2 keeps its name but loses its cell readings (`subcell_solids.md` §7.3 reports them unavailable) |
| N4 moving landmark | rejected (by this reviewer) | evidence for Maxim's deferred retrosplenial plan, not a defect in this design; no fold needed |

## New findings in folded text

### B-K1. BLOCKER (§8, "NPCs can't shift in K1"): the gate is on a path NPCs won't use when K1 lands

- **Defect:** §8 puts the refusal gate in `StructureModulator.execute`: "checks the affordance against its declared
  list before `parse_action`". But K1 lands after 5b (§7.1, KR3). From 5b an NPC's acts come through its
  **per-actor body modulator and the agent adapter** (`tile_and_client.md` §3.2, "A body affordance, not a region
  one", DC-S7; `boundaries.md` §7.2, "Per-actor binding"). Under `phase1/agents`, `execute` "only parses, checks the
  bound actor and appends the intent to the stepping agent's outbox" (the `TEMPORARY(phase1/agents)` marker in
  `bridge.py::StructureModulator.execute`). §3.4 also makes `shift` a body-in-reach act targeted by a point, the
  shape of `kindle`, which is a body affordance. §8 names no gate on the body modulator or the adapter's parse, and
  K1's test exercises a modulator that won't be the NPC's shipped path.
- **Why it's contract:** which membrane surfaces may emit which kinds is an interface between the adapter and the
  core, and round 1 rated it a BLOCKER (T3, W7, S1). "A fix ships with a caller" asks that the claim be measured on
  the shipped path.
- **Failure scenario:** 5b ships a body modulator whose `execute` maps any kind `parse_action` knows to an intent, as
  `StructureModulator` does today. K1 adds `shift` to `parse_action`. An NPC's LLM emits `shift` with a `point_mm`
  through its body tool. The structure modulator's gate is never consulted, the intent is appended, and the door
  opens. K1's test, run against `StructureModulator`, stays green.

### S-K1. SHOULD-FIX (§4.1, §8, "displaced air keeps its labels"): air-region labels move in space, so footprint and cells part

- **Defect:** the permutation conserves each region's cell count, but it moves the displaced air's region labels to
  the vacated cells, the far end of the swept box. An air region whose cells lie in a movable region's travel (a named
  pocket, an alley the pocket opens onto, a "doorway") ends up with cells outside its authored footprint, while the
  opened doorway carries the pocket's label. §8's "a room's mean is over the same volume" is true by count and false
  by place. `grid.py::Region` promises that the footprint and the cells give the same "where is it" answer at every
  spacing, and §2.3 changes only movable regions' footprints, not the air regions whose cells moved.
- **Failure scenario:** slice 2 authors a named `doorway` air region at the opening. While the door is closed, the
  door owns those cells. When it slides open, the opening's cells take the pocket's label (unnamed air, or the
  alley's), so `doorway`'s `temperature_mean` never covers the open doorway. Meanwhile any reader of an air region's
  footprint (`imagine`'s world rules, a zone integral, a receptor site in metres) disagrees with its cells. §5's bars
  (counts, there-and-back identity) all pass.

### S-K2. SHOULD-FIX (§2.2, §6 Action limits row): scene build checks limits it is never handed

- **Defect:** scene build refuses more than `movable_max` movable regions, a region larger than `movable_max_m3`, and
  a `max_step_m` above `shift_max_m`. All three live in `actions.yaml`. But `Scene.__post_init__` and
  `Scene.build(materials, *, dx_m)` (`scene.py:343`) receive no `ActionLimits`. The limits reach only `World`
  (`simulation.py:125`; the slice at `sim.py:52`, after the build). The design names no reader, and no version link
  between a scene and the limits it was checked under.
- **Failure scenario:** the check is put in `Simulation.from_scene`. The slice never calls it, so the slice accepts a
  scene that `from_scene` refuses. Separately, lowering `shift_max_m` in a later `actions.yaml` makes a committed
  scene illegal with no scene version change. Its first refusal is at load, as a scene error, in a run that never
  touched the scene.

### S-K3. SHOULD-FIX (§2.3, §10): "every reader reads the present footprint" leaves out the slice, and doesn't say which name means which

- **Defect:** §2.3 keeps "the authored footprint as it is" and adds a present-footprint accessor. It doesn't say
  whether `Region.footprint` keeps meaning authored or is renamed. Every existing reader of `.footprint`
  (`applier.py::_on_region`, `applier.py::_centroid_m`) keeps reading the authored box unless it changes. §10's list
  leaves out the slice's own reader, `sim.py::Sim._strike`, which aims at
  `self.frame.regions[target].footprint.bounds_m`, and the slice is the path where K1 is claimed to be played (§9).
- **Failure scenario:** the player opens the door and strikes it. The slice aims at the authored (closed) bounds,
  and the engine's `_on_region`, now on the present footprint, refuses `not_on_region`. Today's slice raises on a
  refusal (`sim.py:124`). After §9's change it shows a refused strike on a door the player can see in front of them.
  If the applier instead keeps the authored footprint, the strike lands in the empty doorway.

### S-K4. SHOULD-FIX (§3.2, §6 Refusal codes row): `busy` joins `out_of_range` as a stage-2 code tile §3.4 classes unlogged

This is new text the fold added, on top of W6's open part. §3.2 step 3 produces `busy` at stage 2 ("already moved this
tick"). Tile §3.4 has `busy` at **decode**, with an `error` reply and not logged. A shift's `busy` depends on other
records in the same tick, so it must be logged for a replay to agree (`boundaries.md` §6.2's reason for logging stage
2).
- **Failure scenario:** step 7's writer follows tile §3.4, so it neither logs `busy` nor replies `intent_result`. Two
  actors shift one door in one tick. The live run refuses the second, and the log lacks the refusal, so a replay's
  record count and its digest member 5 differ.

### NITs

- **N-K1 (§3.4, "A v1 log still reads"):** the log is held by others, and under `Format` a v2 reader reads v1 only
  through a registered migration (`schema.py:408-442`). None is named. Failure: K1's reader refuses every 5b bug
  report by version.
- **N-K2 (§6, "What K1 breaks"):** the list leaves out the scene format's version, which `boundaries.md` §6.3 puts in
  every header ("Every version: ... scene format"). Bumping a repo-only scene is a break, and the row's "its digest
  doesn't change" rests on the migration W11 shows can't exist. Failure: the goldens' header mismatch is unrecorded.
- **N-K3 (§8, "A trigger fires"):** the deferral is "recorded ... with K1 as the trigger" and is written in K1's branch,
  so its trigger has fired by the time it's written. It names no forward event at which `sem_stimuli.md` freezes the
  contact or motion row. Failure: the row stays unowned, which is S6's original scenario one step later.
- **N-K4 (§8, never perceivable):** the list covers the pose's own fields. But the present footprint now changes in
  time, and strike's `not_on_region` (`applier.py::_on_region`) and its aimless centroid read it. v1 receipts hide both
  (`sem_stimuli.md` §6.2), but T11's sweep is per affordance over "footprint", and nothing says its plant includes a
  **moved** region. Failure: when target-dependent receipts return as a receipt version bump, a strike's refusal
  bisects a door's pose behind a wall, and a static-region plant can't see it.
- **N-K5 (§8, the archetype):** the design rejects Maxim's `environmental` archetype for doors, whose description
  names doors and whose `mechanism_state` it calls an oracle, but files no Phase 3 item and gives no reason not to
  push back (CLAUDE.md, "Push back on Maxim"). Searched Maxim `origin/main` for `mechanism_state`: only the archetype
  (no producer). Failure: Maxim's own LLM design prompts keep scaffolding doors with a state sensor, and the evidence
  that it's an oracle lives only here.

## What I didn't check

The physics, determinism and trust-boundary lenses of the fold (permutation correctness, bar kinds, Hypothesis
reach). Whether 5b's body modulator will parse through `parse_action`: it isn't built, so B-K1's scenario is a
reading of the designs, not of code.
