# Stage 1c step 2, delta 3: Wire integrity, Architecture, Determinism and replay

Diff reviewed: `16b9bc7..ea68165`, in my own export (`<scratchpad>/d3_wire`, `git archive ea68165`), using the
worktree's interpreter. Baseline: `spikes/specgen1c/tests`, `tests/test_determinism.py` and `tests/test_isolation.py`
give **635 passed** (19 s). The harness alone has 439 tests, which matches the fold's count. Every probe file I added
was deleted afterwards. The one source mutation, to `replay.py`, was restored, and a `diff` against
`git show ea68165:spikes/specgen1c/replay.py` came back empty. Nothing was written in `<worktree>`.

## 1. Reviewer statuses for the Delta 2 rows in my lenses

| Id | Status | Reason, read from the tree |
|---|---|---|
| W2-1 / W-7 (SF-1) | **open** | `sent_seed` is gone from `SERVER_FIELDS`, the replay and the tests, and `host.call`'s test now asserts `Call.seed == 1`. Those parts are done. Measured through `replay.main` against the stub: for a seed-rule drift (with the retry's reply also moved, as a real server would move it), the first line is `attempt 0: seed (stage 1b's loop)`. For a feedback drift the first line is `attempt 0: fed_back (stage 1b's loop)`. Both are right. **But the swap reverses the old failure:** a server drift now prints first as stage 1b's loop (D3-1 below). That case is the one the exit test exists to catch. The smaller case W2-1 also named, an instrument `retries` drift labelled as the server's through `attempts`, is neither fixed nor mentioned in the row (D3-3). |
| W2-2 | **fixed**, with a residual (D3-2) | `except OSError` comes after the server's clause and exits 2. The test makes the split's hash raise `PermissionError` and asserts that nothing is sent. The catch is wider than "a local file", though: see D3-2. |
| W2-3 | **fixed** | Step 5's "Deferred here" now opens with the W-4 clause. `wc -w` gives exactly 2,500, and `scripts/check_plan.py` passes with 0 findings. The cut in step 2's "Stage 1b's open items" drops "named", "(`serve.py`'s)", "default-tier" and "in this step's first commit". All three items are closed in the tree: the clock parameter, B47's function exemption, and a43ae08's slow marks. Nothing that is still owed was dropped. NIT: the new clause leaves out half of W-4's recorded trigger, "the reader refuses a local decoding without `thinking`". "Names `thinking`" covers the record but not the reader's refusal test. The edited line is also about 200 characters long in a file wrapped at 120. |
| W2-4 | **rejected, agreed** | No caller trips the check: `run_sample` sets `response_format` only when the arm is constrained. Plan step 3's "the call's one `constrained` value" carries the intent, and `chat.py` documents the rule. I agree with making no change. |
| W2-5 (SF-3) | **fixed**, with a NIT (D3-4) | A named import of `wall_clock` is flagged from any module, and so is the re-export row. A star import is flagged only from a module derived from `SPIKE_HOST_FUNCTIONS`, and a star import of `records` is not flagged. The scan and isolation tests pass on the repo. Probed with `findings()`: a key outside `spikes/` makes the derivation raise `ValueError` on every file, which fails closed and loudly. A relative star import (`from .host import *`) and a star import from a package `__init__.py` entry both return `[]`, which fails open (D3-4). |
| W2-6 | **fixed** | B47's record and its generated row both say "the sites ... and the conftest guard's own test", and the index hash changed. I couldn't run `scripts/records.py index` in a non-git export, so the row's consistency with its record was checked by eye only. |

## 2. The fold table against the tree

- **SF-1 / W2-1 / W-7**: overstated. "`compare` walks the loop's fields first, so a drift is named before the reply
  it moved" is true for drifts that start in the loop. Left unsaid: a reply that moves on its own is now named after
  the loop fields it moved, under the loop's label. The new test (`["seed", "raw"]`) can fail. It would go red with
  the server fields first, as the row claims. But no test holds the order for a server drift.
- **SF-2** (Executor's row): the five `FAULTS` are parametrized, and every one exits 3. On the Determinism side, the
  `hang` case waits on a real 0.2 s socket timeout, as the row says. Its outcome doesn't depend on timing: any timeout
  gives exit 3, and the stub holds the socket until teardown. It cost about 0.35 s. I accept it as a bounded,
  outcome-deterministic wait, because it proves that urllib raises `TimeoutError` from `getresponse` unwrapped, which
  a fake `post` can't show. It deserves a one-line note in B47 as the one real-clock wait the spike tests make. That
  is a NIT, not a blocker.
- **NIT-1, W2-2, W2-3, W2-6**: accurate. The test count (439) and "gate PASS at 16b9bc7, before this fold" are
  stated honestly. No PASS is claimed for ea68165.

## 3. New findings

### SHOULD-FIX

**D3-1. `spikes/specgen1c/replay.py::compare` (with `Mismatch.source`): a server drift now prints first as "stage 1b's loop".**
The fold's order `(*LOOP_FIELDS, *SERVER_FIELDS)` puts the loop's *outcome* fields (`klass`, `verdict`, `faults`,
`diagnostics`, `fed_back`) ahead of `raw` within an attempt. Those fields are computed from `raw`. A reply that
differs because of the server or the client almost always changes them too.

Measured through `replay.main` (stub, k04 run, attempt 0's reply replaced). The first three lines are:
- `f16 attempt 0: klass (stage 1b's loop): 'plan_fault', now 'parse_failure'`
- then `faults (stage 1b's loop)`
- then `fed_back (stage 1b's loop)`

`raw (the server or the client)` only comes fourth.

Failure scenario: on the mini, the exit test's own target, llama-server not reproducing a reply at engine-1, stops
the build. Its first line then sends the operator to stage 1b's frozen files. That is W-7's failure with the labels
swapped. The docstring's claim that a loop-field difference "names stage 1b's drift, not the client" is also false
for these downstream fields.

The root cause: `LOOP_FIELDS` mixes the request's input (`seed`) with values derived from the reply. Causal order is
request input, then reply, then what the loop made of it.

Fix, **verified**: iterate `(LOOP_FIELDS[0], *SERVER_FIELDS, *LOOP_FIELDS[1:])`. Better, split `LOOP_FIELDS` into a
named request part (`seed`) and an outcome part, so the order can't rot. With the mutation, the same probe's first
lines are `raw (the server or the client)` for the server drift, `seed (stage 1b's loop)` for the seed drift and
`fed_back (stage 1b's loop)` for the feedback drift. The harness passed (439 plus my 3 probes = 442). The mutation
was restored afterwards.

The fix should also add:
- a test that a server drift's first mismatch is `raw`;
- a docstring line saying the loop's outcome fields after a differing `raw` are consequences, not a separate drift
  (unverified wording).

### NIT

**D3-2. `replay.py::main`, the `except OSError` clause: a network fault that isn't a `ConnectionError` reads as "a local file", exit 2.**
urllib wraps faults at connect time in `URLError`, but not faults raised while reading the response. Python maps only
EPIPE, ECONNABORTED, ECONNREFUSED, ECONNRESET and ESHUTDOWN to `ConnectionError`. So EHOSTUNREACH or ENETUNREACH on a
`recv`, for example a tailnet drop during an 1,800 s call, lands in the local-file clause.

Measured: `host.Connection.post` patched to raise `OSError(EHOSTUNREACH)` gives exit 2,
`replay: refused: a local file: [Errno 65] No route to host`. The module docstring's exit-code list also doesn't say
that 2 now covers a local file.

Fix, unverified: catch the local `OSError` where the local files are read (`_checked`, before the `Connection` is
built). Or have `Connection.props` and `post` turn a socket `OSError` into `CallFailed`. Either way the clause can no
longer see the server.

**D3-3. `replay.py::setting` / `Mismatch.source`: W2-1's retries case was dropped without a status.**
The header's `decoding.retries` (3 in k04) isn't compared with `load_instrument().retries`. A drift there surfaces
only as the `attempts` pseudo-field, which isn't in `LOOP_FIELDS`, so it's labelled "the server or the client". It's
not in the fold table either.

Fix, unverified: refuse in `setting` when the two differ, the way the pack and schema are held, or label `attempts`
as the loop's.

**D3-4. `tests/test_determinism.py::_clock_references`, `hosts`: the star rule misses a relative import and a package entry.**
The import name is derived as a path relative to `spikes/`, so two cases slip through:
- `from .host import *` (module `"host"`, level 1)
- a future `SPIKE_HOST_FUNCTIONS` key like `spikes/x/serve/__init__.py` (derived as `x.serve.__init__`, imported as
  `x.serve`)

Both give `findings == []`. No relative imports exist in `spikes/` today, so this is latent.

Fix, unverified: strip a trailing `.__init__`, and for `level > 0` resolve `node.module` against the scanned file's
package before testing membership.

## Counts

| Item | Count |
|---|---|
| Rows given a status | 6 |
| fixed | 4 (W2-2, W2-3, W2-5, W2-6, two of them with a residual) |
| rejected, agreed | 1 (W2-4) |
| open | 1 (W2-1 / W-7) |
| BLOCKER | 0 |
| SHOULD-FIX | 1 (D3-1, fix verified) |
| NIT | 3 (D3-2, D3-3, D3-4), plus the W2-3 trigger and line-length NIT and the B47 note under SF-2 |
| Fold-table overstatements | 1 (the SF-1 row's ordering claim) |
