---
version: 1
id: sweat-evaporates-whatever-the-air-holds
slug: sweat-evaporates-whatever-the-air-holds
title: Warmth evaporates the whole sweat command whatever the air's humidity; there is no evaporative limit.
date: '2026-12-23'
kind: physics
gate: 'none: an ANALOG divergence named until the world has humidity'
closes_at: 'a humidity field (Phase 2 gas fields) and the evaporative limit at the skin; checklist "Warmth''s plant"'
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
with Gagge 1986's skin-dependent LR, 17.0 K/kPa. `sweat_rate`'s ceiling commands 1,349 W, about 4.1× that, and the
plant evaporates all of it.
