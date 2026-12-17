# Velocity suite, round 1: what the author folded

The author's account of each round 1 finding, folded in 1bf1493 over 087ef4f. **Status** is set by a delta reviewer
from the tree (O25), not by the author; until then it reads `open`.

| Finding | Author's fold | Status |
|---|---|---|
| Wire SF-1: B46's trigger fired, unfixed | `remote_gate.py::local_masks` masks the local home and account; test red without it; B46 marked done; name boundaries not taken (they let a private host show inside a longer name) | open |
| Wire SF-2: rules.md says logs never go in the worktree | rules.md notes the remote gate's ignored log | open |
| Wire N1, Architecture A-N1: control lines read from the whole log | PRIVATE only before HEAD; first HEAD only; PASS must be the last line; each proved red when reverted | open |
| Wire N2, Executor N5: a refusal leaves an older log | the log is removed before the gate's ssh call; tested | open |
| Wire N3: `.coverage.*` not ignored | added to `.gitignore` | open |
| Wire N4: pyproject comment restates prepush's flags | comment names prepush.sh as their owner | open |
| Architecture A-S1, Executor N6: one shared Godot group | one group per module, named after it; measured: the two modules take 32 s together on the mini, under the 82 s corpus test | open |
| Architecture A-S2: lint_standards profile unrecorded | the plan's V2 bullet records it (home-path scan 25 s over 146 MB, Markdown parse 11 s) and that nothing changed, with why | open |
| Architecture A-N2, Executor S1, Concurrency N4: guard misses other pytestmark shapes | the guard finds Godot modules by their call that reads the switch and reads pytestmark in any shape; four plants | open |
| Architecture A-N3, Determinism N2: shuffle method unstated | hand-off note: a seeded `pytest_collection_modifyitems` plugin outside the repo, seed 20261216, on PYTHONPATH, under `-n auto --dist loadgroup`; nothing installed in the gate's venv; checked that it reorders the collection | open |
| Executor S2: testmon note contradicts check_lock | CLAUDE.md: testmon only in a venv of its own, never the gate's | open |
| Executor N3: `--lf` called "last failures first" | reworded: only its last failures | open |
| Executor N4: stderr in the log untested | the install-failure test checks `pip broke` reaches the log | open |
| Executor N7: flags matched in a comment | the guard reads code lines only; plant red | open |
| Concurrency SF1: sessions gating at once oversubscribe the mini | `remote_gate.py --workers N` sets `PYTEST_XDIST_AUTO_NUM_WORKERS` through `env -i`; tested; a machine-wide lock left to the owner | open |
| Concurrency SF2: nothing guards two workers writing one worktree path | backlog row B70, with its check and trigger | open |
| Concurrency N3: a refused second run overwrites the running gate's log | not folded: two local runs of one branch from one worktree; the log is rewritten when the first ends | open |
| Determinism N1: wall-clock limits under full load | hand-off note: margins of 2–3× measured at load 48; a CI flake is contention, never a quiet limit raise | open |
