---
version: 1
id: O169
slug: the-windows-shader-job-is-required-on-pull-requests
title: The Windows shader job is required on pull requests (owner, 2026-12-13).
date: '2026-12-13'
who: owner
owner_section: []
---
**The Windows shader job is required on pull requests (owner, 2026-12-13).** B40 item 4 asked for a Windows CI runner
so that a shader edit or a Godot upgrade can't break Windows unseen; until now one manual run on the owner's PC was
the only evidence (B40). The owner chose GitHub's hosted runner over a self-hosted one on that PC: the repository is
public, so a self-hosted runner would run any fork's pull request on the owner's machine, and it needs the PC on and
logged in. `golden.yml`'s `windows-shaders` job, on the pinned `windows-2025` image, draws every golden scene through
ANGLE on Direct3D 11 (`scripts/golden_run.py --rendering-driver opengl3_angle`) and runs the measured checks; the
goldens are not judged, since the renderer differs. The runner has no GPU, so ANGLE draws on Microsoft Basic Render
Driver, Windows' software Direct3D 11: ANGLE's translation of each shader to HLSL and Microsoft's compiler run as on a
player's machine, but no GPU vendor's driver does, and native OpenGL isn't tested (the runner has no OpenGL 3.3, and
Godot falls back to ANGLE with only a warning, which `golden_run.py` now fails). The job joins O102's list
(`scripts/check_ruleset.py::REQUIRED`), and the owner adds `windows-shaders` to the `main-protection` ruleset when
this lands. Accepted cost: an update to the hosted Windows image that breaks software Direct3D 11 blocks every merge
until it is fixed. The alternatives weighed were an advisory job, which a break can be merged past, and the
self-hosted runner.
