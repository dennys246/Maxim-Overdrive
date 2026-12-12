# Creator content: how the world is abstracted so others can build in it

**What this is.** An input for the third planning session (`docs/roadmap.md`, "Phase 1 at `v0.1.0`") and for the
designs it names. It proposes; it is not a contract. Each proposal reaches a contract only through the owner section
it names and that section's review. The owner's rulings on its questions go in §6. Written 2026-12-11 at the owner's
ask.

**The owner's idea (2026-12-11, paraphrased).** Long term, a marketplace where artists sell assets and players build
their own server worlds. Build now so the system takes as many kinds of asset as possible, and gameplay stays dynamic
with whatever a creator makes: objectives, perception, constraints, builds. For example, every body is a generic but
detailed stick figure the simulation knows, shown at a coarseness the user picks, with creators' assets laid over
it. And make assets searchable, and imagined objects consistent with the place and time they appear in.

**How this was checked.** Five independent readers: the world's abstraction; bodies and perception; imagination and
search; the client and the trust boundary; outside prior art. The author checked each repository citation below at
Overdrive `origin/main` `19688e1`. Two readers had read a stale checkout: their "`region_id` is not built" is false
(it is a cell field, `fields.py`). The reports are not kept. The remote-play session (`phase1/remote-client`) and the
spec generator session were asked what they own; their answers are cited where used.

## 1. What exists, and the verdict

**The base bet is right for a marketplace.** The world simulates specs (primitives and materials in metres), the
client draws simulation state, and behaviour is engine code (`docs/architecture.md`, "Imagination: specs, not
assets"; `boundaries.md` §2.1). That is the split every engine that sells assets keeps between the simulation's
representation and the drawn one. Unreal's physics asset is capsules authored apart from the mesh. Dwarf Fortress's
creatures are data body plans whose damage resolves against tissue layers. A seller's mesh must never decide who is
hit, or every server's balance becomes whatever the art happens to be.

**What exists to build on:**
- Content identity is a reviewed contract (`ip_and_licensing.md` §6): `SpecId` by content alone, a provenance and
  licence record per placement, material ids that are not a creator namespace, never a percept. It is not built.
- Content can never set a physical property (`boundaries.md` §8.2).
- No game callable runs inside `Simulation.step`; a new mechanism is engine code (`boundaries.md` §2.1).
- The wire ignores unknown optional channels and tables, and adding one bumps only the registry version
  (`client_rendering.md` §4.1).
- The body standard: the part-level body spec is the base and a skeleton one view of it (BS1–BS6, O91–O96,
  `docs/plans/body_standard_note.md` §5).

**Where it is weak, ranked by cost of waiting:**
1. **Persisted identity.** An object is a region: a name, an id and its cells. It has no spec reference, parts,
   owner, licence, version or tags in `src/`. `SPEC_KEYS` is `{name, primitives}` (`imagination.py`). Archetypes and
   items are 1-based indices into `welcome`'s lists (`client_rendering.md` §4.1). The flexibility review already found
   that the expensive doors are saves and logs, not the wire (`reviews/flexibility/contracts.md`, finding 1). Save v0
   (step 9) is the deadline.
2. **No home for an artist's product.** "Visuals come from snapshot channels, not art" (CLAUDE.md, client
   standards). The client is one cell raymarch shader coloured by material, actors are capsules, and nothing anywhere
   holds a mesh, texture or sound.
3. **Behaviour is closed.** A battery, a lock, a sensor or a trigger each needs a field, a law, an act and a
   perception row: core PRs with closed-form tests. Locks aren't designed (`kinematics.md` §1.3).
4. **No place context.** The generator gets no district, era, faction or lore. Specs carry no description, category
   or tag, and the generator's one-sentence `intent` is dropped before placement (`spikes/specgen/arms.yaml`,
   `drop_before_place`). Zones and districts have no style, era or faction attribute anywhere.
5. **Thin things don't exist physically.** Features under 0.4 m are aliased away until sub-cell solids land: a
   table's 0.04 m top vanishes at 0.2 m and 0.1 m
   (`docs/known_gaps/place-accepts-an-object-that-loses-most-of-its-geometry-or.md`). Most props a seller makes hit
   this first. `subcell_solids.md` S1 is the fix, with its own regime differences (§2.3).

## 2. Proposals

### CC1. Every asset has three layers, and only the first two are world state

| Layer | Who reads it | Owner, or where it would live |
|---|---|---|
| **Physical spec**: geometry and materials | the simulation | `ip_and_licensing.md` §6 and `subcell_solids.md` §11.2, as today |
| **Perceivable attributes**: closed vocabularies, such as colour class, coverage and pattern for appearance; insulation and coverage only where an engine law reads them | NPCs through SEM, and the client | body-instance or object data through a loader; the vocabulary in `sem_stimuli.md`, the physical parts in the law's own section |
| **Decoration**: mesh, texture, sound | the client only | a new optional render pass (`client_rendering.md`), held to the physical body's bounds within a declared distance |

This keeps BS3 (appearance is world state NPCs can perceive) and the rule that players see nothing NPCs can't
sense, while giving artists a product. Decoration never shows state: a cracked wall under a seller's skin still
shows its crack channel (CLAUDE.md, "never by colour alone"). It needs the CLAUDE.md rule reworded (Q1).

### CC2. Namespaced ids for every content vocabulary, not only materials

`ip_and_licensing.md` §6 item 5 gives third-party materials string ids mapped to per-world indices. Proposed: the
same rule for every content vocabulary a save or log persists (archetypes, items, recipes, object kinds, appearance
vocabularies, materials): a `namespace:name` id, first-party content in one reserved namespace, and the save's
header carrying the name dictionary, so a per-world index never outlives its world. The wire keeps compact indices,
since server and client ship from one commit. Prior art: Minecraft's `namespace:path` registries; without a
namespace two creators' `steel_door` collide. Owner: save v0's design (step 9), and an amendment of §6 item 5 by its
owner. Trigger: before save v0 freezes.

### CC3. A metadata sidecar, outside the id

A spec gains a sidecar: a description (keeping the generator's `intent` sentence), a category from a closed
vocabulary (stage 1b's part `function` list is a start, `spikes/specgen1b/instrument.yaml`), and tags from closed
vocabularies (era, faction, style). It is not hashed into `SpecId`, so retagging never changes identity, and it is
never a percept (§6 item 6 stands). Search starts as filters over closed tags; free text and embeddings come later,
in the host. Owner: spec v1 (6.0b, `fire_solid.md` §5.2), the next spec format bump. Trigger: 6.0b's design.

### CC4. An asset reference on the wire is an optional table, and a fetch slot stays open

Decoration refs reach the client as an optional table, a compact id to a content digest, sent in `welcome` like the
recipe map. Under §4.1's rule that is a registry bump, not a protocol bump, so it doesn't need to land before
protocol v0. A versioned, optional fetch slot is reserved and not filled: whether a guest without an asset downloads
it from the host or must own a licensed copy is open (Q4). Bytes a stranger's host serves are untrusted input to the
guest's client: a new gate with its own row in `boundaries.md` §5.3 and a Trust-boundary review (the remote-play
session's flag), and Phase 9's bandwidth item budgets the transfer. Owner: `client_rendering.md` §4.1 when built;
Phase 9 (O155, on `phase1/remote-client`, unmerged) for serving.

### CC5. Bodies: the part spec simulates, an armature draws, and fit is to the canonical body

This extends BS1 and does not reopen it.
- **The simulation body stays the part-level spec:** parts with volumes in metres, site sets, a small posture
  vocabulary (BS1, R3). A jointed skeleton adds nothing to Maxim's mechanisms (R2). Dwarf Fortress is the
  precedent: body plans with tissue layers as data, and damage resolved against them.
- **A canonical armature is derived from the spec for drawing,** with a small required core and named optional
  bones, written once so no consumer quietly widens it. Prior art: VRM 1.0 requires 15 humanoid bones
  (`https://vrm.dev/en/vrm1/humanoid`), and VRChat and Cluster each made more mandatory.
- **Animation is retargeted through named chains,** as Unreal's IK Retargeter does, never by bone-name matching,
  which breaks once proportions differ. Non-human bodies (slice 2's rack, a drone) are their own part specs, not a
  humanoid with fallbacks.
- **Garments and cyberware fit the canonical body,** through an inner and outer shell (Roblox's layered-clothing
  cages), never a seller's body. Second Life fitted clothes to third-party mesh bodies, and now clothes for one
  brand seldom fit another.
- **Cyberware's capability is data on engine affordances,** as the torch's physics is the item's
  (`tile_and_client.md` §3.2); a new capability is engine code (`boundaries.md` §2.1).
- **The user's coarseness is client level of detail only.** It never moves a site, exposure or reach (world_model
  D20), and a bulky outfit changes collision only through its physical spec.
- **Name.** Call it the armature, never a rig: "rig" already means a rendering tier (`protocol/tiers.py`) and, in
  older text, a test grid.

Owner: step 5b's design for the spec's armature hook and the fit volume as body contract; step 8 for the drawn
figure. Trigger: 5b's design session, as an input beside BS1–BS6.

### CC6. Creators compose engine mechanisms; they never ship code

What a creator's world can do grows with a catalogue of engine mechanisms, each verified once the usual way (a
charge store, a latch, a switch, an emitter, a detector, a trigger volume). Creators compose and tune them in data,
through gates. An objective is a constraint over world state that the world checks, like Skyrim's Radiant aliases
filled from typed conditions, not a script. Creator code is declined. Garry's Mod's workshop shows the end state:
in 2022 a popular addon was altered to push a jump-scare to everyone who had it installed. Here code would also break
determinism and the verification rule; `ip_and_licensing.md` §4 already rates store-hosted code "avoid unless it is
the product", and B39 says untrusted code needs a capability boundary. Owner: a mechanism-catalogue design. Trigger:
slice 2's verdict, beside Phase 5's design (Q3).

### CC7. Place context is typed world data, checked by the world, and the generator retrieves before it invents

- **Context as data.** A zone or district carries closed vocabularies: era, faction, style tags, a material
  palette, allowed categories. These are game data in `content/`, read through a gate. Dwarf Fortress's entity raws
  and Caves of Qud's culture-first ruins are the pattern: culture first, artefacts derived from it.
- **Checked, not only prompted.** Stage 2 (`imagination.judge`) gains deterministic refusals such as "material not
  in this zone's palette". Because a verdict then reads context, the context joins the world's identity
  (`simcore.core.inputs`), or a replay could flip a verdict. The prompt carries the same context, but a prompt is a
  suggestion and the judge is the guarantee.
- **Retrieve first.** The host searches the catalogue by tags and offers a variant of an existing asset before
  generating from scratch: one base asset with named faction or era variants, the way USD's variant sets work.
  Retrieval, embeddings and the LLM live in the host. Only the chosen spec, with the context and retrieval results
  it was chosen from, enters the log (O57's rule that replay never re-runs the generator).

Owner: Phase 6's design and `generation_harness.md`. Trigger: Phase 6's design; the zone vocabulary with zones'
first design.

### CC8. Asset packs are data only, read by our importer, never by Godot's loader

Godot's `.tres`, `.tscn`, `.res` and `.pck` files can bind scripts that run on load; the project's own
`client/game/palette.tres` binds one. An oss-security post of 2026-10-26 also reports code execution through a `.po`
file's Plural-Forms header in Godot 4.1.0 to 4.7.2, unpatched when posted
(`https://openwall.com/lists/oss-security/2026/10/26/19`). The client loads no outside file today, so nothing is
exposed now.

A pack is:
- a versioned closed-schema manifest;
- geometry as specs the server validates and voxelizes;
- decoration as glTF and PNG bytes our own importer turns into `ArrayMesh` and `ImageTexture`, under size budgets;
- no shader and no script.

Each item is content-addressed, creator-signed, with a store-signed licence grant (`ip_and_licensing.md` §4), and a
B8 manifest row. Owner: the importer gate's design, with a §5.3 row. Trigger: the first non-first-party asset, never
before Phase 8's decision.

## 3. What this does not change

The verification rule and D20; content never sets physics (§8.2); no game callable in the step (§2.1); `SpecId`
never a percept (§6 item 6); the marketplace waits for Phase 8's decision (`docs/roadmap.md`). CC2 and CC3 are the
only items to settle before a freeze; the rest wait for their triggers.

## 4. Unchecked, to measure where built

- Whether a decoration bound (CC1) catches the misleading cases: a garment drawn larger than its coverage, a prop
  drawn over a hole. It is measured in the render pass's goldens.
- Whether closed tag vocabularies are rich enough for search before free text is needed. A test, at the first
  catalogue of more than one creator.
- What the retrieval-first path (CC7) costs against generation, in the generation harness.

## 5. What it may need from Maxim

Nothing new. Perceivable appearance runs through the person re-identification draft
(`docs/maxim_upstream/person_reid_DRAFT.md` on `phase1/slice2-design`), which already lists clothing colour among a
body's perceivable features. Searched Maxim for asset, marketplace and skeleton terms: not done for this note. The
Bio-faithful lens checks it in review.

## 6. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Reword CLAUDE.md's "Visuals come from snapshot channels, not art"? | Yes, to "State comes from snapshot channels; decoration may draw over it and never contradicts it" (CC1), when the first decoration pass is designed |
| Q2 | Purchased appearance under BS3 | Perceivable attributes declared in closed vocabularies; decoration bounded by them (CC1) |
| Q3 | Creator behaviour | Composition of engine mechanisms only; no creator code (CC6) |
| Q4 | A guest who lacks a host's asset | Open: download it, or own a licensed copy. Reserve the fetch slot only (CC4) |
| Q5 | Retrieve before generating | Yes, in Phase 6's design (CC7) |
| Q6 | Namespaced ids | Every persisted content vocabulary, in save v0 (CC2) |
