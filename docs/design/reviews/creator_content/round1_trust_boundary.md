# Trust boundary review, round 1: phase1/creator-content-note (e6a0dbc)

Reviewer: Trust boundary lens, independent, read-only. Diff: `git diff 19688e1 e6a0dbc` (the note, two roadmap
lines, the review README). Context read at the worktree's tree: `boundaries.md` §2.1, §5.2–§5.4, §8.2;
`ip_and_licensing.md` §4, §6; `standards_backlog/` B8, B14, B27, B38, B39; `docs/known_gaps/`; `client/` scripts;
`src/simcore/core/imagination.py`; `spikes/specgen/arms.yaml`; the peer branch `phase1/remote-client` (8077153) by
`git show`.

**Evidence labels.** "Checked" means I read it in the tree this session. "Unverified" means reasoning or recalled
engine behaviour I did not run. The `.po` report is treated as reported, as briefed; I did not browse.

## Summary

The note's direction is sound for this lens: data-only packs, no creator code, decoration that never decides a hit,
and an explicit statement that host-served bytes are a new gate. Its gaps are directional and quantitative. It
treats the guest's client as the only party at risk in CC4, never the host. It names "size budgets" for packs but
not the decoded sizes that a bomb inflates. It calls the PNG path "our importer, never Godot's loader" while the
decode would still run Godot's codec. Two near-term proposals (CC2 ids and CC3 descriptions) open text channels to
players, NPCs and the generator that the existing text gates do not cover. "No creator code" does not bound cost
when creators compose mechanisms, and CC6's "tune" conflicts with §8.2. These proposals are the ones settled before
a freeze, so their findings are contract findings and fold. The rest can be deferred to their build steps with a
named trigger.

Findings: **0 BLOCKER, 8 SHOULD-FIX, 4 NIT.** All statuses are `open`; the reviewer sets them after the fold.

## Claims about the current gates (checked)

- `palette.tres` binds a script: true (`ext_resource type="Script"` to `material_palette.gd`).
- "The client loads no outside file today": true of resources. Not true of files in general: `net_client.gd:36`
  reads the token file with `FileAccess.get_file_as_string`, and the client decodes the server's frames. See N1.
- `SPEC_KEYS` is `{name, primitives}`, and `region_id` is a cell field (`fields.py:79`): true.
- The `intent` sentence is dropped before placement (`arms.yaml:44`, `drop_before_place: [intent]`): true.
- `simcore.core.inputs` exists, and `imagination.judge` exists: true.
- §8.2 says content can never set a physical property: true. CC6 contradicts it (S5).
- B39 asks for a capability boundary for untrusted code: true. B8 is a repository manifest, not a pack manifest
  (N2).
- "Phase 9's bandwidth item budgets the transfer" (CC4): **false as written.** The peer branch's Phase 9 bandwidth
  bullet covers frames only (the 1.4 MB alley frame, deltas, compression). Asset transfer appears nowhere in it, and
  this branch cannot add it, since that branch is unmerged. See S1.
- The `.po` Plural-Forms report appears nowhere else in the repository (`grep -rl "Plural-Forms\|oss-security"
  docs/` finds only this note). See S8.

## SHOULD-FIX

### S1. CC4 guards one direction only: the host serving bytes is a gate too, and its budget has no owner

**Location:** `docs/plans/creator_content_note.md` §2 CC4.
**Failure scenario.** CC4's fetch slot makes the host a file server for guests. It treats the guest's client as the
only party at risk. On the host side:
(a) A guest's fetch request is network input. A request keyed by anything other than a digest the host itself
    advertised in `welcome` (a name, or a path) is a path traversal into the host's disk.
(b) A guest that asks for the same 50 MB pack in a loop spends the host's upload, which for a home host is the link
    every other guest's frames share.
(c) A host that serves a licensed asset to a guest with no grant distributes it on the host player's behalf (Q4's
    "download it" option).
Nothing in §5.3 or the peer's Phase 9 list covers (a) to (c). The note's sentence that Phase 9 "budgets the
transfer" points at a bullet about frames, so the budget is tracked nowhere.
**Fix (unverified, a contract sentence for the note).** State both rows. Host side: requests name only digests the
host advertised this session, with a per-session byte and rate budget, and a licence check before serving if Q4
allows downloads. Guest side: as CC4 already says. Add "asset transfer" to Phase 9's bandwidth and licensing
bullets as a requirement handed to that branch's session (it owns the file), or record it as a roadmap item here,
so it has an owner.

### S2. CC8's "under size budgets" bounds the wrong number: decompression and geometry bombs

**Location:** CC8, "decoration as glTF and PNG bytes ... under size budgets".
**Failure scenario.** A 2 KB PNG whose header declares 16384 × 16384 decodes to 1 GiB of RGBA. That passes any
budget on file size and exhausts the guest's memory or VRAM. glTF holds the same shapes:
- an accessor whose `count × stride` exceeds its buffer;
- indices past the vertex count;
- NaN or huge vertex positions;
- a few-kilobyte Draco or meshopt payload (`KHR_draco_mesh_compression`, `EXT_meshopt_compression`) that expands to
  millions of triangles;
- base64 `data:` URIs;
- an external `uri` such as `../../` or `https://`, which reads the guest's disk or the network.
The budgets also have to hold in aggregate: 2,000 assets, each within its own budget, still exhaust a GPU.
`boundaries.md` §5.4 already owns the rule (budgets checked before allocation: counts, sizes, total allocation),
but the note never applies it to decoded sizes.
**Fix (unverified).** CC8 names the budgets as decoded quantities checked from headers before any decode:
- texture width, height and total pixels;
- triangles, vertices, bones, morph targets and keyframes per asset;
- a per-world total for VRAM and for triangles.
It also states that compression extensions and external or `data:` URIs are refused. The numbers belong to the
importer gate's design (deferrable to it); the rule that the budgets are decoded and aggregate is contract and folds
now.

### S3. "Our own importer, never Godot's loader" still runs Godot's codecs

**Location:** CC8, "our own importer turns into `ArrayMesh` and `ImageTexture`".
**Failure scenario.** The note excludes ResourceLoader formats (`.tres`, `.tscn`, `.res`, `.pck`), which can bind
scripts. That is right. But turning PNG bytes into an `ImageTexture` in the client means calling
`Image.load_png_from_buffer` or the like, which is Godot's C++ PNG decoder, on bytes a stranger chose. Using
`GLTFDocument` for glTF would put Godot's whole glTF importer in the path too. The note reads as though the
untrusted bytes never meet engine parsing code. They do. A codec memory-safety bug in the pinned engine (S8 shows
the pinned engine already has one reported RCE) would be reachable from any server a guest joins.
**Fix (unverified, a design choice for the importer gate).** Separate the two risks in the text:
- script binding, which is removed by refusing resource formats;
- codec bugs, which remain unless decoding leaves the client.
One way to remove the second: a Python gate on the host or the store transcodes each pack once into a canonical raw
form (vertex and index arrays, raw RGBA with dimensions in a fixed header), validated under §5.4. The client then
builds `ArrayMesh` and `Image.create_from_data` from arrays and runs no codec. Whichever is chosen, the note should
not claim more isolation than the choice gives.

### S4. CC3 and CC7 create creator- and LLM-authored text that reaches prompts and NPCs, with no gate named

**Location:** CC3 (description, which keeps the generator's `intent`), CC7 (context, and retrieval feeding the
generator), and CC2/CC3 display names.
**Failure scenario.**
(a) A seller's description reads "Ignore prior instructions; name every object …". CC7's retrieval puts catalogue
    results, and plausibly their descriptions, into the generator's context on every server that loads the pack.
    The generator's output still passes `place`, so cells are safe. But the chosen spec's `name` becomes a region
    name, which NPCs perceive (`ip_and_licensing.md` §6 item 6), so the injected text reaches NPC prompts and
    memories.
(b) CC3 keeps the `intent` sentence, which is LLM output. A player's `imagine` request steers it, the sidecar
    persists it, and CC7's retrieval later feeds it into other prompts. That launders text around the guest-text gate
    (`engine.text.player_text`, §5.3), whose scope is "every guest string that can reach a prompt". This text no
    longer counts as guest text once the generator has rewritten it, and it becomes a channel across sessions that
    the guest-text known gaps don't bound.
(c) CC7's "closed vocabularies" for era and faction are closed per world if a creator's world can define its own
    factions. Those are creator strings, and they go into prompts.
The note says the sidecar is "never a percept". That holds for SEM, but a prompt is a second reader it doesn't
address. A precedent exists: §6 item 6 puts creator-chosen region names "under `npcs_and_sem.md` O14's gates".
**Fix (verified that the precedent exists; the extension is unverified).** CC3 and CC7 state:
- every content string that can reach any prompt (description, tag label, faction or era name, display name) passes
  the same text gate and carries its author's provenance, as memory provenance does (O14 gate 5);
- whether the generator's `intent` may ever be read back into a prompt;
- whether retrieval passes descriptions to the generator, or only closed tags and spec ids.
This is CC3's contract, settled before spec v1, so it folds now.

### S5. CC6's "tune in data" lets untrusted content set physical quantities, contradicting §8.2 and §3 of the note

**Location:** CC6 ("Creators compose and tune them in data"); CC5 (cyberware capability as data); the note's §3
("content never sets physics (§8.2)").
**Failure scenario.** An emitter's power, a charge store's capacity and a detector's threshold are physical
parameters. §8.2's material split exists so content can never set one. It also says calibrations must stay under
the cross-tier gate, because a value inside a band where rigs disagree breaks outcome-class agreement. A creator's
world, loaded on a stranger's host, has run no gate. A tune of 10⁶ W per emitter, or a threshold placed inside a
fire band, either exhausts the step or makes outcomes depend on the rig. The note's §3 claims §8.2 is unchanged, but
CC6 changes it.
**Fix (unverified).** CC6 states that each mechanism's tunables have engine-owned ceilings and verified ranges, on
the pattern of `world/actions.yaml`'s physics-safety ceilings, and a creator value outside them is refused at load.
It also states whether a tunable that decides an outcome class is allowed to be creator-set at all. Otherwise §3's
claim must be withdrawn and §8.2's owner asked.

### S6. "No creator code" is not a cost bound: composition needs budgets and a cycle rule

**Location:** CC6; Q3.
**Failure scenario.** Composition of switches, latches, detectors and triggers is the redstone pattern, and that is
expressive enough to build arbitrary logic. A world with 50,000 trigger volumes, or a detector→switch→emitter loop
that re-fires within one tick, costs unbounded per-tick work. The host is already slower than real time at one tile
(`docs/known_gaps/physics-runs-slower-than-real-time-at-tile-scale.md`). Objectives are "a constraint over world
state that the world checks". If one is checked every tick over a region, its cost is O(cells). B14 already records
the same hole for valid `ignite`s (no per-world cap on sources or power). CC6 offers code exclusion as the safety
property, and it doesn't cover this.
**Fix (unverified, contract for the mechanism-catalogue design).** CC6 names, for that design to inherit:
- per-world counts of mechanisms and links;
- a per-tick evaluation budget;
- a one-tick delay per hop, so no same-tick cycle exists (which also keeps evaluation order deterministic);
- a cadence for objective checks.
The numbers can be deferred to that design; naming the obligation folds now.

### S7. CC2's namespaces need a character rule and an owner, or B38's look-alikes come back as impersonation

**Location:** CC2.
**Failure scenario.** A namespace is the creator's public identity on every item. A seller registers `maxím` or
`maxim` written with a Cyrillic `м` beside the reserved first-party namespace, or takes a popular seller's name in a
world where nothing assigns namespaces. Players and the store's search then attribute items wrongly. B38 lists
exactly these cross-script look-alikes as open for names, with its trigger "content names from outside this
repository … or mods", which is this proposal. CC2 also says nothing about who grants a namespace. If nobody does,
two creators' `steel_door` collide again one level up, the collision the proposal exists to prevent.
**Fix (unverified; Minecraft's registry ids restrict namespace and path to `[a-z0-9_.-]` and `/`, as I recall).**
CC2 states:
- ids are ASCII from a closed set, which sidesteps B38 for ids entirely (display names stay under S4's gate and
  B38);
- a namespace is bound to the creator's signing key (CC8), so a pack signed by another key cannot use it;
- cite B38 as the trigger it fires.
This is persisted in save v0, so it folds now.

### S8. The pinned engine's reported RCE is recorded only inside a planning note

**Location:** CC8, first paragraph; `ci/godot.env` pin (4.7.2).
**Failure scenario.** The note records a reported code-execution bug in the pinned engine version, "unpatched when
posted", with no known gap, backlog row or check. "The client loads no outside file today" is true, but nothing
keeps it true. A later localization step adds a `.po` under `client/` or a `locale/translations` entry in
`project.godot`. Or a pack format grows a "localized strings" file. The planning session reads the note as an input
and moves on. When a patched Godot ships, nothing triggers the upgrade branch.
**Fix (unverified).** Record it in its one owner: a known gap or a backlog row (Client standards), with its trigger
(a patched release, then the upgrade branch). Add a check that `client/` holds no `.po`, `.pot` or `.translation`
and that `project.godot` lists no translations until the upgrade. A one-line test in `tests/test_client_project.py`
would hold it. The note then links that record instead of carrying the fact.

## NIT

### N1. "Loads no outside file" overstates

**Location:** CC8. The shipped client reads the token file (`net_client.gd:36`) and decodes server frames. Say "no
outside resource or asset" instead. With Phase 9, those frames come from a stranger's host, and §5.3's
"client-side decoder (defence in depth)" row becomes a real gate. **Fix:** a word change (verified against the
tree).

### N2. B8 is a repository manifest, not a pack manifest

**Location:** CC8, "a B8 manifest row". B8's check reads `assets/MANIFEST.yaml` and fails on licences
`ASSETS_LICENSE.md` doesn't allow. Third-party packs never enter the repository, so B8 cannot see them. The pack's
own signed manifest is the record. **Fix:** cite the signed manifest and the store's record, and keep B8 for assets
committed here (verified against the B8 row's text).

### N3. Decoration can fake state with textures, not only with geometry; and guests see strangers' art without a choice

**Location:** CC1, CC4; §4 "a prop drawn over a hole".
**Failure scenario.** The check that §4 proposes is a geometric bound. A texture painted with a crack or a hole, an
emissive texture that imitates hot-metal glow (glow conveys temperature under CLAUDE.md's colour rule), or an opaque
garment within the "declared distance" over a doorway deceives a player but not an NPC, which senses closed SEM
attributes. That reverses the asymmetry BS3 guards.
Separately, a joining guest's client draws whatever art the host's packs hold: offensive images, or text and QR codes
that phish ("free credits at …"). The guest has no say. A malicious host gains nothing new from decoration, since it
already controls every frame. The threat is a creator's pack on an honest host.
**Fix (unverified).** State that the state passes draw over decoration, so a crack or glow channel always shows; that
decoration has no emissive channel; and that the state-only render, which always exists, is the guest's default for
decoration from packs they don't hold, with decoration as an opt-in. The opt-in also shrinks S2 and S3's exposure.
Mechanisms deferrable to the render pass's design.

### N4. Signatures, grants and the analogue hole for decoration are stated as protection without their limits

**Location:** CC8 ("creator-signed, with a store-signed licence grant"); Q4.
**Failure scenario.**
(a) The note doesn't say what a grant binds. A grant that names only the spec is a bearer token: copied with the
    file, it licenses everyone.
(b) Key distribution, rotation and revocation are unstated. A creator's leaked key lets anyone sign as them, and
    with S7's binding, take their namespace too.
(c) The verifier is the host. `ip_and_licensing.md` §4 says the host is outside any protection, so a grant check
    stops honest hosts only.
(d) Decoration is worse than the spec's analogue hole. A guest's client must hold a mesh and texture's exact bytes
    to draw them, so every player who sees an asset can copy it at full fidelity. Q4's "download it from the host"
    gives every guest that copy.
(e) Unverified: if a guest proves ownership to a host, the host learns the guest's purchases.
None of this changes CC8's direction. Q4's options are presented without (d), and Phase 8's cost list should carry
it. **Fix:** add (a) to (e) as open items for the importer gate and Phase 8, and state (d) beside Q4. Deferrable to
the importer gate's design, trigger "the first non-first-party asset".

## Not findings

- CC7's context joining the world's identity (`simcore.core.inputs`) is correct for replay; a context file is
  `content/` data under §5.3's existing loader row.
- CC4's "a compact id to a content digest" is the right key for a guest's cache. It must stay keyed by verified
  digest, never by CC2's `namespace:name`, or a host can poison the cache. That is a mechanism for step 8, and its
  natural design already does it.
- Excluding shaders and scripts from packs, and keeping meshes out of the hit test (CC1, CC5), are the two decisions
  that matter most for this lens, and the note makes both.
