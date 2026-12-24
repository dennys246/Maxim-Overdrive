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
2026-12-23).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on Q1, Q2, Q3 and C1–C7", the coordinator's recommendations, found building 5b PR (3b). They are the author's C1–C5 and C7, one module's contract, with C4 amended.
- **C1.** `tissue.skin`, K, one value per `skin` point, saved and digested; written by the `tissue` law (step 3,
  before the needs) and by the applier at `join`, at the steady state for the body's initials at the ambient
  (PH2-N3). A point's capacity is its column's (area × deepest depth × skin ρc); the core's is the body's less theirs.
- **C2.** `core/body/needs/warmth.py` and `data/needs/warmth.yaml`: the store `core` (K, bounds of physical
  impossibility only), the effectors `skin_blood_flow`, `sweat_rate` and `metabolic_rate`, cadence one tick, reading
  `tissue.skin`.
- **C3.** A need declares exchange fields into a body-law field in its file's `exchanges:` (need file v2); a target
  that isn't a body-law field is refused. Warmth's one, `warmth.skin` (W per point), carries perfusion less the point's
  share of evaporation; tissue sums every exchange registered into its field, naming no need, and resets it. The
  one-tick lag this makes is the scheme the core node's bar is derived for (`bodies.md` §11).
- **C4, amended.** Tissue's sinks per point: convection and linearised radiation to a fixed reservoir. The reservoir
  (T_a, h_c) is world data, `data/world/tissue.yaml`; skin ε and ρc are the archetype's, so the archetype file's
  format version moves. The author had leaned to one file.
- **C5.** The `bodies` ledger is per-body J accumulators, one per signed term, derived and not saved.
- **C7.** The stand-in: Gagge 1971's proportional laws on the core and area-mean skin errors, set points and gains in
  the file's `stand_in`, ANALOG, moving into Maxim at M20.
- Its parameter values wait on the owner's ruling on the cited values.
