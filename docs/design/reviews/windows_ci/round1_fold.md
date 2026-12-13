# phase1/windows-ci: round 1 fold

Round 1 reviewed `c609f82` with five lenses (Executor, Architecture, Wire integrity, Client and rendering, Trust
boundary): 0 BLOCKER, 6 SHOULD-FIX (two pairs are the same finding), 14 NIT. The reports are the `round1_*.md` files
beside this one. "What the author did" is the author's account; each **Status** is set by a delta reviewer from the
tree (O25), and reads `open` until one does.

| Finding | What the author did | Status |
|---|---|---|
| Client S1: the job judges no goldens, so a uniform colour error passes | Owner ruled (2026-12-13): judge them. `golden_compare.cross_renderer_key` and `judge(..., cross_renderer=True)`; `golden_run --cross-renderer`; the job passes it; tests in `test_golden_compare.py` and `test_golden_run.py`, each red when its call is planted out | open |
| Client S2: native OpenGL on Windows lost its rerun rule | B40 item 4 restores it: every shader edit and Godot upgrade reruns native OpenGL on the owner's PC until a CI runner with a GPU does | open |
| Architecture A1 = Wire SF1: O169 doesn't amend O102 | O169 declares `amends: [O102]`; the index now reads "amended by O153; amended by O169" | open |
| Architecture A2 = Wire SF2: `client_rendering.md` §6.5 and §7.4 are stale | §6.5 links O169's required Windows job and drops its copy of the draw command (`DRAW` owns it); §7.4 says an unasked fallback fails; O169's `owner_section` is §6.5. The document is 3,733 words, under its 3,737 | open |
| Executor S1: two WIP spike commits on the branch | Owner ruled: squash-merge #132 | open |
| Architecture A3: the renderer line is parsed in two places | Rejected: they read different things (driver family, llvmpipe build), and a changed prefix fails every draw loudly | open |
| Architecture A4: `--no-xvfb` reads as "advisory" for the Windows job | `golden_run`'s docstring rewritten; judging is now its own `Judging` value (`build`, `cross-renderer`, `none`) | open |
| Architecture A5 = Wire N3: the ruleset verdict says only "O102" | Rejected: O169 now amends O102, so the record chain is traceable; the printed text is asserted by tests and the nightly's issue title | open |
| Trust N1 = Wire N4: `godot_env` is described as HOME and XDG only | CLAUDE.md and `tests/test_isolation.py` now say HOME, XDG and APPDATA | open |
| Wire N5: the console build's exit status relay is unmeasured | Measured on the owner's PC: `quit(3)` exits 3 from the console build, the GUI build, and through a pipe. `ci/godot.env`'s comment corrected: the GUI build relays the exit status too | open |
| Wire N6: spike run 49045589940 measured nothing | Correct: it failed in its probe (a quoting error), and only its UserInteractive reading stands. 49045795676 carries the measurements; the fold commit says so | open |
| Executor N1: the installer's Windows branch is held by string asserts | Accepted as is: the required job runs that path on every PR, and the fold commit names it as the guard | open |
| Executor N2 = Client N2: `driver_findings` matches "ANGLE" anywhere in the line | Rejected: every renderer line seen (llvmpipe, Metal GL, ANGLE on Metal, ANGLE on D3D11, NVIDIA native) classifies correctly; no device name containing ANGLE is known | open |
| Client N1: "as on a player's machine" holds only at feature level 11 | O169 now names feature level 11 (shader model 5) | open |
