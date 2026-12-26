---
version: 1
id: warmth-s-unsourced-body-values
slug: warmth-s-unsourced-body-values
title: Warmth's basal metabolism, stand-in's CSTR, layer depths, vasoconstricted floor, radiating area and emissivity band have no primary source.
date: '2026-12-23'
kind: physics
gate: 'none: validation against cited data (CLAUDE.md, outcome bars); each value is marked unsourced where data/ holds it'
closes_at: 'a primary source read for each value below, or a measured whole-body two-node dataset the plant is validated against; checklist "Warmth''s plant"'
---
**Warmth's basal metabolism, stand-in's CSTR, layer depths, vasoconstricted floor, radiating area and
emissivity band have no primary source.** The owner ruled (2026-12-23) that cited values go into `data/` and that values with no primary source go in
marked as unsourced, never presented as cited. As of 2026-12-24:
- **Basal metabolism, about 80 W** (`sem_stimuli.md` §3.1, **M**): no primary source was found.
- **CSTR, the vasoconstriction coefficient** (O277 C7): its digit is unreadable in Gagge, Fobelets and Berglund's
  1986 listing (an OCR'd scan, which sources the stand-in's other values); 0.5 is held from ASHRAE 55, secondhand,
  and Ji et al. 2021 report 0.1 for 1986.
- **The radiating area:** tissue radiates over Ar/AD 0.73 of the skin (standing, Fanger 1970), read only as de Dear
  et al. (1997) quote it, never at Fanger (O279 amendment 9); tile §2.1's projected area toward a source (0.5 m²) is
  from memory. Measured from the shipped secant (ε 0.98 × 0.73): h_r 4.42 W/m²·K at 33.7 °C skin and air 12 K cooler
  (de Dear's one stated difference): 4.42, 1.8% below 4.5; no scatter, so no pass band; the range (ASHRAE 4.7,
  Ichihara 4.3, as de Dear quote them) is context (O279 amendment 9). Full area gave 6.06, 1.37×.
- **Skin emissivity outside its measured band:** ε 0.98 is Steketee's (1973, read secondhand) to 14 μm, yet about
  47% of 34 °C skin's own emission lies beyond 14 μm, and 10–18% of a 1100–1300 K flame's below 2 μm, where skin
  absorbs short-wave at an unsourced value (derived fractions, Planck; PHYS-6).
- **Layer depths** (`scripts/human_archetype.py`, [0.0001, 0.0021, 0.0121] m): the subcutis 10 mm against a
  secondary table's 18 mm attributed to Torvi and Dale (1994), not read at the paper. One record tags every point's
  depths, and the skin's ρc weighted by them, unsourced (O287).
- **The vasoconstricted floor of skin blood flow:** no cited value was found. The maximum, 6–8 L/min (Charkoudian
  2003), and shivering at 4.9× resting metabolism (Eyolfson 2001) are in `data/` as the effectors' ceilings, 8 L/min
  (secondhand: its abstract as a search summary quotes it; the range takes its floor's tag, unsourced, O287) and
  400 W (unsourced: from memory); neither paper is read.
Each value's effect on the core is measured when the plant is built, against the cited values' bars (checklist).
