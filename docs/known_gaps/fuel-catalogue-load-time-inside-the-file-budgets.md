---
version: 1
id: fuel-catalogue-load-time-inside-the-file-budgets
slug: fuel-catalogue-load-time-inside-the-file-budgets
title: A full fuel catalogue inside today's file budgets can take most of an hour to load
date: '2026-12-17'
kind: performance
gate: 'none: no load-work budget; the files are bounded by size and entry counts only (fire_solid §5.1)'
closes_at: 'the roadmap''s Load row: a verdict cache with the Store step (phase1/content-store), a world''s declared recipe set with 6.0b, and a load-work budget (O190 R6)'
---
`FuelCatalogue` judges every recipe at every corner of its variant box (up to 2⁸ = 256), and the truncation bound
and retention cap read the chemistry's feed graph at each (Review round 1, Trust T2). The graph and everything no
corner changes are now built once per catalogue. What is left scales with the feed graph's edges at each corner, and the
budgets allow about 8,000 (256 reactions of 32 yields each). Measured on this branch with an 8-variant recipe of 8
loadings (Mac, load average 48 to 58): a chain of 255 reactions costs 0.10 to 0.22 s per recipe (author's and Trust's
runs), and a dense graph 0.39 to 0.91 s (Trust, delta round DT2), most of it in `Feeds.largest`. The 16 MiB recipe
budget holds about 13,700 such recipes, so a full directory would take about 89 minutes at the dense graph's best
rate, more for recipes written compactly. No game content comes near it (no recipe ships), and a load is once per
world.
