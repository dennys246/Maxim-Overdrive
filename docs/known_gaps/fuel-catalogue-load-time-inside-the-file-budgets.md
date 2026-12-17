---
version: 1
id: fuel-catalogue-load-time-inside-the-file-budgets
slug: fuel-catalogue-load-time-inside-the-file-budgets
title: A full fuel catalogue inside today's file budgets can take most of an hour to load
date: '2026-12-17'
kind: performance
gate: 'none: no load-work budget; the files are bounded by size and entry counts only (fire_solid §5.1)'
closes_at: 'step 8, when the content store sets recipe counts and a load-work budget (O190 R6)'
---
`FuelCatalogue` judges every recipe at every corner of its variant box (up to 2⁸ = 256), and the truncation bound
and retention cap read the chemistry's feed graph at each (Review round 1, Trust T2). The graph and everything no
corner changes are now built once per catalogue. Measured on this branch against a chemistry at its budgets' worst
case (256 components, a chain of 255 reactions) with one 8-variant recipe of 8 loadings: the chemistry builds in
2.6 s and each recipe takes 0.16 s, the best of three runs on a Mac at load average 58 (runs of 0.16 to 0.47 s). The
16 MiB recipe budget holds about 13,700 such recipes, so a full directory would take about 37 minutes at that rate.
No game content comes near it (no recipe ships), and a load is once per world.
