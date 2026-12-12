# Engine components, delta round: Bio-faithful integration

## Scope

The fold commit 18dff99 against its parent 5a2b2b6, `git diff 5a2b2b6 18dff99 -- . ':!docs/design/reviews'`, for
this lens: the note's §2 (navigation, the named divergence, the three gaps), EC2's NPC half, §4 Q6, the roadmap's
OD-C17 row, O163 (2) and (3), lesson 66 and the body standard's new R2 bullet. Input: `docs/code_review.md`
(Bio-faithful lens), CLAUDE.md ("Push back on Maxim", "Search Maxim before proposing", "A future bar is tracked"),
the README and `round1_bio_faithful.md`. The merge at HEAD is not reviewed.

Maxim was read only with `git show` and `git grep` against objects already in the local clone, never fetched or
written. Its `origin/main` there is now `c56fb0e03`, four commits after the round-1 recheck at `cfc563733`; none of
those four touches `docs/plans/deferred/retrosplenial_spatial_frames.md`, `roadmap_1_4.md`,
`bio_faithful_roadmap.md`, `deferred/grounded_word_binding.md`, `deferred/modality_resolution_and_alignment.md`,
`src/maxim/similarity/place_code.py`, `src/maxim/spatial/` or `src/maxim/memory/` (checked with `git diff --stat`).
`git grep` for "mental map", "place re-identification" and "cognitive map" in `docs/plans/` and `DECISIONS.md` at
`c56fb0e03`: no hit, so OD-C17's "committed in neither repository" still holds. Nothing was run: every claim here
is about what plans and code exist and say.

Counts: 8 round-1 findings: 5 fixed, 3 open. New: 0 BLOCKER, 2 SHOULD-FIX, 3 NIT.

## Status of round-1 findings

| Id | Status | Evidence at 18dff99 |
|---|---|---|
| BF1 | fixed | OD-C17 is recast as "questions to Maxim's `deferred/retrosplenial_spatial_frames.md`", quotes the front gate ("not a new bio-system with its own store") and names the return-to-place trigger and E2. O163 (2) rules it. Two problems remain in how the question is put (DB1): it omits the plan's own scope exclusions, and it says T1 fires at E2, which Maxim does not say. §5's re-validation registry is still uncited (in DB1). |
| BF2 | fixed | The global planner is named an ANALOG divergence in the note's §2, in R2 and in lesson 66, with the mineflayer half as a pushback inside OD-C17 (O163 (3)). The pushback's reasoning is narrower than the confound it names (DB2), and the design that owns the planner is silent (Architecture DA5). |
| BF3 | open | Two of the four missed items are now cited: `similarity/place_code.py` (Exp 46) and the dormant `SpatialMemoryBridge` (D45). Still missing: `deferred/modality_resolution_and_alignment.md` (lines 160–194 at `cfc563733`: head-direction cells a cosine-tuned ring population, place cells sparse and multi-field "not an RBF tiling", grid cells a periodic multi-scale modular code, attractor dynamics absent), and `bio_faithful_roadmap.md` rows 86–87 (OD-C17 quotes only row 42's "OPEN"; row 87 says place/grid coding is "ANALOG for now. Only meaningful after the transform above exists"). §2's searched-terms list added "place, location" but not "spatial memory", "landmark", "head direction" or "retrosplenial", and the list is still dated to `b96c6bc09`, so it now reports as searched items the reviewer found. `place_code.py` is also described inaccurately (DB3). |
| BF4 | open | Folded in part: vision is no longer the map ("places known from motion … corrected by what it sees"); a self-motion percept is on the game-side list; place ids are "for scoring only". Not folded: the proposed first rung's divergence is not tagged (the RSC plan's bearing key is angular, and the 1.3.6 plan's first step is re-identification from vision; neither is a place or grid code, and neither is named as such); naming is now framed as a *correction* of the map (DB3), the reverse of BF4's point; `deferred/grounded_word_binding.md`, the plan the naming half belongs to, is not cited. |
| BF5 | fixed | OD-C17: "delivered a plan to the owner in conversation on 2026-12-11 … committed in neither repository". Verified absent at `c56fb0e03`. |
| BF6 NIT | fixed | EC2: "Recorded seeds identify runs; they don't reproduce them (OD-I13). Each rate is paired with a deterministic check that the membrane carried the stimulus." |
| BF7 NIT | open | The date half is folded (§2: "itself deferred, so that wait has no date"). The other half, quoting row 87 beside row 42 and adding their disagreement to the ask, is not, and the commit gives no reason. Row 87 also bears directly on DB1. |
| BF8 NIT | fixed | Lesson 66, with its evidence and consequence. Its consequence sentence is overstated (DB2). |

The "search Maxim before proposing" rule holds for OD-C17's central framing: it now routes to the existing plan
instead of filing a new bio-system. It does not yet hold fully: BF3's residue, and `grounded_word_binding.md`
uncited for the naming half. The OD-C17 row still says "Read at Maxim `b96c6bc09`, rechecked at `cfc563733`"
without saying the recheck was the round-1 reviewer's; this round's recheck at `c56fb0e03` found the cited files
unchanged.

## New findings

### DB1 SHOULD-FIX: OD-C17 asks the RSC plan to take a scope that the plan explicitly excludes, without saying so, and overstates its E2 link

**Anchor:** `docs/roadmap.md::OD-C17`; `docs/plans/engine_components_note.md::§2` (the RSC bullet).

**Defect.** Three things, read at `cfc563733` (unchanged at `c56fb0e03`):

- The RSC plan's §3, right after the front gate OD-C17 quotes, says: "**What it is NOT:** not SLAM, not a metric
  map, not grid cells. One angular frame transform plus a modality channel. Range/position come later, if ever."
  Its memory key is an allocentric *bearing*. OD-C17 states the owner's goal as places known "from motion (path
  integration, as place and grid cells do) … and relates them to each other", then asks "does E2's design take that
  scope". A reader of OD-C17 alone takes the RSC plan to be a place-memory plan with a scope question at the edges.
  In fact the goal is outside the plan's declared scope, and `bio_faithful_roadmap.md` row 87 ("place/grid coding
  ANALOG for now. Only meaningful after the transform above exists") puts it after that plan, not in it.
- OD-C17 says "its T1 (place memory across motion) and T3 (return-to-place) triggers fire at `roadmap_1_4.md`
  E2's design". `roadmap_1_4.md` lines 456–457 say only T3 "IS E2's question verbatim and fires at E2's DESIGN";
  T1 is not tied to E2 anywhere I found. O163 (2) itself says only "its return-to-place trigger", so OD-C17 states
  more than the ruling. The note's §2 bullet ("T1 … and T3 …, which `roadmap_1_4.md` says 'fires at E2's DESIGN'")
  reads the same way.
- The plan's §5 re-validation registry (Exp 42/42b, 44b/c, 45/45e, 46, 48, 49/50 re-run, touched Earned rows
  Stale on merge) is the cost any place key in EC pays, and it bears on the "when" OD-C17 asks; it is uncited.

**Failure scenario.** Maxim's session answers OD-C17's ask as posed: "yes, E2's design opens the RSC transform".
It delivers an angular bearing key, which is what the plan scopes. The owner, reading OD-C17, believes the
place/grid-cell goal is on Maxim's 1.4 path, and Overdrive writes a return-to-place bar against a capability no plan
in Maxim intends. Or the ask is rejected as already answered by the plan's §3, and the owner's goal is lost without a
decision. This is the same shape as lesson 44's miss in reverse: the plan is found, but its exclusions are not read
into the ask.

**Fix (verified by reading the quoted lines at `cfc563733` and checking them unchanged at `c56fb0e03`):** OD-C17
quotes the "What it is NOT" line and row 87, and makes the scope gap the first question: given the plan excludes a
metric map and grid cells, does Maxim want the owner's goal as a later rung of this plan (after the transform, as
row 87 implies) or elsewhere? State T3 alone as firing at E2's design, and cite §5 for the cost. O163's words stay
as they are.

### DB2 SHOULD-FIX: the pushback blames the confound on the planner alone, but the allocentric target is half of it

**Anchor:** `docs/lessons/66-a-pathfinder-over-the-true-map-is-a-map-never-learned.md::Consequence`;
`docs/roadmap.md::OD-C17` ("Pushback: …"); `docs/plans/engine_components_note.md::§2`.

**Defect.** Lesson 66 concludes "Any return-to-place bar has to restrict the planner to the agent's own map first;
otherwise it measures the pathfinder, not memory." That is too strong. With `avatar.move_to {x, z}` the agent must
still supply the target, so a return-to-place task still needs *some* memory of where the reward was. The confound
is that the memory can be a coordinate pair (a GPS no body has, which OD-C11 already records) and the route
is free (the omniscient planner). Each half alone breaks the bar differently. With an allocentric target and a
restricted planner, the task measures coordinate recall plus local search. With egocentric moves only (OD-C11) and
no `move_to`, the omniscient planner is never invoked. Round 1's BF2 failure scenario ("an NPC with no place memory
at all passes") carried the same overstatement, and the fold inherited it. The pushback's evidence is a review
finding and an argument; no failing scenario or number from the game backs it yet (CLAUDE.md asks for evidence "from
here", and a review finding qualifies, but the argument must then be exact).

**Failure scenario.** Maxim reviews the pushback and rejects it: "the agent still has to remember the place; the
pathfinder only walks". That is correct as far as it goes. The real confound (target by coordinate plus a free route)
then never reaches Maxim's E2 design, and E2's Minecraft arm passes on coordinate recall, which the RSC plan's
bearing key does not even represent.

**Fix (unverified):** lesson 66 and OD-C17's pushback name both halves and cite OD-C11: a return-to-place bar is
meaningful only with targets the agent can express without a position oracle (egocentric moves or a percept id) and a
planner that knows only what the agent could know. The lesson is new on this branch, so the body can change without
an `amended` entry; after merge it would need one.

### DB3 NIT: three biology statements in the fold are inaccurate

**Anchor:** `docs/roadmap.md::OD-C17`; `docs/plans/engine_components_note.md::§2` (the `place_code.py` item).

- "path integration, as place and grid cells do". Self-motion integration is attributed to the medial entorhinal
  grid network and the head-direction system; place cells inherit a path-integrated signal and are anchored by
  landmarks and boundaries. Better: "path integration (grid and head-direction cells), read out by place cells and
  anchored by landmarks".
- "corrected by … the names people use (word binding)". Names don't correct a position estimate. They label a
  place concept (lexical-semantic binding, Maxim's `deferred/grounded_word_binding.md`, which is deferred behind an
  entry gate that has not passed; that bears on "when"). Round 1's BF4 made this point; the fold reversed it.
  O163's wording ("corrected by sight and by the names people use") is the owner's and stays. OD-C17 can carry the
  goal as "known from motion, corrected by sight, labelled by the names people use", citing the word-binding plan.
- "`similarity/place_code.py`, a head-direction code behind a flag". Its docstring: a Gaussian population code for
  scalar sensors, applied to sound-source azimuth (`doa_to_azimuth`, egocentric, a line segment and "NOT a ring
  code"), tagged FUNCTIONAL by analogy to head-direction *tuning*, with MECHANISM requiring "bump persistence, path
  integration from commanded yaw, and landmark correction". It encodes no heading. Say "a direction-tuned population
  code for sound azimuth (FUNCTIONAL against head-direction tuning)".

**Failure scenario.** OD-C17's draft goes to Maxim with these phrasings, and Maxim's bio lens (whose own
`modality_resolution_and_alignment.md` states the distinctions) discounts the ask; or a later rung claims a place
or head-direction Bio-mapping it doesn't earn. **Fix (unverified):** the rewordings above.

### DB4 NIT: R2's existing bullet still calls Minecraft's pathfinder spinal, beside the new bullet that says it isn't

**Anchor:** `docs/plans/body_standard_note.md::R2`.

The first bullet still reads "playing the spinal and brainstem role that Reachy's daemon and Minecraft's
pathfinder play"; the new bullet says "a route planner over the true walk grid is not spinal". Read in order, R2
first asserts and then contradicts the analogy. **Fix (unverified):** qualify the first bullet ("stepping and local
avoidance; route planning is the named divergence below"), which is the narrowing round 1 proposed. If R2 is an
owner-ruled rule (BS rulings), this needs the owner's nod, since it narrows the ruled wording.

### DB5 NIT: "E2's trigger moves it earlier" overstates E2's timing

**Anchor:** `docs/roadmap.md::OD-C17` (Status).

`roadmap_1_4.md` §"Phase 3 — E2" is "MECHANISM-GATED": E2 waits on Phase 5's cluster-keyed relief store, "does not
freeze until the store exists", and ships in 1.4.0 only under the conditional T5, otherwise 1.4.x. E2's *design*
could open before then, so the claim is not false, but "earlier" than the 1.3.6 plan's "after 1.4.0" is not
established. **Fix (unverified):** "E2's design, whenever it opens (E2 is mechanism-gated on Phase 5's relief store and
conditional for 1.4.0, T5), fires T3 and is the earliest point the question can be put".
