# Concurrency and lanes lens: `origin/main..f6c23cb` (phase1/velocity-cuts)

The report as the reviewer returned it (the harness refused the reviewer a file write); saved by the author unedited
apart from this line. No BLOCKER; one SHOULD-FIX, three NITs.

Ran everything in an export at `<scratchpad>/rev-concurrency/tree` with the worktree's venv and
`PYTHONDONTWRITEBYTECODE=1`; nothing in `<worktree>`, nothing on the mini.

## What I ran

1. `tests/test_prepush.py` (19 tests) under four exported environments: none; `PREPUSH_COVERAGE=off`;
   `PREPUSH_COVERAGE=bogus GITHUB_ACTIONS=true`; `GITHUB_ACTIONS=true CI=true PREPUSH_COVERAGE=off`. 19 passed each
   time: a developer's or CI's exported switch does not flip a test.
2. A plant on the helper: removed `"PREPUSH_COVERAGE"` from `_gate`'s `inherited` set and reran with the variable
   exported, then restored. With `off`, 3 failed (`test_the_gate_runs_in_a_worktree_on_a_phase_branch`,
   `test_a_shared_venv_is_never_offered_an_install`, `test_the_gate_compares_against_origin_main_before_a_stale_local_main`);
   with `bogus`, those plus `test_github_actions_is_exempt_because_its_clone_is_fresh`. The strip is load-bearing, and
   CI's 3.12 legs, which export the switch into the pytest that runs these tests, would show it too.
3. `PREPUSH_COVERAGE` is read only by `prepush.sh` (and by `test_workflows.py` as text). No other test spawns the real
   `prepush.sh`; `test_remote_gate.py` uses a stub.

## Lens questions

**A variable leaking between sessions.** `PREPUSH_COVERAGE` alone can't change a gate's meaning: `off` without
`GITHUB_ACTIONS=true` stops the gate before any step, and any value but `on`, `off` or empty stops it; it fails
closed and the tests hold it. `GITHUB_ACTIONS=true` set by hand was already a hole before this diff (it skips the
main-branch and main-checkout refusal, and with `GITHUB_EVENT_NAME=schedule MAXIM_OVERDRIVE_UNLOCKED=1` the lock
check). This diff widens it: with `PREPUSH_COVERAGE=off` it now also skips the floor and the 95% diff coverage, and
still prints `prepush: PASS <sha> ... (isolation check skipped: GitHub Actions) (coverage skipped: O188)`. The skip
shows in the suffix but nothing checks it (SF1). A real leak is unlikely (shell state doesn't persist between Bash
calls); a deliberate shortcut is the likelier route, and the refusal message names the condition that unlocks it. The
mini is not exposed: `GATE_SCRIPT` runs `env -i PATH HOME LANG GODOT [PYTEST_XDIST_AUTO_NUM_WORKERS] bash
scripts/prepush.sh`, which also drops `BASH_ENV`.

**Venv rebuilds on the mini when sessions switch 3.12/3.14.** No new collision: `rm -rf .venv`, venv, pip install,
stamp last, all inside `<clone>/.worktrees/<branch>` under that branch's `mkdir` lock in the session's own clone. The
stamp holds the interpreter path and version, so a switch rebuilds. Shared across clones: the Godot binary (read
only); Godot's home is per worktree (`godot_env`); pip's cache was shared before and pip writes it atomically.
Pre-existing and unchanged: two gates of different branches in one clone run `git fetch origin` and
`git worktree prune` at once and could race on ref locks.

**Tests isolate their environment.** `_gate` builds from `isolated_env()` minus `CI`, `GITHUB_ACTIONS`, `PYTHON`,
`BASE` and `PREPUSH_COVERAGE`, then adds only what each test passes (runs 1 and 2).

## Findings

**SF1 SHOULD-FIX: `scripts/prepush.sh::coverage_choice`: a forged `GITHUB_ACTIONS` now also skips coverage, and
nothing reads the PASS suffix.** Failure: a session on its 3.12 venv runs `GITHUB_ACTIONS=true PREPUSH_COVERAGE=off
scripts/prepush.sh`, gets a line containing `prepush: PASS <sha>`, and hands over a branch with 60% diff coverage as
gated. CI's required 3.14 job still catches it, so the merge is protected; the harm is a false local PASS in a
hand-off note. Before this diff coverage could not be skipped at all. The skip is broader than O188 argues: `off` is
honoured on 3.14 too, where it saves nothing (123/125 s with coverage vs 118/124 s without). Proposed fix
(unverified): honour `off` only when the gate's interpreter is 3.12 (moving `coverage_choice` after the `PY` check
and adjusting the `PAST_THE_REFUSAL` tests); optionally refuse a hand-off PASS containing `skipped`. This narrows the
forge to the case O188 argues for; it can't close it, since every Actions variable can be set by hand. If the owner
rules forging out of scope, record that in O188.

**N1 NIT: `scripts/remote_gate.py` still says 3.12** (the docstring's `Run:` line, `--python` default `python3.12`),
while CLAUDE.md says `<abs python3.14>`. Failure: a session reading `--help` or omitting `--python` gates on 3.12 with
coverage on, about 166 to 225 s vs about 120 s of pytest on the shared mini, the lane cost O188 point 3 removes; the
result is still correct, but the mini's Python is stated in two places that disagree. Fix (unverified): default
`python3.14` or make `--python` required, and update `Run:`.

**N2 NIT: a wave of 3.14 venv rebuilds on the mini after merge.** Every active session's next remote gate rebuilds its
venv, and several `pip install -e '.[dev,maxim]'` compete with running gates; `--workers` doesn't limit pip. Each
rebuild is isolated; say so in the merge or hand-off note.

**N3 NIT: `scripts/remote_gate.py::verdict` accepts a PASS line with a skip suffix.** `PASS = ^prepush: PASS
([0-9a-f]{12,40}) ` matches `(coverage skipped: O188)` and `(isolation check skipped: ...)` suffixes. Can't happen
today (`env -i` keeps both variables off the mini); if the remote ever gained `GITHUB_ACTIONS` through a pass-through
or a login profile, it would relay a coverage-skipped PASS as clean. Fix (unverified): a test that `verdict` refuses a
remote PASS containing `skipped`.

**Observation: protection timing.** Between merge and the owner's `main-protection` edit, the nightly
`check_ruleset` opens its drift issue, the intended detector. Other sessions' open PRs are unaffected: `pull_request`
runs the merge ref's workflow and `prepush.sh` together.

## Summary

The switch fails closed for every local value, the mini is shielded by `env -i`, and the helper's strip of
`PREPUSH_COVERAGE` is proven by the plant. Venv rebuilds are per clone, per worktree and under a per-branch lock. The
one real gap is SF1: the old `GITHUB_ACTIONS=true` forge now also skips coverage locally, marked in the PASS line but
checked nowhere; limiting `off` to a 3.12 interpreter would narrow it.
