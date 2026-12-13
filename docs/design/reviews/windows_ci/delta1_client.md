# phase1/windows-ci: delta 1, Client and rendering

Read `c609f82..9bb3053`. Copied by the author from the reviewer's returned report (subagents could not write files);
statuses are in `round1_fold.md`.

**New findings:** no BLOCKER, no SHOULD-FIX.

- **NIT 1, `scripts/golden_run.py::golden_job`:** the docstring still describes a `goldens` bool and says a run off
  the CI image skips judging; under `cross-renderer` the Windows run is judged.
- **NIT 2, `scripts/golden_run.py::main` and `tests/test_client_project.py::test_the_golden_job_renders_under_xvfb_and_keeps_its_frames`:**
  nothing stops `--cross-renderer` on the Linux llvmpipe build; `cross_renderer_key` never checks that the log names
  another renderer, and the Linux job's guard is a substring test that still passes with the flag appended. At a
  Mesa or LLVM bump, the new build would be judged against the old goldens instead of failing with "no golden at",
  skipping §6.5's regeneration. Low likelihood: nothing passes the flag on Linux today.

**Checked, no finding:**

- §6.2's tolerance is unchanged: both modes go through `compare(...).findings()` with mean 1.0, p99.5 4.0, blob 64 px
  at ΔE > 10. Only the choice of golden set differs.
- No vacuous pass and no wrong reference: the glob `compat-llvmpipe-*-godot{ver}` is end-anchored (4.7.2 can't match
  4.7.20); zero or several sets raise, and become a finding; a missing golden is a finding; a missing frame raises;
  all six tier × scene pairs are judged; the tree holds exactly one set.
- `--cross-renderer` wins over `--no-xvfb` in `main`, so the Windows job, which passes both, is judged.
- Planted `golden_findings(..., cross_renderer=False)` in a private copy (`git archive 9bb3053`, whose tests load
  its own `scripts/`): the Windows-job test went red; its mismatch half asserts a `fire.png: mean ΔE` finding per
  tier.
- CI on `9bb3053`: windows-shaders run 49049677410 passed with `--cross-renderer` on its command line, ANGLE on
  Microsoft Basic Render Driver, ending `golden_run: PASS (27 shots, 6 goldens across renderers, cut-away, stick
  stability)`.
- O169's numbers, from that run's artifact against the committed set: laptop fire 0.110 / fuel 0.116, p99.5 0.858,
  blob 4 px; rig and max fire 0.181 / fuel 0.183, p99.5 1.251, blob 1 px. They match O169.
- The changed docs (§6.5, §7.4, O169, B40 item 4, CLAUDE.md) say what the code does.
