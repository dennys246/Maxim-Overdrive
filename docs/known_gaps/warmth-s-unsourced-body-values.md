---
version: 1
id: warmth-s-unsourced-body-values
slug: warmth-s-unsourced-body-values
title: Warmth's basal metabolism, stand-in parameters, layer depths, vasoconstricted floor, radiating area and emissivity band have no primary source.
date: '2026-12-23'
kind: physics
gate: 'none: validation against cited data (CLAUDE.md, outcome bars); each value is marked unsourced where data/ holds it'
closes_at: 'a primary source read for each value below, or a measured whole-body two-node dataset the plant is validated against; checklist "Warmth''s plant"'
---
**Warmth's basal metabolism, stand-in parameters, layer depths, vasoconstricted floor, radiating area and
emissivity band have no primary source.** The owner ruled (2026-12-23) that cited values go into `data/` and that values with no primary source go in
marked as unsourced, never presented as cited. As of 2026-12-23 these have none:
- **Basal metabolism, about 80 W** (`sem_stimuli.md` §3.1, **M**): no primary source was found.
- **Every stand-in parameter** (Gagge 1971's two-node control, O277 C7): the core and skin set points, the sweat and
  shivering gains, the basal skin blood flow and the vasoconstriction coefficient. The skin-blood-flow coefficient is
  120 in one implementation (pythermalcomfort) and 50 in an ASHRAE statement, neither read at a primary source; the
  author first quoted 200 from memory, which neither gave.
- **The radiating area:** tissue radiates every skin point to the ambient, the whole 2.007 m², where a standing body
  sees itself over part of it; tile §2.1's projected area toward a source (0.5 m²) is from memory too. de Dear et al.
  (1997, abstract) measured a whole-body h_r of 4.5 W/m²·K standing, the outcome the integrated radiation is
  validated against (PHYS-5, BF-7). The miss is predicted now (derived, ε 0.98, exact secant, full area): 5.87
  W/m²·K at 34 °C skin and 15 °C air, 6.16 at 25 °C air, 1.30× to 1.37× de Dear's, about 52 W too much loss at 15 °C;
  the built plant replaces this with its measured number at de Dear's conditions and area basis.
- **Skin emissivity outside its measured band:** ε 0.98 is Steketee's (1973, read secondhand) to 14 μm, yet about
  47% of 34 °C skin's own emission lies beyond 14 μm, and 10–18% of a 1100–1300 K flame's below 2 μm, where skin
  absorbs short-wave at an unsourced value (derived fractions, Planck; PHYS-6).
- **Layer depths** (`scripts/human_archetype.py`, [0.0001, 0.0021, 0.0121] m): the subcutis 10 mm against a
  secondary table's 18 mm attributed to Torvi and Dale (1994), not read at the paper.
- **The vasoconstricted floor of skin blood flow:** no cited value was found. The maximum, 6–8 L/min (Charkoudian
  2003), and shivering at 4.9× resting metabolism (Eyolfson 2001) have sources, still to be read by the author
  before they enter `data/`.
Each value's effect on the core is measured when the plant is built, against the cited values' bars (checklist).
