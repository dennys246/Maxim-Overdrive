---
version: 1
id: O277
slug: warmth-s-contract
title: 'Warmth''s contract: its module and file, the skin field, its exchange, the reservoir and the ledger (owner, 2026-12-23).'
date: '2026-12-23'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/bodies.md
  cell: §8.2
---
**Warmth's contract: its module and file, the skin field, its exchange, the reservoir and the ledger (owner,
2026-12-23).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on Q1, Q2, Q3 and C1–C7", the coordinator's recommendations, found building 5b PR (3b); after 3b's paper round 1, "accept the amendments" (amendments 2, 4 and 5); after its
delta round, "agreed with your recommendations on Q-A, Q-B and Q-C", the coordinator's (amendment 6, marked below).
- **C1.** `tissue.skin`, K, one value per `skin` point, saved and digested; written by the `tissue` law (step 3,
  before the needs), which on a body's join tick solves the steady profile (PH2-N3; amendment 5, ARCH-6; amendment 6,
  Q-C: no saved flag, no archetype initial; the applier writes only the exchanges' initials). Capacities as `sem_stimuli.md` §3.1.
- **C2.** `core/body/needs/warmth.py` and `data/needs/warmth.yaml`: the store `core` (K, bounds of physical
  impossibility only), the effectors `skin_blood_flow`, `sweat_rate` and `metabolic_rate`, cadence one tick, reading
  `tissue.skin`.
- **C3.** A need declares exchange fields into a body-law field in its file's `exchanges:` (need file v2); a target
  that isn't a body-law field is refused. Warmth's one, `warmth.skin` (per point), carries perfusion less the point's
  share of evaporation; tissue sums every exchange registered into its field, naming no need, and resets it.
  Amendment 2 (PHYS-1 to PHYS-3, ARCH-4): a one-law-step lag, J per landing, saved and digested with its initial at
  `join`, summed in key order (`bodies.md` §8.2).
- **C4, amended.** Tissue's sinks per point: convection and radiation, the exact secant per point (amendment 4), to a fixed reservoir. The reservoir
  (T_a, h_c) is world data, `data/world/tissue.yaml`; skin ε and ρc are the archetype's, so the archetype file's
  format version moves.
- **C5, amended.** The `bodies` ledger is per-body J, one signed term each, derived, not saved; an exchange in flight
  is held. Amendment 7 (Q1 (b), owner, 2026-12-24, relayed: "agreed with your recommendations on all six"): each
  need module states its stores' heat content, and `join` books it with the exchanges' initials and tissue's steady
  skin.
- **C7, amended.** The stand-in: Gagge 1986's two-node control (amendment 8, the same words: built before ruled; 1971's was
  misread; divergences a Known gap) on the core and area-mean skin signals (corrected, BF-8), set points and gains in
  `stand_in`, ANALOG, reading rows one tick late as an agent does (amendment 6, Q-B), moving into Maxim at M20.
