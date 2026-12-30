---
version: 1
id: O284
slug: warmth-conducts-through-the-tissue-and-the-blood
title: 'Warmth''s core conducts to the skin through the tissue as well as the blood, at Gagge 1986''s values (owner, 2026-12-24).'
date: '2026-12-24'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/bodies.md
  cell: §8.2
amends:
- O277
---
**Warmth's core conducts to the skin through the tissue as well as the blood, at Gagge 1986's values (owner,
2026-12-24).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on D1 through
D4", the coordinator's recommendation for D4 (add Gagge's passive core–skin conductance, primary, re-solve the
initials untuned, let the shivering stand), found by 5b PR (3b)'s code round (Bio-faithful BF3c-3); and "agreed on
69.78" for the blood's term.

- **Amends O277 C3.** The exchange `warmth.skin` carries the core's conduction to each skin point, less the point's
  share of evaporation: `Kᵢ = k·SBF·aᵢ/A + h·aᵢ`, Gagge, Fobelets and Berglund 1986's `(5.28 + 1.163·SKBF)` per
  m² (appendix B listing). `h` is `passive_conductance`, 5.28 W/(m²·K), applied per point by area; `k` is
  `blood_conductance`, 69.78 W/K per L/min (1.163 W·h/(L·K)), replacing 63.9 from memory (world_model §11). Both
  are primary in `data/needs/warmth.yaml`.
- **The initials are re-solved, not tuned.** Warmth's idle steady state in the 20 °C reservoir moves from core
  36.85 °C, skin 25.24 °C, 80 W to core 36.60 °C, skin 28.04 °C, skin blood flow 0.0550 L/min and 123.6 W: the core
  now sits below its set point, so the stand-in shivers, 55% over basal. The shiver stands; the cited subjects did
  not shiver at that air, which `known_gaps/warmth-s-resting-skin-is-2-4-k-cold.md` records.
- **Consequences.** The rows' quantum is re-derived on this plant (D1, `sem_stimuli.md` §2.2); the closed-form,
  steady-state and freeze tests carry `h·A` in the two-node conductance.
