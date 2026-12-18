---
version: 1
id: fuel-catalogue-load-time-inside-the-file-budgets
slug: fuel-catalogue-load-time-inside-the-file-budgets
title: A full fuel catalogue inside today's file budgets can take minutes to load
date: '2026-12-17'
kind: performance
gate: 'none: no load-work budget; the files are bounded by size and entry counts only (fire_solid §5.1)'
closes_at: 'the roadmap''s Load row: a verdict cache with the Store step (phase1/content-store), a world''s declared recipe set with 6.0b, and a load-work budget (O190 R6)'
---
`FuelCatalogue` judges every recipe at every corner of its variant box (up to 2⁸ = 256), and the retention cap reads
the chemistry's feed graph there (Review round 1, Trust T2). Until the floor's build the truncation bound read it too,
through `Feeds.largest`, whose cost scaled with the graph's edges at each corner, about 8,000 inside the budgets (256
reactions of 32 yields each); that bound and `Feeds.largest` are gone (O197 R6). Measured at the floor's build with
Trust DT2's dense case (256 components, 7,168 edges, one recipe of 8 loadings and 8 variants), as the marginal cost of
a recipe once the graph is built ((t of 9 recipes − t of 1) / 8, best of 3, two runs each, Mac, load average 45 to
68): 0.010 and 0.051 s per recipe, against 1.03 and 1.29 s on `main` in the same minutes. The graph and the chemistry
are built once per catalogue (0.7 to 1.3 s here). The 16 MiB recipe budget holds about 13,700 recipes of DT2's 1,225
bytes, so a full directory would take about 2 to 12 minutes, against about 89 before; more for recipes written
compactly. The probe is in `docs/design/reviews/validity_floor_build/README.md`. No game content comes near it (no
recipe ships), and a load is once per world.
