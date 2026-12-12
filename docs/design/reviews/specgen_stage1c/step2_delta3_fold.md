# Stage 1c step 2, delta 3: statuses and fold

Readers: Executor and Trust boundary (`step2_delta3_executor_trust.md`); Wire integrity, Architecture and
Determinism (`step2_delta3_wire_architecture_determinism.md`). Both reviewed `16b9bc7..ea68165`, each in their own
export. This file is separate from `step2_round1_fold.md` to keep that one under its 3,000-word budget.

**Reviewer statuses for the Delta 2 rows** (`step2_round1_fold.md`, "Delta 2"), as the reports set them:

| Id | Executor and Trust | Wire, Architecture, Determinism |
|---|---|---|
| SF-1, W2-1, W-7 | fixed | open: the server's drift now printed as the loop's first (D3-1) |
| SF-2 | fixed; the `hang` row breaks the no-wall-clock rule; `ConnectionError` rests on the reset row alone (NIT-B) | accepted the `hang` row, with a B47 note |
| SF-3, W2-5 | fixed | fixed; relative star import missed (D3-4) |
| NIT-1 | fixed | |
| W2-2 | fixed; some server faults read as "a local file" (NIT-A) | fixed; same residual (D3-2) |
| W2-3 | | fixed; half of W-4's trigger missing, long line |
| W2-4 | | rejection agreed |
| W2-6 | | fixed (by eye) |

**Delta 3's findings and the fold.** Reviewers set the last column in a delta 4, if the owner wants one.

| Report | Id | Finding | What was done | Reviewer status |
|---|---|---|---|---|
| W | D3-1 (SF) | Loop-first order names a server drift as the loop's (`klass` before `raw`) | `compare` walks cause before effect: `LOOP_INPUT` (the seed), then `SERVER_FIELDS`, then `LOOP_OUTCOMES`. Test: a moved reply with its moved outcomes prints `raw` first. Red: loop-first and server-first orders each fail one test | |
| E, W | NIT-A, D3-2 | A host lost mid-call, or a TLS error, exits 2 as "a local file" | Moved to the root: `host.Connection` turns every `OSError` and `HTTPException` on its own I/O into `CallFailed` (`host._server_io`), so `main`'s exit 3 is `CallFailed` alone, and `except OSError` (exit 2) is a local file's only. Docstring: exit 2 names a local file. Rows: `EHOSTUNREACH`, `TimeoutError`, `ConnectionResetError`, `ssl.SSLError`, raised in urllib's opener, beneath the connection. Red: catching only `HTTPException` (6), only `OSError` (2), `ConnectionError` and `HTTPException` (3) | |
| E | SF-2 `hang` | A real 0.2 s timeout breaks the no-wall-clock rule | The readers split; the rule and the slice's precedent (B47) decide it. `hang` is gone. `TimeoutError` is raised in the opener instead (the reader's `Connection.post` patch would skip `_server_io`). The four stub faults run at `FAST_S` | |
| E | NIT-B | `ConnectionError` rests on a reset that is sometimes `RemoteDisconnected` | The opener row raises `ConnectionResetError` itself | |
| E | NIT-C | The SF-2 row undercounts its reds | Superseded: the rows above give the counts against `_server_io` | |
| W | D3-3 | `decoding.retries` and `retry_seed` aren't compared | `setting` refuses a run whose retry count or seed rule isn't today's stage 1b's, before anything is sent. Two rows. Red. All 28 committed B dev runs still pass | |
| W | D3-4 | `from .host import *` is missed | The scan resolves a relative import against the file's package. Rows: `.host`, `..host` from a test directory; `.records` and `.` aren't findings. Red: the absolute-only rule fails two | |
| W | W2-3 NIT | Half of W-4's trigger; a 200-character line | Step 5 carries the whole trigger, wrapped; words cut to hold 2,500 | |

Tests: 445 stage 1c tests, the determinism and isolation scans pass; `python -m mypy` and ruff are clean. Gate on
`ea68165`: `prepush: PASS ea68165f904d` on the mini, before this fold.
