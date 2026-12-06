# lock-135, round 1: Determinism and replay

Reviewer: Determinism and replay lens (independent). Diff: `git diff d12627c..HEAD` (b490905, c5541cf, 9fd6d01) on
`phase1/lock-135`. Read-only; nothing in the worktree was edited, installed or committed.

**Verdict: no BLOCKER.** The simulation state is bit-identical across the lock move, measured directly (below). There
is one SHOULD-FIX, on a claim about the check, not on the state, and two NITs.

## What I ran

1. **The lock diff, read line by line.** In both lockfiles only `pymaxim` 1.3.4 -> 1.3.5 (b490905), then `grimp`
   3.13 -> 3.20, `import-linter` 2.6 -> 2.17 and `rich` 13.9.4 -> 15.0.0 (c5541cf) move. The rest is `# via`
   annotation churn (typing-extensions no longer "via grimp/import-linter"). numpy 2.5.5 and scipy 1.18.1 don't move.
   The two lockfiles' pins are identical (`diff` of the `==` lines is empty), so the "one numerical stack" rule holds.
2. **`scripts/check_lock.py`** in the worktree venv: `PASS (py3.12.txt, 0 difference(s))`.
3. **pymaxim 1.3.5's declared requirements** (`importlib.metadata.requires`): numpy `>=1.26,<3.0`, scipy
   `>=1.11,<2.0`, as in 1.3.4; `rich<16.0`. No new base dependency.
4. **A cross-lock state digest.** I built a venv from `d12627c`'s lock and tree under my scratchpad
   (`review-det/venv`: pymaxim 1.3.4, rich 13.9.4, import-linter 2.6, grimp 3.13, numpy 2.5.5, scipy 1.18.1), and
   ran `tests/test_determinism.py::run` + `::digest` (cells, original material, integrity, temperature, regions,
   sources, clock, latest frame; the module imports the SEM bridge, so `maxim` is imported in the process) in each
   venv:

   | spacing | old lock (1.3.4) | new lock (1.3.5) |
   |---|---|---|
   | 0.2 m | `45ef5012…08a1d7` | `45ef5012…08a1d7` |
   | 0.1 m | `26d2bbdd…be8c055` | `26d2bbdd…be8c055` |

   Identical. `np.geterr()` after `import maxim` is the same in both (`divide/over/invalid: warn, under: ignore`), so
   pymaxim 1.3.5's import does not change numpy's floating-point error state either.
5. **The determinism, wire and fixture tests on the new lock:** `test_determinism`, `test_wire`, `test_golden_fuel`,
   `test_golden_stability`, `test_fuel_fixtures`, `test_client_fixtures`, `test_scene_v1`, `test_simulation`,
   `test_converters`, `test_sem_bridge`, `test_sem_compat`, `test_act_validation`, `test_check_lock`, `test_frames`:
   **923 passed, 2 skipped, 3 xfailed** in 432 s. The committed wire and snapshot fixtures
   (`client/tests/fixtures/wire/`, the snapshot fixtures) still match byte for byte, and the hash-seed subprocess
   test agrees. The 2 skips are the tier switch (`test_wire.py:186`, 5,400 frames; `test_act_validation.py:506`,
   0.1 m), which the gate turns on; I did not run them. The 3 xfails are the strict red gates in
   `test_act_validation.py` for three existing known gaps (fire across rigs, thin-wall breach, hollow region), none
   tied to the lock.
6. **What in the release could reach the world.** `simcore` imports `maxim` only in `adapters/sem/bridge.py`
   (types only). `src/`, `scripts/` and `spikes/` call no `CostTracker`, salience map or router (grep for
   `CostTracker|cost_tracker|salience|world_time`: no hits). The deleted `tests/test_maxim_fixes_pending.py` held
   no determinism bar of Overdrive's own; its OD-I1 gate tested Maxim's clock handling, not ours.

## Findings

### D1 SHOULD-FIX: the lock move's bit-identical check is claimed against replay goldens that don't exist yet

`git show b490905` (commit message) and O78 (`docs/design/decisions/boundaries/O78-…md`): b490905 says "numpy and
scipy, which the replay goldens are recorded on, stay as they were", and O78 says each move "reruns the whole gate,
whose replay goldens are the bit-identical check". There is no committed replay golden: `tests/test_determinism.py`
says so twice (line 90, "A golden digest isn't committed: only the outcome class is promised across machines", and
line 500), `docs/design/fire_solid.md:28` lists the digest as "no golden committed", and O113/O114 schedule the
first replay golden for step 6c. The brief's stop condition ("If a replay golden or digest moves, stop and report
it") therefore could not fire, and the branch's measurement list (b490905) records no cross-lock comparison of
state. The gate's determinism tests compare two runs **on one lock** (`test_two_runs_are_bit_identical`, the
hash-seed test), so they would pass on a lock that changed the physics' numbers.

*Failure scenario:* a later lock move bumps numpy (say a ufunc's rounding changes on one platform). The gate is
green, because every determinism test compares the new stack with itself, and the PR says "the replay goldens are
the bit-identical check". The physics' numbers have changed and nothing in the record says the check was never
there. Before 6c that is exactly the position this branch is in. It is harmless this time only because numpy and
scipy didn't move (and item 4 above measured it).

*Fix (unverified as text; the evidence behind it is verified, item 4):* in the PR body and the review record (the
commit can't be reworded without a force-push), say that no replay golden exists before 6c, so the bit-identical
check across this move was (a) unchanged numpy/scipy pins and (b) a cross-lock state digest, with the two digests
above or the author's own rerun. Whether O78's wording needs an owner amendment, and whether lock moves before 6c
need a standing cross-lock digest step, is for the owner. Note: the brief carries the same assumption, so this is
not only the author's slip.

### D2 NIT: O141's "nothing here reads a cost tracker's time" is true of `src/` but not of the NPC path to come

`docs/design/decisions/boundaries/O141-…md`. In 1.3.5, `maxim.models.language.router` builds a `CostTracker`
(`router.py:248`) whose windows now always read `time.time()` (`cost_tracker.py:397`, `:492`, `:505`), and the router
routes on them: a `blocked` budget tier falls back to local providers or rejects (`router.py:719-720`, `:1786`).
When `phase1/agents` sends NPC calls through Maxim's router, which backend answers, or whether a call is refused,
depends on the wall clock. That is not a replay defect: replays read logged intents and never call a model (the
lens's question) as long as the log records the agent's outcome rather than re-asking it. But O141's sentence
reads as "no wall clock enters through this", and the reason the clock is harmless is the log design, not the
absence of a caller.

*Failure scenario:* a later session, reading O141, treats the cost path as clock-free and records a NPC
"decision" as a re-derivable call (prompt + model) instead of its outcome. The replay then diverges whenever the
original run hit a budget tier and the replay doesn't. *Trigger:* `phase1/agents` (or the intent log's agent
record, 6c). *Fix (unverified):* one clause in the agents step's checklist, or on O141 if the owner prefers, saying
the router's budget routing reads the wall clock (D-WC5), so an agent's output is logged, never recomputed.

### D3 NIT: stage 1b's provenance hashes the whole lockfile, so c5541cf forces a rescore for a change that touches no numerical package

`spikes/specgen1b/provenance.py::engine` (outside this branch's diff; pre-existing). The module docstring says
re-derivation depends on "the numerical stack the lockfile pins", but `engine` records the sha256 of the whole
`constraints/py3.12.txt`, and `drift` compares it. c5541cf moves only dev tooling (grimp, import-linter, rich), yet it
changes the hash, so every committed stage 1b run (`spikes/specgen1b/runs/…`) is refused as drifted on this tree
and needs `--rescore-on-this-tree`, which the output names as a deliberate rescore. The brief's part 5 (tell the
stage 1b session and the owner) covers the notice; the false positive itself stays. *Failure scenario:* each
dev-tool bump forces a "rescore on a moved tree" flag that is indistinguishable in the output from a numerical
move, teaching readers to pass it without looking. *Trigger:* the next lock move, or stage 1b's next rescore.
*Fix (unverified):* hash the pinned versions of the packages re-derivation imports (numpy, scipy, pyyaml, and
whatever else `simcore` and stage 1's modules import), not the file. Not this branch's to fix; the stage 1b
session's.

## Checked and sound

- No numerical package moves; both lockfiles resolve one stack; `check_lock` passes on the worktree venv.
- Simulation state is bit-identical across the old and new locks at 0.2 m and 0.1 m (item 4), with `maxim`
  imported, and numpy's error state is unchanged by the new pymaxim import.
- The committed wire and snapshot fixtures still match on the new lock; the hash-seed test agrees.
- The intermediate commit b490905 is itself a coherent lock (only pymaxim moved), so the history has no state where
  the stack splits.
- The salience fix in 1.3.5 (`is not None`) changes Maxim's behaviour for a world time of 0.0, but nothing here
  passes Maxim a world time yet, so no Overdrive output depends on it.
- `rich` 15 is pulled only by import-linter and pymaxim; nothing in `src/`, `scripts/` or `spikes/` imports it, and it
  reaches no simulation path.
- Deleting `tests/test_maxim_fixes_pending.py` removes no Overdrive determinism guard.
