---
version: 1
id: B40
slug: client-standards-a-fix-ships-with-a-caller
title: Client standards; a fix ships with a caller
date: unknown
rule: Client standards; a fix ships with a caller
lands_with: per item, above
status: open
---
Each item has its own trigger. (1) The renderer's composition (environment, tier to viewport scale, pixel footprint, cut wiring with the cut-away's anti-flicker hold, which only unit tests thread today, the region-bounds cache, keyed today on the snapshot object, not a `regions_version`) lives in `client/tests/support/render_stage.gd`, so every golden and measured check describes the test stage: it moves into an engine node that `client/game/main.tscn` and the check scenes share, keeping the night black (Godot 4.7.2 Compatibility maps any other clear colour differently with glow on, off and at render scale 0.5, measured). Trigger: `main.tscn`'s scene tree in step 8. (2) The flame pass (`client_objects.md` §5.3) isn't built; `RenderTier.flame_particles` is read by nothing. Trigger: the flame pass in step 8. (3) The perspective ray path is never drawn. Trigger: the first perspective camera. (4) The shaders compiled on Windows once, by hand: on 2026-12-12, main `e673d39` drew `client/tests/golden.tscn`'s fire shot at each tier and the fuel shot at rig, which use all six shaders in `client/addons/engine/render/`, on the owner's PC (Windows 11, an NVIDIA RTX 5080) through ANGLE on Direct3D 11 and through native OpenGL 3.3 (driver 610.88), with no error or warning, within the golden tolerance of the llvmpipe goldens (mean ΔE 0.11–0.25, p99.5 0.86–1.25, blobs 1–4 px). Nothing reruns it, so a shader edit or a Godot upgrade can break Windows unseen. Trigger: a Windows CI runner, or until then every shader edit and Godot upgrade reruns it on that PC.
