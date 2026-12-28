---
version: 1
id: warmth-s-core-loses-no-heat-through-breath
slug: warmth-s-core-loses-no-heat-through-breath
title: Warmth's core loses no heat through breath; Gagge 1986's respiratory terms are omitted.
date: '2026-12-26'
kind: physics
gate: 'none: a validation departure from the cited model, sized here; no verification bar reads it'
closes_at: 'the evaporative-cap branch (O288), which adds the respiratory terms to warmth''s plant against its constant ambient humidity (owner, 2026-12-26)'
---
**Warmth's core loses no heat through breath; Gagge 1986's respiratory terms are omitted.** Gagge, Fobelets and
Berglund's two-node model (ASHRAE Trans 92(2B), appendix B, read at an OCR'd scan, lines 942–949) takes two
respiratory losses off the core's balance, `htcr = rm - (tcr - tsk)(5.28 + 1.163 skbf) - cres - eres - wk`:
latent, `eres = 0.017251·rm·(5.8662 - p_a)` (p_a in kPa; 5.8662 kPa is 44 mmHg), and dry,
`cres = 0.0014·rm·(34 - t_a)·ata·ff`, both in W/m². Warmth's plant books the heat made and the conduction to the skin
and nothing through the airway. The world has no humidity, so `p_a` has no source.

The size, derived (3b delta 2, BF3e-1, recomputed by the author and the coordinating session): at the idle state,
123.6 W made over 2.007 m² (rm 61.58 W/m²), in `tissue.yaml`'s 20 °C air at sea level (ata = 1; the scan never sets
ff, assumed 1 here), the loss is 12.4 W at 50% relative humidity, 10.1% of the heat made (latent 10.0 W, dry 2.4 W);
9.9 W saturated; 14.9 W dry. The plant therefore lacks a 12.4 W sink on the core, a tenth of the idle heat flow.

The error lands mostly in the controller's effort (3b delta 4 BF4-1, the idle state re-solved with the terms at
50% RH, rerun by the author): the stand-in shivers 13.3 W more (136.9 W against 123.6 W, +10.7%), and the sink grows
to 13.8 W with it. The temperatures move less, but an agent can feel the core's: 59 mK is about six quanta of
`core_temperature` (0.01 °C), while the skin's 33 mK is under one of `tissue_temperature`'s (0.2 °C) (delta 5 D5-2).
An agent learning the cost of cold air learns it without breath's share, and the step that closes this gap measures
the metabolic command and the core's row, not the skin's.

`breathe` is out of body vocabulary v1 (O173 R3); that rules the action, not this heat loss. A step that adds these
terms moves the idle initials and re-derives the core's quantum (`body-rows-quanta-are-set-by-unsurvivable-states`).
