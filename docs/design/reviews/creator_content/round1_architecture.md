# Round 1, Architecture lens: `docs/plans/creator_content_note.md`

Reviewed: `git diff 19688e1 e6a0dbc` (the note, the two roadmap pointers, the review README), read against CLAUDE.md,
`docs/code_review.md`, `docs/architecture.md`, `boundaries.md` §2.1, §5.3, §6.2–§6.3, §8.2, `ip_and_licensing.md`
§4, §6, §7, `ip_marketplace.md`, `sim_core.md` §5.1, `world_model.md` §8, `client_rendering.md` §4.1,
`subcell_solids.md` §11.2, `fire_solid.md` §5.2, `generation_harness.md` §5.3, `body_standard_note.md` §5,
`reviews/flexibility/contracts.md`, `checklists.md` "Step 9", the roadmap's Phases 1, 5, 6, 8 and (peer branch
`phase1/remote-client`) Phase 9, and the code: `simcore/core/imagination.py`, `inputs.py`, `fields.py`, `grid.py`.
All findings `open`; fixes unverified unless marked.

**Overall.** The note's direction (simulate specs, draw decoration, compose engine mechanisms, no creator code) is
sound and its layering is mostly right: retrieval and LLMs in the host, the judge in the core reading documents, the
importer as a gate. Its weakness is the one the owner asked about: several proposals name an owner that is not the
section that owns the contract, two triggers are already late, one claim ("what this does not change: the
verification rule") is not shown and is at risk, and the note presents a reversal of `architecture.md` as an
extension. It also leaves out four things that would hamstring creators: per-object permissions, asset upgrades and
takedown, where a placement's appearance lives, and how composed mechanisms couple.

## Findings

### A1. BLOCKER: creator tuning can break the verification rule, and §1 misstates §8.2

- **Where:** `creator_content_note.md::CC6` ("Creators compose and tune them in data, through gates"),
  `::§1 What exists` ("Content can never set a physical property"), `::§3` ("does not change: the verification rule").
- **Defect.** `boundaries.md` §8.2 does keep physical columns in the engine, but it puts calibrations that decide
  outcome classes (`fracture_energy_*`, `degrade_*`, combustion tuning) in content, and holds them to the resolution
  gate: "the game's gate runs `engine.verify`'s cross-tier suite over its own content tables". That gate runs in this
  repo's CI. A creator's world has no CI. CC6 lets creators tune mechanisms in data, and nothing in the note says a
  tuned value must stay where the mechanism's verification holds.
- **Failure scenario.** A creator tunes a latch's trigger temperature, or a material calibration, to a value inside
  the band where the 0.2 m and 0.1 m grids disagree. The laptop host and the rig host now get different outcome
  classes (a door that opens on one and not the other) on one world. That is exactly what world_model D20 and the
  verification rule forbid, and it would be invisible because the cross-tier suite never ran on that world's tables.
  §3 then asserts the rule is unchanged, which is false as written.
- **Fix (unverified).** CC6 states that every tunable is a range its mechanism's verification covers, refused
  outside, never clamped; and that a creator world's content tables pass §8.2's resolution gate before they load,
  where that gate runs (at publish, by the store, or by the host at load) being an open question for the owner (a
  Q7). §1 quotes §8.2 accurately: content cannot set physical columns, and the calibrations it can set are gated.

### A2. SHOULD-FIX: CC1 reverses `architecture.md`, and the note presents it as an extension

- **Where:** `::CC1`, `::§1` ("The base bet is right"), `::§6 Q1`.
- **Defect.** `architecture.md` "Imagination: specs, not assets" states the plan for every asset type: a validated
  spec, then the asset derived deterministically (Look from the material table and cell state; Sound synthesized from
  material properties). The roadmap's Phase 6 repeats it ("Assets are derived deterministically from specs ...
  Image-model art is cached decoration only"), and so does `imagination.py`'s module docstring. CC1's seller mesh,
  texture and sound are not derived from the spec. That is a reversal of a stated architecture decision, which
  CLAUDE.md requires to be reviewed on a design before code. Q1 only offers to reword CLAUDE.md's client line.
- **Failure scenario.** The owner rules Q1 "yes"; CLAUDE.md is reworded; `architecture.md`, the Phase 6 bullet and the
  docstring still say assets are derived. The decoration pass's designer gets two contradictory owners, and the
  "one owner per contract" lint cannot see prose (B36).
- **Fix (unverified).** Say "reverses" in CC1, and have Q1 name every place the decision is stated
  (`architecture.md`'s table as its owner; the Phase 6 bullet and the docstring linking it), changed together when the
  decoration design lands.

### A3. SHOULD-FIX: CC1 lets declared data set insulation, a physical property

- **Where:** `::CC1` table, row "Perceivable attributes": "insulation and coverage only where an engine law reads
  them", owner "body-instance or object data through a loader".
- **Defect.** Insulation that a law reads is physics. Declaring it in a body-instance or object file is content
  setting a physical property, which §8.2 refuses, and it skips the closed-form and cross-grid tests every physics
  parameter needs.
- **Failure scenario.** A seller's jacket declares `insulation: high`; the skin law reads it; a burn that should
  injure does not. The value came from a data file nobody verified, and on another server the same jacket file says
  something else.
- **Fix (unverified).** Anything a law reads comes from layer 1, the physical spec (material and thickness of the
  garment's parts); layer 2 holds only perception vocabularies (colour class, pattern, visible coverage). Coverage
  that a law reads is geometry, so it is layer 1 too.

### A4. SHOULD-FIX: no owner for the per-placement appearance binding

- **Where:** `::CC1`, `::CC4`.
- **Defect.** Which body or object wears which decoration, and which perceivable attributes it carries, is per
  placement. It must be persisted (a save), replicated (every client draws the same skin) and, for layer 2, perceived
  by NPCs, so it changes behaviour and must be digested and replayable. The note names an owner for the vocabulary
  (`sem_stimuli.md`) and for the wire table (§4.1), but not for the binding itself. For imagined or placed objects
  there is no "loader": they arrive through `imagine`.
- **Failure scenario.** The binding is built as host-side state "because decoration isn't world state". A save
  restores the world without it; every NPC's colour percept of the player changes on load; a replay diverges from
  the live run at the first percept, and the tick digest does not catch it because the field is undeclared.
- **Fix (unverified).** Place it explicitly: perceivable attributes in the spec (hashed) or in `ip_and_licensing.md`
  §6 item 4's per-region record (digested, saved, declared writers), and the body instance's in step 5b's body
  contract; the decoration reference hangs off that record and is the only part that is client-only.

### A5. SHOULD-FIX: CC2's trigger is too late for materials, and it restates step 9's checklist

- **Where:** `::CC2` ("Trigger: before save v0 freezes"), `::§3`.
- **Defect.** Materials are referenced by name in specs (`imagination.py`), those names are hashed into `SpecId`
  (§6 item 1: every key the reader accepts), `imagine` logs its typed spec since 6c, and the content store step
  persists spec rows as checkpointed, digested state before step 7, well before step 9. Namespacing materials after
  that either changes every `SpecId` (refused across versions by item 1) or creates two spellings of one material.
  Separately, "the save's header carrying the name dictionary" is already `checklists.md` "Step 9", "Names, not
  positions"; CC2 restates it without linking it.
- **Failure scenario.** Save v0's design adopts `overdrive:steel`; every committed 6c log and content-store fixture
  holds `steel`; the spec reader now refuses or remaps them, and every `SpecId` in committed fixtures moves.
- **Fix (unverified).** Settle, before the content store step, that an unqualified name denotes the reserved
  first-party namespace in every persisted form (so nothing already written moves), and amend §6 item 5 then. Link
  the step 9 checklist line as the save half instead of restating it.

### A6. SHOULD-FIX: "materials" as a creator vocabulary has no defined meaning under §8.2

- **Where:** `::CC2` (materials in the namespaced list), `ip_and_licensing.md` §6 item 5 as cited.
- **Defect.** If content can never set a physical column, a third-party material can only be an alias of an engine
  material, perhaps with gated calibrations. The note namespaces it as though creators ship materials.
- **Failure scenario.** A creator publishes `acme:carbon_weave` with its own conductivity; the merge refuses the
  physical keys (correctly), and the creator has a namespaced id that names nothing new. Or the importer is written to
  accept them, and §8.2 is broken.
- **Fix (unverified).** One sentence: a creator material is an engine material plus content calibrations under A1's
  gate, or it is refused; new physical materials are engine PRs.

### A7. SHOULD-FIX: CC3 names the wrong owner, a passed trigger, and an overstated urgency

- **Where:** `::CC3` ("Owner: spec v1 (6.0b, `fire_solid.md` §5.2) ... Trigger: 6.0b's design"), `::§3`.
- **Defect.** Spec v1's format is owned by `subcell_solids.md` §11.2 ("settled in S0", merged); `fire_solid.md` §5.2
  owns the fuel half. 6.0b's design is merged; what remains is its build. And a sidecar inside the spec contradicts
  §6 item 1 ("every key the spec reader accepts") and item 3 (unknown keys refused) unless both are amended. If the
  sidecar is instead a separate record keyed by `SpecId`, it touches no spec format, needs no freeze, and §3's claim
  that CC3 must settle before a freeze is false. The `intent` sentence has a home already: the generation record
  (`generation_harness.md` §5.3).
- **Failure scenario.** 6.0b builds spec v1 as `subcell_solids` §11.2 specifies; the third planning session schedules
  CC3 "at 6.0b's design", finds it already merged, and either bumps the spec format a second time or folds an
  unhashed key into a reader whose contract is that every accepted key is hashed.
- **Fix (unverified).** Make the sidecar a separate record keyed by `SpecId`, outside the spec format; owners
  `ip_and_licensing.md` §6 (store) and Phase 6's design (vocabularies); drop CC3 from §3's freeze list, or, if the
  author wants it in the spec, name §11.2 and §6 items 1 and 3 as the sections amended, before 6.0b's build.

### A8. SHOULD-FIX: CC7's judge would gate on creator-declared, unhashed tags

- **Where:** `::CC7` ("allowed categories" in zone context, deterministic refusals in `judge`) with `::CC3`.
- **Defect.** Category is self-declared by the creator in an unhashed sidecar. A stage-2 refusal that reads it is
  spoofable, and a verdict that reads it makes the sidecar a Simulation input, so it must be digested and logged:
  "retagging never changes identity" then holds for `SpecId` but not for the world.
- **Failure scenario.** A zone allows `decor` only; a creator tags a fuel-packed spec `decor`; the judge accepts it,
  and it burns. Or a creator retags between a live run and its replay, and the verdict flips.
- **Fix (unverified).** The judge reads only what it can derive from the physical spec and zone data (materials,
  extent, mass, roles). Tag filters stay in the host's retrieval, advisory.

### A9. SHOULD-FIX: CC7 puts non-inputs in the world log and cites a module instead of the owner sections

- **Where:** `::CC7` ("Only the chosen spec, with the context and retrieval results it was chosen from, enters the
  log"; "joins the world's identity (`simcore.core.inputs`)"; "Owner: Phase 6's design and `generation_harness.md`").
- **Defect.** `boundaries.md` §6.2: the log holds every input to the `Simulation`; retrieval results are not one
  (the spec is), and replay calls nothing live. O57 says a Phase 6 design that changes `imagine`'s payload amends
  §2.2 and §6.2. What a log header names is §6.3's. The owner list omits all three, and cites a module.
- **Failure scenario.** Phase 6's design, following the note, adds retrieval results to the intent record without
  amending §6.2; the log grows host-side data the Simulation never reads, its digest now covers catalogue state, and
  a catalogue change makes old logs fail their header check for no physical reason.
- **Fix (unverified).** Zone context joins via `WorldDocuments` and §6.3's header (owner named); retrieval provenance
  goes in the generation record or §6 item 2's provenance record (parent spec ids). Name §6.2 and O57 as amended by
  Phase 6's design.

### A10. SHOULD-FIX: CC6 doesn't place composition or objectives against `sim_core.md` §5.1

- **Where:** `::CC6`.
- **Defect.** Wiring a trigger to a latch to a door is coupling between mechanisms. §5.1 allows laws to couple only
  through declared fields with ordered writers and one resolver per input kind. The note doesn't say what a
  composed connection is (a declared signal field? its writers? its evaluation order within a tick?). An objective
  "the world checks" is either an observer over published frames or a law; its consequences (a reward, an opened
  door) are either logged records or field writes. Unplaced, "compose in data" becomes an untyped scripting language
  in YAML: triggers, latches and switches are already a state machine. Verifying each mechanism once also doesn't
  verify a composition (a feedback loop through a heat emitter and a thermal detector can oscillate at the substep).
- **Failure scenario.** Two latches wired in a cycle resolve in dictionary order; the order differs between a
  creator's edit and a reload; a door's state differs on replay.
- **Fix (unverified).** CC6 names §5.1 as an owner: a composed connection is a declared field with ordered writers;
  objectives are observers over published frames, and their consequences are host-issued logged records; and the
  catalogue design states what verification a composition needs (at least bounded gain or a cycle refusal).

### A11. SHOULD-FIX: missing, per-object ownership and permissions

- **Where:** the note as a whole (`::§2`).
- **Defect.** In a world strangers join (Phase 9, O155), a player's placed, purchased asset needs a rule for who may
  strike, douse, move, imagine over or destroy it. `boundaries.md` §5.3 authorizes per kind and budget only;
  `imagination.Imagine` already lists "ownership" among what stage 2 judges, with no contract behind it. And there is
  an honest limit the note should state: permissions can gate intents at stage 2, never physics. A fire a guest
  lights on public ground spreads into a protected build.
- **Failure scenario.** Phase 9 opens public servers; griefers destroy creators' builds with ordinary `strike`s, and
  the fix is bolted onto the applier per kind (a band-aid repeated at each call site).
- **Fix (unverified).** A CC9 or Q7: per-placement permissions as world state read at stage 2, owner
  `boundaries.md` §6.1's authority table plus Phase 9's design; creator identity across worlds waits for
  `ip_and_licensing.md` §7's persistent identity (the provenance `creator` is a per-world `body_key`).

### A12. SHOULD-FIX: missing, asset upgrades and takedown

- **Where:** `::§2`, `::§3`.
- **Defect.** A creator will ship version 2 of an asset. Under §6 item 1 that is a new `SpecId`; placed copies keep
  the old spec (saves embed placed specs, world_model §8); lineage has a slot (§6 item 2's parent spec ids, empty in
  v0). Decoration updates are different: a new mesh under an old placement changes what players see, and a changed
  layer-2 attribute changes what NPCs remember perceiving. Takedown versus replay is an open question owned by
  `ip_and_licensing.md` §7 and `ip_marketplace.md` (item 3, "revocation reaches memory"). The note mentions none of
  this, yet "versioning and upgrade" and "takedown" are what decide whether creators can maintain products at all.
- **Fix (unverified).** One paragraph: physical upgrades are new ids with lineage (link §6 item 2); decoration
  updates may never change layer 2; takedown links §7 and stays open.

### A13. SHOULD-FIX: §5 claims "Nothing new" from Maxim without the search CLAUDE.md requires

- **Where:** `::§5`.
- **Defect.** "Searched Maxim for asset, marketplace and skeleton terms: not done for this note", yet the section
  concludes Maxim needs nothing new. CC1's perceivable vocabularies and CC5's armature touch SEM rows. CLAUDE.md
  ("Search Maxim before proposing") requires the search or an explicit "not claimed". Two lenses finding this is
  signal; Bio-faithful owns it.
- **Fix (verified by reading the rule).** Either search Maxim `origin/main` and cite it, or say "not assessed".

### A14. NIT: composite and articulated objects are not addressed

- **Where:** `::§2`. Creators' doors, drawers and vehicles have moving parts; the note treats parts only for bodies
  (CC5). Owner: `kinematics.md` K2 (poses with rotation). Trigger: K2's design. A line naming it suffices.

### A15. NIT: CC4 extends §4.1's bump rule to `welcome` without §4.1 saying so

- **Where:** `::CC4` ("Under §4.1's rule that is a registry bump, not a protocol bump").
- **Defect.** §4.1's optional-ignored rule is stated for cell-frame channels, tables and grids. A new `welcome` key
  is not covered; whether the client ignores unknown `welcome` keys is not stated there. Wire integrity should check
  the client's reader. Unverified.

### A16. NIT: the zone context's owner list omits the scene format

- **Where:** `::CC7`. Zones live in the scene, whose format is `tile_and_client.md` §1.3's; zone attributes amend it.

### A17. NIT: the roadmap pointer makes the note's §6 the rulings' owner

- **Where:** `docs/roadmap.md` (Phase 1 table preamble): "the owner's rulings are its §6".
- **Defect.** The body standard's precedent records rulings in its note and files them as O-records
  (`decisions/npcs_and_sem/`). Say the same here, so decision ids have one home.

### A18. NIT: the budget leaves no room for folds

- **Where:** the note, 2,370 of 2,500 words; A2 to A12 add text. CC5's and CC6's prior art are the natural cuts.

## What was checked and found sound

- **Layers.** Retrieval, embeddings and the LLM in the host (CC7); the judge's context as a core document, reached
  through `WorldDocuments` (`inputs.py` exists and is the right mechanism); the importer as a gate with a §5.3 row
  (CC8); the fetch slot in the host and Phase 9 (CC4). No proposal puts IO in the core or an upward import.
- **One-way flow.** Decoration never writes world state; CC5 keeps coarseness as client level of detail (D20) and
  collision through the physical spec. No proposal has an input writing an outcome, apart from A3 and A10.
- **CC5's owners and trigger** (5b's design, running now; step 8 for drawing) are real and correctly ordered; it
  extends BS1 without reopening it. The "armature, not rig" naming is right.
- **CC8** is correctly scoped; **no creator code (CC6, Q3)** agrees with `boundaries.md` §2.1 and
  `ip_and_licensing.md` §4, and I agree with it. `region_id` is built (`fields.py`), as the note says. The Phase 8
  roadmap pointer links rather than restates.

## Summary

1 BLOCKER, 12 SHOULD-FIX, 5 NIT.
