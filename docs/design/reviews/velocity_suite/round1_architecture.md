# Round 1, Architecture lens: phase1/velocity-suite (c74e5aa..087ef4f)

Reader: Architecture. Read: the three commits and their messages, CLAUDE.md, `docs/code_review.md` (Architecture
row), `docs/plans/dev_velocity.md` §1 and §2 (V1, V2), O180, `scripts/prepush.sh`, `scripts/remote_gate.py`
(GATE_SCRIPT, `ssh`, `verdict`, `gate_branch`, `Remote.keep`), the two Godot modules and their fixtures,
`tests/conftest.py`, the `.github/workflows/` gate calls, and the two earlier reviews that reasoned from "no xdist"
(`docs/design/reviews/drift_and_lock/round1_determinism.md` D2, `docs/design/reviews/standards_lock/review.md`).

Ran (in my own export, `git archive HEAD`, worktree venv, `PYTHONDONTWRITEBYTECODE=1`):
1. `MAXIM_OVERDRIVE_GODOT=1 pytest -k golden_scene --durations=5 tests/test_godot_gate_fixtures.py`: pass; the
   session import (setup) 21.5 s, the call 0.89 s against its 5 s `HANG_TIMEOUT_S`.
2. `MAXIM_OVERDRIVE_GODOT=1 pytest -n 4 --dist loadgroup --durations=40 tests/test_godot_gate_fixtures.py
   tests/test_godot_net.py tests/test_heat.py tests/test_cross_tier.py` on an 8-core Mac shared with other sessions:
   58 passed, 3 skipped, 2 xfailed in 191.6 s. The `godot` group's durations, all on one worker, add up to about
   180 s of the 191 s (largest: 29.1 s setup, 28.7, 26.1, 12.1 setup, then about twenty calls of 2.5 to 7.7 s).

## Findings

### A-S1 SHOULD-FIX: `tests/test_tooling_config.py::test_the_gate_runs_the_tests_on_every_core_with_each_godot_module_on_one_worker` (and the two `xdist_group("godot")` marks)

**Defect.** The branch puts every Godot-gated module into one xdist group, and the new guard makes that a standing
rule ("each Godot module on one worker", one group named `godot`). The stated reason is that the session fixture
imports the client, so it should happen once. But the import is about 21 to 29 s, and the group then runs every
Godot test serially on one worker: about 180 s of serial work in my run (run 2). Each fixture test copies the
imported project into its own `tmp_path` (`project` fixture), so the tests don't depend on each other and could
spread over workers, each paying for one import. With `loadgroup`, the largest group sets a floor on the suite's
wall time. On this machine the group was 94% of the run. On the mini the whole parallel pytest took 121 s, so the
Godot chain may well be the critical path there too. Neither the commit nor the plan's new §1 line says how long
the group took, although `--durations=30` printed it.

This conflicts with V1's own rule ("the next cut comes from a profile") and with "measured, not guessed". The
design choice was made from the plan's text, the guard now locks it in, and the profile that would test it was
not read. Note too that `test_godot_net.py`'s import fixture is `scope="module"`, not the session `imported`, so
grouping the two modules together saves no import: each module still imports once. Its comment ("one worker
imports the client once") is true only per module.

**Failure scenario.** The Godot suite grows (B6 adds a fixture per failure mode; slice work adds net tests). Every
new Godot test adds its full time to one worker's chain, and the gate's wall time follows that chain, not the core
count. The guard then fails any attempt to split the group, so the fix becomes a rule change, not a tuning.

**Proposed fix (unverified).** Read the Godot group's summed duration from the mini's `--durations` output (or
from `--durations=0`) and put it next to the 121 s in the hand-off. If it is close to the wall time, compare against
(a) no group at all, so each worker that draws Godot tests imports once, or (b) one group per module. Then make the
guard hold whatever the measurement picks. Either way, the guard should state the reason it really enforces. If the
reason is "a module's import fixture must not run on more than one worker", the per-module form does that without
serialising the modules against each other.

### A-S2 SHOULD-FIX: scope, `docs/plans/dev_velocity.md` §2 V2, third bullet

**Defect.** V2 has three bullets. The branch does the first two (the inner-loop command; the remote log and the
re-measurement) and drops the third, "Profile `scripts/lint_standards.py` (29 s, now the largest step after
pytest) before touching it", without a word. Nothing in the three commit messages, the plan, the roadmap or a
backlog row says it was deferred, by whom or until when. The commit title "(dev velocity V2)" reads as V2 done.

**Failure scenario.** The owner reads "V1, V2" in the hand-off and checks them off. The lint profile, now the gate's
largest step after pytest is cut fourfold, never happens. This is the silent deferral CLAUDE.md's first principle
forbids.

**Proposed fix (unverified).** Either run the profile (the plan asks only to profile it, which is cheap:
`python -m cProfile -s cumtime scripts/lint_standards.py`, with its top entries in the hand-off), or name the
deferral in the hand-off and the plan with a reason and a trigger.

### A-N1 NIT: `scripts/remote_gate.py::verdict` / `ssh` (the control-line parsers now read the whole gate output)

**Defect.** `HEAD_LINE`, `PRIVATE_LINE` and `PASS` share one stream with the gate's own output. Until now the gate
contributed only its last 40 lines; now every line of pytest's output goes through `ssh()` (which removes any
`remote-gate: PRIVATE …` line and adds a mask for it) and through `verdict()` (which collects every `remote-gate:
HEAD …` line). Both checks fail safe: a stray HEAD line makes `gated != [head]`, and a stray PASS line can't pass
a gate that exited non-zero. But a failing test in `tests/test_remote_gate.py` whose captured output pytest prints
could (a) add a mask for a short value, such as `remote-gate: PRIVATE user a`, which garbles both the log and the
tail shown, or (b) turn an ordinary test failure into "the remote gated [x, y], not z". That message points the
reader at the bundle machinery, not the failing test.

**Failure scenario.** A remote_gate test fails on the mini. The operator gets a misleading refusal, and the kept log
(the very thing V2 adds) has every `a` replaced with `<user>`.

**Proposed fix (unverified).** Parse control lines only from the GATE_SCRIPT's own preamble, up to the line before
`prepush.sh` starts (for example a `remote-gate: GATE` marker echoed just before it), and treat everything after
that as opaque gate output apart from the final PASS check. Not reachable unless a remote_gate test fails, so NIT.

### A-N2 NIT: `tests/test_tooling_config.py::_module_marks` (how the guard spots a Godot module)

**Defect.** A module counts as Godot-gated only if it has a list-valued `pytestmark` whose calls mention the string
`MAXIM_OVERDRIVE_GODOT`. Three things escape it: a module that runs Godot but gates per test with a decorator, a
bare `pytestmark = pytest.mark.skipif(...)` (not a list, so `[]`), and a module gated by a fixture. Today it catches
both real cases. I grepped `import_step` and `run_godot` across tests/, and only these two modules call them;
`test_godot_check.py` never launches Godot. The guard keys on a string near the resource, not on the resource.

**Failure scenario.** A future Godot module written with a per-test `skipif` and no group is spread across
workers, and each worker re-imports the client. That costs time, not correctness, which is why this is a NIT.

**Proposed fix (unverified).** Key the set on the modules that call `gc.import_step` or `gc.run_godot`, read from
the syntax tree as `tests/test_isolation.py` already does for spawn sites. Hold "gated on the switch" as a separate
assertion.

### A-N3 NIT: the evidence for the shuffled run and for CI

**Defect.** V1 says "one run in shuffled order" before relying on xdist, and that the branch "measures before and
after with one method", with CI's 780 s as the baseline. The brief says a seeded shuffle passed, but the lock has
no `pytest-randomly` or `pytest-random-order`, and no commit names how the shuffle was made or its seed. The plan's
new §1 line records the mini only. CI's after-number (the figure the plan's 7 to 9 min estimate is about) doesn't
exist until the push.

**Failure scenario.** The shuffle evidence can't be reproduced. The plan's CI estimate stays an estimate while the
branch reads as measured.

**Proposed fix.** In the hand-off, name the shuffle mechanism and seed, and say whether it touched the venv (if a
plugin was installed into the mini's gate venv, `check_lock.py` would refuse that venv afterwards, which is worth
confirming). After the push, report the required job's pytest time against 780 s, as it comes out.

## Checked, nothing found

- **Root cause, not band-aid.** Parallelism goes after the measured 95% of gate time, and the coverage path is
  unchanged in meaning: one pytest run feeds `fail_under` and diff-cover, and `rm -f .coverage.*` clears worker
  leftovers from an aborted run. No flag routes around a failing check.
- **Right layer and owner.** The scheduling policy lives in `scripts/prepush.sh`, which every workflow runs
  (`test.yml`, `nightly.yml`, `drift.yml`). No workflow calls pytest directly, so CI and local runs share one
  command, and the guard reads that one file. The marks sit on the modules that own the fixtures. The lock move
  covers both lockfiles, with only xdist and execnet added. The drift job installs unpinned, so it will pick up new
  xdist releases, which is its job.
- **Earlier reviews that assumed serial runs.** `drift_and_lock` D2 called a process-wide `numpy.load`
  monkeypatch safe because there was "no xdist". xdist workers are processes, not threads, so it is still safe.
  `standards_lock` warned about an xdist plugin installed by hand, outside the lock. It is now in the lock and
  auto-loads, which is the intended state.
- **Isolation.** Godot runs still go through `run_godot` with a home in `tmp_path` (or `tmp_path_factory`, which is
  per worker under xdist). Servers bind port 0. I found no fixed paths that workers would collide on.
- **Timeouts under contention.** The shortest real-work Godot budget, the 5 s golden headless refusal, took 0.89 s
  alone and passed under `-n 4` alongside physics modules. That leaves headroom, but the group serialises Godot
  only against itself, not against CPU-bound workers.
- **remote_gate log.** It lands in `--work` (default `.remote_gate/`, gitignored), per worktree, overwritten on each
  run, and masked by the same `shown()` as the printed tail. The failure message names the file without an
  absolute path. `Remote.keep` has one job. `gate_branch` stays a short list of steps. Dropping `tail -n 40` also
  removes the `PIPESTATUS` handling, and `exit "$?"` is correct without a pipe. A refusal raised inside `ssh()`
  before the HEAD line (for example a failed venv build) writes no log. That is acceptable, because the gate never
  ran.
- **Docs honesty.** CLAUDE.md's new lines are accurate, and the testmon note matches V2. The plan's §1 correction
  states its method and keeps the plan under its word budget, as the commit says.

## Summary

0 BLOCKER, 2 SHOULD-FIX, 3 NIT.
- A-S1 SHOULD-FIX: one serial `godot` group holds about 180 s of independent Godot tests on one worker (measured
  locally). The guard locks that in, and the profile that would test the choice wasn't read; measure it, then pick
  no group or one group per module.
- A-S2 SHOULD-FIX: V2's third bullet (profile `lint_standards.py`) is neither done nor named as deferred.
- A-N1 NIT: the remote's control-line parsers now read the whole gate output; a failing remote_gate test can garble
  the masks or the refusal message.
- A-N2 NIT: the guard finds Godot modules by an env-var string in a list `pytestmark`, not by the `import_step` and
  `run_godot` calls.
- A-N3 NIT: the shuffled run's mechanism and seed, and CI's after-number, are not recorded.
