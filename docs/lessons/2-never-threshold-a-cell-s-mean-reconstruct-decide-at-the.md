---
version: 1
id: 2
slug: never-threshold-a-cell-s-mean-reconstruct-decide-at-the
title: 'Never threshold a cell''s mean: reconstruct, decide at the point, integrate'
date: '2026-11-16'
section: World and physics
amended: []
---
**Averaging then applying a threshold is not applying a threshold then averaging, and the error grows with the
cell size.** *Evidence:* burning as a threshold on cell-mean temperature converged slowly and left the coarse grid far
off (the degradation driver 1.3–1.5× larger at one grid than another while mean temperature agreed within 1 °C);
cell-mean ignition took 1,350 s at 0.2 m against a closed form of 5.2 s; wall heat exchange gave 104 MJ/m² against a
converged 48. *Consequence:* a CLAUDE.md physics standard; every law reconstructs the sub-cell profile, evaluates the
law on it, and integrates.
