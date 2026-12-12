---
version: 1
id: B47
slug: tests-are-deterministic-and-fast-no-wall-clock
title: Tests are deterministic and fast (no wall clock)
date: unknown
rule: Tests are deterministic and fast (no wall clock)
lands_with: 'the general scan: when a test reaches the wall clock of an exempt host module other than the slice''s and stage 1c''s (today spikes/specgen1b/serve.py), or the scan is built. The slice''s part landed 2026-12-03 (phase1/slice-week4), stage 1c''s 2026-12-12 (phase6/specgen1c-step3)'
status: open
---
Since #68 the gate runs `spikes/slice/tests`, and two of its server tests waited on the wall clock: the vendor-line test (2.95 s) and the hello deadline (0.9 s). The determinism scan passes them because `SPIKE_HOST` exempts the slice's server, `__main__` and voice modules (`docs/design/reviews/vertical_slice/port_fold.md`, round 1 Det S2, deferred by its reviewer). The check: a scan that fails a test which reaches a wall-clock read in an exempt host module.

**The slice's part landed (2026-12-03, `phase1/slice-week4`, owner's ruling in its review round 1).** A third such test had been added (2.93-2.96 s). The fix this row named went in: `Server.run(start_after_auth=True)`, and a clock the server takes for pacing and the hello deadline. Every slice server test now runs at test pacing, under 0.15 s each. A narrower check holds it: `spikes/slice/tests/conftest.py::_no_real_pacing` fails any slice test that builds a `Server` at the real pacing on the wall clock (it failed 17 tests before they moved); a test that hands the server its own clock may check the real pacing without waiting for it. Still waiting: the general scan this row names, for the other exempt host module, `spikes/specgen1b/serve.py`.

**Stage 1c's part landed (2026-12-12, `phase6/specgen1c-step3`, step 2's review: round 1 Det S1 and S2, delta Det N1).** Stage 1c's host is exempt by function, not by module. `tests/test_determinism.py::SPIKE_HOST_FUNCTIONS` names `spikes/specgen1c/host.py::wall_clock`, whose body may only read a monotonic clock. `SPIKE_HOST_CALLERS` names the sites that may reach it: `replay.py::main`, which hands the clock in, and the conftest guard's own test. A reach anywhere else fails the scan. `spikes/specgen1c/tests/conftest.py::_no_real_clock` makes the real clock raise in every stage 1c test. Still waiting: the general scan this row names, for `spikes/specgen1b/serve.py`, which stays exempt whole.
