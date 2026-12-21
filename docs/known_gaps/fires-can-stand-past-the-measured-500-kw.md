---
version: 1
id: fires-can-stand-past-the-measured-500-kw
slug: fires-can-stand-past-the-measured-500-kw
title: Fires can stand past the measured 500 kW.
date: '2026-12-19'
kind: physics
gate: tests/test_bodies.py::test_no_wall_holds_fires_past_the_measured_500_kw
closes_at: '6.1b, whose pilot sets no sphere source (torch_pilot.md §2); before then, before any logged host takes v0 ignite'
---
**Fires can stand past the measured 500 kW.** `actions.yaml`'s marked ceiling keeps one fire at the powers the
physics has been measured at, at most 500 kW. O224 R6 holds one live pilot per region, which stops two actors
stacking pilots on one wall (Physics F3 measured 1.0 MW before it). Nothing sums across kinds or regions. Measured
2026-12-19 on the alley: an unlogged host's v0 `ignite` of 500 kW on `wall_south`, then a kindle there, both apply,
and `sources` holds `fire:wall_south` and `pilot:1` at 500 kW each, 1.0 MW at one wall. Pilots on two regions whose
surfaces meet can sum likewise near the seam; that case is unmeasured. Logged hosts take no v0 `ignite` (O221), so a
logged session reaches only the second case.
