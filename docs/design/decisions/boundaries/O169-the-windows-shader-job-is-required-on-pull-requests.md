---
version: 1
id: O169
slug: the-windows-shader-job-is-required-on-pull-requests
title: The Windows shader job is required on pull requests and held to the goldens (owner, 2026-12-13).
date: '2026-12-13'
who: owner
owner_section:
- log: boundaries
  path: docs/design/client_rendering.md
  cell: §6.5
amends:
- O102
- O155
---
**The Windows shader job is required on pull requests and held to the goldens (owner, 2026-12-13).** B40 item 4
asked for a Windows CI runner, so that a shader edit or a Godot upgrade can't break Windows unseen. The owner chose
GitHub's hosted runner over a self-hosted one on the owner's PC: the repository is public, so a self-hosted runner
would run any fork's pull request on that machine, and it needs the PC on and logged in. `golden.yml`'s
`windows-shaders` job, on the pinned `windows-2025` image, draws every golden scene through ANGLE on Direct3D 11
(`scripts/golden_run.py --rendering-driver opengl3_angle`), runs the measured checks, and, by the owner's second
ruling, holds the shaded frames to the llvmpipe goldens of the same Godot version at §6.2's tolerance
(`--cross-renderer`). Goldens are still recorded only in the Linux image. Measured on its first runs, the Windows
frames sit at mean ΔE 0.11–0.18 (limit 1.0), p99.5 0.86–1.25 (limit 4.0), largest blob 1–4 px (limit 64). The
runner has no GPU, so ANGLE draws on Microsoft Basic Render Driver, Windows' software Direct3D 11 at feature level 11
(shader model 5): ANGLE's translation to HLSL and Microsoft's compiler run there, but no GPU vendor's driver does, nor
native OpenGL, which most Windows players with OpenGL 3.3 draw through; B40 item 4 keeps that path on the owner's
PC. This amends O155 (5) only where it left the Direct3D 11 shader compile waiting for the owner's PC: this job compiles
it on every pull request. Godot falls back from OpenGL to ANGLE with only a warning, so `golden_run.py` fails a draw
through a driver it didn't ask for. The job joins O102's list (`scripts/check_ruleset.py::REQUIRED`), and the owner adds
`windows-shaders` to the `main-protection` ruleset when this lands. Accepted cost: an update to the hosted Windows
image that changes software Direct3D 11's output beyond the tolerance, or breaks it, blocks every merge until it is
fixed. The alternatives weighed were an advisory job, which a break can be merged past, a job that judged no goldens,
which a uniform colour error passes, and the self-hosted runner.
