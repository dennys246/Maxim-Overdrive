# Delta review 5: phase6/specgen1c-node-gate, fold commit c38523e (against 3db3f1b)

Runs and plants in an export of c6cd79f (`<scratchpad>/review-chrome/delta5`), byte-equal to `git show c6cd79f:` for
the touched files. Plants ran only there (`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, alarm 120 s);
afterwards each planted file `cmp` equals the saved original and `git show c6cd79f:`. No run hit the alarm, and no
`fake-chrome` process was left (checked with `ps` after the loops and the plants). Nothing sealed was opened.

**A write I did not intend, first:** one coverage run from the worktree (to check the author's 407d183, below) wrote
`.coverage` into the worktree root (ignored file, 12:09). It may have overwritten one already there. I left it; the
author should delete or regenerate it. Every later coverage run used `COVERAGE_FILE` in `<scratchpad>`.

Totals: **0 BLOCKER, 0 SHOULD-FIX, 1 NIT** new from this fold, plus one uncaptured observation (O1). Fold 5: **2 fixed,
1 open**.

## Plants and runs

| # | Plant / run | Runs | Result |
|---|---|---|---|
| C1 | Correct code, whole file, `-n 6` | 36 | **Green 36 of 36**, 13 to 31 s, load 47 to 142 |
| C2 | As C1 with `--cov=scripts --cov-branch` (12 in the export, 3 in the worktree at the author's change) | 15 | One worktree run red, 3 failures (O1), load about 100; the other 14 green, load 50 to 85 |
| P1 | `_exit_code` back to `self._proc.poll()` | 5 | **`[lingers]` red 5 of 5**; `[exit]` and `outlives` green (as expected: poll says `None` for both) |
| P2 | The `TimeoutExpired` handler removed | 5 | **`outlives` red 5 of 5** (the timeout escapes as a non-ChromeError); the rest green |
| S1 | Stall probe, `TIMEOUT_S = 2`: a fake that closes its stdout pipe and keeps running | 1 each | Fold: 4.7 s, waits `[2, 2, None]`. Parent 3db3f1b: 2.7 s, `[2, None]` |
| S2 | As S1, the fake closes both pipes | 1 each | Fold: 8.0 s, waits `[2, 2, 2, None]`. Parent: 2.9 s, `[2, None]` |
| I1 | Installer: an arm holding a two-line string whose second line starts `*)`, then a reachable `macos-x86_64)` arm naming the arm64 build (`bash -n` passes) | 1 | **Green** (residual, see N1 below) |
| I2 | A `macos-*)` glob arm naming the arm64 build after `macos-arm64` (delta 4 G-a) | 1 | Red |
| I3 | Fallback spelled `* )` | 1 | Green, correct (the fallback names no build) |
| I4 | Fallback on the last arm's line | 1 | Green, correct |
| I5 | A trailing `# ... *)` comment, then a bad third arm (delta 4 G-b) | 1 | Red |

## Focus answers

1. **P0.** The wait is sound on both call sites: on `_chunk`'s EOF and on `_send`'s `BrokenPipeError`, the process
   has closed its end, so it is normally dying; `wait` reaps it and the code is right (C1: no failure in 36 runs up to
   load 142, where delta 4 saw 4 in 73). Both plants go red. The cost is the stall, N3.
2. **Fakes.** Neither can fail on correct code from load: `lingers` exits 1 s after its EOF and gets 300 s;
   `outlives` reaches EOF well inside the 60 s call deadline and `__exit__` kills it (also under P2). Stderr is
   flushed before the pipe closes. No process left in any run.
3. **N1.** Holds (I2, I5 red; I3, I4 correct). Fooled only by a quoted or heredoc line starting `*)` (I1):
   contrived, beyond a regex over shell, not a finding.
4. **Fold table.** Fold 4 rows read "fixed (delta 4)", which matches delta 4's statuses, and the Fold 5 preamble
   matches its totals. The P0 row's claims (red first, both plants red) reproduce (P1, P2).

## Fold 5 statuses (set by me, from the tree)

| Finding | Status | Evidence |
|---|---|---|
| P0: the exit code was read before the process ended | **fixed** | C1 36 of 36; P1, P2 red 5 of 5. Cost: N3 |
| N1: arms after a stray `*)` are skipped | **fixed** | I2, I5 red; I3, I4 green and correct. I1 is a residual not worth a fold |
| N2: the Linux pin has no ruling and nothing tracks it | **open** | The fold says it asked the owner; the tree records no ruling and no trigger. Fixed once O198 (or a new record) carries the answer |

## New findings

### N3. NIT: `scripts/chrome.py::Browser._exit_code` stacks full `TIMEOUT_S` waits on a Chrome that outlives its pipe

**Evidence.** S1 and S2: each refusal now waits `TIMEOUT_S`, and `__exit__` both calls `_send` (whose
`BrokenPipeError` path calls `_exit_code` again, inside a `suppress`) and then waits once more. At the real
`TIMEOUT_S = 300`, a Chrome that closes its stdout and hangs takes **600 s** to refuse and be killed (was 300 s); one
that closes both pipes takes **900 s** (was 300 s). The caller's own deadline (`call(..., timeout_s=5)`,
`Tab.until`) is not honoured either. The docstring's "as long as any other wait" is true per wait, not in total.

**Failure scenario.** Chrome hangs in shutdown after closing its pipe: the page test is red either way, but 10 to
15 minutes later.

**Direction (unverified).** Bound the grace in `_exit_code` by something much smaller than `TIMEOUT_S` (the window
is milliseconds), or skip the second wait in `__exit__`'s suppressed `_send` path. Either keeps the red-first test.

### O1. Observation, not a finding of this fold: three uncaptured failures under coverage

One coverage run at load about 100 failed all three `test_output_outside_the_protocol_is_refused` cases (the
`pytest.raises` match, line 310), messages not captured; the Fold 5 row reports 3 uncaptured failures too. Those
cases allow `timeout_s=5`, so a fake slow to start under load would miss it. Unproven, and outside this fold.

## The author's 407d183 (scope update)

`_started()` returns `(proc, to_chrome, from_chrome)`; `_send` [1], `_chunk` [2] and `_exit_code` [0] index it
correctly, no test reads `_pipes` or `_started`, and `_exit_code` runs only after `_started` succeeded. Worktree at
407d183: 3 of 3 green under `-n 6` (load 70 to 87), 2 of 3 with coverage (the third is O1). Nothing breaks.

## Status addendum (after the push at 407d183)

**O1 captured.** 8 pairs of concurrent whole-file runs under `-n 6 --cov` in the export: the first pair (load about
100) failed 2 and 3 cases of `test_output_outside_the_protocol_is_refused`, all with `Actual message: 'Chrome sent no
reply before the deadline'`; 14 runs green (load 54 to 102). Under coverage that makes 3 red runs in 31 of mine, plus
the author's 1 in 22. Plant: a 6 s start delay in the fake for those three modes: at `timeout_s=5` all 3 red with that
message; at `timeout_s=60` all 3 green. Line 311 is the only short deadline whose expected outcome needs the fake to
start in time (the others expect the deadline to fire). It came in with 7a29087 (round 1 fold), on this branch.

| Finding | Status | Reason / trigger |
|---|---|---|
| N3: stacked `TIMEOUT_S` waits in `Browser._exit_code` / `__exit__` (NIT) | **deferred** | A failure path only; the gate's outcome is unchanged, only later (600 to 900 s). Trigger: the next change to `scripts/chrome.py::Browser`'s `__exit__` or `_exit_code`, or the first gate or CI log with a "closed its DevTools pipe (exit None)" refusal, whichever comes first |
| O1: `tests/test_chrome.py::test_output_outside_the_protocol_is_refused` misses its 5 s deadline under load (SHOULD-FIX, this branch's code, not this fold's) | **open: fold before merge** | The gate runs this file under coverage, so it goes red at random on a loaded machine, the same class as P0. Fix (verified by the plant above): `timeout_s=60` at line 311, as line 250 already does; the fake's output, not the deadline, ends the wait, and a broken refusal still goes red after 60 s |
