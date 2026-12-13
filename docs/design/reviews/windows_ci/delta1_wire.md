# phase1/windows-ci: delta 1, Wire integrity

Read `c609f82..9bb3053`. Copied by the author from the reviewer's returned report (subagents could not write files);
statuses are in `round1_fold.md`.

**What ran:** PR #132 on `9bb3053`: windows-shaders (run 49049677410) passed with `--no-xvfb --rendering-driver
opengl3_angle --cross-renderer`, ANGLE on Microsoft Basic Render Driver (D3D11-10.0.26100.33648), ending `PASS (27
shots, 6 goldens across renderers, ...)`; golden passed; two prepush legs were still pending. The artifact against
the committed set reproduced O169's ΔE figures. Plants in a private copy of `9bb3053`: `golden_run` passing
`cross_renderer=False`, `judge` ignoring the flag, and `cross_renderer_key` accepting several sets each turned a
test red; unplanted, 71 passed. `lint_standards.py` passed; `records.py index` in the copy changed nothing; O102's
row reads "amended by O153; amended by O169". `client_rendering.md`: 3,737 words at `c609f82`, 3,733 at `9bb3053`.
Run 49045589940's probe printed uname, the adapter and UserInteractive before failing on `$PID`, a little more than
the fold's "only UserInteractive".

**New findings:** no BLOCKER, no SHOULD-FIX.

- **NIT 1, `scripts/golden_run.py::golden_job`:** the docstring describes the removed `goldens` bool; the module
  docstring's step 3 says frames are judged "keyed by the build the log names", which cross-renderer contradicts.
- **NIT 2, `golden_run.py::main` / `golden_compare.cross_renderer_key`:** `--cross-renderer` on an llvmpipe log skips
  `golden_key`'s refusal of another build; someone adding it to the Linux job to get past a Mesa bump would stop the
  goldens regenerating.
- **NIT 3, O155:** its (5) still says the D3D11 compile waits for the owner's PC; nothing amends it.
- **NIT 4, `client_rendering.md`:** §7.4's "unasked, it fails" reads as the shipped client refusing the fallback,
  though only `golden_run.driver_findings` fails it; §6.5's "B7 passes only when the CI job is green" now has two
  required jobs behind it.
- **NIT 5, the squash merge:** GitHub's default squash body joins the commit messages, so `c609f82`'s wrong spike
  citation would land beside its correction unless the squash message is edited.
