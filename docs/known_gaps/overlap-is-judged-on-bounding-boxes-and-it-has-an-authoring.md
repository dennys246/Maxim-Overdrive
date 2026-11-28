---
version: 1
id: overlap-is-judged-on-bounding-boxes-and-it-has-an-authoring
slug: overlap-is-judged-on-bounding-boxes-and-it-has-an-authoring
title: Overlap is judged on bounding boxes, and it has an authoring cost.
date: unknown
legacy:
  position: 11
  group: '**Known gaps (tracked, not gated yet):**'
kind: physics
gate: unknown
closes_at: 'unscheduled: per-cell ownership (design v2''s region id array) removes it, decided by the flames design; no step is named'
---
**Overlap is judged on bounding boxes, and it has an authoring cost.** Named solids may not overlap a later solid
(`scene._check_no_solid_overlaps`, and `imagination.place` for imagined objects), and a cylinder's box corners
count as its own, so two barrels close together can be refused although they don't touch. A solid window, sign or
vent inside a named wall is refused too, so such a wall must be split into pieces or left unnamed. Per-cell
ownership (design v2's region id array) removes both. Decided by the flames design (after R0–R1).
