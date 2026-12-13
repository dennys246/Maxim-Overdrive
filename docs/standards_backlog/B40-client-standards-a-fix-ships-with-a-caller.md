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
Each item has its own trigger. (1) The renderer's composition (environment, tier to viewport scale, pixel footprint, cut wiring with the cut-away's anti-flicker hold, which only unit tests thread today, the region-bounds cache, keyed today on the snapshot object, not a `regions_version`) lives in `client/tests/support/render_stage.gd`, so every golden and measured check describes the test stage: it moves into an engine node that `client/game/main.tscn` and the check scenes share, keeping the night black (Godot 4.7.2 Compatibility maps any other clear colour differently with glow on, off and at render scale 0.5, measured). Trigger: `main.tscn`'s scene tree in step 8. (2) The flame pass (`client_objects.md` §5.3) isn't built; `RenderTier.flame_particles` is read by nothing. Trigger: the flame pass in step 8. (3) The perspective ray path is never drawn. Trigger: the first perspective camera. (4) Windows is checked on every pull request: `golden.yml`'s required `windows-shaders` job draws every golden scene through ANGLE on software Direct3D 11 and holds the frames to the goldens (O169). No GPU vendor's driver and no native OpenGL run there, and native OpenGL is what most Windows players with OpenGL 3.3 draw through; the owner's PC (Windows 11, an NVIDIA RTX 5080) drew the shaders on both ANGLE and native OpenGL 3.3 on 2026-12-12 (main `e673d39`, within the golden tolerance). Trigger: every shader edit and every Godot upgrade reruns native OpenGL on that PC until a CI runner with a GPU does.
