---
version: 1
id: fuel-catalogue-load-time-inside-the-file-budgets
slug: fuel-catalogue-load-time-inside-the-file-budgets
title: A full fuel catalogue inside today's file budgets takes minutes to load
date: '2026-12-17'
kind: performance
gate: 'none: no load-work budget; the files are bounded by size and entry counts only (fire_solid §5.1)'
closes_at: 'the roadmap''s Load row: a verdict cache with the Store step (phase1/content-store), a world''s declared recipe set with 6.0b, and a load-work budget (O190 R6)'
---
`FuelCatalogue` judges every recipe at every corner of its variant box (up to 2⁸ = 256). Until the floor's build the
truncation bound read the feed graph at each corner through `Feeds.largest`, whose cost scaled with the graph's edges;
that bound and `Feeds.largest` are gone (O197 R6). What is left per corner is the joint loading and the retention cap.
The cap's worst shape is not the dense graph but loadings that each reach many liquids (Trust T1, round 1 of the
floor's build): 32 loadings each reaching 96 liquids, 8 variants, a 1,470-byte recipe. Its density per loading, the
least of the liquids it can become, was recomputed at every corner, 98% of the build; the build finds it once per
catalogue now, so the liquids reached no longer cost per corner and the worst shape is the most loadings at the most
corners, which this shape has (Trust TD1). Marginal cost of a recipe once the chemistry and its graph are built ((t of 9 recipes − t of 1) / 8,
best of 3, Mac, two runs at load average about 130): 0.37 and 1.04 s before, 0.018 and 0.019 s after (Trust measured
0.107 and 0.196 s before at a lower load); Trust DT2's dense graph (256 components, 7,168 edges) takes 0.0098 s. The
16 MiB recipe budget holds about 11,400 recipes of 1,470 bytes, so a full directory of the worst shape takes about
3.5 minutes here, more for recipes written compactly, plus the chemistry (0.5 to 1.3 s). Both probes are in
`docs/design/reviews/validity_floor_build/README.md`. No game content comes near it (no recipe ships), and a load is
once per world.
