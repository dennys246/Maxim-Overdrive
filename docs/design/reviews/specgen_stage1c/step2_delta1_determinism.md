# Step 2, delta round 1: Determinism and replay (with Concurrency and lanes for the stub server)

Diff: `git diff 3c504b3..19512bb` (the fold commit) on phase6/specgen1c-step3. No model and no network beyond 127.0.0.1 were used. Every mutation of mine was restored byte for byte from a scratch copy (`host.py`, `test_specgen1c_harness.py`, `test_specgen1c_rounds.py`).

**Shared-tree note first.** During my run `git status` showed `spikes/specgen1c/replay.py` modified (`json.JSONDecodeError` dropped from `main`'s exit-3 handler). I did not make that edit. Another reader of this round was mutating the same worktree at the same time. I left it alone; its owner must restore it. My suite results below were taken before it appeared (first run) and, where noted, after it was gone. Parallel readers mutating one worktree can make each other's red/green results wrong. That is a process hazard for this round, not a code finding.

Counts: BLOCKER 0, SHOULD-FIX 1, NIT 3.

## Reviewer status for the rows in my scope

| Report | Id | Reviewer status | Read from the tree |
|---|---|---|---|
| Det | S1 | **fixed** | `replay.main(argv, *, clock=None)` resolves `clock or host.wall_clock` at the call. `test_the_wall_clock_moves_forward` is gone. `spikes/specgen1c/tests/conftest.py::_no_real_clock` (autouse) makes `host.wall_clock` raise. Verified by mutation: with `_main` calling `replay.main(argv)` without a clock, 3 tests go red with the conftest's AssertionError. The other 4 refuse before any call and stay green, which is correct. B47 was not updated; see N1 below. |
| Arch | A-8 | **fixed** | Same as S1. `wall_clock` carries `# pragma: no cover - the real clock: tests pass a fake one (review A-8)`. That is the right shape now that no test may run it. |
| Det | S2 | **fixed** | `_clock_shape` and `_clock_references` catch every escape from round 1 (probe below): `call()` calling `wall_clock()`, the global, returning the function, a nested def, `import time as t`, `from time import monotonic`, `getattr(time, ...)`, `time.time()`, a class attribute alias, `from host import wall_clock as wc`, and a new unlisted spike module or test reaching `host.wall_clock`. On the real tree, a module-level `REAL = _h.wall_clock` added to `test_specgen1c_rounds.py` fails `hidden_sources` (verified). The residual escapes are minor (N2). |
| Exec | NIT 4 | **fixed** | The exempt body may now hold only a docstring, `import time` and `return time.monotonic()`/`perf_counter()`. `import random` inside it is a finding (probe and parametrised row). |
| Det | S3 | **open (in part)** | Seed drift: fixed. `seed` is in `LOOP_FIELDS`, the identical test asserts the 74 seeds sent, and `test_a_changed_seed_rule_is_named_as_stage_1b_s_drift` holds attribution. Feedback drift: fixed. Decoding drift: fixed (`setting` holds `head["decoding"]` to engine-1's). Prompt-text and schema drift: **not fixed**. Round 1's second proposal (hold `prompts.sha256` and `schema_digest`) was not folded and not rejected, and the fold row does not mention it. See SF-1. |
| Det | N1 | **fixed** | `Connection` opens through `build_opener(ProxyHandler({}))`. Verified by mutation: with a plain `build_opener()`, `test_the_connection_ignores_a_proxy_in_the_environment` goes red. |
| Det | N2 | **fixed** | `--timeout-s`. Every test that reaches the network passes `FAST_S` (10 s): `_main`, `_replayed`, and both direct `Connection`s. The one argv without it (`test_main_refuses_a_run_or_weights...`, weights `0*64`) refuses before a `Connection` is built. |
| Det | N3 | **rejected** (agree) | The spike tests' own `ALL_TIERS` is stage 1b's pattern. It is harmless while the variable name is shared. |
| Det | N4 | **rejected** (agree) | It was a measurement, not a defect. Both tests stay `slow`. |

## SHOULD-FIX

### SF-1. The replay check still cannot see prompt or schema drift from the recorded run, and on the mini would blame it on the server or client
Location: `spikes/specgen1c/replay.py::setting` (and the module docstring's attribution rule, `Mismatch.source`).

The run's header records `prompts.sha256` (the SHA-256 of stage 1's dev prompt file, `runcell.choose_prompts`) and `schema_digest` (`digest(pack.schema(arm))`). `setting()` checks neither. Stage 1b's own reader of outcomes already holds `schema_digest` (`specgen1b/outcomes.py:85`), so the precedent exists.

The byte check (`same_as_loop`) cannot cover this. Both sides of it, `request.body(... schema=s.pack.schema(a))` and the loop's own body, read today's prompt pool and today's `Pack.schema`, so they drift together.

Probe (scratch `replay_probe2.py`): run `replay.replay` over k04 S-B3 with an in-process `post` that answers the recorded replies.
- As is: 0 mismatches. 74 calls.
- Every tuning-pool text with `" (edited)"` appended: **all 74 requests differ from the as-is requests, and there are 0 mismatches.**
- `Pack.schema` adding a `description` key: **74 of 74 requests differ, and there are 0 mismatches.**
- Today `head["prompts"]["sha256"] == protocol.sha256_file(dev split)` → True, and `head["schema_digest"] == digest(pack.schema(arm))` → True.

Failure scenario: someone edits a dev prompt, or a change to `specgen1b/pack.py` alters `pack.schema()`, before the replay runs on the mini. The real server then answers different requests, `raw` moves on the first attempt, and `main` prints `raw (the server or the client)`. The build stops with the wrong cause named. That is the same failure round 1's S3 described for the seed. The fold fixed it for the seed and the decoding, not for the two inputs the header can already prove. In the stub tests this drift is invisible: the replay reports "identical" while sending 74 requests the run never sent.

Proposed fix: in `setting()`, refuse (exit 2, `ReplayRefused`) a header whose `prompts.sha256` isn't `protocol.sha256_file(protocol.HERE / protocol.SPLITS["dev"])`, or whose `schema_digest` isn't `digest(dict(pack.schema(stage1b_arm(arm))))` (None for an unconstrained arm). Add a row for each. **Verified** that both values match on today's tree, so the check refuses nothing today (probe above). The code change itself is unverified. If the author decides against it, the row should say so as a rejection, and the module docstring's claim that a server-field difference "is the client or the server" should name this case.

## NIT

### N1. B47 was not updated, though its trigger fired and the fold acted on it
Location: `docs/standards_backlog/B47-tests-are-deterministic-and-fast-no-wall-clock.md`.

`lands_with` reads "when a test reaches the wall clock of an exempt host module other than the slice's". Round 1 S1 named that trigger, and its proposed fix ended with "Then update B47". The fold built the narrower checks (the `_no_real_clock` conftest and the scan's reach rule) but left B47 saying only the slice's part has landed and listing `serve.py` as "the other exempt host module". The row is now stale. It does not say that specgen1c's host has a check, or that `serve.py` is still the open part.

Failure scenario: a later reader of the backlog believes stage 1c's clock is still unguarded, or the general scan's scope is planned without knowing two narrow guards exist.

Fix (unverified): add a paragraph like the slice's, naming `_no_real_clock`, `SPIKE_HOST_CALLERS` and `_clock_references`, and keep `serve.py` as what is still waiting.

### N2. Residual escapes in the reach rule (all need deliberate code, none realistic by accident)
Location: `tests/test_determinism.py::_clock_references`, `SPIKE_HOST_CALLERS`.

Probe (scratch `exempt_probe2.py`, run against `findings`). Each of these gives `[]`:
- `getattr(host, "wall_clock")()` in another module, or `vars(host)["wall_" + "clock"]`. The scan is syntactic, and the rest of the scan has the same limit for `getattr(time, "time")`.
- `from specgen1c.host import *` followed by a bare `wall_clock()` in another module. The bare-name rule applies only to the exempt module itself.
- Inside `replay.main`, the whole body is allowed. `global CLK; CLK = host.wall_clock` there, then `CLK()` in another function of replay.py, passes. So does a nested def in `main` that is stored and called later. The caller exemption is by function body, as the clock exemption was before this fold.
- A test calling `replay.main(argv)` without `clock=` is not a scan finding. The conftest catches it at run time, but only for tests under `spikes/specgen1c/tests/`. A test of stage 1c placed in `tests/` would not be guarded.
- `time.monotonic(**{})` passes `_clock_shape`, because `not args` doesn't check `keywords`. This is harmless.

Fix (unverified, optional): flag `ast.ImportFrom` with `*` from `specgen1c.host`. Within an allowed caller, allow only a load of `host.wall_clock` that is the right operand of a `BoolOp` or a call argument, not an `Assign`. Or record these limits in the `SPIKE_HOST_CALLERS` comment.

### N3. The reach rule claims `.wall_clock` as an attribute name across the whole scanned tree
Location: `tests/test_determinism.py::_clock_references` (`isinstance(node, ast.Attribute) and node.attr in names`).

Any `x.wall_clock` in `src/` (simulated part), `tests/` or a scanned spike is a finding, whatever `x` is. Today there is none, and the real-tree scan passes. The slice's conftest binds a local `wall_clock` as an `ast.Name` in a different module, so it is not hit (verified: the bare-name rule is limited to `host.py`). Still, `wall_clock` is a natural attribute name. The slice's server has a clock parameter of that sense, and a future `self.wall_clock` in a scanned module would get a confusing "reaches an exempt clock" finding.

Fix (unverified): match on `_dotted(node)` ending in `host.wall_clock`, or on a module alias resolved from the file's imports. Or accept the over-reach and document it in the comment.

## Checked, no finding

- **Escape probes.** Round 1's `exempt_probe.py` was extended to 22 cases in `exempt_probe2.py`. Everything round 1 listed as an escape is now caught (table above).
- **The conftest guard.** It patches the module attribute `specgen1c.host.wall_clock`. Every in-repo route reads that attribute at call time. `replay.main` resolves it in the body, not as a default. `loop_chat` and `host.call` take no default. A capture at import time (a module-level alias, a `from ... import wall_clock`, a default argument) is a scan finding (verified on the real tree with `test_specgen1c_rounds.py`). `test_no_test_reaches_the_real_clock` is red if the fixture is removed, because `wall_clock` then returns. No exception handler between `host.call` and `main` catches `AssertionError` (verified by the mutation in S1).
- **Stub server and the closed-port and proxy tests.** All bind `("127.0.0.1", 0)`. Teardown is `shutdown`, then `server_close`, then `join`. The client is sequential, so `answers.pop(0)` and `received.append` don't race. An empty `answers` closes the connection (IndexError in the handler), which gives `RemoteDisconnected` (an OSError, so exit 3), not a hang. The "dead" port, bound then closed, has a theoretical reuse race. If another process took that port, the proxy test would still fail on a non-proxy reply, and the closed-port test would still exit 3 through a non-JSON `/props` or the 10 s timeout. Nothing leaves localhost. No sleeps. There is no wall-clock read in any test, because `poll_interval` is a select timeout, not a read the test asserts on. No timing is asserted.
- **The determinism of the identical test.** It depends only on the recorded replies and today's stage 1b loop. The fold's measurement that all 74 attempts match in every field is consistent with my probe (0 mismatches as is).
- **Suites.** `tests/test_determinism.py -k "hidden_sources or exempt or caller or exemption"`: 13 passed. `spikes/specgen1c/tests tests/test_isolation.py`: 466 passed in 9.6 s. Both ran on the clean tree, before the other reader's `replay.py` edit appeared.
