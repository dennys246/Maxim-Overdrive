---
version: 1
id: warmth-s-stand-in-departs-from-gagge-1986
slug: warmth-s-stand-in-departs-from-gagge-1986
title: Warmth's stand-in departs from Gagge 1986 in its mean body temperature and its caps.
date: '2026-12-24'
kind: physics
gate: 'none: an ANALOG controller''s divergence from its cited form, moving into Maxim at M20'
closes_at: 'the stand-in weighting the actual mean body by α(skin blood flow) and applying 1986''s caps, or Maxim''s controller replacing it (M20); checklist "Warmth''s plant"'
---
**Warmth's stand-in departs from Gagge 1986 in its mean body temperature and its caps.** O277 C7 (amendment 8,
owner, 2026-12-24) names Gagge, Fobelets and Berglund's 1986 two-node control (ASHRAE Trans 92(2B), appendix B, read
at an OCR'd scan); the switch from 1971 was built before it was ruled. These departures stand:
- **The mean body temperature's skin weight.** 1986 weights the set point's skin by 0.10 but the actual mean body by
  α = 0.0417737 + 0.7451832/(SKBF + 0.585417), 0.05 at its 90 L/(m²·h) cap to 0.73 at its 0.5 floor (SKBF in L/(m²·h)); the
  stand-in uses 0.10 for both. At the idle state (SKBF 1.65 L/(m²·h), O284) 1986's α is 0.376, so its warm body
  signal, which drives sweating, weights the skin 3.76× the stand-in's.
- **The caps.** 1986 caps skin blood flow at 90 L/(m²·h), about 3.0 L/min for this human, and sweating at RGSWL
  (500 g/(m²·h) in ASHRAE 55's form, about 16.7 g/min); the stand-in commands within the effector ranges, 8 L/min and
  33.3 g/min, so it can dilate 2.7× and sweat 2.0× past them. 1986 floors skin blood flow at 0.5 L/(m²·h); the
  effector's floor is 0, so the stand-in constricts past it once the cold skin signal passes 23.2 K (skin below
  10.5 °C).
- **No evaporative cap, drip rule or skin diffusion:** owned by `sweat-evaporates-whatever-the-air-holds`.
- **No respiratory heat loss** (the plant's, not the stand-in's): owned by `warmth-s-core-loses-no-heat-through-breath`.
- **Its rate.** The stand-in commands every tick it is due (0.1 s); Maxim acts at its cognition rate (D14), so at M20
  its commands will come slower and be held between (ANALOG), which the stand-in does not model.
