---
version: 1
id: O197
slug: deferred-extent-replaces-the-cutoff-truncation
title: The cutoff becomes a cited validity floor; deferred extent, first ruled, is superseded after its review; 6.1's code waits on it (owner, 2026-12-17).
date: '2026-12-17'
who: owner
owner_section: []
---
**Deferred extent replaces the cutoff's truncation bounds (owner, 2026-12-17).** The owner answered the three
questions of `docs/plans/deferred_extent_note.md` §7 "yes" in this session, and gave the same answer first through
the coordinating session ("yes to all three of -f0's recommendations"). This record, not the note, is the ruling.
- **R1.** Deferred extent, the note's §2, replaces `fire_solid.md` §4.2's truncation bounds (O179 R2, O190 R2 and R5)
  as the design to review: below T_cut a reaction's progress is kept as an integer count of quanta of ∫k dt and
  applied later by the exact update, never dropped. O179 R1's declared ambient cap and margin stay, as the boundary
  between stepped and deferred progress.
- **R2.** The wake thresholds are derived per node from `fire_solid.md` §4.6's spreads, as O190 R2 derived the bounds.
- **R3.** 6.1's code waits until this design is ruled after its review.
- **R4 (`deferred_extent.md` §9 as of dd2ff9d, option (a)).** Each reaction cites T_valid, the lowest temperature its
  kinetics are claimed for, with provenance. Below T_valid the reaction does not proceed, a cited statement about the
  material, not an approximation; between T_valid and T_cut its progress is deferred. Given in this session after the
  author found that deferral would apply `PMMA1`'s fit at room temperature (0.99% a day, 97% a year).
- **R5 (after the design review, `docs/design/reviews/deferred_extent/`).** R1 and R2 are superseded: deferred extent
  is not built. Its review found that the floor of R4 does the work: for real data T_valid sits above where the
  deferred band would run, so the accumulators would never run, while carrying eight BLOCKERs (a digest that breaks
  sleep's identical bits, 181–626 ms a step, overflow, objects that never sleep again), and that the floor itself
  needed a bound against §4.6's FDS runs. The owner chose the validity floor alone: below its cited T_valid a reaction
  does not proceed, above it it steps exactly, and the catalogue holds what the floor leaves out to §4.6's tolerance.
  `docs/design/validity_floor.md` holds the contract. R3 stands: 6.1's code waits until it is built.
- **R6 (after the floor's delta round).** The floor's distance from FDS is measured, not bounded at load: 6.1's §4.6
  verification runs use each set's cited floor and must pass §4.6's graded tolerances, red if a floor moves a graded
  feature past them. The load-time bound of R5 is dropped, since it admitted `PMMA1` floors only up to 309.7 K and so
  forbade any floor cited where the data begin; FDS 6.11.1 has no pyrolysis threshold to take the floor itself.
