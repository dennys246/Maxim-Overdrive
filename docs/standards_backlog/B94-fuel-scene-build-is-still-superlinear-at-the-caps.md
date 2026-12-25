---
version: 1
id: B94
slug: fuel-scene-build-is-still-superlinear-at-the-caps
title: A fuel scene's read and build still grow faster than linearly at the caps (6.0b PR (2) review, 2026-12-24)
date: '2026-12-24'
rule: 'Performance has budgets, measured, not guessed'
lands_with: 'the first scene or `imagine` batch from outside the repository (6.0b PR (4)''s `imagine`) or one that approaches the caps (2,000 objects, 4,096 entries or primitives), or B5''s turn-time budget for scene build and `place`'
status: open
---
6.0b PR (2)'s review (Performance F2–F5, Trust T2) measured a scene's fuel checks as quadratic: 65.5 s to build 2,000
rods (the `max_objects` cap), 67.8 s before 4,096 entries were refused, 50.9 s to read 4,096 entries against 4,096
boxes. Its fold added a box prefilter (`simcore.core.overlap_index`), the object count before the window, and a fuel
region named with no grid mask. Remeasured with the reviewer's bench (single runs, 0.06 m rods at 0.2 m): 1.65 s,
0.65 s and 2.3 s.

What stays superlinear, each measured in that run:
- **`regions.taken`** runs Maxim's name rule over every row for each new name, O(regions) per name. *Pre-existing*
  (the grid split, 6.0b PR (1)): every named paint pays it too. Most of the 1.65 s at 2,000 objects.
- **The fuel tables** are concatenated once per insert (`fuel.appended`), O(rows) per object: about 1.5 s of a
  profiled 10.5 s run at 2,000 objects.
- **`scene._check_no_solid_overlaps`**, primitive against primitive, 6.9 s at 4,096 primitives. *Pre-existing.*
- **The broad phase's worst case at read** (delta review Fd1): a box prefilter skips only pairs whose boxes are apart,
  and a rod's bounding square has four corners it never fills. 4,096 identical rod entries (radius 1 m) with 4,095
  small unnamed boxes in those corners send every pair to the exact test: 16,773,120 tests, 94.8 s CPU. Entries are
  unbounded in size at read and may overlap each other there; unnamed primitives may overlap each other. Scenes are
  repository-only today, so the owner deferred it here (2026-12-24). The fix is the exact test vectorised over the
  candidates in integer micrometres, with a differential test against `overlap.overlaps`; its trigger is the first
  scene or `imagine` batch from outside the repository.

Not checked: no test holds any of these to a time; B5 has no budget for scene build yet.
