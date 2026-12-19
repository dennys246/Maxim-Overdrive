---
version: 1
id: O251
slug: full-heat-in-the-pool-air-fill-apart-merge-after-5b
title: "The debris pool holds each material's full heat, the air that fills a destroyed cell is its own line, and the mass ledger merges after 5b's code (owner, 2026-12-19)."
date: '2026-12-19'
who: owner
owner_section:
- log: world_model
  path: docs/design/world_model.md
  cell: cites §2
---
**The debris pool holds each material's full heat, the air that fills a destroyed cell is its own line, and the mass
ledger merges after 5b's code (owner, 2026-12-19).** Source: the coordinating session's questions on the step's first
heat design, which booked ρc_solid·T·V − ρc_air·T·V to the pool: the pool's J was then not a material's enthalpy, so
Phase 2's rubble would need the air term back, and the air that fills a destroyed cell (at the solid's temperature, up
to 542 °C at 0.2 m and 660 °C at 0.1 m) got heat from no source. Measured 2026-12-19 on eff62f1a, a 500 kW fire alone
for 180 s: that air holds 36.6 kJ and 0.067 kg at 0.2 m, 96.9 kJ and 0.163 kg at 0.1 m, about 0.12% of the destroyed
solid heat; no book counts its mass (§2: no gas in cells). Asked (relayed): "Do you accept the revised heat design for
the mass ledger: full heat in the pool, the air_fill line, and the air-fill known gap?"; the owner: "Awesome, agreed
with the revisions". On the order, the owner: "after 5b is ok" (both 2026-12-19, relayed by the coordinating
session). This record is the ruling. - **The pool** books each material's full ρc·T·V above 0 °C (amends O249's
"enthalpy" to that). - **`air_fill`** is its own digested line: the J it appeared with, its kg counted apart; the Known
gap `a-destroyed-cell-fills-with-air-at-the-solid-s-temperature` stands. - **The order:** the step merges after 5b's
code (within O236's "beside"), takes the digest scheme after 5b's `raw-2` and re-records the replay golden on CI's
Linux image (O152).
