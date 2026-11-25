# Kinematics: fold 1 (author's claims, for the delta round)

The author folded round 1 into `kinematics.md` from the owner's rulings (`rulings.md` KR1–KR4). Every "where" below
is the **author's claim**. A delta reader sets each finding's status (`fixed`, `deferred`, `rejected` or `open`) from
the tree, not from this file (O25).

The fold's root change: a move is now a whole number of 0.2 m steps, applied as a cyclic permutation of the swept
box's cells (§4.1). That removes the remap, the residual rule and the repaint, which most blockers were about.

## Blockers (26)

| Finding | Claimed where | How |
|---|---|---|
| X1, P3 (grid-dependent remap diffusion) | §2.1, §4.1 | whole steps only; values move verbatim |
| X2, P2, A11, D12 (residual rule, energy reference) | §4.1 | no cell-count change: a box on the lattice translates by whole cells |
| X3, P5 (conservation bar can't fail) | §5 rows 1–3 | bars compare against an independent `numpy.roll` reference and invariants |
| X4, A2, D2, T1, P1, W3, B1 (heals craters) | §4.1 | destroyed cells keep their state and move with the region |
| X5, D3, T11, S3 (air regions lose cells) | §4.1, §8 | displaced air keeps its labels; every region's cell count is invariant |
| X6, A1 (outcome outside a law; applier's Topology batch) | §4.1 | Topology permutes; no value is computed; the request follows PR 4b's `imagine` path |
| X7, T2, A3 (unnamed solids, one owner per cell) | §3.3 | the sweep reads cells: only the region's own cells and unowned air are free |
| A4, W1 (no vocabulary version) | §3.4, §6, §7.1 | K1 after 5b, as vocabulary v2 with the header bumped |
| A5 (three position copies) | §2.3 | `pose_um` is the one state; the present footprint is derived from integers |
| D1 (whole-cell bars false) | §4.1, §5 | the repaint is gone, so the whole-cell bars hold by construction |
| W2 (no carrier for movable data) | §2.3 | the movable block goes into the region table at construction |
| T3 (NPCs could shift) | §8 | the membrane checks the declared affordances before `parse_action`; K1 tests the refusal |
| P4 (vacating books destruction) | §4.1 | no `Destroy` in a move |

## Should-fix and nits

The other findings are claimed as follows; anything not listed is claimed as made moot by the root change, and a
delta reader may disagree:
- §2.2: X14, W10, W17, T6, P10, A12, A16 (shape, lattice, whole-range build check, caps).
- §3.1–§3.2: T4, T5, W5, W14, D6, D7, D10 (integer `steps`, `to` rules, refusals before writes, one per tick).
- §3.3: X15, T12, A13, A14 (no tolerance; objects and bodies in the sweep).
- §3.4: X8, T9, T10, A15 (vocabulary, authority, reach, wire).
- §4.2: X9, P6, P9, W15, W16, X13's fuel point (air, sources, pilots).
- §4.3: T7, X22 (cost, the counter).
- §5: X10, D5, D9, P8 (the bars named by members, with no outcome margin needed for a whole-cell door).
- §6: A7, W4, W6, W9, W11, W12, X20, X21, D8, D11, T13, T14 (formats, owners, breaks).
- §7.2: A8, A9, A10, T15, X13 (K2, the representation row, D38).
- §8: X16, S1, S2, S4, S5, S6, N1 (readings, the membrane, never perceivable, receipts, triggers).
- §9: W8, X18 (the slice).
- §10: A6, A18, X12, X17, X19 (revisions; no ledger term, so X17 is moot).
