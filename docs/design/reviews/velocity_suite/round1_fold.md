# Velocity suite, round 1: what the author folded

The author's account of each round 1 finding, folded in 1bf1493 over 087ef4f. **Status** was set by the delta reviewers
from the tree (O25; their reports are `delta1_*.md`), copied here by the author, who set none of them.

| Finding | Author's fold | Status |
|---|---|---|
| Wire SF-1: B46's trigger fired, unfixed | `remote_gate.py::local_masks` masks the local home and account; test red without it; B46 marked done; name boundaries not taken (they let a private host show inside a longer name) | fixed (Wire delta) |
| Wire SF-2: rules.md says logs never go in the worktree | rules.md notes the remote gate's ignored log | fixed (Wire delta) |
| Wire N1, Architecture A-N1: control lines read from the whole log | PRIVATE only before HEAD; first HEAD only; PASS must be the last line; each proved red when reverted | fixed (Wire and Architecture deltas) |
| Wire N2, Executor N5: a refusal leaves an older log | the log is removed before the gate's ssh call; tested | fixed for a refusal inside `ssh()` (Wire, Executor deltas); earlier refusals were Wire D-N1, folded in delta 1's fold |
| Wire N3: `.coverage.*` not ignored | added to `.gitignore` | fixed (Wire delta) |
| Wire N4: pyproject comment restates prepush's flags | comment names prepush.sh as their owner | fixed (Wire delta) |
| Architecture A-S1, Executor N6: one shared Godot group | one group per module, named after it; measured: the two modules take 32 s together on the mini, under the 82 s corpus test | fixed (Architecture and Executor deltas) |
| Architecture A-S2: lint_standards profile unrecorded | the plan's V2 bullet records it (home-path scan 25 s over 146 MB, Markdown parse 11 s) and that nothing changed, with why | fixed (Architecture delta) |
| Architecture A-N2, Executor S1, Concurrency N4: guard misses other pytestmark shapes | the guard finds Godot modules by their call that reads the switch and reads pytestmark in any shape; four plants | fixed (Architecture, Executor, Concurrency deltas); the stem collision and other reads of the switch they found are delta 1's findings |
| Architecture A-N3, Determinism N2: shuffle method unstated | hand-off note: a seeded `pytest_collection_modifyitems` plugin outside the repo, seed 20261216, on PYTHONPATH, under `-n auto --dist loadgroup`; nothing installed in the gate's venv; checked that it reorders the collection | fixed for the shuffle; CI's after-number deferred to the PR's first CI run (Architecture delta); fixed as recorded, the hand-off note to name how the plugin loaded (Wire delta) |
| Executor S2: testmon note contradicts check_lock | CLAUDE.md: testmon only in a venv of its own, never the gate's | fixed (Executor delta) |
| Executor N3: `--lf` called "last failures first" | reworded: only its last failures | fixed (Executor delta) |
| Executor N4: stderr in the log untested | the install-failure test checks `pip broke` reaches the log | fixed (Executor delta) |
| Executor N7: flags matched in a comment | the guard reads code lines only; plant red | open: flags in a trailing comment still passed (Executor delta); folded in delta 1's fold |
| Concurrency SF1: sessions gating at once oversubscribe the mini | `remote_gate.py --workers N` sets `PYTEST_XDIST_AUTO_NUM_WORKERS` through `env -i`; tested; a machine-wide lock left to the owner | fixed; the machine-wide lock left to the owner (Concurrency delta) |
| Concurrency SF2: nothing guards two workers writing one worktree path | backlog row B70, with its check and trigger | deferred to B70, with its check and trigger (Concurrency delta) |
| Concurrency N3: a refused second run overwrites the running gate's log | not folded: two local runs of one branch from one worktree; the log is rewritten when the first ends | rejected: its premise was false, since the lock refuses before the HEAD line, so no log is written (Concurrency delta, correcting its own round 1) |
| Determinism N1: wall-clock limits under full load | hand-off note: margins of 2–3× measured at load 48; a CI flake is contention, never a quiet limit raise | fixed as recorded; the note itself is the hand-off's (Wire delta) |
