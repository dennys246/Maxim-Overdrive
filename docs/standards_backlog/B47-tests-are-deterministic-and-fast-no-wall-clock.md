---
version: 1
id: B47
slug: tests-are-deterministic-and-fast-no-wall-clock
title: Tests are deterministic and fast (no wall clock)
date: unknown
rule: Tests are deterministic and fast (no wall clock)
lands_with: 'the reviewer''s trigger: either test over 3 s or flaking, or the slice server gaining a start-after-authentication hook. The author adds (2026-11-23): at the latest, the first post-tag slice session'
status: open
---
Since #68 the gate runs `spikes/slice/tests`, and two of its server tests still wait on the wall clock: the vendor-line test (2.95 s) and the hello deadline (0.9 s). The determinism scan passes them because `SPIKE_HOST` exempts the slice's server, `__main__` and voice modules (`docs/design/reviews/vertical_slice/port_fold.md`, round 1 Det S2, deferred by its reviewer). The check: a scan that fails a test which reaches a wall-clock read in an exempt host module. The fix it waits on (unverified): the loop takes the client's authentication before its first tick, so both tests can step a fake clock.
