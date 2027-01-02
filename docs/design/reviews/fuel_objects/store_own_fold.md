# The store-ownership commit's rounds: where each finding ended

The round on c5905641 ("the world owns the fuel store") and its three deltas, on 2a46e74a, 6a4d9cac and fac19736. Each
status below was set by a reader from the tree (O25), in the report named, except Ef1, whose status is the author's. The
rounds stopped after the delta on fac19736 (0 BLOCKER, 0 SHOULD-FIX), on the coordinating session's call, accepted by
the owner on 2026-12-27 ("accept the no-review fold", relayed by the coordinating session): one Executor reader on the
last fold, the rounds stop when it finds nothing at SHOULD-FIX or worse, and the fold of its NIT, Ef1, goes without a
review round.

| Round (report) | Findings | Statuses, and the report that set them |
|---|---|---|
| c5905641 (`store_own_*.md`) | 0 BLOCKER, 9 SHOULD-FIX, 7 NIT | `store_own_delta1_*.md`: 13 fixed; Wo1 and Eo1 fixed with the fuel tables and version deferred to the digest commit (checklist); Ao2 deferred by O290 to the digest commit |
| 2a46e74a (`store_own_delta1_*.md`) | 0 BLOCKER, 0 SHOULD-FIX, 7 NIT (Wd1 = Ad3) | `store_own_delta2_executor.md`: Wd1, Ad1, Ad2, Ad3, Td1, Dd1 fixed; Wd2 deferred to the loader item (checklist) |
| 6a4d9cac (`store_own_delta2_*.md`) | 0 BLOCKER, 0 SHOULD-FIX, 4 NIT (Ee1 overlaps Te2) | `store_own_delta3_executor.md`: Ee1, Ee2, Te1, Te2 fixed |
| fac19736 (`store_own_delta3_executor.md`) | 0 BLOCKER, 0 SHOULD-FIX, 1 NIT | Ef1: fixed, the author's status (below) |

**Ef1, the author's status: fixed, with the reader's verified fix.** `tests/test_inputs.py::_hostile_snapshot` set its
raising `limits` property on a shared class after building the instance, so a second build in one process failed in
the dataclass `__init__` before reaching `_fuel_fits`. The reader verified the fix with two builds in one process: the
property is the class's from the start, and the instance is built with `object.__new__` and its `__dict__`. The commit
that folds it adds `test_the_hostile_snapshot_can_be_built_twice_and_each_reaches_the_check`, red on the old helper
(`AttributeError: ... has no setter`), and red under the snapshot-type clause set to True and to `isinstance`. No reader
has read this fold from the tree.
