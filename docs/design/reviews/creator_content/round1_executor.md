# Round 1, Executor lens: `docs/plans/creator_content_note.md`

Reviewed at `e6a0dbc` against base `origin/main` `19688e1` (`git diff 19688e1 e6a0dbc`: the note, this directory's
README and two pointer edits in `docs/roadmap.md`). Every repository claim was read with `git show 19688e1:<path>` or
`git grep ... 19688e1`, not from a working tree. The two web citations were fetched on 2026-12-11. Lens question: is
each claim about existing code, documents and numbers true at `19688e1`?

Result: 0 BLOCKER, 3 SHOULD-FIX, 4 NIT. Every status is `open`.

## Findings

### X1 (SHOULD-FIX): CC3's sidecar "not hashed into `SpecId`" contradicts the contract and a code comment, and CC3 names the wrong owner and a trigger that has passed

**Where:** `creator_content_note.md::CC3`.

**What is true at `19688e1`:**
- `ip_and_licensing.md` §6 item 1 says `SpecId`'s content is "every key the spec reader accepts, parts included,
  except the spec's and each part's `name`".
- `src/simcore/core/imagination.py:79-81`, above `SPEC_KEYS`: "A new one (a description, provenance, a licence) is
  added here and to the content its id hashes, as one list (docs/design/ip_and_licensing.md, section 6)."
- So under today's contract and code, a description or tags the spec reader accepts are hashed. CC3 says the reverse
  and never names §6 item 1 as a section to amend.
- The spec v1 format's one owner is `subcell_solids.md` §11.2 ("One tagged spec format, v1 ... settled in S0, before
  6.0b ships"). `fire_solid.md` §5.2 defers to it. S0 is merged (#51, roadmap step 6 row). `fire_solid.md` is 6.0b's
  design (2026-11-20, reviewed), so "Trigger: 6.0b's design" has already passed in the sense the note means. What
  remains is 6.0b's build, which the third planning session schedules (roadmap step 6 row).

**Failure scenario:** the planning session assigns CC3 to `fire_solid.md` §5.2 at "6.0b's design". The builder
follows the `SPEC_KEYS` comment and adds `description` and `tags` to the reader and to the hashed content. Retagging
then changes `SpecId`, which is exactly what CC3 promised would not happen, and nobody amended §6 item 1 to say
otherwise.

**Fix (unverified):** name `ip_and_licensing.md` §6 item 1 (what the id hashes) and `subcell_solids.md` §11.2 (spec
v1's keys) as the owners to amend. Say whether the sidecar is a separate document or a key the hash excludes, and
note the `imagination.py` comment that would have to change with it. Make the trigger "before spec v1's `Format` is
built (6.0b's build)".

### X2 (SHOULD-FIX): CC4's "under §4.1's rule that is a registry bump" applies a rule about cell-frame tables to a `welcome` field

**Where:** `creator_content_note.md::CC4` and §1's "What exists" bullet on the wire.

**What is true at `19688e1`:**
- `client_rendering.md` §4.1's extension rule ("they ignore unknown optional ones. An optional channel or table bumps
  the registry version, not the protocol") governs the cell frame's `grids`, `tables` and `arrays`. The code is
  `protocol/grammar.py` (extension rule, item 6; "v0 knows no table") and `frame_header.py::TABLE`.
- Tables have "typed columns ... an integer key column, no strings" (§4.1). A content digest (`sha256/c14n-1:...`) is
  a string, so a frame table cannot carry "a compact id to a content digest" as written.
- `welcome` is a JSON message whose contents are one row of §4.1's table, under the `server.messages` contract
  marker. The recipe map is a `welcome` field, not a table. §4.1 does not say which bump adding a `welcome` field
  takes. (Today's client `net_session.gd::_on_welcome` reads named fields and does not refuse unknown keys, but that
  is a property of the code, not the rule the note cites.)

**Failure scenario:** the planning session relies on "doesn't need to land before protocol v0" and freezes v0. Then
the decoration map turns out to be a `welcome` schema change whose bump class nobody stated, or a frame table that
can't hold its digest column. That is the persisted-door cost the note's own weakness 1 warns about, moved onto the
wire.

**Fix (unverified):** either (a) make it an optional frame table keyed by integer id, with the digest carried as
integer words, and cite §4.1's rule; or (b) keep it in `welcome`, and say that the bump class for a new `welcome`
field is an open question for §4.1's owner, raised before protocol v0.

### X3 (SHOULD-FIX): "The client is one cell raymarch shader coloured by material, actors are capsules" is false at `19688e1`

**Where:** `creator_content_note.md::§1`, weakness 2.

**What is true:**
- The client already has a second render pass. `client/addons/engine/render/fuel_pass.gd` draws fuel objects with
  `fuel_rod.gdshader`, `fuel_rod_fringe.gdshader`, `fuel_slab.gdshader` and `fuel_flame.gdshader`, coloured through
  `client/game/recipe_palette.tres`. It is designed in `docs/design/client_objects.md` and fed by the frame's fuel
  tables (`client_rendering.md` §4.2, "plus the fuel tables (`client_objects.md` §3.5)").
- Capsules are the design (`client_rendering.md` §6, §7.1). The shipped `client/game/main.tscn` draws no actor.
  Capsules exist only in `client/tests/support/render_stage.gd`.

**Failure scenario:** CC1 proposes "a new optional render pass" as if the client had none. A reader misses the
existing precedents: the fuel pass (a non-cell pass, with its never-by-colour-alone measures and goldens) and the
fuel tables (the precedent for an optional frame table, relevant to X2). The planning session then scopes CC1 and CC4
from a false baseline.

**Fix (unverified):** "The client draws the cell volume with one raymarch shader and fuel objects with a second pass
(`client_objects.md`), both coloured from material and recipe palettes. Actors aren't drawn yet (capsules are the
design)." Cite the fuel pass as CC1's precedent.

### X4 (NIT): "Content identity ... It is not built" is partly false

**Where:** `creator_content_note.md::§1`, "What exists".

§6 item 3 is marked "(built: `imagination.SPEC_KEYS`)". The rest (`SpecId`, the store, provenance) is unbuilt:
`git grep SpecId 19688e1 -- src` finds nothing. A reader could take "not built" to cover the closed spec reader,
which CC3 depends on.

**Fix (unverified):** "Only item 3 (the closed reader) is built."

### X5 (NIT): "The client loads no outside file today" is literally false

**Where:** `creator_content_note.md::CC8`.

`client/addons/engine/net/net_client.gd::token_from_environment` reads the file named by `MAXIM_OVERDRIVE_TOKEN_FILE`
with `FileAccess.get_file_as_string`. It is read as plain text, not through Godot's resource or translation loaders,
so the note's conclusion ("nothing is exposed now") stands.

**Failure scenario:** a Trust-boundary reader trusts the absolute claim and stops looking for outside reads.

**Fix (unverified):** "The client reads no outside file through Godot's resource or translation loaders today (its
one outside read is the token file, as text)."

### X6 (NIT): the person re-identification draft is on `main`, not only on `phase1/slice2-design`

**Where:** `creator_content_note.md::§5`.

`git show 19688e1:docs/maxim_upstream/person_reid_DRAFT.md` exists. Line 91 lists "clothing colour" among a body's
perceivable features, so the content claim is true. Only the location is stale.

**Fix (unverified):** drop "on `phase1/slice2-design`".

### X7 (NIT): "Features under 0.4 m are aliased away" overstates the measured gap

**Where:** `creator_content_note.md::§1`, weakness 5.

- 0.4 m is `subcell_solids.md` §2.2's proposed `object_threshold_um`: two cells of the coarsest 0.2 m grid.
- At 0.1 m a 0.2 to 0.4 m feature spans 2 to 4 cells and is not "aliased away". It only differs in outcome class
  across grids, which is §2.3's concern.
- The known gap measures only the 0.04 m top. It vanishes at 0.2 m and 0.1 m, which is true: 0.032 m³ and 0.007 m³
  remain of 0.0455 m³.

**Fix (unverified):** "Features under 0.4 m are below the verification bar (two cells of 0.2 m) and voxelize
differently per grid; a 0.04 m table top vanishes at both 0.2 m and 0.1 m."

## Claims checked

| Claim | Where checked (at `19688e1` unless noted) | Verdict |
|---|---|---|
| "Imagination: specs, not assets" | `docs/architecture.md:115` | true |
| No game callable in `Simulation.step`; a new mechanism is engine code | `boundaries.md` §2.1 | true |
| Content can never set a physical property | `boundaries.md` §8.2 (the material split) | true |
| Content identity is a reviewed contract: `SpecId`, provenance per placement, materials not a creator namespace, never a percept | `ip_and_licensing.md` §6 items 1, 2, 5, 6; roadmap line 38 (reviewed, O118, O137) | true |
| ... "It is not built" | §6 item 3 "built: `SPEC_KEYS`"; no `SpecId` in `src/` | partly (X4) |
| Wire ignores unknown optional channels and tables; one bumps only the registry | `client_rendering.md` §4.1; `grammar.py` | true |
| BS1–BS6, O91–O96, body_standard_note §5 | the note §5 table; `decisions/npcs_and_sem/O91`–`O96` files exist | true |
| R2 (skeleton adds nothing to Maxim's mechanisms), R3 (posture vocabulary) | `body_standard_note.md` §2 | true |
| An object is a region with no spec reference, parts, owner, licence, version or tags in `src/` | `git grep` for SpecId, licence, tags in `src/`: only chemistry provenance and the `SPEC_KEYS` comment | true |
| `SPEC_KEYS` is `{name, primitives}` | `imagination.py:82` | true |
| Archetypes and items are 1-based indices into `welcome`'s lists | `client_rendering.md` §4.1 welcome row (also tile §2.2) | true (design; not built in `replies.py::welcome`) |
| Flexibility review finding 1: expensive doors are saves and logs | `reviews/flexibility/contracts.md`, the main finding and row 1 | true |
| `region_id` is a cell field (the stale readers were wrong) | `fields.py:79` | true |
| "Visuals come from snapshot channels, not art"; "never by colour alone" | CLAUDE.md, client standards | true |
| One cell raymarch shader; actors are capsules | `client/addons/engine/render/`, `main.tscn` | false (X3) |
| Nothing anywhere holds a mesh, texture or sound (as content) | no `.glb`, `.gltf` or authored audio in `client/`, `data/`, `content/`; meshes and textures are made procedurally | true in its meaning |
| Locks aren't designed | `kinematics.md` §1.3, line 39 | true |
| Generator's one-sentence `intent` dropped before placement | `spikes/specgen/arms.yaml:44` (`drop_before_place: [intent]`), `:121` ("one sentence") | true |
| No style, era or faction attribute anywhere | `git grep` in `src`, `data`, `content`, world_model: no hit | true |
| 0.04 m table top vanishes at 0.2 m and 0.1 m | `docs/known_gaps/place-accepts-...md` | true |
| Features under 0.4 m aliased away | `subcell_solids.md` §2.2 | partly (X7) |
| S1 is the fix, with regime differences in §2.3 | `subcell_solids.md` §2.3, §13 | true |
| Physical spec owners: ip §6 and subcell §11.2 | as cited | true |
| Spec v1 at 6.0b, `fire_solid.md` §5.2 | §5.2 exists; the format owner is subcell §11.2 | partly (X1) |
| Sidecar not hashed into `SpecId` | ip §6 item 1; `imagination.py:79-81` | contradicts the contract (X1) |
| Stage 1b's part `function` list | `spikes/specgen1b/instrument.yaml:33` | true |
| ip §6 item 5: third-party material string ids to per-world indices | ip §6 item 5 ("would get") | true |
| ip §4: store-hosted code "avoid unless it is the product"; store-signed licence grants | ip §4 table | true (paraphrase of the row) |
| B39: untrusted code needs a capability boundary | `standards_backlog/B39-...md` | true |
| B8 manifest row | `standards_backlog/B8-assets-and-data.md` | true |
| A new gate takes a §5.3 row | `boundaries.md` §5.3 (the gates) | true |
| `simcore.core.inputs` holds the world's identity | `src/simcore/core/inputs.py` docstring (O152) | true |
| `imagination.judge` is stage 2 | `imagination.py:241`, `applier.py:100` | true |
| O57: replay never re-runs the generator | `decisions/boundaries/O57-...md` | true |
| Torch's physics belongs to the item | `tile_and_client.md` §3.2, line 204 | true |
| D20: one simulation truth | `decisions/world_model/D20-one-simulation-truth.md` | true |
| "rig" means a rendering tier | `protocol/tiers.py`; CLAUDE.md layout | true |
| `palette.tres` binds a script | `client/game/palette.tres` (`ext_resource type="Script"`) | true |
| The client loads no outside file | `net_client.gd::token_from_environment` | partly (X5) |
| Clothing colour in person_reid_DRAFT, on `phase1/slice2-design` | on `main`, line 91 | content true, location stale (X6) |
| Marketplace waits for Phase 8's decision | roadmap Phase 8, "decided, not assumed" | true |
| Phase 9 (O155) on `phase1/remote-client`, unmerged, with a bandwidth item | `git show phase1/remote-client:docs/roadmap.md:480,499` | true |
| Answers from the remote-play and spec-generator sessions | not in the tree | unverifiable here |
| VRM 1.0 requires 15 humanoid bones | vrm.dev/en/vrm1/humanoid: 15 (hips, spine, head, and 3 arm and 3 leg bones per side; neck and chest required only in VRM0) | true |
| oss-security 2026-10-26: Godot 4.1.0–4.7.2 `.po` Plural-Forms RCE, unpatched when posted | openwall post, subject and "Unpatched as of 2026-10-26"; fix PRs unmerged at posting | true (patch state today not checked) |
| Note within the 2,500-word plan budget | `wc -w`: 2,370 | true |
| Roadmap pointer edits | both point at the note; neither restates a contract | true |

**Not checked (outside this lens or the tree):** the prior-art anecdotes (Unreal physics asset, Dwarf Fortress raws,
Caves of Qud, Garry's Mod 2022, Second Life fitting, Roblox cages, Skyrim Radiant, USD variant sets, Unreal IK
Retargeter, VRChat and Cluster). §5's "Nothing new" from Maxim is unsearched, by the note's own statement, which is
the Bio-faithful lens's question.
