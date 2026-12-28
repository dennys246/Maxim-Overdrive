---
version: 1
id: O274
slug: body-irradiance-is-its-own-unfunded-term-until-6-1b
title: 'Body irradiance is booked as its own unfunded term in the bodies ledger until 6.1b gives a flame a radiant share (owner, 2026-12-23).'
date: '2026-12-23'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §3.1
---
**Body irradiance is booked as its own unfunded term in the `bodies` ledger until 6.1b gives a flame a radiant share
(owner, 2026-12-23).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on
Q1, Q2, Q3 and C1–C7", then, after 3b's paper round 1, "accept the amendments" (amendment 1), and after its delta
round "agreed with your recommendations on Q-A, Q-B and Q-C", the coordinator's (Q-A, amendment 2). A heat source
(`world.HeatSource`) deposits all its power into cells, so the radiant flux a body absorbs, which `sem_stimuli.md`
§3.1 debits from the flame's unreceived share, has no share to debit: every watt a body absorbs is created. Splitting
a radiant fraction χ_r from the sources now, or deferring irradiance, were the other options.
- Body irradiance is computed and booked as its own named, unfunded signed term, so the `bodies` ledger closes and
  its residual stays a bug detector.
- World plus bodies, without that term and with two named boundary outflows (the exchange with `tissue.yaml`'s
  fixed reservoir and sweat's latent heat, which reach no cell), is a strict red conservation gate with the narrowest `raises=`, in a named
  fire scene with a derived tolerance, naming 6.1b's flame model (the χ_r split) as the step that flips it. A Known
  gap carries its measured number, per body and per scene (bodies don't shade, so it grows with the body count).
- Amended before merge: the first ruling booked it into the ledger's residual. The paper round (ARCH-9, PHYS-4)
  showed that hides a real conservation bug near any flame, and makes a red gate on the residual pass for any bug.
- Amendment 2 (Physics N2, Architecture N3): without the outflows the gate could never flip. Overdraw left
  unfunded after 6.1b is deferred, its trigger 6.1b's χ_r split.
