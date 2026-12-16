---
version: 1
id: O179
slug: chemistry-cutoffs-sit-above-a-declared-ambient-cap
title: 'Physics D2: each reaction''s cutoff sits above a declared ambient cap, with a bounded truncation error (owner, 2026-12-14).'
date: '2026-12-14'
who: owner
owner_section: []
---
**Physics D2: each reaction's cutoff sits above a declared ambient cap, with a bounded truncation error (owner,
2026-12-14).** Source: the owner chose option (c) of planning_3 question 1 (`docs/design/reviews/planning_3/README.md`),
after asking whether oxygen, not cooling, is what stops the reaction. The answer given: pyrolysis is thermal and needs
no oxygen; oxygen limits the flame and char oxidation; a reaction stops when its fuel is spent or when it is cold
enough. This record, not the README, is the ruling.
- **R1.** Each reaction's T_cut is at least T∞,max + δ. T∞,max is a declared cap on a scene's `ambient_c` (default
  20 °C), and the scene loader refuses a warmer ambient; δ is a declared margin that cooling crosses. Both carry
  their provenance. A cutoff at or below the ambient never fires, because a cooling surface only approaches T∞.
- **R2.** The truncation error is bounded by k(T_cut)·t of each component's own initial mass over a named window t,
  weighted per reaction (mass fraction and |ΔH|), against one tolerance ε. The weight, ε and the source ε comes from
  are chemistry v1's to state. For verification, t is `fire_solid.md` §4.6's graded windows (at most 1,500 s); for
  the game, it is the sleep cap 6.2 sets.
- **R3.** `fire_solid.md` §4.2's 10⁻⁹ s⁻¹ definition and the v0 loader's `RATE_FLOOR_PER_S` check are replaced by
  the bound in R2, with the refusal test rewritten: a `CHEMISTRY` format rule change, carried by the v1 bump. Left in
  place beside R1, the two checks would refuse every `PMMA1` set.
- **Who builds it.** Chemistry v1 builds R2 and R3. The declared cap and the scene refusal land with whichever of
  chemistry v1 and 6.0b merges second. Still open under this ruling: the sleep cap (6.2) and the validation line,
  where chemistry v1 cites a room-temperature stability figure or records a Known gap.
