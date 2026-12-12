# Step 6c round 1: Determinism and replay

Reviewer: Determinism and replay lens. Diff: `origin/main..bfe5365` (`phase1/intent-log`). Read-only; every plant ran
in a `git archive HEAD` copy under the scratchpad with `PYTHONDONTWRITEBYTECODE=1`. Probe scripts:
`<scratchpad>/review_determinism/scripts/` (`golden_probe.py`, `probes.py`, `probe_e.py`, `docker_*.sh`).

## What I ran and what held

- `.venv/bin/pytest tests/test_replay.py tests/test_intent_log.py`: 86 passed (3.5 s).
- The scripted session's log text is byte-identical under `PYTHONHASHSEED=1`, `2` and `77` (sha256 prefix
  `87522908043673d6` all three).
- The committed golden replayed on this Mac under Python 3.14.6 (scratch venv, the lockfiles' numpy 2.5.5 and
  scipy 1.18.1): `Replay(ticks=14, first_difference=None, environment=('python',))`; every tick's digest equal.
- The golden replayed in Docker `linux/arm64` (`python:3.12-slim`, Python 3.12.16, same numpy and scipy): both golden
  tests pass.
- The golden replayed in Docker `linux/amd64` (emulated x86_64, AVX2 and FMA, `scipy-openblas 0.3.34`): **fails**,
  see B1.

Bar 4 from construction and from a checkpoint is sound in the sense it tests: record and replay in one process, every
published tick compared, the digest covers every state member (cell fields, sources, exposure, regions, the tick's
outcome rows, topology version), and the one-ulp plant is named at tick 5. The findings below are about what the
replay can't see, what the recorder can write wrongly, and the golden on CI.

## BLOCKER

### B1. `tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_on_its_environment` fails on Linux x86_64, and on CI it never asserts exactness anywhere

**Defect 1 (red on Linux x86_64).** Measured under Docker `--platform linux/amd64` with the lockfile's numpy and
scipy:

```
>       assert result.ticks == 14
E       AssertionError: assert 3 == 14
E        +  where 3 = Replay(ticks=3, first_difference=3, unchecked=(), environment=('blas', 'cpu_features', 'machine', 'python'), tail=0).ticks
FAILED tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_on_its_environment
```

The cause is tick 3's strike: `LoadEffect.absorbed_j` is `238624.93877328406` on x86_64 and `238624.93877328403` on
arm64 (macOS and Linux), one ulp apart. It comes from `src/simcore/core/damage/loads.py` line 63,
`float(cell_energy[solid].sum())`, a numpy SIMD reduction whose lane count follows the CPU (NEON against AVX2), and it
enters the digest through `tick_digest.outcome_row` (the per-tick `records` member). The cell state is the same: a
full per-tick comparison differs at tick 3 only. Because `replay` stops at the first difference, `ticks == 14` fails.

Caveat, stated plainly: this is an emulated x86_64 on Apple silicon, not a GitHub runner. But the mechanism (SIMD
width in a float reduction) is real hardware behaviour, and GitHub's ubuntu runners vary between AVX2 and AVX-512
hosts, so even a golden recorded on a Linux runner would not be stable across runners. The author's flag says
"whether the golden replays digest for digest on CI's Linux runners is unmeasured"; under emulation it does not, and
the test as written turns that into a red `ubuntu-latest` job on both Python versions.

**Defect 2 (what the test asserts off its environment).** On any environment that differs, the test asserts
`result.ticks == 14`, which, since replay stops at the first difference, means "every digest equal through tick 13,
tick 14 unchecked". That is neither of the two promises: not equal digests (only through 13) and not
`boundaries.md` §6.3's outcome-class check. It is an exactness bar in disguise, which is why defect 1 fails it.

**Defect 3 (the exact branch is unreachable on CI).** `environment.capture` records the Python patch version. The
golden was recorded on 3.12.12; `actions/setup-python` with `3.12` installs the newest 3.12 (the current slim image
is 3.12.16). So on every CI job `result.environment` is non-empty and `assert result.exact` never runs: the golden's
digest-for-digest guarantee, which CLAUDE.md's "Replays are first-class" rule names as guarded, is checked only on
the author's machine (and any machine with exactly 3.12.12, arm64, Accelerate).

**Failure scenario.** Push this branch: the two `ubuntu-latest` prepush jobs fail on this test (as measured under
emulation); the two `macos-latest` jobs pass while asserting only "digests equal through tick 13".

Fix: not proposed (it needs a ruling on what the golden asserts off its environment and whether outcome rows carry
reduction results bit for bit). Unverified on a real runner; the emulated reproducer is
`scripts/docker_pytest.sh` in the scratchpad.

## SHOULD-FIX

### S1. `src/simcore/host/replay.py::Replay.exact` ignores unchecked ticks; a replay can be "exact" while the world differs

`exact` is `first_difference is None and not environment`. An `unpublished` tick is stepped and checked for nothing,
and the module's justification ("the next tick's digest covers the state it left") fails in two ways:

- When the unpublished tick is the log's last, nothing covers it. Reproducer (`probe_e.py`): record ticks 1 to 4,
  plant a publication raise at tick 5 (a physics tick), then replay with the one-ulp heat plant from
  `test_replay_names_the_first_tick_a_one_quantum_law_change_moves`:
  `Replay(ticks=5, first_difference=None, unchecked=(5,), environment=()) exact = True`, while the replayed
  checkpoint's members differ from the live one's (`False`).
- Mid-log, the next published digest covers the state but not the unpublished tick's own `records` member (it is in
  `PER_TICK`, rehashed every tick), so a difference in that tick's outcomes that leaves no state trace is never seen;
  and a state difference that starts at the unpublished tick is named at the next published tick, not the first
  tick that moved (the question "is the first differing tick named correctly": not here).

Fix: unverified.

### S2. `src/simcore/host/replay.py::replay` raises when an unpublished tick's raise reproduces

The rolled-back path expects the recorded raise (`_reproduces`); the unpublished path calls `simulation.step` bare. A
publication that raises deterministically (an encoding bug, a frame invariant) raises again on replay and escapes
`replay` as that exception, instead of a `Replay` result. Reproducer (`probes.py`, case A): `_publish` raises at
tick 1 on both runs; recording logs `unpublished` and continues; `replay` raises `Planted publish`. The only test
(`test_an_unpublished_tick_is_stepped_and_left_unchecked`) restores `_publish` after one raise, so replay never meets
a reproducing raise. A log carrying an unpublished tick is exactly the bug report §14 says the log is for, and the
replay of it crashes. Conversely, when the replay's publication does not raise, nothing says the recorded raise
failed to reproduce. Fix: unverified.

### S3. `src/simcore/host/intent_log.py::Recorder.step` trusts its own tick counter and keeps recording after an interrupt

`Recorder` catches `Exception` only (by design, "an interrupt ... ends the log"), but nothing ends it: the recorder
stays usable, and it never checks `self._ticks.tick == self._sim.tick`. Two reproducers (`probes.py`):

- **B, interrupt inside the window.** `KeyboardInterrupt` in tick 1's `_run` (actor 1's ignite, rolled back, no tick
  line). The host carries on: `rec.step([ignite actor 2 seq 7])` then ticks 2 to 9. The log's tick 1 now holds both
  records (keys still increase, so the reader accepts it); the live run applied only actor 2's. Replay:
  `Replay(ticks=1, first_difference=1)`: a false nondeterminism finding on a run that was deterministic.
- **C, interrupt in publication.** `KeyboardInterrupt` in tick 1's `_publish`: the tick committed and the clock moved
  (`sim.tick == 2`), the log has tick 1's records and no tick line. The host carries on with two empty steps: the
  recorder logs them as ticks 1 and 2 (its counter never moved) carrying the digests of simulation ticks 2 and 3.
  Replay: `first_difference=1`. The whole log is off by one tick from then on.

The same happens if anything steps the simulation around the recorder, which the docstring forbids but nothing
checks. Fix: unverified.

### S4. `src/simcore/host/replay.py::replay` and `Recorder.__init__`: the world identity doesn't identify the simulation it is compared with

The module docstring promises "a replay of any other world is refused before it steps a tick (a content mismatch)",
and the author's first flag says replay compares the log with "the documents and the simulation it is handed". But
`Simulation.identity` carries spacing, config, law tuple, scheme, registry and budget only; the scene, the material
table and the action limits the simulation was actually built with appear only as digests of `documents`, which
`replay` takes separately and never ties to `simulation`.

- Reproducer (`probes.py`, case D): `replay(log, build(docs_with_wood_conductivity_doubled), documents())` is not
  refused; it returns `Replay(ticks=10, first_difference=10)`, a content mismatch reported as if the engine were
  nondeterministic. The same holds for a checkpoint from another world on the restore path (the O137 test accepts
  that as caught at the first tick digest; it is caught, but misclassified).
- `chemistry` and `world_limits` are in `content` but feed nothing the simulation computes
  (`WorldDocuments.simulation` builds `Chemistry` and discards it; `WorldLimits` isn't built), so a change to either
  refuses a replay whose world is unchanged.
- The recorder checks only `first_tick` and `config` against the simulation. Reproducer: a header built for the
  reversed law tuple, handed to `Recorder` over a forward simulation, records 14 ticks without complaint, and that
  log then replays "exact" on a reversed-tuple simulation (in this session the two orders happen to give equal
  digests). A log whose header lies about its world is writable.

Fix: unverified.

### S5. `src/simcore/host/environment.py::capture`: the environment misses what changes bits and holds what doesn't

- **Missing:** the OS and its maths libraries. The simulation calls platform `libm` (`scipy.special.ndtr` in
  `damage/strike.py`, which uses `exp`; `math.log` in `chemistry.py`), and on macOS the BLAS is the OS-bundled
  Accelerate (`"blas": "accelerate unknown"`, no version). Two Macs on different macOS releases, or two Linux images
  on different glibc, report identical environments, so `Replay.exact` is promised where nothing guarantees it. This
  is a gap in `boundaries.md` §6.3's list as well as in the code.
- **Present but bit-neutral:** `hash_seed` (the log is byte-identical across three seeds, measured above; the
  determinism test asserts this), the Python patch version (the arithmetic is numpy's, scipy's and libm's; this is
  also what makes B1's exact branch unreachable on CI), and `engine_sha`/`dirty`, which identify code, not a machine.
  Each one downgrades a replay whose bits are equal. `hash_seed` is in §6.3's list, so that part is the contract's
  call; `None` (unset) also stands for "a random seed", so the entry wouldn't identify the seed even if it mattered.

Fix: unverified.

## NIT

- **N1 `replay.py::_reproduces`** compares `type(exc).__name__` only: a same-named class from another module, or the
  same class raised for another reason, counts as reproduced. The log keeps no message or module to compare.
- **N2 `replay.py::WorldDocuments.content`** digests "the recipe set" as `list(self.recipes)`, so the digest depends
  on the order the caller loaded the files in. Directory listing order differs between APFS and ext4, so two
  machines loading one `content/` directory would refuse each other's logs as a content mismatch. Latent while
  `recipes=()`; trigger: step 8's content store.
- **N3 `replay.py::WorldDocuments.simulation`** validates `chemistry` through its type ("so a document its type
  refuses can't be logged as content") but not `world_limits` or the recipes, which are logged as content unread.
- **N4 `intent_log.py::Recorder.step`** labels a raise by whether the clock moved, but the window commits inside
  `Simulation._run` before `self._clock.advance()` (`work.cells_copied +=`, `self._physics.builds()` lie between). A
  raise there would be logged `rolled_back` for a committed tick. Practically unreachable (only a `MemoryError`), but
  the status's meaning rests on it.
- **N5** After an `unpublished` tick the live run's frame sequence lags the replay's by one (replay publishes).
  Frames aren't digested, so tier 1 is unaffected, but a checkpoint taken in the replay carries a different `frame`
  from the live one's.
- **N6** The world part's `engine` is `__version__` (`0.0.1`), constant across commits, so the header doesn't
  identify engine code; digests catch law changes (the ulp test proves that), so it's an overstated claim
  ("the engine build"), not a hole.

## Status

All findings `open` (round 1). B1 is a CI-red risk measured under emulation, plus a test that asserts something
neither promise says, and an exact branch that never runs on CI. S1 to S3 are ways the replay passes while the world
differs, or fails on a deterministic run; S4 and S5 are misclassification and promise gaps.
