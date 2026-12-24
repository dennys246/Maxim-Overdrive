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
2026-12-23).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on Q1, Q2, Q3 and C1–C7", the coordinator's recommendations, found building 5b PR (3b); then, after 3b's paper round 1, "accept the amendments" (amendments 2, 4 and 5,
marked below). They are the author's C1–C5 and C7, one module's contract, with C4 amended.
- **C1.** `tissue.skin`, K, one value per `skin` point, saved and digested; written by the `tissue` law (step 3,
  before the needs) and by the applier at `join`, the archetype's initial; tissue's first step on a body solves the
  steady profile (PH2-N3; amendment 5, ARCH-6: the applier computing it would write an outcome). A point's capacity is its column's (area × deepest depth × skin ρc); the core's is the body's less theirs.
- **C2.** `core/body/needs/warmth.py` and `data/needs/warmth.yaml`: the store `core` (K, bounds of physical
  impossibility only), the effectors `skin_blood_flow`, `sweat_rate` and `metabolic_rate`, cadence one tick, reading
  `tissue.skin`.
- **C3.** A need declares exchange fields into a body-law field in its file's `exchanges:` (need file v2); a target
  that isn't a body-law field is refused. Warmth's one, `warmth.skin` (per point), carries perfusion less the point's
  share of evaporation; tissue sums every exchange registered into its field, naming no need, and resets it.
  Amendment 2 (PHYS-1 to PHYS-3, ARCH-4): (a) the lag is one law step, not one tick, so it shrinks as the step is
  refined; (b) an exchange carries J per landing, so a cadence-N writer loses nothing; (c) `warmth.skin` is saved
  and digested, with its steady value at `join`; (d) a field's exchanges are summed in sorted key order.
- **C4, amended.** Tissue's sinks per point: convection and radiation, the exact secant per point (amendment 4), to a fixed reservoir. The reservoir
  (T_a, h_c) is world data, `data/world/tissue.yaml`; skin ε and ρc are the archetype's, so the archetype file's
  format version moves.
- **C5.** The `bodies` ledger is per-body J accumulators, one per signed term, derived and not saved; an exchange in
  flight counts as held.
- **C7.** The stand-in: Gagge 1971's two-node control on the core and area-mean skin signals (corrected, BF-8), set points and gains in
  the file's `stand_in`, ANALOG, moving into Maxim at M20.
- Its parameter values wait on the owner's ruling on the cited values.
