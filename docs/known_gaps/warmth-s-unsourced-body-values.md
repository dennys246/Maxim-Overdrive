---
version: 1
id: warmth-s-unsourced-body-values
slug: warmth-s-unsourced-body-values
title: Warmth's basal metabolism, CSTR, layer depths, flow floor, sweat ceiling, radiating area and emissivity band have no primary source.
date: '2026-12-23'
kind: physics
gate: 'none: validation against cited data (AGENTS.md, outcome bars); each value is marked unsourced where data/ holds it'
closes_at: 'a primary source read for each value below, or a measured whole-body two-node dataset the plant is validated against; checklist "Warmth''s plant"'
---
**Warmth's basal metabolism, CSTR, layer depths, flow floor, sweat ceiling, radiating area and emissivity
band have no primary source.** The owner ruled (2026-12-23) that cited values go into `data/`, and values with no primary source go in marked
unsourced, never presented as cited. As of 2026-12-26:
- **Basal metabolism, about 80 W** (`sem_stimuli.md` §3.1, **M**): none found.
- **CSTR, the vasoconstriction coefficient** (O277 C7): its digit is unreadable in Gagge, Fobelets and Berglund's
  1986 listing (an OCR'd scan, the stand-in's source); 0.5 is held from ASHRAE 55, secondhand,
  and Ji et al. 2021 report 0.1 for 1986.
- **Radiating area:** tissue radiates over Ar/AD 0.73 of the skin (standing, Fanger 1970), read only as de Dear
  et al. (1997) quote it, never at Fanger (O279 amendment 9); tile §2.1's projected area toward a source (0.5 m²) is
  from memory. The shipped secant (ε 0.98 × 0.73) at 33.7 °C skin, air 12 K cooler (de Dear's one stated
  difference), gives h_r 4.42 W/m²·K, 1.8% below their 4.5, which may not be independent of the 0.73 they quote; no
  scatter, so no pass band; ASHRAE's 4.7 and Ichihara's 4.3, as they quote them, are context. Full area gave 6.06.
- **Skin emissivity outside its measured band:** ε 0.98 is Steketee's (1973, secondhand) to 14 μm; about 47% of
  34 °C skin's emission lies beyond it, and 10–18% of a 1100–1300 K flame's below 2 μm, where skin absorbs at an
  unsourced value (Planck; PHYS-6).
- **Layer depths** (`scripts/human_archetype.py`, [0.0001, 0.0021, 0.0121] m): Torvi and Dale (1994) as Jasiński 2003
  tabulates them, checked against Jasiński only (`physics_spike/body.md` §3); an unnamed secondary source gives the
  subcutis 18 mm; a review recalls Torvi's epidermis as 80 µm, unverified (Physics N7). One record tags them, and
  the skin ρc they weight, unsourced (O287).
- **Sweat ceiling, 33.3 g/min:** from memory. With the flow ceiling it sets the worst state behind the skin's
  0.2 °C quantum, partly resting on it (headroom: `body-rows-quanta-are-set-by-unsurvivable-states`).
- **Skin blood flow's vasoconstricted floor:** none cited. The maximum, 6–8 L/min (Charkoudian
  2003), and shivering at 4.9× resting metabolism (Eyolfson 2001) are in `data/` as the effectors' ceilings, 8 L/min
  (its abstract as a search summary quoted it, the range unsourced by its floor, O287) and
  400 W (unsourced: from memory); neither paper is read.
Each value's effect on the core is measured when the plant is built, against cited values' bars (checklist).
