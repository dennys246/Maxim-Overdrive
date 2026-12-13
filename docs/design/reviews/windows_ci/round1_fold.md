# phase1/windows-ci: round 1 fold

Round 1 reviewed `c609f82` with five lenses (Executor, Architecture, Wire integrity, Client and rendering, Trust
boundary): 0 BLOCKER, 6 SHOULD-FIX (two pairs are the same finding), 14 NIT. The reports are the `round1_*.md` files
beside this one. "What the author did" is the author's account; each **Status** is set by a delta reviewer from the
tree (O25), and reads `open` until one does.

| Finding | What the author did | Status |
|---|---|---|
| Client S1: the job judges no goldens, so a uniform colour error passes | Owner ruled (2026-12-13): judge them. `golden_compare.cross_renderer_key` and `judge(..., cross_renderer=True)`; `golden_run --cross-renderer`; the job passes it; tests in `test_golden_compare.py` and `test_golden_run.py`, each red when its call is planted out | fixed (delta 1, Client: CI run 49049677410 judged 6 goldens across renderers; the plant goes red) |
| Client S2: native OpenGL on Windows lost its rerun rule | B40 item 4 restores it: every shader edit and Godot upgrade reruns native OpenGL on the owner's PC until a CI runner with a GPU does | fixed (delta 1, Client) |
| Architecture A1 = Wire SF1: O169 doesn't amend O102 | O169 declares `amends: [O102]`; the index now reads "amended by O153; amended by O169" | fixed (delta 1, Wire); its O155 part, delta 1 Wire N3, is folded in delta 1's fold |
| Architecture A2 = Wire SF2: `client_rendering.md` §6.5 and §7.4 are stale | §6.5 links O169's required Windows job and drops its copy of the draw command (`DRAW` owns it); §7.4 says an unasked fallback fails; O169's `owner_section` is §6.5. The document is 3,733 words, under its 3,737 | fixed (delta 1, Client) |
| Executor S1: two WIP spike commits on the branch | Owner ruled: squash-merge #132 | deferred, the author's per the owner's ruling (delta 1, Wire): squash merge; trigger, #132's merge |
| Architecture A3: the renderer line is parsed in two places | Rejected: they read different things (driver family, llvmpipe build), and a changed prefix fails every draw loudly | rejected (delta 1, Wire: the reason holds) |
| Architecture A4: `--no-xvfb` reads as "advisory" for the Windows job | `golden_run`'s docstring rewritten; judging is now its own `Judging` value (`build`, `cross-renderer`, `none`) | fixed (delta 1, Wire); `golden_job`'s docstring, delta 1 N1, folded in delta 1's fold |
| Architecture A5 = Wire N3: the ruleset verdict says only "O102" | Rejected: O169 now amends O102, so the record chain is traceable; the printed text is asserted by tests and the nightly's issue title | rejected (delta 1, Wire: the reason holds) |
| Trust N1 = Wire N4: `godot_env` is described as HOME and XDG only | CLAUDE.md and `tests/test_isolation.py` now say HOME, XDG and APPDATA | fixed (delta 1, Wire) |
| Wire N5: the console build's exit status relay is unmeasured | Measured on the owner's PC: `quit(3)` exits 3 from the console build, the GUI build, and through a pipe. `ci/godot.env`'s comment corrected: the GUI build relays the exit status too | fixed (delta 1, Wire: measured on the owner's PC; no log of it is in the tree) |
| Wire N6: spike run 49045589940 measured nothing | Correct: it failed in its probe (a quoting error), and only its UserInteractive reading stands. 49045795676 carries the measurements; the fold commit says so | fixed (delta 1, Wire); it reaches main only if the squash message keeps it (delta 1 Wire N5) |
| Executor N1: the installer's Windows branch is held by string asserts | Accepted as is: the required job runs that path on every PR, and the fold commit names it as the guard | rejected, accepted as is (delta 1, Wire: run 49049677410's Install Godot step ran that branch) |
| Executor N2 = Client N2: `driver_findings` matches "ANGLE" anywhere in the line | Rejected: every renderer line seen (llvmpipe, Metal GL, ANGLE on Metal, ANGLE on D3D11, NVIDIA native) classifies correctly; no device name containing ANGLE is known | rejected (delta 1, Client: the reason holds) |
| Client N1: "as on a player's machine" holds only at feature level 11 | O169 now names feature level 11 (shader model 5) | fixed (delta 1, Client) |

## Delta 1

Delta 1 (Client and rendering, Wire integrity) read the fold, `c609f82..9bb3053`: 0 BLOCKER, 0 SHOULD-FIX, 7 NIT, two
found by both. The reports are `delta1_client.md` and `delta1_wire.md`.

| Finding | What the author did | Status |
|---|---|---|
| Client N1 = Wire N1: `golden_job`'s and the module's docstrings describe the old `goldens` flag | Both rewritten for `Judging` and the driver check | fixed (delta 2) |
| Client N2 = Wire N2: `--cross-renderer` on an llvmpipe log skips the exact build key | `cross_renderer_key` refuses a log `RENDERER_LINE` matches; a test, red with the refusal planted out | fixed (delta 2: the plant goes red); its git-Mesa edge, delta 2 N1, folded in delta 2's fold |
| Wire N3: O155 (5) still says the D3D11 compile waits for the owner's PC | O169 also amends O155 | fixed (delta 2); naming the clause in O169's text, delta 2 N2, folded in delta 2's fold |
| Wire N4: §7.4 reads as the client refusing the fallback; §6.5's "the CI job" | "fails a golden run"; "both CI jobs" (3,736 words) | fixed (delta 2; the word count not recounted) |
| Wire N5: a squash merge would carry `c609f82`'s wrong citation | The PR description carries the squash message to use | fixed (delta 2: every claim in it checked against the branch diff and the spike runs) |

## Delta 2

Delta 2 (Client and rendering, Wire integrity) read delta 1's fold, `9bb3053..914d10a`, and PR #132's description:
0 BLOCKER, 0 SHOULD-FIX, 2 NIT. The report is `delta2.md`.

| Finding | What the author did | Status |
|---|---|---|
| N1: `cross_renderer_key` refuses only logs `RENDERER_LINE` parses, so a git build's Mesa (a space in its version) is judged across renderers | The refusal matches `llvmpipe` in any line; the test gains that log, red under the old condition | fixed (delta 3: the old condition and `if False:` each turn it red) |
| N2: O169's text never says which part of O155 it amends | One sentence: it amends O155 (5) only where the Direct3D 11 compile waited for the owner's PC (O169 stays under its family's 400 words) | fixed (delta 3: 345 words; the clause matches O155 (5)) |

## Delta 3

Delta 3 (Client and rendering, Wire integrity) read delta 2's fold, `914d10a..44b4c38`: 0 BLOCKER, 0 SHOULD-FIX, 1
NIT, and found that no line of an ANGLE run's log names llvmpipe (ANGLE on Vulkan over lavapipe would, on Linux
only, and fails loudly). The report is `delta3.md`.

| Finding | What the author did | Status |
|---|---|---|
| N1: O169's inserted sentence left a 145-character line | The record's body rewrapped at 120, its words unchanged | fixed, the author's: a whitespace-only change to a record, no code (no delta round) |
