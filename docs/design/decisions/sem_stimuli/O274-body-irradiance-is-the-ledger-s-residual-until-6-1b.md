---
version: 1
id: O274
slug: body-irradiance-is-the-ledger-s-residual-until-6-1b
title: 'Body irradiance is booked as the bodies ledger''s residual until 6.1b gives a flame a radiant share (owner, 2026-12-23).'
date: '2026-12-23'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §3.1
---
**Body irradiance is booked as the `bodies` ledger's residual until 6.1b gives a flame a radiant share (owner,
2026-12-23).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on Q1, Q2, Q3 and C1–C7", the coordinator's recommendations, found building 5b PR (3b). A heat source (`world.HeatSource`) deposits all its power into cells, so the radiant flux a body
absorbs, which `sem_stimuli.md` §3.1 debits from the flame's unreceived share, has no share to debit: every watt a
body absorbs is created. Splitting a radiant fraction χ_r from the sources now, or deferring irradiance, were the
other options.
- Body irradiance is computed and booked; the energy it adds is the ledger's residual, measured.
- A Known gap carries the residual's measured number, and a strict red conservation gate with the narrowest `raises=`
  names 6.1b's flame model (the χ_r split) as the step that flips it.
