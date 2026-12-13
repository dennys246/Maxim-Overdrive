# phase1/windows-ci: delta 2, Client and rendering and Wire integrity

Read `9bb3053..914d10a` and PR #132's description. Copied by the author from the reviewer's returned report
(subagents could not write files); statuses are in `round1_fold.md`.

**What ran** (an export of `914d10a` under `<scratchpad>`, `PYTHONDONTWRITEBYTECODE=1`, another worktree's venv
read-only): `pytest tests/test_golden_compare.py tests/test_golden_run.py`, 47 passed. Plant: the refusal's
condition in `cross_renderer_key` replaced by `if False:` turned `test_an_llvmpipe_run_is_never_judged_across_renderers`
red (1 failed, 25 passed); restored, it passes. Probe: `golden_key` and `cross_renderer_key` on an llvmpipe log
whose Mesa version is a git build (N1).

## Status of the Delta 1 rows

| Finding | Status | What was checked |
|---|---|---|
| Client N1 = Wire N1 | fixed | The module docstring names `DRAW` and the driver check (`driver_findings`), and the cross-renderer judge; `golden_job`'s docstring describes `Judging`; neither mentions `goldens` |
| Client N2 = Wire N2 | fixed | `cross_renderer_key` refuses any log `RENDERER_LINE` matches; the test covers the exact build and a new LLVM and goes red with the refusal planted out; `judge` turns the `ValueError` into a finding, so `golden_run` fails. Residual edge: N1 |
| Wire N3 | fixed | O169's frontmatter amends O102 and O155; O155's rows in `boundaries.md` and `decisions_index.md` read "live; amended by O169"; the indexes were regenerated. Wording: N2 |
| Wire N4 | fixed | §7.4: "unasked, it fails a golden run (O169)"; §6.5: "B7 passes only when both CI jobs are green". The 3,736 words not recounted |
| Wire N5 | fixed | The squash message cites 49045795676 as the measuring run (27 shots on Basic Render Driver, D3D11-10.0.26100.33648) and 49049677410 as the judged run (6 goldens), never 49045589940; its numbers match `delta1_client.md` and O169 |

Wire N5, the squash message checked against the branch diff: `windows-shaders` on `windows-2025` under Git Bash with
`--no-xvfb --rendering-driver opengl3_angle --cross-renderer`; the golden, cut-away and stability scenes match
`draw_all`; `godot.env` pins the win64 console binary; `install_godot.sh` maps `MINGW64_NT*/x86_64`, extracts with
Windows' `tar`, moves APPDATA and LOCALAPPDATA and strips `\r`; `godot_env` moves APPDATA and LOCALAPPDATA;
`REQUIRED` gains `windows-shaders`; O169 amends O102 and O155; `nightly.yml` runs `check_ruleset` daily. Run
49045795676 drew its 27 shots through ANGLE although its step asked for `opengl3` (round1_executor); the message's
own bullet on the fallback covers it. "Delta 2: to follow" and "Gate: to follow" are honest; the PR isn't ready
until both are filled.

## Findings on the fold diff

0 BLOCKER, 0 SHOULD-FIX, 2 NIT.

**N1 (NIT), `scripts/golden_compare.py::cross_renderer_key`: the refusal matches the strict `RENDERER_LINE`, not
llvmpipe itself.** A Mesa whose version holds a space, a git build printing `Mesa 25.3.0-devel (git-abc123) -
Compatibility - … llvmpipe (LLVM 21.1.0, 256 bits)`, doesn't match `RENDERER_LINE`'s `\S*`. Measured on that log:
`golden_key` refuses it, and `cross_renderer_key` accepts it and returns the committed set's key, so an llvmpipe
run under `--cross-renderer` is judged against another build's goldens instead of refused. Likelihood low: the
golden image pins Mesa by package version, and only the Windows job passes `--cross-renderer`, where the driver
check refuses non-ANGLE drivers. Fix (unverified): refuse any line containing `llvmpipe`, with that log as a second
test case.

**N2 (NIT), O169's record: its text never names O155.** `amends:` lists O155 and O155 reads "amended by O169", but
O169's body never says which clause it replaces, O155 (5)'s "its shader compile on D3D11 waits for the owner's PC";
O153 sets the pattern ("This amends O102's names and nothing else in it"). A reader of O155 (5) has to infer the
clause from O169's coverage paragraph. Fix (unverified): one sentence in O169, within its family's budget.

Nothing else in the fold diff is a defect: `main`'s `Judging` wiring is consistent (`--cross-renderer` wins over
`--no-xvfb`; `none` prints its own line), the test asserts the refusal's message, not just any `ValueError`, and the
generated indexes are tool output.
