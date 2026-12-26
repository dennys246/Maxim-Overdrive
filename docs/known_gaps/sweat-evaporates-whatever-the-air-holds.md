---
version: 1
id: sweat-evaporates-whatever-the-air-holds
slug: sweat-evaporates-whatever-the-air-holds
title: Warmth evaporates the whole sweat command whatever the air's humidity; there is no evaporative limit.
date: '2026-12-23'
kind: physics
gate: tests/test_warmth.py::test_a_skin_under_any_accepted_file_stays_physical_without_raising
closes_at: 'the evaporative-cap branch (O288): E_max, its drip rule, skin diffusion and its condensation branch against a constant ambient humidity in tissue.yaml; a humidity field (Phase 2 gas fields) later makes that ambient a field'
---
**Warmth evaporates the whole sweat command whatever the air's humidity; there is no evaporative limit.** Warmth's
exchange carries each point's share of `sweat_rate` × the latent heat (O277 C3). The world has no humidity field, so the
air's capacity to take vapour (skin wettedness at most 1, the ambient vapour pressure) is not modelled, where Gagge's
own two-node model caps evaporation at E_max = (p_sk,s - p_a)/R_e (Gagge, Fobelets and Berglund 1986, appendix B,
read at an OCR'd scan). In a hot, saturated room a body
sweating at its command cools as if the air were dry, and a controller that learns from it would learn, as a prediction
with no NPC run behind it yet, that sweating always works (BF-6). The size, derived: at the skin set point (33.7 °C) in
`tissue.yaml`'s 20 °C air at 100% relative humidity, nude, E_max = LR·h_c·(p_sk,s - p_a)·A is 326 W (LR 16.5 K/kPa,
ASHRAE as de Dear 1997 quote it; h_c 3.4; 2.895 kPa by the Antoine form pythermalcomfort uses; 2.007 m²), or 336 W
with Gagge 1986's skin-dependent LR, 17.0 K/kPa. `sweat_rate`'s ceiling commands 1,359 W, about 4.1× that, and the
plant evaporates all of it. Gagge's drip rule (sweat past the critical wettedness, 0.85, drips) and skin diffusion
(0.06 of E_max on unwetted skin) are omitted with it. **The cold side** (found in 3b's delta 1, Trust N-A): a cold
skin's vapour pressure falls, so E_max falls to zero and, below the air's dew point, goes negative: vapour condenses
and warms the skin (Gagge's condensation branch, `emax.lt.0.`), yet the plant still evaporates the command. An
accepted file (set points 1 K, sweat ceiling 2e6 g/min) drives the skin below 0 K, to −45.9 K on the step after tick
5 (−103.1 K at its lowest unguarded, at 2.448 MJ/kg). Tissue raises (`SkinBoundExceeded`) and rolls the tick back, so
a world built from that file never advances; the red gate holds the case. The skin's 0.2 °C quantum was derived on this uncapped law
(`body-rows-quanta-are-set-by-unsurvivable-states`), so it may move when the cap lands.
