---
version: 1
id: O194
slug: deferred-extent-replaces-the-cutoff-truncation
title: 'Deferred extent replaces the cutoff''s truncation bounds, its wake thresholds derived per node, and 6.1''s code waits on it (owner, 2026-12-17).'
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
- **R4 (`deferred_extent.md` §9, option (a)).** Each reaction cites T_valid, the lowest temperature its kinetics are
  claimed for, with provenance. Below T_valid the reaction does not proceed, a cited statement about the material,
  not an approximation; between T_valid and T_cut its progress is deferred. Given in this session after the author
  found that deferral would apply `PMMA1`'s fit at room temperature (0.99% a day, 97% a year).
