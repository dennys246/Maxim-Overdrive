---
version: 1
id: O98
slug: stage-1-s-labels-are-given-on-a-3d-page-not-the-sheet-s-svgs
title: Stage 1's labels are given on a 3D page, not the sheet's SVGs (owner, 2026-11-28).
date: '2026-11-28'
who: owner
owner_section: []
---
**Stage 1's labels are given on a 3D page, not the sheet's SVGs (owner, 2026-11-28).** The spec generator spike's SVG renders painted the isometric view's parts in centroid order, so 135 of 218 showed pixels of the wrong part. The owner labels all 218 on a 3D page that draws the same authored primitives, checked against a CPU ray cast (worst per-part miss 0.21%), under the frozen rubric and with no regeneration (plan §7). The fewer than 10 labels already given on the SVGs are discarded. This departs from plan §5 M6's four fixed views; the labelling instrument is redesigned for the next pre-registered round. The page and its tools are `spikes/specgen/labelling/`; the record is `research/specgen_spike/stage1/method.md`.
