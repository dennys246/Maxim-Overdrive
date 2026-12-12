# Engine components, round 1: Bio-faithful integration

Scope: HEAD 5a2b2b6 on `phase1/engine-components-note`, `git diff origin/main...HEAD`: the new plan
`docs/plans/engine_components_note.md` (§2 navigation, EC2's statistical NPC half, §4 Q6), the roadmap's
"Engine components" section and its OD-C17 row, the `foundations_plan.md` listing, and decision record O161.
Read: `docs/code_review.md` (Bio-faithful lens, "Design reviews"), CLAUDE.md ("Push back on Maxim", "Search Maxim
before proposing to it", "Keep Maxim untouched", "A future bar is tracked", "Tests are deterministic and fast"),
`tile_and_client.md` §2.1–§2.3 and §3.3, `body_standard_note.md` R2, the roadmap's OD-C11 row.
Maxim: read-only at the cited `b96c6bc09` and at local `origin/main` `cfc563733` (not fetched by me; 23 commits
after `b96c6bc09`, of which only `docs/plans/baseline_floors*.md` touch the searched paths). Not run: every claim
checked here is about what code and plans exist, and nothing in the diff depends on a measured behaviour.
Searched `src/`, `docs/plans/` (archive aside) and `DECISIONS.md` for: place cell, place code, grid cell,
cognitive map, mental map, hippocamp, head direction, landmark, retrosplenial, parahippocampal, spatial memory,
place memory, pathfind, navigat, vision, visual. Also searched branch `origin/docs/release-1-3-6-plan-followup` and
this repository's `docs/` for the 1.3.6 session's mental-map plan.

## Verdict

The note's central claim holds at both commits: Maxim plans no paths, and its only walker is the game's
(`minecraft_player.yaml` `avatar.move_to {x, z}`, "Pathfind to the given x/z coordinates"; `simulation/minecraft.py`
names `pathfinder.goto`; a timeout is booked `unknown`). Putting walking below the agent is right. Every quoted
Maxim fact I checked is accurate at `b96c6bc09` and unchanged at `cfc563733`.

The problems are in what the search missed and how the mental-map item is framed. Maxim already has a deferred plan
for exactly the "where things are" gap, with a front-gate answer that says it is *not* a new bio-system with its
own store, with registered triggers that a game's return-to-place task fires, and with a 1.4 rung whose design
fires one of them. OD-C17 cites that plan for one negative fact and then files a new memory bio-system, which is
the duplication CLAUDE.md turns into a question to the existing plan. Separately, the navigation design's global
A\* gives an NPC route knowledge of geometry it never saw, an unnamed divergence that will confound the very bar
OD-C17 exists to reach. Nothing is built around Maxim here, and nothing in the diff is a contract, so there is no
BLOCKER. Five SHOULD-FIX, three NIT.

## Findings

### BF1 SHOULD-FIX: OD-C17 files a new bio-system where Maxim has a plan whose front gate says otherwise

**Anchor:** `docs/roadmap.md::OD-C17`; `engine_components_note.md::§2` gap 3; O161's (Q6).

**Defect.** `deferred/retrosplenial_spatial_frames.md` (at `b96c6bc09` and `cfc563733`) is Maxim's plan for a
persisted spatial memory key. Its §3 answers the front-gate question in writing: "Not a new bio-system with its own
store. A **transform layer** … the allocentric value becomes the **memory key** … allocentric bearing joins
`Perception.location` via the already-reserved `memory/spatial.py` types, so episodes become *placed* and recall can
be place-conditioned." Its §4 registers the triggers: **T1** place memory across motion, **T3** return-to-place
("reward depends on returning to a previously-rewarded location"). `roadmap_1_4.md` (Phase 3 E2, and lines 456–457)
says T3 "IS E2's question verbatim and fires at E2's DESIGN", and `rationale/roadmap-1-4/scope-engineering.md`
repeats it. Its §5 is a re-validation registry (Exp 42/44/45/46/48/49 re-run on any EC-clustering change; touched
Earned rows go Stale on merge), which any place memory that adds an EC channel inherits.

OD-C17 cites this plan only for "(no persisted spatial frame)". It does not cite the front gate, the triggers, E2,
or the registry, and it describes "a new memory bio-system". It also reports the 1.3.6 session's plan as "a theme
after 1.4.0 (a 1.5 candidate)", which does not square with E2's design firing T3 inside 1.4.

**Failure scenario.** Maxim's session works from OD-C17's framing and opens a new memory-system sub-plan. Maxim's
own review then finds it duplicates the RSC plan and skipped its front gate and §5 registry, the same miss lesson 44
records for OD-C16 (the 1.3.5 lane's "no home" answer missed `cross_modal_perception_fabric.md` §B). Or the 1.5
theme and 1.4's E2 both build a place key, and the §5 re-runs happen twice.

**Fix (unverified).** Reword OD-C17 as questions to the RSC plan: does the game's district (several places, return
trips) fire T1/T3; does the owner's "concept of a place from what is seen there" need more than §3's transform plus
`memory/spatial.py`; how it sequences with E2's T3 trigger in 1.4. Cite §3's front gate, §4, §5 and
`roadmap_1_4.md` E2. Keep the owner's words in O161 as they are; the row is where the framing lives.

### BF2 SHOULD-FIX: global A\* hands an NPC a map of what it never saw, and the divergence is unnamed

**Anchor:** `engine_components_note.md::§2` ("What it means here", gap 3); `tile_and_client.md::§2.3` (walk grid,
A\*) as cited; `body_standard_note.md::R2` ("the spinal and brainstem role that … Minecraft's pathfinder play").

**Defect.** The walk grid is built from the truth cells of the whole tile, and A\* searches all of it. A body that
receives `move_to` therefore routes around walls, rubble and doors the agent has never perceived, and finds the
way into rooms it has never entered. That is route knowledge, a hippocampal–prefrontal job (planning on a learned
map), not a spinal or brainstem one. The spinal and brainstem analogue is local: stepping, balance, and steering
around what is sensed now. The note's "an NPC can walk to what it perceives" is true of the *target* under OD-C11
but not of the *route*. Neither the note nor R2 tags this ANALOG; `tile_and_client.md` §2.1 names one ANALOG for the
actor table and none for the planner. The same divergence is Maxim's in Minecraft: mineflayer's pathfinder plans
over every loaded chunk.

**Failure scenario.** OD-C17's evidence (its own plan: a scripted world, then live Minecraft; Overdrive tests after
Phase 4) measures return-to-place or route learning. An NPC with no place memory at all passes, because `move_to`
plus omniscient A\* (or mineflayer's `goto`) already returns it by the shortest route through unseen space. The bar
measures the body's planner, not the agent's map, and a red gate never isolates the cause, which is what the
future-bar rule's isolating evidence exists to prevent.

**Fix (unverified).** In §2, name the global planner as an ANALOG divergence (route knowledge from truth, not from
experience), say R2's spinal analogy covers stepping and local avoidance only, and add to OD-C17's game-side list:
a planner restricted to geometry the NPC has observed, or local steering only, for any place-memory bar. Raise the
mineflayer half as a pushback in the OD-C17 question to Maxim, since its live-Minecraft evidence has the same
confound. Changing `tile_and_client.md` §2.3 is its owner's, at step 5b or Phase 4, not this note's.

### BF3 SHOULD-FIX: the §2 and OD-C17 searches missed four pieces of Maxim prior art

**Anchor:** `engine_components_note.md::§2` ("Searched …"), `docs/roadmap.md::OD-C17` ("Read at Maxim …").

**Defect.** The term list searched "place cell" but not "place code", "spatial memory", "landmark" or "head
direction". Found at `b96c6bc09`, unchanged at `cfc563733`, none cited:

1. `src/maxim/similarity/place_code.py` (Exp 46, PR #499): a Gaussian population code tiling a scalar, wired into
   the exteroceptive channel behind a flag (`runtime/substrate_proposal.py::place_code_exteroception_enabled`). Its
   docstring tags it FUNCTIONAL against head-direction cells and lists what MECHANISM would need: bump persistence,
   path integration from commanded yaw, landmark correction. That is the "orientation" half of O161's
   "vision- and orientation-based memory", already in Maxim, with its own bar.
2. `spatial/spatial_map.py` is not only reachability: its docstring item 3 is "Remembers what was seen at
   different gaze positions (spatial memory)", and `bridges/spatial_bridge.py::SpatialMemoryBridge` connects
   Hippocampus, SpatialMap and AttentionNetwork for "multi-session spatial priors". It is dormant (D45, "restores
   zero because nothing writes the key it reads"). A "what is seen where" memory exists in image space and is
   parked; reviving or retiring it is the first question any new place memory must answer. The note's "it is not a
   map of the world" is true, but "a reachability grid" understates it.
3. `deferred/modality_resolution_and_alignment.md` (about lines 160–192) already writes the biology for this
   design: head-direction cells are a cosine-tuned ring population, place cells are sparse and multi-field (not an
   RBF tiling), grid cells are a periodic multi-scale modular code, and attractor dynamics are absent. Its revive
   trigger is re-keyed to GL3's registry stage.
4. `docs/plans/bio_faithful_roadmap.md` rows 86–87, beside the quoted row 42: the RSC transform is "OPEN → EARN on
   trigger", place/grid coding is "ANALOG for now", and "Place-code wiring shipped PR #499".

**Failure scenario.** The 1.3.6 session's plan, or a later Overdrive draft built on OD-C17, proposes a place code or
a gaze memory that Maxim already has, the duplicate CLAUDE.md's search rule exists to stop, and the owner rules
on a picture that omits Exp 46's measured result.

**Fix (verified by reading the paths above at both commits).** Add the four to the OD-C17 row (or to §2's found
list, with the row linking it), and add the missing terms to §2's searched list.

### BF4 SHOULD-FIX: the biology OD-C17 asks for is described as vision, and its divergences are not named

**Anchor:** `docs/roadmap.md::OD-C17` ("forms each place's concept from what is perceived there (the name people
give it, the structures seen) … an extension of vision"); O161 (Q6), which is the owner's wording and stays.

**Defect.** Three points about the mechanism the row asks for, none tagged EARN, ANALOG or OPEN:

- **The hippocampal map is not a visual system.** Place fields are driven by self-motion as much as by sight:
  they persist in darkness (Quirk, Muller & Kubie 1990) and form in blind rats (Save et al. 1998), through path
  integration on medial entorhinal grid cells and the head-direction system. Vision anchors and corrects the map
  through landmarks and boundaries. Scene recognition ("this is the market") is parahippocampal (PPA) and occipital
  (OPA); turning a recognised view into a heading is retrosplenial; and the RSC plan's bio-lens caveat already
  says the landmark-recognition deficit is parahippocampal, the direction deficit retrosplenial. "An extension of
  vision" covers the PPA half, not the map.
- **A place's name is not part of the spatial map.** Naming is lexical-semantic binding; in Maxim that is
  `deferred/grounded_word_binding.md`'s territory, a separate plan the row should send the "name people give it"
  half to.
- **"Relates places to each other"** is the cognitive map (Tolman 1948; O'Keefe & Nadel 1978). Without a
  self-motion signal, the only relation the system can learn is co-occurrence or sequence (which place followed
  which), a topological graph, not a metric map. That may be the right first rung, but it should be named.

The game-side list follows from this: it names a visible-landmark percept and egocentric moves (OD-C11), but no
self-motion percept (achieved displacement and turn, the vestibular and proprioceptive input path integration
needs). The RSC plan's open question (commanded or achieved pose as the memory key) is the same point. The list's
"ground-truth place ids" are scorer-only and must never cross the membrane: a place id handed to an NPC is the
privileged predictor `sem_stimuli.md` §6.4 already rules out.

**Failure scenario.** Maxim's deep dive builds "place re-identification from vision" as the map, gets a
recognition system with no relations, and tags it with a place-cell Bio-mapping it doesn't earn. Or a game test
hands the NPC the scorer's place id and passes for the wrong reason.

**Fix (unverified).** In OD-C17's row, say the requested mechanism has three parts with three homes (scene
recognition, PPA; the relational map, hippocampal-entorhinal with self-motion; naming, word binding) and tag the
proposed first rung's divergence. Add a self-motion percept to the game-side list, and mark place ids as
scorer-only.

### BF5 SHOULD-FIX: the 1.3.6 session's plan is cited but not in any tree

**Anchor:** `docs/roadmap.md::OD-C17` ("its plan went to the owner on 2026-12-11: a theme after 1.4.0 … needs a
vision plan; evidence first in a scripted Maxim world, then live Minecraft").

**Defect.** I found it nowhere: not on Maxim `origin/main`, not on `origin/docs/release-1-3-6-plan-followup`
(its only hit for the terms was `docs/plans/README.md`, which holds no such plan), not in `docs/` on the first 200
of Maxim's remote branches ("mental map", "place re-identification"), not in this repository. The row
records another session's conclusions with no path, commit or issue. "Needs a vision plan" may itself duplicate
`deferred/cross_modal_perception_fabric.md`, which already plans vision as its own encoder into EC ("Vision foveal |
**NEW** fixed pretrained image encoder") and records that "Nothing visual is encoded into EC at all".

**Failure scenario.** The conversation that held the plan is gone (the scratchpad is not durable), the row's
summary is the only record, and the next session acts on a plan no one can read. A reviewer cannot check the
"1.5 candidate" against BF1's E2 timing.

**Fix (unverified).** Cite where the plan lives (an issue, a branch path at a commit) or mark the summary as
"reported by the 1.3.6 session, not yet in a tree". Ask that plan to cite the cross-modal fabric's vision encoder
and the RSC plan.

### BF6 NIT: EC2's NPC half needs the membrane check beside each rate, and seeds don't reproduce a run

**Anchor:** `engine_components_note.md::§3 EC2` ("runs N times with recorded seeds, reports rates with
intervals … never a pytest test").

The "no model calls in tests" rule is respected: the NPC half is a tool, the world half runs in CI. Two gaps. A
creator's low NPC rate is uninterpretable unless the deterministic half also shows that the stimulus reached the
bridge (the values the membrane emits, on its clock) for that scenario; that is the future-bar rule's isolating
evidence, and without it every miss reads as "Maxim can't" when it may be the scene. Second, model runs are
tier-2 (`boundaries.md` §6.3): a recorded seed identifies a run, it does not reproduce one, and the text could be
read as the latter. **Fix (unverified):** each NPC expectation pairs with a world-half membrane check; say
"seeds identify runs; they don't make them reproducible".

### BF7 NIT: "not before the 1.3 perception work" has no date, and Maxim's roadmap disagrees with itself

**Anchor:** `engine_components_note.md::§2` third bullet; OD-C17 "Read at".

Row 42 of `bio_faithful_roadmap.md` says place/grid coding is OPEN, "not before" the 1.3 perception fabric; row 87
says ANALOG for now. The fabric is itself deferred (`cross_modal_perception_fabric.md`'s revive trigger), so "not
before" names no time. Quote both rows, and say the gating plan is deferred. The two-row disagreement is a small
question worth adding to the BF1 ask.

### BF8 NIT: no lesson for a finding the note makes

**Anchor:** the diff adds nothing under `docs/lessons/`.

"Maxim leaves walking to the body, and the body's planner knows the map" (BF2, with the Minecraft half) is a
lesson about putting Maxim in a game, with evidence and a consequence for every place-memory bar. CLAUDE.md asks
for it in the commit that taught it. If BF2 is rejected, the negative finding (Maxim plans no paths, by design)
still qualifies.

## What I checked and found sound

- `avatar.move_to {x, z}` "Pathfind to the given x/z coordinates" (`minecraft_player.yaml` line 201), mineflayer
  `pathfinder.goto` and the `unknown` timeout convention (`simulation/minecraft.py` lines 40–55): accurate at both
  commits.
- `memory/spatial.py` dormant until "the landmark-anchored symbolic location of the 1.2 spatial scoping (D45)":
  accurate.
- The RSC plan's "no persisted spatial frame": accurate as far as it goes (its corrected §2 item 5 notes a
  transient ego-to-allo transform ships in `motor_backend.py`; the persisted key is what's missing).
- No Maxim change is built or worked around here; OD-C17 sits under Phase 3 and routes through Maxim's session and
  process. The EC1 editor and EC3 audio touch no NPC signal; EC3's Q4 already requires a named player-side
  divergence and forbids an NPC-only or player-only channel without a record, which is right.
- "Mental map", "cognitive map": no hit in Maxim `src/`, `docs/plans/` or `DECISIONS.md` at either commit.
