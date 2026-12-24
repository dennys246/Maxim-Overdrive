---
version: 1
id: warmth-s-unsourced-body-values
slug: warmth-s-unsourced-body-values
title: Warmth's basal metabolism, skin-blood-flow coefficients, layer depths and vasoconstricted floor have no primary source.
date: '2026-12-23'
kind: physics
gate: 'none: validation against cited data (CLAUDE.md, outcome bars); each value is marked unsourced where data/ holds it'
closes_at: 'a primary source read for each value below, or a measured whole-body two-node dataset the plant is validated against; checklist "Warmth''s plant"'
---
**Warmth's basal metabolism, skin-blood-flow coefficients, layer depths and vasoconstricted floor have no primary
source.** The owner ruled (2026-12-23) that cited values go into `data/` and that values with no primary source go in
marked as unsourced, never presented as cited. As of 2026-12-23 these have none:
- **Basal metabolism, about 80 W** (`sem_stimuli.md` §3.1, **M**): no primary source was found.
- **The stand-in's skin-blood-flow gains** (Gagge 1971's proportional laws, O277 C7): the coefficient on the core
  error is 120 in one implementation (pythermalcomfort) and 50 in an ASHRAE statement, and neither was read at a
  primary source. The author first quoted 200 from memory, which no source gave.
- **Layer depths** (`scripts/human_archetype.py`, [0.0001, 0.0021, 0.0121] m): the subcutis 10 mm against a
  secondary table's 18 mm attributed to Torvi and Dale (1994), not read at the paper.
- **The vasoconstricted floor of skin blood flow:** no cited value was found. The maximum, 6–8 L/min (Charkoudian
  2003), and shivering at 4.9× resting metabolism (Eyolfson 2001) have sources, still to be read by the author
  before they enter `data/`.
Each value's effect on the core is measured when the plant is built, against the cited values' bars (checklist).
