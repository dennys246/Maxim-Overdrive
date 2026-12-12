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
Each item has its own trigger. (1) The renderer's composition (environment, tier to viewport scale, pixel footprint, cut wiring with the cut-away's anti-flicker hold, which only unit tests thread today, the region-bounds cache, keyed today on the snapshot object, not a `regions_version`) lives in `client/tests/support/render_stage.gd`, so every golden and measured check describes the test stage: it moves into an engine node that `client/game/main.tscn` and the check scenes share, keeping the night black (Godot 4.7.2 Compatibility maps any other clear colour differently with glow on, off and at render scale 0.5, measured). Trigger: `main.tscn`'s scene tree in step 8. (2) The flame pass (`client_objects.md` §5.3) isn't built; `RenderTier.flame_particles` is read by nothing. Trigger: the flame pass in step 8. (3) The perspective ray path is never drawn. Trigger: the first perspective camera. (4) No ANGLE/D3D11 compile of the shader has run. The first export preset (Windows Desktop, `phase1/remote-client`) landed without one, since no Windows machine was in reach (owner, 2026-12-11). Trigger: the first run on a Windows machine, the owner's PC or a Windows CI runner.
