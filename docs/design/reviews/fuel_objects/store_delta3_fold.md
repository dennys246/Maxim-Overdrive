# 6.0b PR (2), delta round 3: the fold of 567557d6

Delta round 3 read `c4b58c4a..567557d6` (delta 2's fold, with the owner's D-tag ruling of 2026-12-26) through
Executor, Architecture, Wire and Trust. Determinism did not run: the fold changes a refusal's code and texts, and
reaches no digest. The mini's gate printed `prepush: PASS 567557d650ec` on the commit read.

## Statuses, set by the readers

| Lens | Fixed | Deferred | Open | Rejected | New |
|---|---|---|---|---|---|
| Executor (`store_delta3_executor.md`) | 4 | 2 | 0 | 0 | none |
| Architecture (`store_delta3_architecture.md`) | 12 | 4 | 0 | 0 | Af1 (NIT) |
| Wire (`store_delta3_wire.md`) | 6 | 5 | 0 | 0 | none |
| Trust (`store_delta3_trust.md`) | 5 | 2 | 0 | 0 | none |

Every deferral names its holder and trigger in its report: the owner's ruling (c) (the commit in which Simulation
owns the store, and the digest commit), B94 (Fd1), B67 (Ed5 (b), Ae2), PR (4) (E7) and `checklists.md` (A7, Wd6,
Pe1). Each reader confirmed the D tag as ruled: §1.2 reads "(D, DP probe f)", fire_solid counts 5,903 words, and
the cut word, §1.3's "judged", carries no rule (the bold lead line still says overlap is judged on present geometry).
567557d6's mutation proofs reproduced: Ae1's (6 failed) in all four lenses, Ee2's (1 failed) in Executor and Wire.

## The new finding and the author's action

| Finding | Action |
|---|---|
| Af1 (NIT): B67's body names the floor's function and code (`scene_fuel.check_entries`, `out_of_range`), a copy no design holds, already corrected once in delta 2 | The parenthetical is gone; B67 says what the floor refuses and why, and the code and the function live only in the code and its gate row. Index regenerated |

Af1's fix is a backlog row's body only; no code changed, so no delta round 4 runs on it. Its status is the author's
until the next round on this branch reads it.

## Unverifiable in an export

`test_records.py::test_lint_records_runs_alone_on_this_repository` needs git (Architecture, Wire); the mini's gate
ran it on 567557d6 and passed.
