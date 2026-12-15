# Stage 1c step 2, delta 4: Executor, Trust boundary, Wire integrity, Architecture, Determinism and replay

Scope: `git diff ea68165..9d862bf`, read from `<worktree>` without writing to it, and run and mutated in
`<scratchpad>/d4` (`git archive 9d862bf`). Baseline: 643 passed (`spikes/specgen1c/tests`, `tests/test_determinism.py`,
`tests/test_isolation.py`), 445 of them stage 1c's, which matches the fold. I restored every mutation and checked it
with cmp. At the end, host.py, replay.py and test_determinism.py were byte-equal to `9d862bf`, the scratch test file
was deleted, and `git status` in the worktree was clean.

One rule I may have broken: to classify a hostname that doesn't resolve, I made one name lookup for
`no-such-host.invalid`. The system resolver may have sent that query off the machine. It was a reserved name, it
carried no data, and no other traffic left 127.0.0.1.

## Statuses for delta 3's table

| Id | Status | Evidence (mutation in the export, then the reds) |
|---|---|---|
| D3-1 (SF) | **fixed** | A loop-first order turns 2 red: the new unit test, and my scratch test that runs `replay.main` with a moved `raw` at attempt 0. A server-first order turns 1 red (the delta 2 seed-before-raw test). Matches "each fails one test". |
| NIT-A, D3-2 | **fixed**, with a count slip (NIT-1 below) | Catching only `HTTPException` gives 6 red and only `OSError` gives 2, as claimed. `ConnectionError` with `HTTPException` gives **4, not 3**. Dropping `_server_io` from `post` gives 8 red. Dropping it from `props` gives 1 red (the refused-port half). |
| SF-2 `hang` | **fixed** | The `hang` row and its event are gone. `TimeoutError` is raised in `OpenerDirector.open`, beneath `_server_io`, and goes red when `post` loses the wrapper. No test waits on a real timeout now. |
| NIT-B | **fixed** | The opener row raises `ConnectionResetError`, and it stays green under the `ConnectionError` mutation, as it should. |
| NIT-C | **fixed** (superseded) | The counts are now against `_server_io`. One of them is off by one (NIT-1). |
| D3-3 | **fixed** | Removing the `_check_retries` call gives 2 red. Dropping `retry_seed` from the check gives 1 red. All 28 committed B dev runs pass `setting` (one script over `runs/k*/*.jsonl` only). Each records `retries` 3 and `"100 * attempt + seed"`. No test keeps the 28 green (NIT-3). |
| D3-4 | **fixed** | Making `_imported_module` absolute-only gives 2 red. Dropping the level slice gives 1 red (`..host`). The repo has no relative imports in `spikes/`, `src/`, `scripts/` or `tests/`, so the repo scan can't report a false finding today. |
| W2-3 NIT | **fixed** | Step 5's "Deferred here" now carries W-4's whole trigger (decoding names `thinking`, two digests, the reader refuses a decoding without it). The diff adds no line over 120 characters. The plan is at 2,500 words, the same as at `ea68165`. The cut changed meaning in one place (NIT-2). |

Delta 2 rows from the first table that delta 3 left open or partial: SF-1, W2-1 and W-7 are now **fixed** through
D3-1. SF-3 and W2-5's relative-import residual is **fixed** through D3-4. W2-2's residual is **fixed** through D3-2.

## Task 2 answers

**(a) `host._server_io`.** Nothing the fold added turns a local fault or a programming error into "the server
failed":

- `ValueError`, `OverflowError` and `CallFailed` from `read_json` pass through untouched.
- The two `with` blocks hold only `self._open(...)` and `r.read()`.
- `loop.py` and `chat.py` have no `except`, so a `CallFailed` always reaches `main`.

Before this fold, the client's own faults that are `OSError` already exited 3, because urllib wraps them in
`URLError`. I measured them on `Connection.props` against a 127.0.0.1 stub:

- `--timeout-s 0` gives `CallFailed: URLError [Errno 36] Operation now in progress`, read as "the server failed".
- A hostname that doesn't resolve gives `CallFailed: URLError [Errno 8]`, also read as "the server failed".
- `--timeout-s -1` and `nan` raise `ValueError`, and `inf` raises `OverflowError`. All three are uncaught and end
  in a traceback.

These predate the fold (NIT-4). The HTTPError path still returns `(status, body)`:

- Replacing the inner `except HTTPError` gives 2 red. `main` then prints `HTTPError: HTTP Error 500` instead of
  `the server answered 500`, and the connection test of a 400 answer also goes red.
- The inner handler sits inside `_server_io`, so it catches first. An `exc.read()` that fails mid-body becomes
  `CallFailed`, which is correct.

**(b) `compare`'s order, run through `replay.main` with a stub that answers the recorded replies.** I used a scratch
test, since deleted:

- **Server drift** (attempt 0's `raw` replaced): the first line is `f16 attempt 0: raw (the server or the client)`.
  It goes red under loop-first.
- **Seed-rule drift** (`protocol.retry_seed` plus 1): the first line is `seed (stage 1b's loop)`.
- **Feedback drift** (`feedback.message` plus a space, with the next reply moved the way a real server would move
  it): the first line is `fed_back`. Cause-first holds across attempts because `fed_back` is recorded on the attempt
  that produced it (`loop.py:132`), and attempts are walked one at a time.

All three passed at `9d862bf`.

**(c)** All 28 `runs/k*` B dev runs pass `setting` (see D3-3).

**(d)** The scan doesn't crash, and the repo yields no false finding (it has no relative imports). Edge cases, run
through `findings` directly: `from ....host import *` in `spikes/specgen1c/tests/` resolves through a negative slice
to `specgen1c.host` and is flagged. `from ..specgen1c.host import *` in `spikes/specgen1c/calls.py` and
`from .specgen1c.host import *` in `spikes/x.py` are flagged too. Python refuses all three imports, because they go
beyond the top-level package. These false findings can only land on code that can't be imported (NIT-5).
`from .. import *` and `from ...... import *` resolve to `''` and aren't findings.

## New findings

**BLOCKER: none. SHOULD-FIX: none.**

**NIT-1. `docs/design/reviews/specgen_stage1c/step2_delta3_fold.md`, the NIT-A, D3-2 row: one red count is
understated.** The row says catching `ConnectionError` with `HTTPException` gives 3 red. Measured, it gives 4. The
refused-port half of `test_main_says_when_the_server_fails_apart_from_a_mismatch` also goes red, because urllib
wraps `ECONNREFUSED` in `URLError`, and `URLError` isn't a `ConnectionError`. Failure scenario: a reader relies on
the table's count to judge the guard and undercounts its reach. The error is on the safe side. Fix: write 4 (verified
by the run above).

**NIT-2. `stage1c_plan.md`, step 5, "T1's first batch": the word cut dropped a duty.** "or T1 stops and reports" is
now "or T1 stops". Failure scenario: a step 5 runner that stops on a failed calibration batch but records nothing
still meets the plan's text, and the evidence for the stop is lost. Fix: restore "and reports" and cut one word
elsewhere (unverified; this is wording).

**NIT-3. `spikes/specgen1c/tests/test_specgen1c_harness.py`: "all 28 committed B dev runs still pass" is held by no
test.** The suite replays only `k04/p04-tuning-k04-S-B3.jsonl`. Failure scenario: a later dev run (k05) records a
`retry_seed` spelt differently. `setting` refuses it on the mini, and no test showed that ahead of time. Fix: one
parametrized test that runs `setting(read_run(p)[0], ARMS_YAML)` over the `runs/k*/*.jsonl` glob (verified as a
script: 28 ok). It is optional for a spike.

**NIT-4 (predates the fold). `replay.py::main` and `_check_endpoint`: `--timeout-s` isn't checked.** A value of 0
prints "the server failed". Negative, NaN and infinite values end in a traceback, not exit 2. The fold's docstring now
says exit 3 is "the server failed", but this input is the operator's mistake, the case delta 2's NIT-1 fixed for
`--endpoint`. Fix: refuse a value that isn't finite and above 0 in `_checked`, as `ReplayRefused` (unverified).

**NIT-5. `tests/test_determinism.py::_imported_module`: a relative level deeper than the package wraps through a
negative slice.** The fallout is the false findings in (d), on imports Python refuses anyway. Fix:
`if node.level > len(package): return ""` (unverified). It is harmless today.

**Wording note (no finding).** `replay.py::_check_retries`'s docstring says a changed "seed rule" is refused before
anything is sent. Only a changed recorded *label* is refused there. A changed `retry_seed` function behind the same
label is caught later, by the `seed` comparison (`test_a_changed_seed_rule_is_named_as_stage_1b_s_drift`). That is
fine. The docstring slightly overstates what the early refusal covers.

## Counts

Delta 3's table, 8 rows: 8 fixed, 0 open. New findings: 0 BLOCKER, 0 SHOULD-FIX, 5 NIT (one predates the fold). I
checked the fold's red counts: 6 of 7 match, and one is understated by one (NIT-1).
