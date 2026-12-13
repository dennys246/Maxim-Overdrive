# Executor review: phase1/windows-ci (c609f82, PR #132)

## BLOCKER
None found.

## SHOULD-FIX

**S1. branch history::660ad1a, 355181d (the WIP spike commits).** The brief calls the diff "one commit", but
`git log origin/main..HEAD` has three: 660ad1a "WIP spike ... Not for merge as is: windows-spike.yml is removed
before the PR", 355181d "WIP spike ...", and c609f82. This repository merges PRs with merge commits (#130 is one), so
merging #132 as it stands puts both on main. Two concrete costs. (a) 660ad1a changes `scripts/golden_run.py` and
`scripts/godot_check.py` with no test change; the tests come one commit later in 355181d. That breaks "tests in the
same commit" commit by commit. (b) Main gets a commit that adds `.github/workflows/windows-spike.yml` and one that
says it is not for merge, so `git bisect` and blame land on a state the author called unmergeable. The fix needs the
owner, since sessions may not force-push: either squash-merge #132, or let the session rebuild the branch as one
commit on a new branch and PR. *Unverified* (a process fix, nothing to run).

## NIT

**N1. ci/install_godot.sh (Windows branch: `extract=(/c/Windows/System32/tar.exe -xf)`, `| tr -d '\r'`).** No local
test exercises these. `tests/test_client_project.py` only asserts that the strings are present, so a wrong `-C` or a
`tr` that strips nothing would pass every local test. The real check is the required `windows-shaders` job, which
installs through this path on every PR (it passed on run 49047387145). That is acceptable, but the commit should say
the job is the guard, not the string asserts.

**N2. scripts/golden_run.py::driver_findings.** It matches the first line that starts with `"OpenGL API "`. A mutation
to `"OpenGL API" in line` survives every test. The two are equivalent on every log seen so far, so this is not a
defect, only a note that the prefix form isn't pinned.

## What I ran and what it showed

- **Touched tests.** `pytest tests/test_golden_run.py tests/test_client_project.py tests/test_godot_check.py
  tests/test_workflows.py tests/test_check_lock.py`: 102 passed.
- **Mutations on `scripts/golden_run.py`.** Copied aside, mutated, restored byte for byte (`cmp`), and
  `git status --short` was clean afterwards. Each mutation ran against `tests/test_golden_run.py`:
  - M1: removed the `driver_findings` call from `draw()`. 3 failed, as the commit claims (the three
    `test_a_draw_through_another_driver_than_asked_fails` cases).
  - M2: made the check one-directional (`"ANGLE" in api and driver != "opengl3_angle"`). 1 failed.
  - M3: no OpenGL API line returns `[]`. 1 failed.
  - M4: `main` ignores `--rendering-driver` (hard-codes opengl3). 2 failed.
  - M5: `startswith` replaced with `in`. Survived (N2).
- **The shipped path on real Godot 4.7.2 (this Mac, M2).**
  - `golden_run.py --no-xvfb` (opengl3): PASS, 27 shots. Every draw printed "OpenGL API 4.1 Metal". So the new driver
    check does not break the owner's advisory Mac run.
  - `golden_run.py --no-xvfb --rendering-driver opengl3_angle`: PASS. Every draw printed "OpenGL ES 3.0 (ANGLE 2.1.1
    ...) ANGLE Metal Renderer", so the ANGLE detection holds on a second real ANGLE backend.
  - **The job's purpose.** Does a shader that compiles in Godot's language but fails in the driver under ANGLE fail
    the run? I added `uniform vec4 big[20000];`, indexed dynamically, to `fuel_rod.gdshader` (a 320 KB uniform
    block, larger than any driver allows) and ran with ANGLE. Exit 1, with "ERROR: SceneShaderGLES3: Program linking
    failed" reported per draw. The file was restored and `git status` was clean. A driver-level shader failure under
    ANGLE does reach the error scan. This was ANGLE on Metal, not Direct3D 11, so the D3D11 HLSL compiler's own
    failure output is inferred, not measured.
- **CI on PR #132 (run 49047387145).** `golden` (Linux) passed: its log carries "OpenGL API 4.5 (Core Profile) Mesa
  ... llvmpipe", so the driver check holds on the golden image. `windows-shaders` passed in 2m18s: ANGLE on
  "Microsoft Basic Render Driver ... D3D11-10.0.26100.33648", 27 shots, goldens not judged.
- **The spike runs the commit cites.**
  - 49045589940 (660ad1a) failed in its Probe step (a PowerShell `$PID` quoting error, exit 127). Its only useful
    measurement is UserInteractive = True.
  - 49045795676 (355181d) succeeded. Its "Draw through native OpenGL" step asked for opengl3 and logged "WARNING:
    Your video card drivers seem not to support the required OpenGL 3.3 version, switching to ANGLE". It then drew
    through ANGLE and passed, 27 shots.
  - The commit's claims check out: UserInteractive is true, Basic Render Driver, 27 shots in about a minute, and the
    silent fallback that `driver_findings` now catches.
- **The ruleset.** `REQUIRED` now includes `windows-shaders`. Until the owner adds it to main-protection, the
  nightly ruleset job on main will report drift. O169 states this, so it is expected, not a defect.

Nothing at BLOCKER. Every new branch in `golden_run.py` runs under a test, and each test fails when its mechanism is
deleted.
