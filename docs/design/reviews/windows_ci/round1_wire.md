# Wire integrity: phase1/windows-ci (c609f82)

## Worktree hygiene: read this first
At 17:58:44 local time, while I was finishing, `scripts/golden_run.py` in the worktree changed to
`if "ANGLE" in api and driver != "opengl3_angle":`, which looks like a guard plant. **I did not make this edit.** My own
deletion proof ran on an rsync copy in the scratchpad, which I have since deleted. Most likely another reader of this
round is planting in the shared worktree. Whoever owns the plant must restore it. I did not touch it. My pytest run
(below) came before it, against a clean tree.

## Contract table

| Contract | Producers before → after | Consumers before → after | What each consumer gets |
|---|---|---|---|
| Required check `windows-shaders` (check_ruleset.REQUIRED) | none → `golden.yml` job id `windows-shaders` | ruleset (owner edit), nightly `ruleset` job | GitHub reports the context as `windows-shaders` (`gh pr checks 132`): matches REQUIRED. |
| `ci/godot.env` WINDOWS_X86_64 triple | none → added | `install_godot.sh` windows case; `test_the_engine_pin_agrees_everywhere` | Verified (below). |
| `install_godot.sh` platform `windows-x86_64` + tar extract | none → MINGW64_NT*/x86_64 | windows job | Ran green on PR run 49047387145. The Docker image and Linux/mac paths keep unzip. |
| `godot_check.godot_env` (+APPDATA, LOCALAPPDATA) | 3 XDG dirs → 5 dirs | `run_godot` (gate, golden_run, fixtures) | A superset; harmless on POSIX. |
| `golden_run.draw/draw_all/golden_job(display=)` (was `wrapper=`) | → `Display` | `main` only. grep: no other caller; `ci/godot-golden/run.sh` uses the CLI | OK. |
| `--rendering-driver` CLI, `driver_findings` | none → new; it now applies to **every** golden_run caller | Linux golden image, Mac advisory, windows job | Linux PR run: API line "4.5 (Core Profile) Mesa … llvmpipe", PASS 6 goldens. Windows: ANGLE line, PASS. Mac: not run here (see below). |
| `DRAW` tuple without `--rendering-driver` | → driver appended per call | `test_the_real_wrapper…` | The flag is still passed on every call (fake Godot records 8/8). |

## Claims checked against CI and the tree
- The windows-shaders and golden jobs ran on head `c609f82` (run 49047387145, event pull_request) and passed. Windows:
  `GODOT=D:\a\_temp/godot/Godot_v4.7.2-stable_win64_console.exe`, 8 draw calls, every one with the ANGLE / Microsoft Basic
  Render Driver / D3D11-10.0.26100.33648 line, then "PASS (27 shots, goldens not judged …)", 68 s. The claim of "about a
  minute" holds.
- Spike 49045795676 (head 355181d): the probe printed `MINGW64_NT-10.0-26100`, no `unzip` (`command -v unzip` printed
  nothing), `/c/Windows/System32/tar.exe`, adapter "Microsoft Hyper-V Video", UserInteractive `True`. The "Draw through
  native OpenGL" step printed "WARNING: … not support the required OpenGL 3.3 version, switching to ANGLE", drew through
  ANGLE and passed. So the commit's account of the silent fallback is accurate.
- Spike 49045589940 (head 660ad1a) **failed**: the Probe step broke on a PowerShell `$PID` quoting error, and every draw
  step was skipped or exited 127. It measured nothing. Citing it beside 49045795676 as a run that "measured" overstates the
  evidence (NIT 6).
- Pinned digest: I downloaded `Godot_v4.7.2-stable_win64.exe.zip` and `SHA512-SUMS.txt` from the release. The SHA-512
  matches the SUMS line (83decd58…), and the SHA-256 is `731980f9…e953`, the pin. The zip holds `…win64.exe` and
  `…win64_console.exe`, so the BIN name is right. *Verified.*
- Guard by deletion: on an rsync copy I removed `+ driver_findings(run, display.driver)` from `draw`, and
  `test_a_draw_through_another_driver_than_asked_fails[case0..2]` failed, 3 of 3. *Verified.*
- Touched tests in the worktree (test_golden_run, test_client_project, test_godot_check, test_workflows, test_check_lock,
  test_isolation): 176 passed.
- At review time the PR's `prepush (ubuntu-26.04, 3.12)` and `prepush (macos-latest, 3.12)` were still pending. Both
  3.14 legs had passed. The PR is not yet fully green.

## Findings

### BLOCKER
None.

### SHOULD-FIX 1: `docs/design/decisions/boundaries/O169-the-windows-shader-job-is-required-on-pull-requests.md::frontmatter` has no `amends: [O102]`
O102 is the ruling whose required-check list `check_ruleset.REQUIRED` states (B49 and the nightly cite "O102's list"). O153,
which only renamed two of those checks, carries `amends: [O102]`, and the index shows O102 as "live; amended by O153". O169
adds a fourth required check, and O102's row still reads "amended by O153" only.

Failure scenario: after merge and before the owner edits `main-protection`, the nightly opens "Required checks on main
differ from O102" with "in O102 but not required on main: windows-shaders". A reader who opens O102, or O102 and O153,
finds no `windows-shaders` and no pointer to O169.

Fix (*unverified*): add `amends: [O102]` to O169 and regenerate with `scripts/records.py index`.

### SHOULD-FIX 2: `docs/design/client_rendering.md::§6.5 "CI and machines"` is stale and doesn't link O169
§6.5 owns the CI-and-machines contract (T12). It still says the golden job is "A required Linux CI job", quotes the
golden_run command with `--rendering-driver opengl3` hard-coded, and describes `--no-xvfb` only as "The Mac is advisory".
After this diff a second **required** job uses `--no-xvfb --rendering-driver opengl3_angle`, and golden_run fails any draw
whose API line names another driver. The new contract is stated in three other places (golden.yml's header, O169, B40
item 4), and the owner section neither states it nor links it. O169's `owner_section: []` names none. This breaks one
owner per contract.

Failure scenario: someone edits §6.5's command line or its "Mac is advisory" rule and believes the design is
self-contained, never seeing the Windows gate.

Fix (*unverified*): a link-only line in §6.5 to O169 and the `windows-shaders` job, taking words from elsewhere in §6.5
(the doc can't grow), and `owner_section` on O169 pointing at §6.5.

### NIT 3: `scripts/check_ruleset.py::findings` / `main` and `.github/workflows/nightly.yml` (TITLE)
The messages still say "O102" ("in O102 but not required on main", "differs from O102", and the nightly issue title). The
list is now O102 as amended by O153 and O169. Together with SHOULD-FIX 1, the drift message sends readers to a record that
lacks the check it names.

### NIT 4: `tests/test_isolation.py` (comment at line 137, message at line 215) and CLAUDE.md "Assume other agents…"
Both say godot_env moves "HOME and the XDG directories". It now also moves APPDATA and LOCALAPPDATA. The text understates
the contract rather than contradicting it.

### NIT 5: `ci/godot.env` comment, and the commit message, on the console build "relays … exit status"
On the runner only exit 0 was observed (the spike and the PR run). A non-zero exit passing through the console wrapper was
never measured. The error scan and the driver check don't depend on it, so the risk is small, but the claim is stated as
measured fact.

### NIT 6: commit message, "spike runs 49045589940, 49045795676"
49045589940 failed in its probe and drew nothing. Only 49045795676 supports the measurements cited.

### Not checked
I did not run golden_run on the Mac (it opens windows on the owner's display). That the Mac path survives `driver_findings`
rests on `tests/test_golden_compare.py::MAC_LOG` ("OpenGL API 4.1 Metal …", no "ANGLE"). It is not re-measured on this
branch.
