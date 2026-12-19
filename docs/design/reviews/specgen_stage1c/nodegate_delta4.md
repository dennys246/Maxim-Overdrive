# Delta review 4: phase6/specgen1c-node-gate, fold commit 3db3f1b (against fdb4016)

I read 3db3f1b in an export (`<scratchpad>/review-chrome/delta4`), checked byte-equal to `git show 3db3f1b:` first.
Plants ran only there (`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, 120 s alarm, the worktree's `.venv`).
Afterwards every planted file `cmp` equals both the saved original and `git show 3db3f1b:<file>`. The worktree was only
read, and I opened nothing sealed. No run hit the alarm, and no `fake-chrome` process is left, mine or anyone's. Load
average was about 26 throughout, from other work. The fold touches only `tests/test_chrome.py`, O198 and its index,
the fold table and delta 3's report.

Totals: **0 BLOCKER, 0 SHOULD-FIX, 2 NIT** new from this fold. Fold 4: **3 fixed, 0 open**. Separately, **1
SHOULD-FIX that predates this fold**: a flaky test I hit while running the whole file under xdist (P0 below).

## Plants and runs

| # | Plant / run | Runs | Result |
|---|---|---|---|
| C1 | Correct code, `-k keeps_sending` | 8 | Green 8 of 8, about 1.5 s each |
| C2 | Correct code, whole file, `-n 6` | 73 | The keeps-sending test never failed. Four runs failed `test_a_browser_that_exits_is_refused_by_its_exit_code` (P0). One more run, the first, failed one test I didn't capture |
| P1 | `Browser._read`: the per-chunk deadline check deleted | 8 | **Both cases red 8 of 8**, 4.5 to 8.7 s, no hang. Which check fired: the idle refusal 15 of 16, the 1 MiB cap once (trickle) |
| P1b | The check moved to once per message | 8 | `[trickle]` **red 8 of 8** (the 1 MiB cap 4 runs, the idle refusal 4). `[stream]` green 8 of 8, as intended |
| P1c | P1, with the idle `select` given a fixed 5 s so the idle refusal can't fire (this isolates the 1000-chunk bound) | 3 | `[stream]` red 3 of 3 with "the wait read 1000 chunks past its deadline". `[trickle]` red at the 1 MiB cap. 34 to 45 s, no hang |
| G-a | Installer: a `macos-*)` arm, installing the arm64 build, added after the `macos-arm64` arm. `bash -n` passes, and the arm is reachable through the platform argument | 1 | **Green, 11 passed** (N1) |
| G-b | Installer: the `macos-arm64` line ends `# the arm before *)`, and a third arm `macos-x86_64)` follows, naming the arm64 build | 1 | **Green** (N1) |
| G-c | A comment line between `case "$platform" in` and the first arm | 1 | Red. False red on valid shell, a nuisance only |
| G-d | A comment after `in` on the `case` line | 1 | Red. False red, a nuisance only |
| G-e | A quoted first arm `"macos-x86_64")` (delta 3 G1) | 1 | Red (F2 fixed) |
| G-f | A leading-paren first arm `(macos-x86_64)` (delta 3 G2) | 1 | Red (F2 fixed) |
| V | N1 direction: truncate at a line-anchored `*)` (`re.split(r"^\s*\*\)", block, flags=re.MULTILINE)[0]`) instead of `block.split("*)")[0]` | 6 | The real installer green. G-a, G-b, G-c, G-e and G-f red |

## Answers to the focus questions

1. **F1.** Sound both ways. Correct code can't reach either bound: the wrapper counts a chunk only if `passed[0]` was
   already true, and the first armed chunk sets it, so the next pass reads 3600 s or more against a 60 s deadline and
   the count stays at 0. The deadline check precedes the cap check while the buffer holds under 128 KiB (two chunks of
   at most 64 KiB). With the check gone, every path ends red in bounded work, and `__exit__` reads no chunks. The
   fold row's planted numbers reproduce. The chunk bound never decided a run on this loaded machine; P1c shows it is
   the working backstop.
2. **F2.** A first arm the parse can't read is now red (G-c to G-f). The `split("*)")` truncation still drops every
   arm after the first `*)` anywhere in the block: N1.
3. **F3.** Now scoped to the mini's macOS arm64 build. The digest and signature statements match `ci/chrome.env`. The
   body is 375 words by `records.words` (budget 400). `lint_records.check_records` over the export's `docs/`: 0
   problems, so the index is current. See N2.
4. **Fold table.** It matches delta 3's report: Fold 3 rows "fixed (delta 3)", preamble 0/1/2, and a correction
   paragraph ("2 runs in 6, past 5 GB in 33 s") that matches P1-t and comes first.

## Fold 4 statuses (set by me, from the tree)

| Finding | Status | Evidence |
|---|---|---|
| F1: a broken deadline hangs the keeps-sending test and grows its memory | **fixed** | C1, plus 73 xdist runs with no failure of this test. P1 red 16 of 16 and P1b's trickle red 8 of 8, no hang. P1c proves the chunk bound |
| F2: a first arm the parse can't read is skipped | **fixed** | G-e and G-f red. A residual in the same class, arms after a stray `*)`, predates the fold: N1 |
| F3: O198 extends the mini's ruling to the Linux pin | **fixed** | The text is scoped to the macOS build and states that the Linux pin has no ruling. Follow-up: N2 |

## New findings

### N1. NIT: `tests/test_chrome.py::test_the_installer_and_the_driver_know_the_same_platform_builds` drops every arm after the first `*)` in the block

**Evidence.** `block.split("*)")[0]` truncates at the first `*)` anywhere in the block, not only at the default arm.
It predates this fold, but the fold's new comment ("an arm the parse can't read is never skipped") is false. Both pass:

G-a (a `macos-*)` arm installing the arm64 build) and G-b (a trailing `*)` comment before a bad third arm).

**Failure scenario.** Delta 2's N2 case: an x86 Mac is sent the arm64 build by a glob arm after the real ones, and
the tie stays green.

**Direction (verified, V).** Truncate at a line-anchored `^\s*\*\)`. The real installer stays green, and G-a, G-b,
G-e and G-f go red. My one-line version is over 120 characters, so it needs wrapping.

### N2. NIT: `docs/design/decisions/npcs_and_sem/O198-…md` records "no ruling covers [the Linux pin] yet" with no ask or trigger

CI installs the Linux build on every run, so after merge an unruled pin is in use, and nothing names who asks the
owner or by when.

**Failure scenario.** The branch merges, and the gap is never closed because nothing tracks it.

**Direction (unverified).** Ask the owner before the push or merge (one line: "accept the Linux digest on the same
terms?"), or name a trigger for asking.

### P0. SHOULD-FIX, predates this fold (neither file changed in 3db3f1b): `tests/test_chrome.py::test_a_browser_that_exits_is_refused_by_its_exit_code` is flaky

**Evidence.** It failed 4 times in 73 runs of the whole file under `-n 6`:

```
Expected regex: "Chrome closed its DevTools pipe \(exit 3\): the fake's last words"
Actual message: "Chrome closed its DevTools pipe (exit None): the fake's last words"
```

`scripts/chrome.py::Browser._exit_code` calls `self._proc.poll()` the moment `_chunk` sees EOF. The child's pipe can
close before the child can be reaped, so `poll()` returns `None`.

**Failure scenario.** Under xdist on a loaded mini or CI runner, the gate goes red about 1 run in 18 with no code
change, so a push waiting on a PASS is blocked at random. The real refusal also loses the exit code.

**Direction (unverified).** On EOF, wait briefly and with a bound for the exit (`self._proc.wait(timeout=…)`, handling
`TimeoutExpired`) before reporting the code. Then rerun the file under `-n 6` many times.
