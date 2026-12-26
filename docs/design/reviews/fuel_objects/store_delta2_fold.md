# 6.0b PR (2), delta round 2: statuses and the fold (c4b58c4a)

Seven readers reviewed `f35a6c7b..c4b58c4a` (P2, Ed5 (a), the delta-1 folds), each in an export without the sealed
set; their reports are `store_delta2_<lens>.md`. The mini gate passed on c4b58c4a before the round.

## Statuses, set by the readers (O25)

| Lens | Fixed | Deferred | Open | Rejected |
|---|---|---|---|---|
| Executor | E6, Ed1, Ed2, Ed3, Ed4, Ed5 (a) | E7, Ed5 (b) | – | – |
| Architecture | A3–A6, Ad1–Ad6 | A1, A2 (owner's (c)), A7 | – | – |
| Wire | Wd1–Wd5, Ad1/Td1/Ed4, Ad2, Ed5 (a), P2 (doc) | W1 (owner's (c)), Wd6, Fd1, Ed5 (b) | – | – |
| Physics | P2, Pd1, Pd2, Ed5 (a) | P3, P4 | – | – |
| Trust | Td1, Td2, Td3, Ed5 (a) | T1 (crash half, owner's (c)), Fd1 | – | – |
| Determinism | Dd1, Pd1/Ed2 | D3 (owner's (c)) | – | – |
| Performance | Fd2 | Fd1, F3, T2 (read half), F4 | – | – |

Nothing is open and nothing was rejected. The deferrals keep their triggers: ruling (c)'s commits, B94 (Fd1, F3,
T2), B67 (Ed5 (b)), `checklists.md` (P3, P4, A7, E7, Wd6).

## New findings and what was done

All are the author's actions, for the next delta to set.

| Finding | Done |
|---|---|
| Ae1 (SHOULD-FIX): a fourth producer of `too_small`, which subcell_solids §11.3 retires at S1 | The floor refuses `out_of_range`, the code §11.3 gives zero volume. Red with `too_small` back (6 failed) |
| Pe3, Fe1, Te1, Ae3, We1, Ee3 (NIT): `_seen_by_overlap` cites B95 | Cites B67 |
| Ae3, We2 (NIT): `store_fold.md` keeps the withdrawn header clause | The row marks it false and withdrawn, pointing at Ad1 |
| Ee1 (NIT): the inputs comment puts extent and overlap at construction | `Scene.from_dict` judges them at read; fuel against fuel and the store's limits at construction. The comment and the test docstring say so |
| Ee2 (NIT): `_crossed`'s `b2 <= 0` half untested | The spent-reach case runs swapped too; red with `b2 < 0` (1 failed) |
| Pe2, Ee4 (NIT): the cylinder's "micrometre over" rests on a float past the tie | Radius 1.001 mm reads; a new test refuses 1.0004 mm (1000 µm, a 2000 µm diameter) |
| Pe1 (NIT): the shell test computes the shells itself | A `checklists.md` line: the conduction step takes node volumes from one `fuel_geometry` function, and the test reads it |
| Ae2 (NIT): the floor lives in the fuel entries' check | B67's body: when the two-cell rule lands, both are one check where primitives are made |
| Determinism's note: 2.0005 mm reads at some origins only | B67's body: the rule says whether a primitive's corners are whole micrometres |

## With the owner

- The §1.2 cut "(D, DP probe f)" → "(DP probe f)" drops the D tag, which marks a claim derived from our own runs
  (Physics, Not findings); every other DP citation in fire_solid keeps it. Restoring it costs one word.
- Ruled 2026-12-26 (owner, relayed by the coordinator: "restore the D tag"): §1.2 reads "(D, DP probe f)" again,
  and §1.3's "judged on its geometry, never its box" loses "judged", a verb the rule does not rest on (its rule,
  geometry and never the box, stays). fire_solid stays at 5,903 words (`len(text.split())`). Author's action;
  delta 3 reads it.
