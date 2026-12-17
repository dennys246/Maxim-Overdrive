# Determinism and replay lens: `origin/main..f6c23cb` (phase1/velocity-cuts)

The report as the reviewer returned it (the harness refused the reviewer a file write); saved by the author unedited
apart from this line. One SHOULD-FIX (D1), one NIT (D2); no test's outcome or determinism depends on coverage.

All runs in an export of f6c23cb at `<scratchpad>/rev-determinism/tree` with the locked 3.12.12 venv; for 3.14 a venv
of my own, `<scratchpad>/rev-determinism/v314` (3.14.6, from `constraints/py3.14.txt`). Nothing ran in `<worktree>`.

## What I ran

1. `test_determinism`, `test_replay`, `test_tick_digest`, `test_checkpoint`, `test_intent_log`, `test_simulation` on
   3.12, `-n 4`: without `--cov` 347 passed (49.8 s); with `--cov` 347 passed (43.4 s). Under `--cov`,
   `test_runs_in_processes_with_different_hash_seeds_agree` compares a traced in-process digest with untraced
   subprocess digests (pytest-cov 7 doesn't reach subprocesses; no `patch = subprocess`); it passed, so the tracer
   moves no bit.
2. The whole default suite on 3.12 without coverage, `-n 6 --dist loadgroup` (the 3.12 CI legs minus the tier and
   Godot variables): 7055 passed, 41 skipped, 8 xfailed, 5 failed; all 5 from the export having no git history; after
   committing the export, all 5 passed.
3. Trace-, frame- or time-sensitive tests in `tests/`, `spikes/*/tests`, `src/`: nothing uses `gettrace`,
   `settrace`, `sys.monitoring`, the recursion limit or `_getframe`; no test times itself; the wall-clock hits are the
   determinism scan's own fixtures; Hypothesis keeps its default deadline, and turning the tracer off only speeds
   tests, so it can't add a deadline flake.
4. 3.12 against 3.14 on one machine (arm64 macOS): `tests.test_determinism.digest(run(dx))` at 0.2 m and 0.1 m
   identical on 3.12.12 and 3.14.6; `capture()` gives the same `cpu_features`, `blas` and `numpy` (only `python`
   differs, not in `BIT_ENTRIES`); a golden recorded on 3.12 with `record_golden()` replays on 3.14 with environment
   `('python',)`, first difference None, exact True, 14 ticks. The committed `alley.log` (Linux x86_64, Python
   3.12.16) differs on a Mac in `blas`, `cpu_features`, `machine`, `os`, `python` and diverges at tick 3, as expected:
   across machines only the outcome class is promised, and the test compares no digest there.
5. Both lockfiles pin numpy 2.5.5, scipy 1.18.1, coverage 7.17.3, pytest-cov 7.1.0, hypothesis 6.170.15.

## Answers

- No test depends on coverage (runs 1 to 3).
- Gating locally on 3.14 changes no golden checking: on any Mac the golden's bit entries differ from its Linux
  recording, so `test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` compares no digest on the
  mini on either Python, before and after; the in-process bit-identical tests (bar 4, hash-seed reruns, checkpoint
  replays) record and replay in one interpreter and give the same digests on both versions.
- Moving the required check to 3.14: the golden comparison is gated on the environment, not the Python version; on the
  arm64 evidence the 3.14 leg reaches it whenever 3.12 did. One thing only the 3.12 required leg enforced is now
  unenforced: D1.

## Findings

**D1 SHOULD-FIX: `constraints/py3.12.txt`, `tests/test_check_lock.py` (missing test): nothing merge-blocking holds the
two lockfiles to one numerical stack.** CLAUDE.md says both resolve one stack and a split is a decision; no test checks
it. The de facto guard was each ubuntu leg installing its own lockfile, plus the golden test asserting under Actions
on Linux that every image entry (`numpy`, `scipy`, `blas`, `os`, `machine`) equals the recording, plus both legs
required. Failure: a branch regenerates only `py3.12.txt` and numpy moves to 2.5.6; 3.14 passes; ubuntu 3.12 goes red
("CI's Linux image or lock no longer matches the golden's recording: ['numpy', 'blas']"), but it is advisory, so the PR
merges; from then on 3.12 sessions and replays run a different numpy from the golden's and the 3.14 gate's, with no
recorded decision. Same for scipy. Fix (verified): a test that every `constraints/py*.txt` pins the same `numpy` and
`scipy` via `check_lock.pins` (numpy's wheel brings the BLAS); an eight-line probe passed on f6c23cb and went red with
only `py3.12.txt` at `numpy==2.5.4` (restored). If the owner would rather allow splits, record it as a ruling, and
O188's "Nothing a PASS promises changes" must say a split lock is caught only by an advisory check.

**D2 NIT: `tests/test_replay.py::test_the_golden_is_the_scripted_session_recorded_on_linux` docstring and O188 point 3:
the cross-version evidence for the golden now carries the gate and is half measured.** The golden was recorded on
3.12.16; after this diff the only required job replaying it is 3.14. The docstring ("on this recording CI's 3.14 job
measures it") and O188 assume the cp312 and cp314 numpy wheels report the same `cpu_features` on GitHub's x86_64
hosts; I measured that on arm64 only. The test passes silently when bits differ (gap
`replay-across-environments-checks-no-outcome-class`), so a CI log can't show whether either leg compared a digest.
Failure: the cp314 wheel dispatches differently on the runners; the required 3.14 leg compares nothing and passes; a
law change that moves a bit merges, catchable only by the advisory 3.12 leg. Fix (unverified): run `capture()` under
both Pythons in the pinned amd64 `ubuntu:26.04` image and cite it, or have the golden test name the bit entries that
differed so a CI log shows whether a digest was compared. Related: O188 says 3.12 "is then checked by CI's 3.12 jobs
and the 3.12 nightly", but the nightly is macOS only, where the golden never compares a digest; Linux 3.12 replay is
checked only by the now-advisory ubuntu 3.12 leg.

## Checked, not findings

- `PREPUSH_COVERAGE` is set only in the Gate steps of `test.yml` and `nightly.yml`; weekly `drift.yml` keeps coverage
  on for 3.12.
- With coverage off no `coverage.xml` is written, so the gate's clean-tree check is unaffected.
- The only version branches are `check_lock`'s and `remote_gate`'s lockfile choice; no determinism test is
  version-conditional.
- `python` and `hash_seed` are reported, not bit entries; the hash-seed rerun runs on every leg.

## Summary

Coverage plays no part in any test's outcome or determinism; the 3.12 suite passes without `--cov`, and bit-identical
tests agree with the tracer on and off. Gating on 3.14 changes no golden checking (a Mac never matches the golden's
bits). D1 is the one real gap: with ubuntu 3.12 advisory, nothing merge-blocking catches a numpy or scipy lockfile
split; a lock-parity test, verified red and green, fixes it. D2: the 3.14 leg's golden comparison is measured on arm64
only, not on the x86_64 runners.
