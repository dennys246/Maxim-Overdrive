---
version: 1
id: O190
slug: chemistry-v1-review-rulings
title: 'Chemistry v1''s rulings: epsilon is two derived bounds, heats close with Kirchhoff, the heat bound stays per kilogram of the object (owner, 2026-12-16 and 2026-12-17).'
date: '2026-12-17'
who: owner
owner_section: []
---
**Chemistry v1's rulings (owner, 2026-12-16 and 2026-12-17).** The first three were given while building, the rest on
review round 1's findings (`docs/design/reviews/chemistry_v1/`). This record, not the review README, is the ruling.
- **R1 (2026-12-16).** O179 R2's ε is derived from `fire_solid.md` §4.6's tolerances, never chosen.
- **R2 (2026-12-17, A2).** ε is two bounds, both derived from §4.6: the mass the cutoffs may drop (half the last
  digit of FDS's spread of mass lost, as a fraction of the object) and the heat they may leave, as a temperature
  (half the last digit of its surface-T spread, 0.05 K). A reaction can drop little mass and much heat, or the
  reverse, so one number bounds neither.
- **R3 (2026-12-16).** `fire_solid.md` §0's landing-order table is cut; the PR says so.
- **R4 (2026-12-17, Physics P1).** Heats close with Kirchhoff's law, in v1: each move's heat is given at its own
  temperature (a transition's `t_k`, a reaction's declared `heat_reference_k`), species carry a specific heat, and
  the Hess solve includes every name's ∫c dT, as FDS's Technical Reference Guide eqs. P.3 and P.4 do.
- **R5 (2026-12-17, Physics P3).** The truncation bound in temperature stays per kilogram of the object, each
  reactant weighed by its largest share; that a burnt-out node holds the heat on less mass is a known gap. The owner
  first ruled it per kilogram of what remains, on the author's claim that real kinetics would only need higher
  cutoffs; that claim was wrong (a higher cutoff raises k(T_cut)), and per remainder MaCFP's `PMMA1` reads 0.23 K at
  the lowest legal cutoff, 298.15 K, passing only at or below 283.1 K, below O179 R1's floor. Reversed the same day.
- **R6 (2026-12-17, Trust T2).** The feed graph is built once per catalogue; the load time left inside the file
  budgets is a known gap until step 8's content store sets recipe counts and a load-work budget.
- **R7 (2026-12-17, Trust DT1, the delta round's BLOCKER).** Chained solved compositions carry their error bound down
  the chain, each name is solved from the move that knows it best, and a solve coarser than an authored value's
  precision is refused only when no move knows it better; the fix gets one Trust boundary check on its own diff, not a
  further round.
