# Stage 1c step 2, delta 3: Executor and Trust boundary

Reviewed `git diff 16b9bc7..ea68165` from a `git archive ea68165` export (`<scratchpad>/d3_exec`), run with the
worktree's interpreter, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`. Every mutation went into the export
only and was restored from `git show ea68165:<file>`, checked with `cmp` after each run. At the end, a `diff -rq`
against a fresh archive showed only `__pycache__` and `.hypothesis` directories. Nothing was written to the
worktree. No model was run, and no network was used beyond 127.0.0.1. The sealed prompts and `runs/test*` were not
touched.

Baseline: `spikes/specgen1c/tests`, `tests/test_determinism.py` and `tests/test_isolation.py` give **635 passed**
(20.95 s).

Side note: the worktree has uncommitted edits to `host.py`, `replay.py` and the harness test, which are not mine
(I never wrote there). This review covers `ea68165` only.

**Counts: 0 BLOCKER, 0 SHOULD-FIX, 3 NIT. All five Delta 2 rows in my lenses: fixed.**

## 1. Reviewer status for Delta 2 rows

| Id | Status | Evidence (export mutations) |
|---|---|---|
| SF-1 / W2-1 / W-7 | **fixed** | `sent_seed` is gone from `SERVER_FIELDS`, `replay` and the test literals. Restoring server-fields-first order in `compare` fails `test_compare_names_the_loop_s_drift_before_the_reply_it_moved` (1 failed). The seed-rule test expects `{("seed", "stage 1b's loop")}` alone. `host.call`'s test asserts `c.seed == 1`. |
| SF-2 | **fixed** (but see the hang verdict in §2 and NIT-B) | Each tuple member is held by a test. Dropping `TimeoutError` gives 1 failed (hang). Dropping `ConnectionError` gives 1 failed (reset only). Dropping `HTTPException` gives 2 failed (garbage, short). `silent` raises `RemoteDisconnected`, which is both a `ConnectionResetError` and a `BadStatusLine`, so it guards neither member alone. |
| SF-3 / W2-5 | **fixed** | Reverting the star rule to any module fails the new "star import of another module" row. Reverting to the 16b9bc7 `endswith("host")`-on-every-name rule fails the re-export row. An empty `hosts` set fails the star row. Each was 1 failed. `hosts` derives `specgen1c.host` from `SPIKE_HOST_FUNCTIONS`, so the rule has no second list to keep in step. |
| NIT-1 | **fixed** | Removing the `_check_endpoint` call gives 4 failed. Removing the scheme, hostname or port condition alone gives 1 failed each, so every row guards its own condition. The check runs before any request (`stub[1] == []`). |
| W2-2 | **fixed** (new mislabel: NIT-A) | Narrowing `except OSError` to `FileNotFoundError` fails `test_main_says_a_local_file_it_cannot_read_is_refused`. The `PermissionError` comes from `protocol.sha256_file` inside `setting`, before any send. |

## 2. The author's question: the `hang` row and the `reset` row

**Hang.** Measured at 0.35 s, against 0.13 to 0.18 s for the other four rows. Its outcome is deterministic: the
stub blocks on an event until teardown, so the client can only time out. Instrumenting `main`'s exit-3 clause gave
`TimeoutError` 30 times in 30 runs, with 8 busy-loop processes loading the machine. The test is therefore not flaky.

It still breaks the letter of CLAUDE.md ("no sleeps, wall clock"): it waits on a real 0.2 s socket deadline. It is
also the kind of test B47's slice ruling moved off the wall clock (a 0.9 s hello deadline). The determinism scan
cannot see it, because a socket timeout is not a clock read.

The real hang adds one thing over a fake: it shows urllib lets `TimeoutError` out raw rather than wrapped in
`URLError`. Delta 2's probe already established that. Even if it were wrapped, the exit would still be 3.

**Verdict: replace the row with a monkeypatch of `host.Connection.post` that raises `TimeoutError`.** Verified in
the export:

- `FAULTS` without `hang`, plus a separate test that patches `post` to raise `TimeoutError("timed out")`, gives
  5 passed. The new test takes 0.13 s.
- With `TimeoutError` dropped from the tuple, the new test is red (1 failed).

In the same change, give the four stub rows `--timeout-s FAST_S` instead of `0.2`. Today all five rows share the
0.2 s deadline, which also bounds `/props`. On a loaded machine, a slow `/props` would time out, exit 3, and pass
any row without ever reaching its fault. I never saw that happen: the `TimeoutError` count matched the hang runs
exactly. With `FAST_S`, the variant passed. Verified, same run as above. Restored afterwards.

**Reset (SO_LINGER 0).** 30 runs of all five rows unloaded: 150 of 150 passed. 30 runs with 8 busy loops: 150 of
150 passed. The exit code is reliable. The exception type is not: under load, one of the 30 reset runs surfaced as
`RemoteDisconnected` instead of `ConnectionResetError` (the instrumented counts were 29 and 31, where an exact split
would be 30 and 30). See NIT-B.

## 3. New findings

### NIT-A: `spikes/specgen1c/replay.py::main`: the new `except OSError` calls a server fault "a local file"

The clause catches every `OSError` the tuple above it misses, and some of those are the server's. urllib wraps only
`h.request`'s `OSError` in `URLError`. An error raised in `getresponse` or `read` escapes raw, and only the errnos
Python maps to `TimeoutError` or `ConnectionError` reach exit 3.

Probe: I patched `HTTPConnection.getresponse` to raise first `OSError(EHOSTUNREACH)` and then `ssl.SSLError`. The
first stands for a tailnet route lost mid-generation; `host.Connection`'s comment names the tailnet as a target.
The second stands for an `https` endpoint, which `_check_endpoint` now admits. Both exited **2** with
`replay: refused: a local file: [Errno 65] No route to host` and `... a local file: ('record layer failure',)`.

Before the fold these were tracebacks (exit 1). Now they are confidently mislabelled, which sends the operator to
check local files. They are rare, which is why this is a NIT.

**Fix (unverified):** classify at the boundary rather than by type in `main`. `host.Connection.props` and `post`
re-raise any `OSError` or `HTTPException` as `CallFailed` (`from exc`). `main`'s exit-3 clause then becomes
`CallFailed`, and any `OSError` left over really is local. This also removes the five-type tuple that SF-2 needed
five stub modes to guard.

### NIT-B: `spikes/specgen1c/tests/test_specgen1c_harness.py::_break`: `ConnectionError` is guarded by one row that does not always raise one

`reset` is the only row holding `ConnectionError`. `silent`'s `RemoteDisconnected` is caught by `HTTPException`
whether or not `ConnectionError` is in the tuple. Under load, `reset` surfaced as `RemoteDisconnected` in 1 of 30
runs, and in such a run the mutant that drops `ConnectionError` survives.

The test never goes falsely red. What is unreliable is the proof that it guards `ConnectionError`.

**Fix (unverified, same shape as the verified timeout variant):** a monkeypatched `post` that raises
`ConnectionResetError`, alongside the timeout one. Alternatively, accept this and say in the fold that only
`reset` holds `ConnectionError`.

### NIT-C: `docs/design/reviews/specgen_stage1c/step2_round1_fold.md` (Delta 2, SF-2 row): the red claim undercounts

The row says "three [red] with `TimeoutError` and `HTTPException` dropped". Measured per member: dropping
`TimeoutError` alone fails 1 row, `ConnectionError` alone fails 1, and `HTTPException` alone fails 2. The row does
not say that `ConnectionError` rests on `reset` alone, so a reader would take `silent` as a second guard for it.
Correct the row when NIT-B is folded.

## 4. Checked and sound

- `_check_endpoint` refuses port 0 (`> 0`) and an out-of-range port (`ValueError` from `.port`, refused). It runs
  after `is_file` and before any read of the run or send.
- The `OSError` clause sits after the server tuple, and `URLError` is an `OSError`. The order is right: removing the
  clause, or narrowing it, is red.
- `compare`'s loop-first order also makes a count mismatch and an overflow come after the field rows. Those tests
  still pass.
- The B47 record and the generated index agree, and the index's hash line changed with them.
