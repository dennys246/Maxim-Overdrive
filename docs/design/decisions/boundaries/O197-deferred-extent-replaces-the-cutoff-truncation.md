---
version: 1
id: O197
slug: deferred-extent-replaces-the-cutoff-truncation
title: The cutoff becomes a cited validity floor; deferred extent, first ruled, is superseded after its review; 6.1's code waits on it (owner, 2026-12-17).
date: '2026-12-17'
who: owner
owner_section: []
amends: [O179, O190]
---
**The cutoff becomes a cited validity floor (owner, 2026-12-17).** Rulings given in this session, R1–R3 first through
the coordinating session ("yes to all three of -f0's recommendations"). This record, not the note or the reviews, is
the ruling. The slug keeps the first proposal's name.
- **R1 (superseded by R5).** Deferred extent (`docs/plans/deferred_extent_note.md` §2) was to replace `fire_solid.md`
  §4.2's truncation bounds (O179 R2, O190 R2 and R5): progress below the cutoff kept as integer quanta, applied later.
- **R2 (superseded by R5).** Its wake thresholds were to be derived per node from §4.6's spreads.
- **R3.** 6.1's code waits until this design is built.
- **R4.** Each reaction cites T_valid, the lowest temperature its kinetics are claimed for; below it the reaction does
  not proceed. Given after the author found the fit would run at room temperature (`PMMA1`: 97% a year at 20 °C). Its
  clause on a deferred band above T_valid fell with R1.
- **R5.** Deferred extent is not built: its review (`docs/design/reviews/deferred_extent/`) found the floor of R4 does
  the work, while deferral carried eight BLOCKERs. The validity floor alone is the design: zero rate below the cited
  T_valid, exact stepping above (`docs/design/validity_floor.md`).
- **R6.** The floor's distance from FDS is measured, not bounded at load: 6.1's §4.6 runs use each set's cited floor
  and must pass §4.6's graded tolerances. A load-time bound admitted `PMMA1` floors only up to 309.7 K, forbidding any
  floor cited where data begin; FDS 6.11.1 has no pyrolysis threshold to share the floor. This amends O179 R2 (the
  truncation bound and its game window) and O190 R2 (the bound's derivation).
