# Creator content: how the world is abstracted so others can build in it

**What this is.** An input for the third planning session (`docs/roadmap.md`) and the designs it names. It proposes; it is no contract. Each proposal reaches a contract only through the owner section
it names and that section's review. The owner's questions are §6; the rulings are filed as decisions. Written
2026-12-11 at the owner's ask; round 1's findings (`reviews/creator_content/round1_*.md`, cited by id) are folded.

**The owner's idea (2026-12-11, paraphrased).** A marketplace where artists sell assets and players build their own
server worlds; build now so any kind of asset fits and gameplay stays dynamic. Every body a detailed stick figure the
simulation knows, drawn at a coarseness the user picks, with assets laid over it. Assets searchable, and imagined
objects consistent with their place and time.

**Checked** by five readers and round 1's seven lenses, at Overdrive `19688e1` and Maxim `b96c6bc09`.

## 1. What exists, and the verdict

**The base bet is right.** The world simulates specs, the client draws simulation state, and a new mechanism is
engine code (`architecture.md`, "Imagination: specs, not assets"; `boundaries.md` §2.1). A seller's mesh must never decide
who is hit, as Unreal's physics asset and Dwarf Fortress's body plans keep the simulated body apart from the drawn.

**To build on:**
- Content identity is a reviewed contract (`ip_and_licensing.md` §6). Its closed spec reader is built
  (`imagination.SPEC_KEYS`); `SpecId`, the store and provenance are not.
- `boundaries.md` §8.2 splits material data: physical columns are engine-only; outcome-deciding calibrations are game
  content held by the game's own cross-tier gate; `color_rgb` is presentation.
- The client already composites a mesh pass with the cell raymarch: fuel objects (`client_objects.md`). The shipped
  scene draws no actors; capsules exist only in the test stage.
- The body standard: the part-level spec is the base, a skeleton one view of it (BS1–BS6, O91–O96).

**Where it is weak, by cost of waiting:**
1. **Persisted names.** First-party names are already in frozen formats: the v0 intent log's `imagine` records name
   materials, and material names are hashed into `SpecId` (W2, A5). Save v0 (step 9) is the next freeze; its
   "Names, not positions" item (`checklists.md`, step 9) is the start.
2. **No home for an artist's product.** "Visuals come from snapshot channels, not art" (CLAUDE.md) and
   `architecture.md`'s table, Phase 6's roadmap bullet and `imagination.py`'s docstring all say geometry and look are
   derived from specs (A2).
3. **Behaviour is closed.** A battery, lock, sensor or trigger is a field, a law, an act and a perception row, each a
   core PR; locks aren't designed (`kinematics.md` §1.3).
4. **No place context.** The generator gets no district, era, faction or lore; specs carry no description or tag;
   the generator's `intent` sentence is dropped (`spikes/specgen/arms.yaml`). No zone carries style or era.
5. **Thin things.** A feature under two cells of the grid is lost: a table's 0.04 m top vanishes at 0.2 m and 0.1 m
   (`docs/known_gaps/place-accepts-an-object-that-loses-most-of-its-geometry-or.md`); `subcell_solids.md` S1 fixes it.

## 2. Proposals

### CC1. An asset is a physical spec plus decoration, and decoration is a player-side divergence with limits

- **The physical spec** is everything the world reads, laws and NPCs alike: geometry, materials and, where a law
  reads it, insulation or coverage. Nothing a law or a receptor reads is a creator-declared label (A3, BF4).
- **Appearance NPCs perceive is a physical read-out, never a vocabulary.** A colour class handed to SEM reads "red"
  in a dark, smoky stall (BF1; lesson 24, `sem_stimuli.md` §7.4). Real perceived appearance needs optical properties
  in the spec and a sight row; that crosses §8.2's split (Q2).
- **Decoration** (mesh, texture, sound) is drawn by the client only. Players see what NPCs can't, so it is BS3's
  divergence, named, not "kept" (CR-S4, BF2). Its limits, to be guarded where it is built:
  - state cues draw after decoration, and decoration has no emissive channel (CR-B1, N3);
  - on cells, a surface term inside the raymarch; on bodies and objects, a depth-composited pass like the fuel
    pass (CR-S1);
  - clipped per fragment to the physical surface within an engine constant in metres, with a coverage floor, so a
    shrunk or invisible skin fails too (CR-S2);
  - checked at import against the never-by-colour-alone and tier limits, with adversarial fixtures (CR-S3);
  - picking reads physical state only (CR-N4); lighting uses the cell shader's includes (CR-N3).
- **The per-placement binding** (which body or object wears which decoration) is declared, saved world state with
  an owner section, never perceived (A4).

It reverses "specs, not assets" for look and sound (Q1). Owner: a decoration-pass design in `client_rendering.md`.
Trigger: Q1's ruling, after Phase 8's decision.

### CC2. Every persisted content name is namespaced, as a structured pair

- **Form:** `{namespace, name}`, never `namespace:name`, which `identity_key` (O40, Maxim's stream seeds) and
  `WireName` (O63) refuse (W1, D4). First-party content keeps its bare names as the implicit first-party namespace,
  so the v0 log, its golden and every `SpecId` stay valid (W2).
- **Namespaces** are a closed ASCII charset bound to the creator's signing key, firing B38's look-alike trigger
  (S7).
- **Per-world indices** are assigned in sorted id order; a registration during play is a logged record; the
  name-to-digest dictionary sits in the log header's world part and save v0's header, and `welcome` carries the
  map (D5, D10, W9).
- **No third-party material** while §8.2 keeps physical columns engine-only (A6).

Owner: step 9's "Names, not positions" and `boundaries.md` §6.3, amending `ip_and_licensing.md` §6 item 5 through
its owner. Trigger: the content-store step, before step 7 (A5).

### CC3. Metadata is a separate record, never a spec key and never an input

A description (keeping the `intent` sentence), a category (stage 1b's `function` list,
`spikes/specgen1b/instrument.yaml`) and tags (era, faction, style) live in a record keyed by `SpecId`, outside the
spec reader, so §6 items 1 and 3 stand and retagging moves no id (X1, W3, A7). It is not world state: never in the
tick digest, never read by `judge`, never a percept, never prompt or NPC text outside O14's gates (A8, D3, S4,
BF7). Search starts as host-side filters over closed tags. No freeze waits on it. Owner: the catalogue's design.

### CC4. Assets on the wire, and both sides of the transfer, are a later design

`welcome` has no rule for an added field and §7.5 refuses the unknown, and frame tables carry no strings, so an
asset map is a protocol decision taken when built (X2, W5). Nothing is reserved now: a slot added later costs the
same (W6). Whether a guest downloads a host's asset or must own a licensed copy is open (Q4). Either way:
- host bytes are untrusted input to the guest, a new `boundaries.md` §5.3 row (the remote-play session's flag);
- guest requests are untrusted input to the host: fetch by advertised digest only, rate-limited, never a licensed
  asset to a guest without a grant (S1);
- no budget covers the transfer: Phase 9's bandwidth item covers frames only, an open item for its design (S1);
- file bytes need a named digest scheme, not c14n-1 or the tick digest's `raw-1`; the header's 64-entry `content`
  cap limits packs per world (W10).

Owner: Phase 9 (O155, on `phase1/remote-client`, unmerged) and `client_rendering.md` §4.1.

### CC5. Bodies: the part spec simulates, an armature draws, fit is to the canonical body

This extends BS1; it doesn't reopen it.
- The simulation body stays the part-level spec with sites and postures (BS1, R3); joints add nothing to Maxim's
  mechanisms (R2).
- A canonical armature is derived from the spec for drawing, with a small required core written once (VRM 1.0
  requires 15 bones; VRChat and Cluster each required more).
- Creator animations retarget through named chains, fitted once at import or spawn (CR-N2), and play only within
  the server's current posture, under CC1's bound (BF6, CR-S5).
- Garments and cyberware fit the canonical body's shells (Roblox's cages), never a seller's body.
- Cyberware is data on engine affordances (`tile_and_client.md` §3.2) and adds no sensor; a new sense is an engine
  stimulus row with a receptor (BF5).
- The user's coarseness is client detail only (D20); each level multiplies the golden matrix, and §6.3's tier
  agreement doesn't hold between a stick figure and a detailed mesh (CR-S5).
- "Armature", never "rig", which means a rendering tier.

Owner: step 5b's design (the armature hook, the fit shells as body contract), step 8 (the figure). Trigger: 5b's
design session, beside BS1–BS6.

### CC6. Creators compose engine mechanisms; they never ship code

- **Mechanisms are engine code,** each verified once: a charge store, a latch, a switch, a detector, a trigger
  volume. Creator code is declined (`ip_and_licensing.md` §4; B39).
- **Creator tuning is bounded by verification.** The game's cross-tier gate runs only in this repo's CI, so a value
  a creator tunes could sit in a band where grids disagree (A1). A mechanism ships with the parameter ranges its
  cross-tier tests cover with outcome margin; the host's loader refuses values outside them (S5, Q3).
- **Composition is placed in sim_core §5.1:** mechanisms couple only through declared fields; firing order is sorted
  by id; an objective is an observer over world state, never a writer (A10, D9).
- **Cost is bounded:** per-world counts, a per-tick budget, one tick per hop, an objective cadence (S6, B14).
- **Never a percept:** a detector or trigger reaches NPCs only through fields, never as a designer event (BF7,
  lesson 4).

Owner: a mechanism-catalogue design. Trigger: slice 2's verdict, beside Phase 5's design.

### CC7. Place context is one world document, checked by the world; the generator retrieves before it invents

- **Context** (era, faction, style tags, a material palette, allowed categories) is a world document read through a
  gate, in the world's `Identity`, stated once. Its scene or zone owner is `tile_and_client.md` §1.3 (A16). Adding
  an identity entry is a header version bump with a rule for old logs (O123; W7, D7). Context that changes in play
  is world state or a logged record.
- **Checked:** `judge` gains deterministic refusals over that document only, never over CC3's tags (A8). A prompt is
  a suggestion; the judge is the guarantee.
- **Retrieve first:** the host offers a variant of an existing asset before generating (USD's variant sets). Maxim's
  imagination already tries a cache and a tag-searched component index before designing (`imagination/trigger.py`,
  `embodiment/component_index.py`; BF8).
- **Replay:** the record carries the resolved spec inline, never a catalogue reference (D2). Retrieval results are
  not simulation input: they go to the response cache and the rerun manifest, never the world log (D1, A9; §6.2,
  O57). Parent spec ids need a record bump.
- **Never a percept:** zone tags reach NPCs neither as percepts nor as prompt text (BF7).

Owner: `boundaries.md` §6.2–§6.3, Phase 6's design, `generation_harness.md`. Trigger: Phase 6's design.

### CC8. Asset packs are data only, through a gate of ours

Godot's `.tres`, `.tscn`, `.res` and `.pck` bind scripts. An
oss-security post of 2026-10-26 reports code execution through a `.po` Plural-Forms header in Godot 4.1.0–4.7.2,
unpatched when posted (`https://openwall.com/lists/oss-security/2026/10/26/19`); the client reads only its token file
and the server's frames, through no resource or translation loader (X5, N1). The importer's design must meet:
- GLB only, every external `uri` refused, an empty base path: `GLTFDocument` with a base path reaches `ResourceLoader`
  (CR-S6, verified at `4.7.2-stable`);
- an allow-list of glTF extensions; meshes taken from `GLTFState`, never `generate_scene`; glTF materials dropped;
  no `Expression` or `bytes_to_var*` on pack bytes (CR-S6);
- budgets on decoded quantities before allocation: pixels from the PNG header, triangles, accessors, per-world totals
  (S2, `boundaries.md` §5.4);
- Godot's codecs still run on stranger bytes, so the design weighs transcoding in a Python gate (S3);
- a per-tier decoration budget counted at import with coefficients calibrated on reference hardware, and a crowd
  cap (CR-S7);
- creator-signed, content-addressed items with store-signed grants that name the holder, and key rotation and
  revocation stated (N4). Decoration gives every viewer a full copy (N4).

Owner: the importer gate's design, with a §5.3 row. Trigger: the first non-first-party asset.

### CC9. What a creator's world also needs

- **Ownership and permissions** per object on a server strangers join. Permissions gate intents, never physics:
  fire spreads into anyone's object (A11).
- **Versions and takedown:** a placed object is pinned by `SpecId`; an update is a new spec linked through §6 item 2's
  parent ids; a takedown against a recorded replay is `ip_and_licensing.md` §7's open question. A grant is checked
  once at the host's gate and its digest joins the world's identity, never rechecked live in replay (A12, D6).
- **Composite and articulated objects** are kinematics K2's (A14).

Owner: Phase 9's design for permissions; `ip_and_licensing.md` §7 for takedown.

## 3. What changes and what doesn't

**Changes, if Q1 and Q2 rule so:** the "specs, not assets" table for look and sound, CLAUDE.md's art line, Phase 6's
roadmap bullet, `imagination.py`'s docstring (A2), and BS3 (CR-S4). **Unchanged:** the verification rule and D20; §8.2's
split; no game callable in the step; `SpecId` never a percept; the marketplace waits for Phase 8. Settle before a
freeze: CC2, at the content-store step.

## 4. Unchecked, to measure where built

Whether CC1's clip catches misleading decoration (its goldens); whether closed tags suffice for search (the first
multi-creator catalogue); what retrieval-first costs (the generation harness).

## 5. What it needs from Maxim

Searched Maxim `origin/main` `b96c6bc09` (BF8): no asset, marketplace or body-schema system; "body schema" is only a
destination of the planned proprioceptive relay (`docs/plans/thalamic_relay.md`). Perceived appearance needs a sight
channel (M11) and recognition (OD-C16), and the person re-identification draft (`docs/maxim_upstream/
person_reid_DRAFT.md`) lists clothing colour among a body's features. Two pushback candidates for Phase 3, filed
when a design binds them: entity and tool names built from creator names steer action choice through the drive table
(`decisions/nac.py`; BF3, lesson 62), so NPCs bind engine kind names only; and Maxim's `cybernetic_arm.yaml` authors
scalar sensor values, including `proprioception` (BF5, BF10).

## 6. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Reverse "specs, not assets" for look and sound, so decoration exists? | Yes, as CC1's divergence; the CLAUDE.md wording is written by the decoration pass's design as testable clauses with guards (CR-B1), not now |
| Q2 | Perceived appearance (BF1, BF2) | Optical properties in the physical spec, sensed through a sight row, with decoration held to them where measurable; this amends §8.2 so content sets them within engine ranges. Otherwise NPCs perceive no appearance and BS3 is amended |
| Q3 | Creator tuning of mechanisms (A1) | Only within each mechanism's verified ranges, refused at the host's loader |
| Q4 | A guest who lacks a host's asset | Open: download it, or own a licensed copy |
| Q5 | Retrieve before generating | Yes, in Phase 6's design (CC7) |
| Q6 | Namespaced names | `{namespace, name}` for every persisted content vocabulary, first-party names bare (CC2) |
| Q7 | Lessons | Ids for two lessons (BF9): an appearance vocabulary is a label, and a creator's name steers Maxim's action choice |
