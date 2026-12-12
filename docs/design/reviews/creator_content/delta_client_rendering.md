# Delta round: Client and rendering

Reader: Client and rendering lens, the same reader as round 1 (`round1_client_rendering.md`). Read the fold's diff
`git diff 00f73a9 7a2546f` (`docs/plans/creator_content_note.md`, the roadmap pointer, the new known gap and its
generated index) and the note whole at `7a2546f`. Statuses were set from the tree at `7a2546f`, not from the fold's
citations. Godot was not run; Maxim was not needed.

## Status of round 1's findings

| Finding | Status | Evidence at `7a2546f` |
|---|---|---|
| CR-B1 Q1 unguardable, CC1 contradicts it | fixed | The "a cracked wall ... still shows its crack channel" premise is gone. CC1: "state cues draw after decoration, and decoration has no emissive channel". §6 Q1: "the CLAUDE.md wording is written by the decoration pass's design as testable clauses with guards (CR-B1), not now", which is the second of round 1's two fixes. |
| CR-S1 decoration of cells must live in the raymarch | fixed | CC1: "on cells, a surface term inside the raymarch; on bodies and objects, a depth-composited pass like the fuel pass". |
| CR-S2 bound not measurable | fixed | CC1: "clipped per fragment to the physical surface within an engine constant in metres, with a coverage floor, so a shrunk or invisible skin fails too". Live-state clipping, alpha scissor and the CPU import check are mechanism, left to the decoration pass's design, which CC1 names as owner. |
| CR-S3 goldens can't show never-colour-alone on arbitrary art | fixed | CC1: "checked at import against the never-by-colour-alone and tier limits, with adversarial fixtures", plus state cues after decoration. §4 no longer says goldens are the check for arbitrary art. |
| CR-S4 CC1 narrows BS3 while claiming to keep it | fixed | CC1: "it is BS3's divergence, named, not 'kept' (CR-S4, BF2)"; §3 lists BS3 among what changes. See CR-D1 for a leftover in Q2's wording. |
| CR-S5 creator animation shows a pose the server doesn't hold; coarseness vs §6.3 | posture half fixed; coarseness half deferred | CC5: clips "play only within the server's current posture, under CC1's bound". CC5 now states that coarseness "multiplies the golden matrix, and §6.3's tier agreement doesn't hold between a stick figure and a detailed mesh" but makes no choice. Deferred by this reader to step 8 (the figure) and the decoration pass's design in `client_rendering.md` (trigger: the first coarseness level beyond the canonical figure gets a golden); reason: which levels carry goldens and whether §6.3 applies per level is the test matrix of a renderer not yet designed, and the note now names the problem so it can't be missed. |
| CR-S6 "our importer, never Godot's loader" false | fixed | CC8: "GLB only, every external `uri` refused, an empty base path: `GLTFDocument` with a base path reaches `ResourceLoader`"; extension allow-list; meshes from `GLTFState`, never `generate_scene`; materials dropped; no `Expression` or `bytes_to_var*`; PNG pixels from the header before allocation; "Godot's codecs still run on stranger bytes, so the design weighs transcoding in a Python gate". The citation matches what round 1 read at `4.7.2-stable`. |
| CR-S7 no decoration performance budget | fixed | CC8: "a per-tier decoration budget counted at import with coefficients calibrated on reference hardware, and a crowd cap". See CR-D2 on where the frame-time half lands. |
| CR-N1 mesh pass already composited | fixed | §1: "The client already composites a mesh pass with the cell raymarch: fuel objects (`client_objects.md`)". Verified: `client/addons/engine/render/fuel_pass.gd` and the fuel shaders exist at `19688e1`. The capsule-in-wall golden is not cited; author's call. |
| CR-N2 retargeting and cages are our code | fixed | CC5: "fitted once at import or spawn (CR-N2)". The probe under `tools/godot_probes/` is not named; left, author's call; trigger: 5b's design session. |
| CR-N3 lighting consistency | fixed | CC1: "lighting uses the cell shader's includes"; no emissive channel. Verified: `lighting.gdshaderinc` and `key_light.gdshaderinc` exist under `client/addons/engine/render/`. |
| CR-N4 picking ignores decoration | fixed | CC1: "picking reads physical state only (CR-N4)". |

**Counts:** 11 fixed, 1 split (posture fixed, coarseness deferred to step 8 and the decoration pass's design), 0
open, 0 rejected.

## Citations the fold added, checked

- §1 "The shipped scene draws no actors; capsules exist only in the test stage": verified. At `19688e1` the only
  file under `client/` naming a capsule is `client/tests/support/render_stage.gd`.
- §1 "The client already composites a mesh pass ... fuel objects": verified (`fuel_pass.gd`, `fuel_rod.gdshader`,
  `fuel_slab.gdshader`, `fuel_flame.gdshader`).
- CC8 and the known gap, "the client reads only its token file and the server's frames": verified for untrusted
  input. The only `FileAccess` read under `client/game` and `client/addons` is `net_client.gd`'s token file; the rest
  are `preload` of shipped shaders. No `.po`, `.pot`, `.mo`, `.translation` or `.csv` is tracked under `client/`
  at `7a2546f`, and `client/project.godot` registers no translation, as the gap says.
- CC8's `GLTFDocument` citation: consistent with round 1's reading of `modules/gltf/gltf_document.cpp` at
  `4.7.2-stable`. Not reread for this round.
- The note is 2,498 words (`wc -w`), inside the plan budget of 2,500, with almost no room left.

## New findings in the fold's text

### CR-D1 NIT: Q2's row implies BS3 changes only if optical properties are refused

- **Location:** `creator_content_note.md` §6, Q2's recommendation ("Otherwise NPCs perceive no appearance and BS3
  is amended"), read with Q1's row ("Yes, as CC1's divergence").
- **Failure scenario:** the owner rules Q2 "yes, optical properties" and reads from Q2's row that BS3 stands. But
  CC1 and §3 say decoration itself is a divergence from BS3 ("never client decoration"), whatever Q2 rules: a seller's
  logo is seen by players and sensed by no NPC even with optical properties in the spec. Q1's row, the one that
  creates the divergence, doesn't mention BS3, so the ruling on Q1 can land without the BS3 amendment §3 lists, which
  is the gap CR-S4 was about.
- **Fix (unverified, text only):** Q1's row says "and amends BS3's 'never client decoration'"; Q2's "Otherwise"
  clause names its own, further change (NPCs perceive no appearance at all).

### CR-D2 NIT: the decoration frame-time budget has no owner in `client_rendering.md` §8

- **Location:** CC8, the budget bullet; CC8's owner line ("the importer gate's design, with a §5.3 row").
- **Failure scenario:** the importer counts a per-tier rank and the crowd cap is built, but §8's frame-time row
  (≤ 16.7 ms at the golden view, per tier) has no decoration line and the golden view has no decorated actors. The
  B5 regression gate then measures a scene the shipped game won't draw, and a renderer change that makes skinned
  decoration twice as costly passes it. The import-time rank is the admission half; the frame-time share is a
  renderer contract, and the note gives it to the importer's owner only.
- **Fix (unverified):** CC1's owner line (the decoration pass's design in `client_rendering.md`) also takes a §8
  row: the decoration frame-time share per tier at a stated crowd size, measured with the adversarial fixtures. One
  clause; it fits the word budget if a word goes elsewhere.

No BLOCKER and no SHOULD-FIX in the fold's text for this lens.

## Summary

Round 1: 11 fixed, 1 split (CR-S5: posture fixed, coarseness deferred to step 8 and the decoration pass's design),
0 open. New: 2 NITs (CR-D1, CR-D2), no BLOCKER or SHOULD-FIX.
