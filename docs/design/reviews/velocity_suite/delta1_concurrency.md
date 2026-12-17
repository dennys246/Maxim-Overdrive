# Delta round 1, Concurrency and lanes: phase1/velocity-suite (087ef4f..85d79c2)

Reader: Concurrency and lanes. Read-only on the worktree; every run was in my own export
(`<scratchpad>/drev-concurrency/tree`, `git archive HEAD` plus a throwaway `git init`), with the worktree's venv and
`PYTHONDONTWRITEBYTECODE=1`.

## A correction to my own round 1 first

**Round 1 NIT 3 was wrong as written.** I said a refused second run of the same branch "replaces the running gate's
earlier log". It couldn't, at 087ef4f or now. `GATE_SCRIPT` refuses on the lock (`busy`, exit 2) *before* it echoes
the HEAD line. `remote_gate.py::ssh` raises `GateRefused` on a non-zero exit with no HEAD line, so `gate_branch` never
reaches `Remote.keep`. I read `keep` without following the raise. With the fold's `kept.unlink` (before the ssh call),
a refused second run now deletes the log. But the running first gate has already deleted that same log, and writes
its own only when it ends, so nothing visible changes. The bundle race next to it (`copy()` replaces the remote bundle
before the lock is taken) is older than this branch and stays out of scope.

## What I ran

- `pytest -n 4 tests/test_remote_gate.py tests/test_tooling_config.py`: **94 passed** in 79 s.
- `scripts/lint_standards.py`: **PASS** (0 findings). B70 is in the generated index, and the rules count reads 25 by
  check and 26 by review.
- Guard plants on `test_the_gate_runs_the_tests_on_every_core_with_each_godot_module_on_one_worker`, results under
  finding NIT-D1.
- I read the installed `xdist/plugin.py::_auto_num_workers_envvar`. `-n auto` takes
  `PYTEST_XDIST_AUTO_NUM_WORKERS` as an int, ahead of the CPU count.

## Fold statuses (Concurrency findings)

| Finding | Status | Evidence from the tree |
|---|---|---|
| Concurrency SF1: concurrent mini gates oversubscribe, can't be capped | **fixed** | `GATE_SCRIPT` passes `${workers:+PYTEST_XDIST_AUTO_NUM_WORKERS=...}` through `env -i`. `config` refuses `--workers` below 1. `shlex.join` keeps an empty `$6` as `''`. `test_workers_reach_the_gate_and_none_is_refused` checks `workers=3` reaches the gate and `--workers 0` is refused, and passes. Two parts were not taken. The plan's "whole gate 150 s" (§1) still doesn't say whether the mini was idle. The machine-wide lock is recorded only in the review files, as the owner's call (that is acceptable, since round 1 said it was a design choice). |
| Concurrency SF2: nothing guards two workers writing one worktree path | **deferred** (reason: the check is its own work; trigger: B70's `lands_with`, "the next test that writes inside the worktree, or the first flake under xdist") | `docs/standards_backlog/B70-...md` exists, with the check (porcelain diff before and after, or extending the isolation scan), and `lint_standards` passes. Two caveats. First, the plan's V1 bullet (`docs/plans/dev_velocity.md`, about line 56) still says "already isolated ... `tests/test_isolation.py`" and doesn't cite B70, which round 1 asked for. Second, the first half of the trigger can't be seen when it happens, because that blindness is the gap itself, so in practice the flake is the trigger. |
| Concurrency N3: a refused second run overwrites the running gate's log | **rejected** (reason: the finding's premise was false, see the correction above; the author's reason, one session per branch, also holds, because git allows one worktree per branch) | `GATE_SCRIPT` exits at `busy` before `echo "remote-gate: HEAD"`, and `ssh` raises before `keep`. |
| Concurrency N4: the guard sees only list-literal `pytestmark` | **fixed** | `_reads_the_godot_switch` finds the module by its `environ.get`/`getenv` call on the switch. `_module_marks` reads `Assign` and `AnnAssign`, in any shape, through `ast.walk`. The spike roots are now scanned. My control plant (`tests/test_heat.py` reading the switch, no group) turns it red. There is a new hole beside it, in NIT-D1. |

## New findings in the fold diff

### NIT-D1: `tests/test_tooling_config.py::test_the_gate_runs_the_tests_on_every_core_with_each_godot_module_on_one_worker`: modules keyed by stem, so `tests/test_wire.py` is silently out of the scan

`trees = {p.stem: ...}` over `tests/` and then `spikes/*/tests/`. `tests/test_wire.py` and
`spikes/slice/tests/test_wire.py` share the stem `test_wire`, so the spike module overwrites the core one, and the core
`test_wire.py` is never checked.

Verified by plant in my export. I appended `_G = os.environ.get("MAXIM_OVERDRIVE_GODOT")` to `tests/test_wire.py`
with no group, and the guard **stayed green (2 passed)**. The same plant in `tests/test_heat.py` **turned it red**.

Failure scenario: the Wire module gains a Godot round trip (that is plausible, since `client/tests/fixtures/wire/`
feeds the Godot decoders) without its own `xdist_group`. Its tests then spread over workers, and each worker imports
the client again. That costs speed, not correctness: every Godot run still gets its own `tmp_path` home through
`godot_env`. The group name `xdist_group("<stem>")` would also be shared by two same-stem modules, which only puts them
on one worker and is harmless.

Fix (unverified): key by path relative to `ROOT`, and keep the stem only for the expected group name.

### NIT-D2: `tests/test_tooling_config.py::_reads_the_godot_switch`: other ways to read the switch are not seen

`os.environ["MAXIM_OVERDRIVE_GODOT"]`, `"MAXIM_OVERDRIVE_GODOT" in os.environ`, or a name bound to the string and
then passed to `getenv` all escape the check. As with round 1's N4, this costs speed only. I mention it so the guard's
reach is on record. No fix proposed.

## Checked, nothing found

- **Per-module Godot groups.** The two modules' client imports can now run on two workers at once. They share no
  writable state: the `imported` session fixture and the `project` module fixture each `copy_project` into their own
  `tmp_path_factory` dir, and every run goes through `run_godot`/`godot_env(home)`. Wall-clock margin under two
  concurrent Godot processes is Determinism N1's question (2–3× at load 48, per the hand-off). I did not rerun it.
- **`--workers` plumbing.** The value is validated as an int of at least 1 in Python and passed as one `shlex.join`ed
  argument. Under `set -u`-free bash, an empty `$6` adds no `env` argument. A local `prepush.sh` run inherits a
  session's own `PYTEST_XDIST_AUTO_NUM_WORKERS`, as the new comment says. No test spawns a nested pytest that would
  inherit it.
- **Control lines (`ssh` prelude, `verdict`).** These are single-threaded parsing of one ssh call's output, with no
  shared state. A log from two concurrent gates can't interleave, because they are different branch names, so
  different `name.log` files.
- **`local_masks`.** It reads `Path.home()` and `getpass.getuser()` once, in `config`. It writes nothing.
- **`.coverage.*` in `.gitignore`.** The gate's `rm -f .coverage .coverage.*` already clears leftovers from a killed
  run, and this ignore stops them showing as untracked in the meantime.

## Summary

Statuses set:
- SF1 **fixed** (the plan's idle-mini caveat was not taken; the machine-wide lock is left to the owner)
- SF2 **deferred** to B70 (the plan still says "already isolated" without citing it)
- N3 **rejected** (my round-1 premise was false: the lock refusal comes before HEAD, so `keep` never runs)
- N4 **fixed**

Findings: 0 BLOCKER, 0 SHOULD-FIX, 2 NIT.
- NIT-D1 `tests/test_tooling_config.py::test_the_gate_runs_the_tests_on_every_core_with_each_godot_module_on_one_worker`:
  modules keyed by stem, so `tests/test_wire.py` is shadowed by `spikes/slice/tests/test_wire.py` and never scanned
  (plant verified green when it should be red). Costs speed only.
- NIT-D2 `tests/test_tooling_config.py::_reads_the_godot_switch`: subscript and `in os.environ` reads of the switch are
  not detected. Costs speed only.
