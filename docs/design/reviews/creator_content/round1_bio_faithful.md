# Round 1: Bio-faithful integration

**Reviewer:** one independent reader, Bio-faithful integration lens (`docs/code_review.md`).
**Read:** `docs/plans/creator_content_note.md` and the two roadmap edits (`git diff 19688e1 e6a0dbc`), against
Overdrive at `19688e1` (and `phase1/slice2-design` at `64071b3` for the person re-identification draft's history), and
Maxim `origin/main` `b96c6bc09` (2026-12-11), read only through `git show` and `git grep` on that ref in
`<maxim clone>`. Nothing was fetched, checked out or run.

**Summary.** 2 BLOCKER, 6 SHOULD-FIX, 2 NIT; all `open`. The base split (the simulation reads specs, the client
draws) is right, and CC3's "never a percept" is the right rule. But the note's own central proposal for appearance
(CC1, and Q2's recommendation the owner would rule on) hands NPCs labels instead of physical read-outs, and the note
never says what of a creator's work reaches an NPC through names, mechanisms, place tags or cyberware. Those are the
channels by which a marketplace would let a seller write into NPC perception and action selection.

## The Maxim search §5 asked for

Searched `origin/main` `b96c6bc09` for: body schema, `body_schema`, skeleton, armature, appearance, clothing,
re-identification, `reidentif`, `person_reid`, propriocept, efference, marketplace, asset store, asset pack, affordance
(in bodies), and listed `src/maxim/_data/components/bodies/`.

- **Nothing for an asset or marketplace system.** "marketplace" appears only as a narrator setting in experiment
  logs and `docs/experiments/protocols/temporal_credit_validation.md`, and as a non-goal in
  `docs/plans/deferred/bio_system_plugin_plan.md:102` ("No plugin marketplace or registry service"). "asset store",
  "asset pack", "armature", `body_schema`, `person_reid` and `reidentif`: no hits. "re-identification": one archived
  privacy note (`docs/plans/archive/mother_maxim_plan.md:822`), unrelated.
- **No body schema or skeleton.** "body schema" appears once, as a destination of the planned `mechano_proprio`
  relay track (`docs/plans/thalamic_relay.md:942`: dorsal column, touch and proprioception, Cerebellum FUNCTIONAL).
  "skeleton" hits are a creature component (`creatures/skeleton_warrior.yaml`), the archetype docstring and camera
  pose estimation for Reachy (`docs/user/vision-audio.md:14,47`), none a body model.
- **"Proprioception" in `src/` is mostly pain and movement tracking** (`src/maxim/proprioception/`: `pain.py`,
  `movement_tracker.py` in yaw, pitch and millimetres for Reachy's head), plus scalar body sensors in component
  YAMLs.
- **A cyberware component already ships:** `src/maxim/_data/components/bodies/cybernetic_arm.yaml`, an
  `entity_type: body_part` with authored sensors (`integrity`, `grip_strength`, `power`, `proprioception`,
  `pain_feedback`, each a `ratio` with an `initial` value) and affordances with parameters (`grip`, `punch`, `crush`,
  `fine_manipulate`, `recalibrate`, `emergency_detach`). Tags, synonyms, category, archetype.
- **Maxim's own content catalogue retrieves before it designs.** `src/maxim/imagination/trigger.py` tries its cache
  (`cache_hit`, :639-643), then `embodiment/component_index.py` (`index_hit`, :673-684, scored by tags and synonyms),
  and only then `imagination/designer.py::ImaginationDesigner` (`design`). Components carry `tags`, `synonyms`,
  `category`. That is prior art for CC3 and CC7 the note doesn't cite.
- **Maxim's text imagination treats clothing as not an entity:** `imagination/trigger.py:103` ("Clothing (not SEM
  entities)"), filtered by `tests/unit/test_imagination.py::test_filters_clothing`.
- **Names still steer action selection:** `decisions/nac.py:681-682` maps `cold` and `thermal` drives to tool names
  containing "warm", "fire", "blanket", "huddle" (the affinity table at :2388, "semantic stand-in until EC
  integration"), and tools are named `f"{entity.name}_{aff_name}"` (`tools/discovery.py:373`). Lesson 62 recorded
  this at `a36dc17fc`; it still holds at `b96c6bc09`.

## Findings

### BF1. BLOCKER: CC1's "perceivable attributes" are labels an NPC is handed, not physical read-outs

**Where:** `creator_content_note.md::CC1` (the table's second row) and `::§6` Q2.

**Defect.** CC1 makes appearance a set of closed vocabularies ("colour class, coverage and pattern"), declared in
body-instance or object data through a loader, read "by NPCs through SEM", with "the vocabulary in
`sem_stimuli.md`". A colour class is a category the creator states, not a quantity any receptor transduces. This is
exactly what lesson 24 rules out ("computed from the world is necessary for a sensor, not sufficient; it must also be
sensible"; "fractions, never labels"), and what `sem_stimuli.md` §7.4 forbids for table constants ("material ids and
table constants never are" perceivable; making a field perceivable is a reviewed data change). It also contradicts
the draft §5 leans on: `docs/maxim_upstream/person_reid_DRAFT.md` §4 says each body's features (clothing colour among
them) are "sensed through distance, light and smoke, as readings of the observer's own senses", and that "an NPC that
never confuses people is being handed identity". A label is lighting-independent, smoke-independent and exact.

**Failure scenario.** A vendor watches a player in a dark, smoke-filled stall. The player's jacket is declared
`colour_class: red`. The vendor's percept says red, at full certainty, at 15 m through smoke; the player sees a dark
smudge on screen. Two players in near-identical jackets declared `red` and `crimson` are never confused. OD-C16's
re-identification test passes because the world handed the NPC a discriminating label, which is the oracle that test
exists to catch. And because Q2 recommends this, an owner ruling on Q2 rules the label in.

**Fix (unverified; no vision row exists to test against).** The perceivable layer is physical surface data in the
physical spec, per part: a reflectance (albedo, per band if sight ever needs colour) on the part's material or
surface, with coverage as geometry over the skin sites. An NPC reads it only through a future sight row as radiance
at its eye, which already depends on light, distance, smoke and line of sight (`sem_stimuli.md` §2.2's "radiance
after line of sight"; §9 M11). A closed colour vocabulary may remain as a creator-facing authoring convenience that a
loader compiles to reflectance values, never delivered. Say plainly in Q2 that until a sight row exists, NPCs perceive
no appearance at all, so BS3 is today unmet on the NPC side for everything. One owner question follows and should be
asked, not assumed: reflectance that feeds sight (and radiant absorption) is a physical property, so content setting
it collides with `boundaries.md` §8.2 ("content can never set a physical property"), while `color_rgb` today is
presentation only (§8.2's table). Either appearance reflectance is a whitelisted, perception-only physical column a
creator may set within bounds, or creators choose among engine-owned surface finishes.

**Status:** open.

### BF2. BLOCKER: decoration is bounded by geometry only, so players see appearance NPCs can't

**Where:** `::CC1` (the decoration row: "held to the physical body's bounds within a declared distance"), `::§6` Q2
("decoration bounded by them"), `::§4` first bullet.

**Defect.** Q2 says decoration is bounded by the perceivable attributes; CC1 bounds it only by the physical body's
bounds. Nothing ties a seller's texture's colour, pattern or markings to the declared or physical appearance. §4 lists
only geometric misleading cases (a garment drawn larger than its coverage, a prop over a hole). BS3 (O93, R5) exists
precisely so that "players see [no] differences NPCs can't sense"; a geometry-only bound reopens it for everything a
seller sells, since a seller's product is mostly colour and surface detail. Text, logos, insignia and faces on a
texture are the sharpest case: players read them, no NPC can.

**Failure scenario.** A body's physical surface is dark grey; a purchased skin draws it neon yellow with a faction
logo. Every player identifies the wearer's faction at a glance; every NPC sees a grey figure. A player's plan ("the
guard will recognise the gang colours") fails for a reason the world never shows, and a perception bar that misses is
blamed on Maxim (lesson 47's "blame the first layer where it appears", lesson 34's divergence naming).

**Fix (unverified).** State which appearance dimensions decoration may vary and which it must match: colour
(within a measured difference of the physical reflectance under the same light), coverage, and any legible text or
symbol are either physical (BF1's layer, so NPCs can perceive them once sight exists) or forbidden in decoration;
only detail below the sight row's resolution is free. Add it to §4 as a golden measure beside the geometric one, and
require the decoration pass to keep a divergence list as `client_objects.md` §5.4 does ("What the player sees that no
NPC senses").

**Status:** open.

### BF3. SHOULD-FIX: creator names and namespaced ids reach Maxim's action selection, not just memory

**Where:** `::CC2`, `::CC3`, `::§3`.

**Defect.** CC3 keeps the sidecar out of percepts, and §3 keeps `SpecId` out, but the note says nothing about the
channel lesson 60 found: an object's name, chosen by its creator, becomes the Maxim `Entity.name`
(`adapters/sem/bridge.py::to_maxim_entity`) and so every tool name (`tools/discovery.py:373`). At `b96c6bc09` that
name does more than carry identity into memory under O14: `decisions/nac.py:681-682` adds up to 0.7 of a cold drive
to any tool whose name contains "warm", "fire", "blanket" or "huddle" (lesson 62). CC2's `namespace:name` ids, if they
ever become entity names, also carry the maker (lesson 60) in every tool name.

**Failure scenario.** A seller names a decorative crate `warm_blanket_chest`. Every cold NPC on every server that
installs it prefers `warm_blanket_chest_open` over the real fire, because of the name, not the physics. A second
seller's `vexcorp:door` tells every NPC that touches it who made it. The marketplace has turned naming into a way to
write into NPC behaviour.

**Fix (unverified).** Add to §3 or CC2: what an NPC binds is never a creator id, namespace or chosen name; entity names
on the SEM path are engine kind names (the rule `person_reid_DRAFT.md` Q6 already asks Maxim to state: names name
kinds, never individuals), and any creator text an NPC can read (a sign) is perceived text under O14's gates. Record
the drive-steering consequence as an amendment to lesson 62 or a new lesson, and list the substring table as a Phase 3
pushback candidate once creator content exists: a "semantic stand-in" that a third party's naming controls is no
longer a stand-in, it is an injection path.

**Status:** open.

### BF4. SHOULD-FIX: insulation is put in the perceivable layer; it is physics no receptor senses

**Where:** `::CC1` (the second row: "insulation and coverage only where an engine law reads them").

**Defect.** Insulation is a material constant. No receptor senses it; a body feels its effect only as tissue
temperature at the skin points (`sem_stimuli.md` §2.2: v1 rows are `tissue_temperature` and `core_temperature`).
Putting it among "perceivable attributes" read "by NPCs through SEM" is lesson 24's flammable-and-porous oracle again,
and declaring it in body-instance data through a loader is content setting a physical property (`boundaries.md`
§8.2).

**Failure scenario.** A seller's coat declares high insulation; the NPC wearing it reads `insulation: 0.9` and learns
a table, not cold; meanwhile the body law, reading the same declared number, lets the wearer stand in a fire.

**Fix (verified by reading the two sections cited).** Insulation and coverage belong to the physical spec (CC1's first
row): a garment is parts made of materials, its coverage is geometry over the skin site set, and its effect reaches
the wearer only through the tissue row. Only coverage's *look* is perceivable by others, through BF1's sight path.

**Status:** open.

### BF5. SHOULD-FIX: CC5 is silent on what cyberware lets its wearer sense, and Maxim's own cyberware shows the risk

**Where:** `::CC5` ("Cyberware's capability is data on engine affordances").

**Defect.** CC5 covers what cyberware lets a body *do*. It says nothing about what it lets a body *sense*, which is
the half a cyberpunk catalogue sells most (thermal sight, threat overlays, a "danger sense"). The obvious template is
Maxim's `cybernetic_arm.yaml`, whose sensors are authored scalars with initial values (`proprioception: 0.7`,
`power: 0.9`), not transductions of anything; its single `proprioception` ratio is not what Maxim's own plans call
proprioception (`thalamic_relay.md:942`'s `mechano_proprio`; the microduck plan's "reduced proprioceptive summary",
body_standard_note §1).

**Failure scenario.** A creator ships an implant whose data adds a `threat_level` sensor. The NPC wearing it learns
from a number the world never produced, the "designer event" lesson 4 forbids.

**Fix (unverified).** Add to CC5: cyberware adds no sensor. A new sense is an engine stimulus row, a reviewed
perceivable-field change under `sem_stimuli.md` §7.4 with a named receptor, or a world instrument (a display, a beep)
the body perceives through its existing senses (lesson 5). Its parameters (range, gain) may be data within the row's
declared bounds.

**Status:** open.

### BF6. SHOULD-FIX: retargeted creator animation moves drawn limbs off the felt body, unbounded

**Where:** `::CC5` (the retargeting bullet) and `::CC1`'s decoration bound.

**Defect.** R3 (body_standard_note) keeps the drawn gait visual and records the drawn-versus-felt limb difference as a
Known gap with a measured number. CC5 adds retargeted animation from creators through named chains, and CC1's bound
covers the mesh's extent, not motion. A seller's emote can put a drawn hand anywhere.

**Failure scenario.** A dance emote swings the drawn hand through a fire; the server burns no hand (sites are the
posture's), the NPC reports no pain, and an observing player concludes the NPC feels nothing. Or the reverse: the drawn
hand is clear of the flame while the server's `reach` posture site is in it, and the NPC screams at nothing visible.

**Fix (unverified).** Animations play only within a server posture (BS1/R3's vocabulary), with drawn sites held
within a declared distance of that posture's sites, the same bound and the same golden measure as the mesh. Anything
an animation needs beyond that is a new server posture with its own cross-tier test.

**Status:** open.

### BF7. SHOULD-FIX: CC6's mechanisms and CC7's place tags have no "never a percept" rule

**Where:** `::CC6`, `::CC7`.

**Defect.** CC3 states its sidecar is never a percept; CC6 and CC7 don't. CC6's catalogue includes "a detector" and "a
trigger volume", and objectives as world-checked constraints; CC7 gives zones faction, era and style tags that the
judge reads and the log records. Nothing says how, or whether, these reach an NPC.

**Failure scenario.** A creator wires a trigger volume to "alert guards"; the natural implementation delivers an event
to NPC percepts, which is a designer stimulus (lesson 4). Or the host puts the zone's `faction: syndicate` tag into an
NPC's prompt context, and the NPC knows whose turf it is without ever having perceived or lived it.

**Fix (verified against `sim_core.md` §5.1's coupling rule as quoted in CLAUDE.md).** Add one line to each: creator
mechanisms reach NPCs only through fields a stimulus row reads (a detector sounds or lights; a trigger moves a door),
since laws couple only through fields; place tags are world data for the judge and the generator, never a percept or
prompt content, and what an NPC knows of a district comes from what it perceives or its cradle's past (Phase 4).
Objectives are player-facing; an NPC never receives one as a goal.

**Status:** open.

### BF8. SHOULD-FIX: §5's "Nothing new" is unsupported, and the search it skipped finds prior art

**Where:** `::§5`.

**Defect.** CLAUDE.md "Search Maxim before proposing to it" (B22) applies to a note whose proposals depend on what
Maxim perceives. §5 says the search was not done and concludes "Nothing new". Perceivable appearance needs a sight
channel Maxim doesn't have (`sem_stimuli.md` §9 M11, a Question to GL3, EARN), and person recognition needs OD-C16;
neither is "nothing". The search (above) also finds Maxim's cache-then-index-then-design imagination path and its
tagged component catalogue, direct prior art for CC3 and CC7 beside Minecraft, USD and Dwarf Fortress, and Maxim's
shipped `cybernetic_arm.yaml`, which bears on CC5 (BF5).

**Fix (the search is verified; the text is the author's).** Replace §5 with: the dependencies (M11, OD-C16, BF1's
sight row), the search terms and ref above with what was found, and the Maxim prior art cited in CC3, CC5 and CC7.
Also correct the draft's location: `person_reid_DRAFT.md` is on `main` at `19688e1`, not only on
`phase1/slice2-design`.

**Status:** open.

### BF9. NIT: record the lessons this note teaches

**Where:** the commit that folds BF1 to BF3.

Two lessons are new enough to record (CLAUDE.md "Record lessons as they're learned", B18): an appearance vocabulary
is a label, and the receptor-first rule applies to what others look like, not only what a body feels (BF1); and under
creator content a chosen name steers Maxim's action selection, not only its memory (BF3, amending lesson 62 or 60).

**Status:** open.

### BF10. NIT: a Phase 3 question candidate on Maxim's component sensors, not to file yet

**Where:** `::CC5`, `docs/roadmap.md` Phase 3.

Maxim's `cybernetic_arm.yaml` models proprioception as one authored ratio, while its relay plan routes proprioception
on a `mechano_proprio` track and its microduck plan wants a reduced summary. Whether component bodies' scalar
"proprioception" is meant as that channel is a fair question to Maxim, but nothing here reads it yet. Trigger: the
first cyberware design that would bind a Maxim body-part component. No Phase 3 row before then.

**Status:** open.

## What holds

- The physical spec decides who is hit, never a seller's mesh (§1, CC5); D20 and §8.2 stand (§3).
- CC5 keeps R2: no joints in Maxim, the armature a drawing view; that matches what Maxim's search shows (no body
  schema, joint control below Maxim on every body it drives).
- CC3 keeps the sidecar out of percepts and out of `SpecId`; CC7 keeps the generator out of replay (O57).
- CC6's refusal of creator code protects determinism and the verification rule as much as security.
