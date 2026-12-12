# Round 1: Client and rendering

Reader: Client and rendering lens, independent. Read at `e6a0dbc` against base `19688e1` (`git diff 19688e1 e6a0dbc`):
`docs/plans/creator_content_note.md`, the two roadmap edits, and the review README. Context read: CLAUDE.md;
`docs/code_review.md` (the lens row, "Design reviews", "When the reviewers are agents");
`docs/design/client_rendering.md` §1–§12; `docs/design/client_objects.md` §2, §4, §5.4, §7;
`docs/plans/body_standard_note.md` R1–R6 and BS1–BS6; `client/game/palette.tres`; the file list of
`client/addons/engine/render/`. Godot was not run.

**What I verified and what I only believe.**
- Verified by reading the source at the `4.7.2-stable` tag (`modules/gltf/gltf_document.cpp`, fetched from GitHub):
  `_parse_images` resolves a non-data image `uri` against `base_path`, calls `ResourceLoader::exists` and then
  `ResourceLoader::load(resource_uri, "Texture2D")`, and falls back to `FileAccess::get_file_as_bytes`.
  `_parse_buffers` reads an external buffer `uri` with `FileAccess::get_file_as_bytes`. glTF `extras` become
  metadata on materials. `KHR_animation_pointer` pointers other than TRS and weights are kept by JSON pointer and
  mapped to Godot properties by `import_object_model_property`, which I did not read. I found no `TYPE_METHOD` track
  and no `script` assignment in the parts I read; about a third of the file I did not read.
- Verified by `strings` on the installed 4.7.2 editor binary (not run): the classes or names `GLTFDocumentExtension`,
  `register_gltf_document_extension`, `GLTFDocumentExtensionPhysics`, `OMI_physics_body`, `EXT_texture_webp`,
  `KHR_texture_basisu`, `KHR_animation_pointer`, `RetargetModifier3D`, `SkeletonProfileHumanoid`, `BoneMap`,
  `TwoBoneIK3D`, `LookAtModifier3D`, `Decal`, `load_png_from_buffer` are present. That is the editor binary; the
  export templates were not checked.
- Verified by fetching the cited oss-security post: it reports what the note says (a `.po` `Plural-Forms` header
  evaluated by `Expression`, reaching `bytes_to_var_with_objects()` to compile and run attacker GDScript; 4.1.0 to
  4.7.2; unpatched on 2026-10-26; two unmerged maintainer PRs).
- Verified in the tree: `client/game/palette.tres` binds `material_palette.gd` as an `ext_resource` script, as the
  note says.
- Believed, not verified: that Godot's bone-map retargeting (`BoneMap` plus `SkeletonProfile`) is applied by editor
  import plugins and does not run on a runtime `GLTFDocument` load; that `RetargetModifier3D` copies poses between
  skeletons sharing a profile by bone name, not by chains; that Compatibility skins on the GPU.

## Findings

### CR-B1 BLOCKER: Q1's wording can't be guarded, and CC1's own mechanism contradicts it

- **Location:** `creator_content_note.md` §6 Q1, and CC1's last paragraph ("Decoration never shows state: a cracked
  wall under a seller's skin still shows its crack channel").
- **Failure scenario:** the owner rewords CLAUDE.md to "State comes from snapshot channels; decoration may draw over
  it and never contradicts it". A seller's wall skin is a mesh drawn in front of the raymarched wall. Under an
  ordinary depth test (the only composition the client has, `client_objects.md` §4.1, `client_rendering.md` §5.3) the
  mesh's fragments win, so the crack grooves, char darkening and glow the raymarch draws underneath are occluded:
  "draw over it" is exactly what hides state, and nothing in the wording says what "contradicts" means, so no check
  can be written against it. The rule today is guarded by `godot_check.py`, the gate fixtures, the client-project
  test, B6 and B7; the new clause would arrive guarded by none of them, and CLAUDE.md's own rule is that a rule
  without a check names a backlog row. The owner would be ruling on a premise (the crack "still shows") that the
  proposed mechanism does not deliver.
- **Fix (unverified, a proposal for the author):** word the rule as testable clauses, each with its guard named in
  the same edit, e.g. (a) decoration is drawn only by the client and feeds nothing back; (b) every state cue
  (`client_rendering.md` §6.4, `client_objects.md` §7.2) is composited after decoration and holds its measured bar
  over every decoration the importer admits, checked on adversarial decoration fixtures (CR-S3); (c) decoration is
  clipped per fragment to live physical state (CR-S2); (d) decoration never removes a body's or object's ID-mask
  coverage (CR-S2). Or keep Q1 as "reword when the first decoration pass is designed" without proposing text now.
- **Status:** open

### CR-S1 SHOULD-FIX: CC1 puts all decoration in one mesh pass; decoration of cells has to live inside the raymarch

- **Location:** CC1's table, row "Decoration" ("a new optional render pass").
- **Failure scenario:** a creator skins a wall region. As a mesh: (1) it occludes the crack and glow channels
  (CR-B1); (2) it stays drawn after the cells under it are destroyed, the "prop drawn over a hole" case §4 lists
  as unchecked, which here is structural, not a tuning question; (3) it is not cut by the cut-away, whose test is a
  uniform inside the cell shader (`client_rendering.md` §2), so the player's ID mask behind a skinned wall drops and
  §2's 95% test fails; (4) picking (§5.6) still hits the cells, not the skin, so the player clicks on art and hits
  something else. The fuel pass escaped (3) only because fuel never sits in a wall (`client_objects.md` §4.1);
  decoration on walls does.
- **Fix (unverified):** split CC1's decoration row by what it decorates. Cell geometry: a surface term inside the
  raymarch, a texture sampled at the hit point (triplanar or per-face) and multiplied under the shader's existing
  crack, char, glow and cut-away terms, so destruction, cut-away and picking hold by construction. Bodies and
  objects: a mesh pass composited by depth against the raymarch's written `DEPTH`, as the fuel pass and the
  capsules already are (the CR-S1 capsule-in-wall golden is the precedent and its depth test).
- **Status:** open

### CR-S2 SHOULD-FIX: "held to the physical body's bounds within a declared distance" is not measurable as written

- **Location:** CC1 table; §4 first bullet.
- **Failure scenario:** the sentence leaves three things open, and each lets a misleading asset through.
  (1) Against what: a bound checked once at import against the spec does not hold after cells are destroyed or a
  body takes a posture; a skinned mesh deforms every frame under client animation (R3 keeps the gait client-side).
  (2) Who declares the distance: if the creator does, it is not a bound. (3) Only over-drawing is bounded: a skin
  that draws less than the body (a fully transparent texture, a mesh shrunk to a point, a held weapon drawn as a
  flower) passes an outer-bound test and hides from players what NPCs can sense. With the multiplayer goal
  (owner, 2026-12-11), an invisible-skin purchase is a cheat sold in the shop.
- **Fix (unverified):** the bound is an engine constant in metres, not creator data; enforced at runtime by a
  per-fragment discard against live state (the cell occupancy for cell decoration, the posed part volumes plus the
  constant for bodies), and checked at import geometrically on the CPU (the server can't render: headless never
  fires `frame_post_draw`, §6.1); an inner bound as a coverage floor: the decorated ID mask covers at least a stated
  fraction of the physical one, measured in the debug ID pass; alpha scissor only, no blended alpha, so a texture
  can't make a body vanish.
- **Status:** open

### CR-S3 SHOULD-FIX: never-colour-alone and tier parity can't be shown on arbitrary art by goldens; §4 puts the check there

- **Location:** §4 ("It is measured in the render pass's goldens"); CC1 ("still shows its crack channel").
- **Failure scenario:** goldens render committed first-party fixtures (§6.1); a seller's asset arrives after
  release and is in no golden. The bars are relative to the drawn base: glow is ≥ 15 L* above the cold frame, char
  ≥ 8 L* darker, cracks ≥ 2× the Sobel edge density (§6.4, `client_objects.md` §7.2). A near-white albedo leaves no
  headroom for +15 L* before the HDR clip; a busy, high-frequency texture already carries the edge density a crack
  is meant to double; a dark texture hides char. Each passes every golden and fails the rule in play. Likewise tier
  parity (§6.3, ID masks within 15%) holds for our LODs, not for a creator's LOD chain whose silhouettes differ.
- **Fix (unverified):** two halves. Admission limits on the asset, computed on the CPU at import: albedo L* range,
  a texture edge-density cap, silhouette agreement across its LOD levels. Adversarial fixtures in the goldens at
  those limits (brightest, darkest, busiest admitted texture), so each state bar is proved over the worst admitted
  asset, not the friendliest. State cues composited after decoration, so their bars don't depend on what is under
  them.
- **Status:** open

### CR-S4 SHOULD-FIX: CC1 narrows BS3 while saying it keeps it

- **Location:** CC1 ("This keeps BS3 ... and the rule that players see nothing NPCs can't sense"); Q2.
- **Failure scenario:** R5, which BS3 adopted, reads "Appearance is world state NPCs can perceive, never client
  decoration", and gives the reason: "If colour or build exist only in the client, players see differences NPCs
  can't sense." CC1 adds exactly that: a seller's texture carries pattern, logos and detail beyond the closed
  vocabulary, seen by players and by no NPC. The owner reads "keeps BS3" and rules Q2 without knowing it reverses a
  clause of a recorded ruling.
- **Fix (unverified):** say CC1 narrows BS3 ("never client decoration" becomes "decoration bounded by declared,
  perceivable attributes"), name the residue as a divergence the way `client_objects.md` §5.4 names four (OPEN, with
  a trigger), and make Q2 ask that explicitly. The Bio-faithful lens owns whether it is acceptable.
- **Status:** open

### CR-S5 SHOULD-FIX: creator animation can show a pose the server doesn't hold

- **Location:** CC5 ("Animation is retargeted through named chains"; "The user's coarseness is client level of
  detail only").
- **Failure scenario:** R3 says the server owns posture (stand, walk, crouch, reach, fallen) because exposure, pain
  and reach read the body's sites, and R6 says the wire carries one posture byte per tick. A creator ships an
  emote or a crouch-walk clip; the client plays it while the server posture is "stand". The player sees a crouched
  body behind cover whose sites stand in the fire's flux, so the drawn body contradicts the state that hurts it,
  which is the contradiction CC1 forbids. Separately, coarseness multiplies the golden matrix: tier × coarseness,
  and §6.3's 15% ID-mask agreement can't hold between a stick figure and a detailed mesh unless the coarse level
  fills the same silhouette.
- **Fix (unverified):** a creator clip binds to one server posture and plays only while that posture byte holds;
  no creator clip adds a posture, and the gait cycle stays the one client-only motion R3 already records as a known
  gap. State whether coarseness is exempt from §6.3 or each level fills the body's silhouette, and which levels
  have goldens.
- **Status:** open

### CR-S6 SHOULD-FIX: "read by our importer, never by Godot's loader" is false for the obvious importer

- **Location:** CC8, the pack's third bullet ("glTF and PNG bytes our own importer turns into `ArrayMesh` and
  `ImageTexture`").
- **Failure scenario (verified at `4.7.2-stable`, see above):** if "our importer" is `GLTFDocument.append_from_buffer`
  with a base path, an image `uri` such as `../other_pack/x.tres` goes to `ResourceLoader::load`, Godot's loader,
  the path CC8 exists to avoid; a buffer `uri` reads any file `FileAccess` can reach. Built-in document extensions
  also run by default: `OMI_physics_body` builds physics nodes, the WebP and Basis Universal decoders parse
  untrusted bytes, `extras` become metadata, and `KHR_animation_pointer` maps JSON pointers to Godot properties
  through code I did not read. `generate_scene` builds a node tree with an `AnimationPlayer` from that data. A PNG
  declaring 16384 × 16384 decodes to 1 GiB of RGBA before any budget sees it. And the `.po` post shows the shape of
  the risk: any `Expression`, `bytes_to_var_with_objects` or similar call on pack data is a script path.
- **Fix (unverified):** state CC8 as an allow-list, not as "data only": GLB with every buffer and image as a buffer
  view, any `uri` refused; the JSON chunk read first by our own strict reader (the wire's rules: closed keys,
  bounded counts) with `extensionsUsed` held to a list; `append_from_buffer` called with an empty base path, and
  only meshes and skins taken from `GLTFState`, never `generate_scene`; glTF materials discarded and our one
  decoration shader used (this is also what "no shader" requires); PNG dimensions read from IHDR and checked before
  `load_png_from_buffer`; no `Expression`, `str_to_var` or `bytes_to_var*` on pack bytes. Each is a row for the
  Trust-boundary lens and the §5.3 gate when the importer is designed. The `GLTFDocument` attack surface (C++
  parsers on untrusted bytes) remains even so, and should be named as accepted or avoided by writing the GLB reader
  ourselves.
- **Status:** open

### CR-S7 SHOULD-FIX: no performance budget for decoration, and "measured" ranks can't be measured with today's tools

- **Location:** CC8 ("under size budgets"); CC5; nothing against `client_rendering.md` §8.
- **Failure scenario:** §8's frame-time row is ≤ 16.7 ms on rig and laptop at the golden view, with no line for
  decoration, and the decode-and-upload row is already broken (B5). R6's estimate draws each NPC as about 11
  capsules in one `MultiMeshInstance3D`; distinct creator meshes per NPC break that batching into a draw call (or
  more, per material) each, with skinning, on Compatibility at the laptop tier's integrated GPU. A VRChat-style
  rank counts triangles, bones and materials, which predicts GPU time poorly; but measuring per asset isn't
  available here: the GPU meter reads 0 on this machine [ran, §8 and §9], the server can't render headless, and
  llvmpipe frame time is unmeasured (`client_objects.md` §2).
- **Fix (unverified):** a decoration row in §8 per tier (frame-time share at a stated crowd size), and an
  admission rank that is counted at import with coefficients calibrated by measurement on reference hardware per
  tier, re-measured when the renderer changes; and a client-side cap (beyond N decorated actors, the rest draw at
  the coarse level), so a crowd of heavy assets degrades detail, not frame time.
- **Status:** open

### CR-N1 NIT: the client already composites a mesh pass with the raymarch

- **Location:** §1 item 2 ("The client is one cell raymarch shader coloured by material, actors are capsules").
- **Failure scenario:** the planning session sizes CC1 as new ground; the fuel object pass (`client_objects.md` §4,
  depth-tested against the raymarch's `DEPTH`) and the capsule-in-wall golden (`client_rendering.md` §5.3, §6.1)
  are the precedent and its test.
- **Fix:** cite them. **Status:** open

### CR-N2 NIT: CC5's retargeting and cages are our code, not Godot's

- **Location:** CC5, retargeting and cage bullets.
- **Failure scenario:** a build step assumes engine support. Godot has a profile-based retarget
  (`SkeletonProfileHumanoid`, `BoneMap`, `RetargetModifier3D`, present in the editor binary; templates unchecked;
  how it maps I believe is by bone name, unverified), not a chain-based IK retargeter, and no wrap deformer for
  cages. Per-vertex deformation per frame in GDScript would cost far more than the 4.4–6.9 ms per-segment loops
  already measured too slow (`client_objects.md` §4.1).
- **Fix:** say fitting to the cage happens once, at import or spawn, and the fitted garment is skinned to the
  canonical armature; name the retargeter as a build to probe under `tools/godot_probes/` (B26).
  **Status:** open

### CR-N3 NIT: lighting consistency is a contract of the decoration shader

- **Location:** CC1, CC8 ("no shader").
- **Failure scenario:** glTF materials become `StandardMaterial3D`, lit by Godot lights; the cells are unshaded
  with a fixed key light, three-tone shading and neighbour AO by tier (§5.3, §5.5). A PBR-lit skin beside a
  raymarched wall reads as pasted on, and tier differences in AO apply to cells only, widening §6.3's gaps. No
  shadows anywhere today keeps the two consistent; Phase 2's dynamic shadows (§11) will have to cover both.
- **Fix:** the one decoration shader uses the cell shader's lighting includes and tier switches. **Status:** open

### CR-N4 NIT: say that picking ignores decoration

- **Location:** CC1.
- **Failure scenario:** a bulky hat or a long coat is drawn outside the body; a click on it hits whatever is behind
  (§5.6 picks cells and analytic objects). That is the right rule (the server validates against the physical), but
  unstated it will be "fixed" by picking the mesh.
- **Fix:** one sentence: the pick reads only physical state. **Status:** open

## What else I checked and found sound

- CC4's claim that an optional table in `welcome` is a registry bump under §4.1: consistent with §4.1 as cited.
- CC5's naming rule ("armature, never a rig"): `protocol/tiers.py` does use "rig" for a tier; correct and useful.
- D20 is kept: coarseness is client LOD, and CC5 says it never moves a site, exposure or reach.
- The two roadmap edits add links only; nothing for this lens.

## Summary

1 BLOCKER, 7 SHOULD-FIX, 4 NIT, all `open`.
