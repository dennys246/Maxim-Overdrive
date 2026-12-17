# Round 1, Determinism and replay lens: phase1/velocity-suite (c74e5aa..087ef4f)

Reader: Determinism and replay. Scope for this branch: do the determinism, bit-identical and replay tests still run,
and still prove what they claim, when the gate's pytest runs across xdist workers in any order? Can worker
distribution or order change what a test observes?

Verdict: no BLOCKER, no SHOULD-FIX. Two NITs. The branch does not touch `src/`; nothing it changes can reach `World`.
The question is only whether the tests that guard determinism and replay keep their teeth under `-n auto --dist
loadgroup`. They do: I ran them under xdist in three orders and planted a hash-seed defect, which went red under xdist.

## What I checked, and how

All runs were in my own export (`git archive HEAD`) under `<scratchpad>/rev-determinism/tree`, using the worktree's
venv with `PYTHONDONTWRITEBYTECODE=1`. I never ran more than 4 workers. The machine was shared and heavily loaded
(load average about 48 on 8 cores) during these runs.

1. **Determinism and replay modules under xdist, three orders.** The modules were `tests/test_determinism.py`,
   `test_replay.py`, `test_intent_log.py`, `test_tick_digest.py`, `test_checkpoint.py`, `test_simulation.py`,
   `test_sem_compat.py` and `test_sem_bridge.py` (361 tests collected, the same count as a serial collect). I ran them
   with `-n 4 --dist loadgroup` in collection order, in reversed order, and in a seeded shuffle (seed 7). The reverse
   and shuffle came from a 6-line `pytest_collection_modifyitems` plugin on `PYTHONPATH`, applied the same way in
   every worker so xdist's identical-collection check still holds. Result: 361 passed in each of the three orders.
2. **The hash-seed test still proves something under xdist**
   (`tests/test_determinism.py::test_runs_in_processes_with_different_hash_seeds_agree`).
   - *Worker hash seeds.* I probed workers directly: pytest-xdist 3.9.0 sets no `PYTHONHASHSEED`, and each worker
     gets its own random seed (gw0 and gw1 hashed `"abc"` differently, `sys.flags.hash_randomization == 1`). The
     docstring's "fourth, random seed" from the in-process run therefore still holds, now per worker.
   - *Subprocess seeds.* The subprocesses set seeds 0, 3 and 4 explicitly. The xdist variables they also inherit
     (`PYTEST_XDIST_WORKER` and others) touch nothing in the simulation.
   - *The gate itself.* Neither the gate, CI nor the workflows set `PYTHONHASHSEED`.
   - *Prove by planting.* I made `heat.py::HeatLaw.step` scale `dt_s` by `1 + 1e-9·[first element of {"a","b","c"} is
     "a"]` and ran under `-n 2`. The first run passed, because my plant's boolean happened to agree across all four
     seeds. The second run failed with `AssertionError: PYTHONHASHSEED=0`. With the plant restored (`diff -q`
     clean), the test passed. So the guard can fail under xdist, and its probabilistic in-process seed is the same
     property it had serially.
   - *A plant that did not bite.* An earlier plant on `grid.py::CellStore.__init__`'s region order didn't bite,
     because regions are added after construction. It proves nothing either way.
3. **Bit-identical tests compare two runs inside one test, in one process.** These are `test_two_runs_are_bit_identical`
   and `test_a_cylinder_scene_is_repeatable_in_process`. Which worker runs them can't change what they compare.
   There is no module-level memoisation in `src/` (no `lru_cache` or `functools.cache`). The only caches in tests are
   `tests/_spec_corpus.py`'s `@cache` helpers. So no earlier test on a worker can warm a path that makes the two runs
   agree for the wrong reason, or disagree.
4. **Replay.** `test_bar_4_*`, the one-quantum law-change test and the committed-golden tests read
   `tests/fixtures/replay/v0/alley.log` read-only. They record to in-memory `Tape`s, and the golden is rewritten only
   under `__main__`.
   - *Environment block.* `host/environment.py::capture` records `hash_seed` from `PYTHONHASHSEED`. That is `None`
     both serially and under xdist, so the environment block a replay compares doesn't change with workers.
   - *Maxim isolation.* The `no_maxim` fixture blocks `maxim` through `monkeypatch.setitem(sys.modules, ...)`. Every
     worker collects every module, and `test_sem_compat` imports the bridge, so `maxim` is already in `sys.modules`
     at collection in every worker, exactly as it was serially. Its effect doesn't depend on order.
5. **Process-global mutation that order could expose.**
   - *Bridge reload.* `tests/test_sem_compat.py::bridge_without_maxim` deletes `maxim.*` from `sys.modules` and
     reloads `simcore.adapters.sem.bridge`, twice. Serially, `test_sem_bridge` ran before it (alphabetical order).
     Under xdist, bridge users can run after the reload. I ran the compat module first, serially, followed by
     `test_sem_bridge`, `test_frames`, `test_act_validation`, `test_formats`, `test_validation`, `test_ownership` and
     `test_lint_gates`: 2,262 passed. The one failure, `test_validation.py::test_every_shipped_data_file_is_at_its_formats_current_version`,
     is an artefact of my export: `git ls-files` fails in a tree that isn't a repository. Reversed and shuffled xdist
     runs (item 1) also put compat before the bridge tests on some worker, and passed.
   - *Module-level registries.* `test_formats.py::VISITED` fills at import (`CASES = _all_cases()`), so every worker
     holds the full set. `OUTSIDE_LAYERS` is constant. No test uses `pytest_sessionfinish`, `config.stash` or
     `request.session`, so no "every case was hit" check reads a registry that other workers filled.
6. **Collection that depends on hash order.** Workers now run with different hash seeds, so a parametrisation built
   by iterating a set of strings would fail loudly at collection ("Different tests were collected"). That makes the
   gate stricter than serial on this axis, not looser. The author's 12-worker run passing is good evidence that no
   such parametrisation exists today.
7. **Hypothesis.** The derandomised property tests seed from their source, so the worker doesn't matter. The shared
   `.hypothesis/` directory database is safe under concurrent writers. The remaining `@given` tests are random per
   run both serially and under xdist. That is pre-existing and not changed by this branch.
8. **Shared files and git under concurrency.**
   - *Writes.* Every test write I found goes to `tmp_path` or a temp-rooted repository. The writer scripts
     (`client_fixtures`, `records_tree` and the others) are invoked on `ROOT` only with `--check` or as read-only lints.
   - *Git.* The tests' git calls on `ROOT` are `ls-files`, plus diffs inside the lints. None takes the index lock,
     so concurrent workers can't trip `index.lock`.
   - *Coverage.* The gate's `rm -f .coverage .coverage.*` clears stale worker data files before the run.
9. **Godot group.** Both Godot-gated modules copy the client into `tmp_path_factory` directories. Neither imports
   into `client/` itself, so running them alongside other workers can't corrupt a shared `.godot/` cache. The group
   is a performance choice (one import per module, as serially), not a correctness one, and the guard test's comment
   says exactly that.

## Findings

### NIT 1: the Godot fixtures' wall-clock limits now run under deliberate CPU contention, with an unrecorded margin

Where: `tests/test_godot_gate_fixtures.py::HANG_TIMEOUT_S` and `FAST_TIMEOUT_S`, and
`tests/test_godot_net.py::CLOSE_WAIT_S`.

Failure scenario: under `-n auto`, the "godot" worker shares the machine with N−1 workers running physics at full
CPU. Several tests depend on a Godot run finishing inside a wall-clock limit while the machine is saturated:

- `test_the_golden_scene_refuses_a_headless_run_instead_of_hanging` must finish its Godot run within the 5 s hang
  limit.
- `test_a_runtime_error_before_quit_hangs_and_the_timeout_ends_it` requires Godot to print its error inside those
  5 s.
- The session `imported` fixture's import has 60 s.

If a slower machine (CI's 2–4-core runners, or the Windows job) is saturated enough, these limits could be crossed.
The result would be a red gate that depends on scheduling, not on the code.

Measured here: on this shared 8-core Mac at load average about 48, the import took 30.4 s against a 60 s limit, about
2× margin. The headless refusal took 1.58 s against 5 s, about 3×. A null load took 2.3 s.

Severity: NIT. The margins held under heavier oversubscription than `-n auto` produces, and the limits were there
before this branch.

Proposed fix (unverified): none needed in code now. Record the measured margin in the hand-off note. If a CI job
flakes on one of these, treat it as a contention finding and don't raise the limit silently.

### NIT 2: the claimed shuffled-order run doesn't name its method

Where: the brief and hand-off; the commit messages don't mention a shuffled run.

Failure scenario: no shuffle plugin is in the lock (pytest-randomly and pytest-random-order are both absent), so a
reader can't rerun "one seeded shuffled order" or know whether the shuffle reached the workers' item lists. A
shuffle applied only in the controller, for example, wouldn't permute what xdist schedules.

Proposed fix (unverified): name the method and seed in the hand-off note, or in the 7b9e2d9 message if it's amended
before push. My own reverse and seed-7 shuffle runs (item 1, through `pytest_collection_modifyitems` in every worker)
cover the determinism and replay modules independently.

## Summary

BLOCKER 0, SHOULD-FIX 0, NIT 2.

- NIT 1: the Godot fixtures' wall-clock limits (`HANG_TIMEOUT_S` 5 s, `FAST_TIMEOUT_S` 60 s, `CLOSE_WAIT_S` 5 s) now
  run under deliberate contention. Measured margins were 2–3× at load 48 on 8 cores; record them, and don't raise a
  limit silently if CI flakes.
- NIT 2: the claimed shuffled-order full-suite run doesn't say how it shuffled. No shuffle plugin is locked. Name
  the method and seed.

Determinism, bit-identical and replay tests: they pass under xdist in collection, reversed and shuffled orders (361
of 361 each). The hash-seed guard still goes red on a planted seed-dependent defect under `-n 2`. Worker hash seeds
are random per worker, so the in-process "fourth seed" claim holds.
