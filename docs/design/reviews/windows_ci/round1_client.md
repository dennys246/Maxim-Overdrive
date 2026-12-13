# Client and rendering lens: phase1/windows-ci (c609f82)

Evidence I gathered: PR #132's windows-shaders run 49047387145 (job 150867968555) passed: 27 shots, measured checks,
every renderer line ANGLE on Microsoft Basic Render Driver, D3D11, vs_5_0/ps_5_0. I downloaded `golden-frames-windows`
and the Linux job's `golden-frames` from the same run and compared them pixel by pixel. I also judged the Windows frames
against the committed llvmpipe goldens with `golden_compare.compare`. Scripts:
`<scratchpad>/review-windows-ci/tools/{cmp,judge}.py`. `pytest tests/test_golden_run.py tests/test_godot_check.py
tests/test_workflows.py tests/test_client_project.py`: 76 passed. The tree is still clean.

## BLOCKER

None.

## SHOULD-FIX

**S1. `scripts/golden_run.py::golden_job` / `.github/workflows/golden.yml::windows-shaders`: the job skips the one
check that would catch a wrong-colour ANGLE translation, and that check passes today.**
When I judged the Windows frames against the committed llvmpipe goldens, they were well inside §6.2's tolerance
(mean ≤ 1.0, p99.5 ≤ 4.0, blob ≤ 64 px):

| tier | mean ΔE | p99.5 ΔE | largest blob |
|---|---|---|---|
| laptop | 0.11–0.12 | 0.86 | 4 px |
| rig | 0.18 | 1.25 | 1 px |
| max | 0.18 | 1.25 | 1 px |

The masks match bit for bit (max difference 0). The measured checks the job runs instead are all relative: G2
against G1, G3 against G1, laptop and max against rig, mask geometry, speckle, stability. Failure scenario: a shader
edit hits an ANGLE or HLSL translation defect that shifts colour the same way in every frame. Examples: a
dynamically indexed `palette[]` uniform array read wrong, a precision change, or a change in HDR/sRGB handling. Cold
and fire, and rig and max, all move together, so the crack and glow deltas and the tier agreement still hold. The job
goes green, the PR merges, and Windows players see wrong colours.

The manual check this job retires (old B40 item 4) did compare against the goldens (mean 0.11–0.25, p99.5
0.86–1.25). So the new required job establishes less than the hand evidence it replaces. Yet B40 item 4 now reads
"Windows is checked on every pull request".

A total break does not pass vacuously: all-black shaded frames fail the crack and glow L* checks. The partial
wrong-colour case above is the gap.

Proposed fix (*unverified* as code; the ΔE numbers above are *verified* by `judge.py` on the run's artifact): judge
the Windows frames against the llvmpipe goldens at §6.2's tolerance, as a named cross-renderer bar. Or, if T12 is to
stay "goldens only on Linux", narrow B40 item 4 and O169 to what the job really shows: it compiles and draws, plus the
relative checks. This needs the owner's ruling, because T12 owns where goldens gate.

**S2. `docs/standards_backlog/B40-...md` item 4 (and O169): Windows players' default path, native OpenGL, lost its
only rerun obligation.**
`client/project.godot` sets no `rendering/gl_compatibility/driver.windows`, so Godot draws through native `opengl3` on
every Windows machine with GL 3.3. It falls back to ANGLE only without GL 3.3 or on the `force_angle_on_devices` list.
So most Windows players compile the shaders with their GPU vendor's GLSL compiler, which nothing in CI runs. O169 and
B40 say this honestly.

But the old trigger ("every shader edit and Godot upgrade reruns it on that PC") is deleted. The new triggers ("a
Windows failure the hosted job can't reproduce, or the first Windows host with real NPCs") never fire on a shader edit.
Failure scenario: a shader edit that Mesa's GLSL compiler and ANGLE both accept, but a vendor's compiler rejects or
miscompiles (AMD and Intel are stricter than NVIDIA in places), merges green. The first sign is a player's black or
missing body.

Mitigation that is real: llvmpipe's Mesa front end is strict, so the residual risk is the vendor-specific kind.
Proposed fix (*unverified*): keep the per-shader-edit manual native-GL rerun as B40 item 4's trigger, or record the
uncovered native path as a known gap with the date and commit of its last run. This is an owner decision; the edit
should not drop the obligation silently.

## NIT

**N1. O169 / `golden.yml` comment: "ANGLE's translation ... and Microsoft's compiler run as on a player's machine"
is stronger than measured.**
The software D3D11 renderer on the runner (WARP, "Microsoft Basic Render Driver") reports feature level 11
(`vs_5_0 ps_5_0`). The players who actually land on ANGLE are those whose GL drivers are too weak, often older iGPUs,
some at D3D feature level 10_x. There ANGLE emits shader model 4 HLSL, with different limits and code paths. The job
covers the FL11 / SM5 path only. Suggest the record say "on a feature-level-11 machine" (*unverified* that any
pinned-device player is below FL11; this is a scope note, not a measured failure).

**N2. `scripts/golden_run.py::driver_findings`: the ANGLE check matches `"ANGLE"` anywhere in the renderer line,
including the device name.**
I checked it against each renderer line I could see:

- the golden image's llvmpipe (`OpenGL API 4.5 (Core Profile) Mesa ...`, from `tests/test_golden_compare.py`): correct;
- the Mac's Metal-backed GL (`OpenGL API 4.1 Metal - 90.5 ...`): correct;
- ANGLE/D3D11 (`OpenGL API OpenGL ES 3.0 (ANGLE 2.1.1 ...`, the real CI log): correct;
- Windows native GL: the expected shape is `OpenGL API 4.6.0 NVIDIA ...`, but no log of it is in the repo (*unverified*).

A device name that happens to contain "ANGLE" would be misclassified. The risk is low. Matching the API field
(`OpenGL API OpenGL ES ... (ANGLE `) would be exact (*unverified*). For the case the commit names, the guard works:
asking for `opengl3` where Godot switches to ANGLE now fails every call. The tests cover all three cases per call.

## Checked, no finding

- **Shader coverage:** the shot list draws all six `.gdshader` files at every tier. That covers both `GLOW_LINEAR`
  variants (laptop is nearest; rig and max are linear), bloom on and off, every fuel pass (rod depth, core, fade, slab,
  flame) and the debug-mask branches. Particles aren't built yet (`render_tier.gd`). `main.tscn`'s own composition is
  undrawn, but B40 item 1 already tracks that.
- **The driver reaches every call:** each of the 8 calls (3 golden, 4 cut-away, 1 stability) gets `--rendering-driver`,
  and the CI log shows ANGLE on each.
- **Error and warning capture:** Godot's stderr reaches `run.lines` through the console build. Shader compile failures
  print `ERROR:`, which `ERROR_LINE` catches.
- **`godot_check.py::godot_env`:** moving APPDATA and LOCALAPPDATA with HOME is correct for Godot's Windows user dir.

## Note on the tree

When I finished, `git status` showed `scripts/golden_run.py` modified. The edit weakens `driver_findings` to
`if "ANGLE" in api and driver != "opengl3_angle":`, and the file's mtime is 17:58. I did not make this edit. It looks
like another reviewer's deletion plant, running in this same worktree. I left it alone. The 76 passing tests above ran
before I saw it.
