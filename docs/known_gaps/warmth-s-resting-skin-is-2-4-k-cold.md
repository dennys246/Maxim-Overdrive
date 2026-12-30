---
version: 1
id: warmth-s-resting-skin-is-2-4-k-cold
slug: warmth-s-resting-skin-is-2-4-k-cold
title: Warmth's resting skin at 20 °C air is about 2.4 K colder than measured, and it shivers where subjects did not.
date: '2026-12-24'
kind: physics
gate: 'none: validation against cited data (CLAUDE.md, outcome bars)'
closes_at: 'the radiating area and loss coefficients validated (warmth-s-unsourced-body-values), then the steady skin and metabolism re-measured against the cited values'
---
**Warmth's resting skin at 20 °C air is about 2.4 K colder than measured, and it shivers where subjects did not.**
The idle steady state (`data/world/tissue.yaml`'s 20 °C reservoir, Gagge 1986's core–skin conductance, O284) puts
every skin point at 28.04 °C, the core at 36.60 °C, and the stand-in shivering at 123.6 W, 55% over the 80 W basal
(before O284: skin 25.24 °C, core 36.85 °C, no shiver; 24.37 °C before Fanger's Ar/AD 0.73, O279 amendment 9).
Gorini Pereira et al. (2025, Front Physiol, doi:10.3389/fphys.2025.1645475; placebo arm, n = 11, semi-recumbent, in
shorts, 6 h at 20 °C, 50% RH) measured mean skin about 30.4 ± 0.5 °C after 3.5 to 6 h (fig. 5C, read by eye), radiant
temperature and air speed not reported; Benedict (1925, read secondhand) reports about 30 °C. They chose 20 °C as
"above the human shivering threshold" and report "we did not observe shivering" (mechanomyography and a bedside
scale, no change). Their placebo energy expenditure is given twice and disagrees: 456 ± 67 kcal over 6 h in the
abstract (about 88 W), 1,825.4 ± 258.5 kcal in the results (about 354 W); no resting rate is reported. So a 55%
shiver does not fit their resting subjects, whichever figure holds. The miss is structural, not a gain: the skin
sits where the heat made balances convection and radiation over the whole 2.007 m², and the core below its set
point drives the shiver, so both move only with the loss coefficients, the radiating area (secondhand, its own gap)
and the stand-in's set points, and the subjects were not shown to be at steady state. No gain is tuned to close it.
