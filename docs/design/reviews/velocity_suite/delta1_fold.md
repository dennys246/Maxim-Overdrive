# Velocity suite, delta 1: what the author folded

The delta round's new findings (no BLOCKER; Executor's one SHOULD-FIX, the rest NITs) and the author's fold of each.
The review stopped after one delta, as the branch's brief set it, so **no reviewer has read these folds**: each status
below is the author's, and says so. Proof of each fold is in its commit message.

| Finding | Author's fold | Status (author's) |
|---|---|---|
| Executor S1, Architecture D-N1, Concurrency NIT-D1, Wire D-N2: modules keyed by stem, so `spikes/slice/tests/test_wire.py` hid `tests/test_wire.py` | the guard keys modules by path; the stem is only the expected group name; a planted read in `tests/test_wire.py` turns it red | fixed, unreviewed |
| Executor N2, Concurrency NIT-D2, Architecture D-N1, Wire D-N2: reads by subscript, `in`, a constant or a fixture escaped | a module counts as Godot-gated if it holds the switch as a whole string, however it reads it; planted subscript, `in` test and named constant each turn it red; a docstring that only mentions it stays green | fixed, unreviewed (a read through a conftest fixture alone still escapes; the cost is speed, not correctness) |
| Executor N3: flags left in a trailing comment passed | trailing comments are stripped before the flags are matched; plant red | fixed, unreviewed |
| Executor N4: a prepush.sh comment line of about 165 columns | rewrapped | fixed, unreviewed |
| Executor N5: a short local account name garbles the kept log | not folded: masking more is the safer error, the HEAD and PASS parsing reads unmasked lines, and `masked`'s docstring states the cost | rejected (author's) |
| Architecture D-N2, Wire D-N1: the older log removed only after bundling and copying, and after `prepare` | `main` removes each branch's log before `prepare`; tests refuse at the bundle and at `prepare` after a PASS; red with the removal gone | fixed, unreviewed |
| Architecture D-N3: `Config.workers` a string with a `""` sentinel | `int \| None`; the remote script's `""` is made at the call | fixed, unreviewed |
| Concurrency (statuses): the plan still says "already isolated" without B70, and the 150 s figure doesn't say how loaded the mini was | the plan cites B70 and gives the load (2.1) the gate started from | fixed, unreviewed |
| Wire (statuses): the hand-off should name how the shuffle plugin loaded | hand-off note: `-p shuffle_order` with `PYTHONPATH` naming its directory, seed 20261216 | fixed in the hand-off |
