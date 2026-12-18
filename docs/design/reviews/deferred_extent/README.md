# Deferred extent's design review

The design is `docs/design/deferred_extent.md` at `dd2ff9d`, with the links it made in `fire_solid.md` and
`fire_model.md`, the owner's rulings O194 and the proposal `docs/plans/deferred_extent_note.md`. A paper round, before
any code (`docs/code_review.md`, "Design reviews").

## Lenses

Executor, Architecture and Wire integrity (always), Physics and resolution, Determinism and replay, Performance (the
solid's per-node loop) and Bio-faithful integration (always, for a design). Each read independently and was not
given the author's reasons; their reports are kept here verbatim.

## Round 1

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 1 | 5 | 4 |
| Architecture | 2 | 7 | 3 |
| Wire integrity | 1 | 11 | 4 |
| Physics and resolution | 1 | 4 | 3 |
| Determinism and replay | 1 | 5 | 3 |
| Performance | 1 | 3 | 2 |
| Bio-faithful integration | 1 | 2 | 2 |

Five of the eight BLOCKERs are one finding seen by five lenses (E1, A2, W13, P1, B1): the inert regime below T_valid
overlaps the stepped one, and as an unbounded truncation it can drop pyrolysis §4.6's FDS verification grades. The
others: sleep moved into 6.1 without a ruling (A1), fire_solid §6 still states the retired law (W1), the digest of a
sleeping object differs from stepping (D1), and the heat test's `math.fsum` costs 181–626 ms a step (F1). Taken to the
owner before any fold, because the shared BLOCKER questions the design itself.

**Ids:** the reports cite the owner's rulings as O194, their id while the rounds ran. It collided with
`phase1/reach-ruling`'s O194, minted first, so this branch's record is O197 (`scripts/records.py renumber`); the
reports are kept verbatim.

## Delta round (fold `af7c00a..51f0861`: the validity floor)

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 1 | 1 | 3 |
| Architecture | 1 | 3 | 2 |
| Wire integrity | 1 | 4 | 2 |
| Physics and resolution | 1 | 1 | 2 |
| Determinism and replay | 0 | 1 | 1 |
| Performance | 1 | 0 | 0 |
| Bio-faithful integration | 1 | 1 | 0 |

Six BLOCKERs, one finding (DE1, DA1, DW1, DP1, DF1, DB1): a floor cited where real kinetics' data begin is refused by
§2's load-time bound against FDS, which admits `PMMA1` floors only up to 309.7 K. FDS 6.11.1 has no pyrolysis threshold
(its User's Guide, read), so it cannot take the floor itself. The owner ruled (O197 R6): the floor's distance from
FDS is measured in 6.1's §4.6 verification runs, not bounded at load.
