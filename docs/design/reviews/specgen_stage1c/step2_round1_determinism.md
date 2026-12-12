# Step 2 review: Determinism and replay (with Concurrency and lanes for the stub server)

Diff: `git diff 9a03c77..HEAD` (a43ae08, 3c504b3) on phase6/specgen1c-step3. The tree was left clean (`git status` empty). All probes ran from scratch scripts in the scratchpad. No model and no network beyond localhost were used.

Counts: BLOCKER 0, SHOULD-FIX 3, NIT 4.

## SHOULD-FIX

### S1. Tests read the real wall clock through the exempt function, and B47's trigger has fired
Location: `spikes/specgen1c/tests/test_specgen1c_harness.py::test_the_wall_clock_moves_forward` and `spikes/specgen1c/replay.py::main`.

- `test_the_wall_clock_moves_forward` calls `host.wall_clock()` twice. That is a direct wall-clock read in a test, which CLAUDE.md ("Tests are deterministic and fast") forbids.
- The test also cannot fail in any useful way. If `wall_clock` is mutated to `return 0.0`, `0.0 >= 0.0` still passes. Its only effect is coverage.
- `replay.main` hardwires `clock=host.wall_clock`. Two tests go through `main` and reach `checked_chat`: `test_the_replay_of_a_dev_run_with_its_recorded_replies_is_identical` (74 calls, so 148 `time.monotonic()` reads) and `test_main_reports_mismatches_and_fails`. Both therefore read the real clock.
- The plan (step 2, O157 (4)) says "its tests pass a fake one". That claim is false for these three tests.
- The scan cannot see these reads, because they go through a function call.
- B47's `lands_with` reads: "when a test reaches the wall clock of an exempt host module other than the slice's". This branch adds exactly that case. The row's trigger fires here and the branch does not act on it.
- Outcomes do not depend on the clock today, because `wall_s` is not in `COMPARED`. That is why this is SHOULD-FIX and not BLOCKER.

Failure scenario: someone later adds `wall_s` to a record that is compared, or adds a timing assertion. The tests then become machine-dependent, and nothing flags it.

Proposed fix (unverified): give `replay.main` a `clock` parameter (default `host.wall_clock`), and have the tests pass `fixed_clock`. Delete `test_the_wall_clock_moves_forward`. Hold the rule with a `spikes/specgen1c/tests/conftest.py` fixture that monkeypatches `host.wall_clock` to raise, as the slice's `_no_real_pacing` does. Then update B47.

### S2. The function exemption is narrower in syntax than the commit claims, but not in effect
Location: `tests/test_determinism.py::_exempt_nodes`, and the commit message and `host.py` docstring ("a clock read anywhere else here is still caught").

I probed `findings(Path("spikes/specgen1c/host.py"), src)` with each variant.

Caught (sound):
- a decorator on `wall_clock`
- a default argument
- a return annotation
- a module-level `import time`
- a class method named `wall_clock`, since only module-level `FunctionDef`s are exempt

Fails loudly, so the exemption cannot go stale silently:
- a module-level lambda named `wall_clock`
- an `async def wall_clock`
- `wall_clock` missing from the module
- `host.py` missing, since it is in `MUST_SCAN_SPIKES`

Escapes:
- `def call(...): s = wall_clock()` in host.py. This is the realistic one: a later edit that drops the `clock` parameter and reads the real clock inside `call` passes the scan.
- `global _t; import time as _t` inside `wall_clock`, then `_t.monotonic()` elsewhere.
- `wall_clock` returning `time.monotonic` itself.
- A nested `def g(): import random; return random.random()` inside `wall_clock`. The body is exempt from every check, not only the clock, so RNG and `hash` reads are exempt there too.
- Any other spike module, such as `calls.py` or a future runner, calling `host.wall_clock()`. The scan sees a name, not a clock.

The first escape is the one that matters. It is exactly what "takes the clock as a parameter" is meant to prevent, and the scan does not hold it.

Proposed fix (unverified): in `findings`, also flag any `ast.Name`/`ast.Attribute` reference to an exempt function's name outside its own body. This catches `wall_clock()` inside `call`. Allow it only at named call sites (`replay.main`), the way `ALLOWED_SPAWNS` works, so a call from a test or a module like `calls.py` is a finding. Separately, limit the exemption inside the body to the clock (BANNED_MODULES `time` only), not RNG or `hash`. If neither change is made, correct the commit and docstring claim to what holds: "no clock read written anywhere else in host.py; a call to wall_clock is not seen".

### S3. The replay check compares too few fields to show that the request was the recorded run's request
Location: `spikes/specgen1c/replay.py::COMPARED`, `replay.setting`.

`COMPARED` holds `raw, finish, context_overflow, reasoning_chars, prompt_tokens, completion_tokens`. It omits fields the recorded attempt carries: `seed`, `fed_back`, `klass`, `passes`, `faults` and `verdict`.

Probe (scratch `replay_probe.py`): replay the k04 S-B3 run through `replay.replay` with an in-process chat that answers the recorded replies, with `protocol.retry_seed` patched to add 1.
- The seeds sent differ from the recorded seeds (`sent seeds == recorded: False`).
- `replay.replay` still reports 0 mismatches.

So the stub test does not show that "a stage 1b run's seed and attempt schedule is reproduced". The byte-identity check (`checked_chat`) compares the new body with the body the current loop builds from current inputs. Both sides read today's code and data, so that check cannot see drift from the run.

The same probe compared every recorded attempt field except `wall_s` against a fresh `loop.run_sample`, and found 0 differences. Adding `seed`, `fed_back`, `klass`, `passes`, `faults`, `verdict` and `step5_ran` to the comparison therefore costs nothing today (verified, run as above).

On the mini, a drifted seed or input would most likely change `raw`. The build would then stop, but the cause would be named wrong: it would read as "the new client differs" when the actual cause is input drift.

`setting()` also checks only engine, arm, model file and the pack's SHA. It does not hold the header's `decoding`, `prompts.sha256`, `schema_digest` or `frozen` hashes to the current files. I hashed the header's `frozen` list against the tree. Stage 1's files all match. Several stage 1b files (`loop.py`, `check.py`, `instrument.py`, `instrument.yaml`, `reply.py`) changed after the run (C2 work, aff9bab..7e17b18). The full-record probe shows those changes do not move B3's records. The module docstring's "all that is new is the client", though, is asserted and not checked.

Proposed fix: extend `COMPARED` as above (verified that it stays identical). Have `setting()` refuse a header whose `decoding` differs from `arms.yaml`'s sampling, or whose `prompts.sha256`/`schema_digest` differ from what the current pool and pack give (unverified).

## NIT

### N1. urllib follows proxy settings for 127.0.0.1
Location: `spikes/specgen1c/host.py::Connection`.

`urllib.request.urlopen` uses the default opener, which honours `HTTP_PROXY` and the macOS system proxy settings. With a proxy set and no `no_proxy`, the stub tests' requests to 127.0.0.1 leave the machine, or fail. This machine has `getproxies() == {}`. Stage 1's `generate.Server` behaves the same way, so the two clients are consistent.

Fix (unverified): build the opener with `urllib.request.build_opener(urllib.request.ProxyHandler({}))`, or document why not.

### N2. Tests through `replay.main` use the 1,800 s default timeout
Location: `replay.main` (`host.Connection(args.endpoint)`).

If the stub ever stopped answering without closing the connection, a test would block for 30 minutes. Today the handler closes the connection on an exception (`answers.pop(0)` on an empty list closes it), so this does not happen now. Threading the timeout through alongside the clock (S1) would cover it.

### N3. The scorer tests define their own `ALL_TIERS`
Location: `spikes/specgen1b/tests/test_specgen1b_scorer.py::ALL_TIERS`.

This is a second definition of `tests/conftest.py`'s switch. It is harmless while the environment variable name stays the same, but it is a second owner of that name.

### N4. Measured times
I reran the five tests under `MAXIM_OVERDRIVE_ALL_TIERS=1 --durations`:

| Test | Measured here | Commit |
|---|---|---|
| lint_standards | 33.5 s | 32 s |
| lint_paths | 21.2 s | 21 s |
| golden hang | 16.6 s | 16 s |
| scorer, two hash seeds | 9.3 s | 15 s |
| scorer CLI | 7.6 s | 11 s |

All five pass. The scorer timings vary with load, and both still deserve `slow`. I did not rerun the whole default tier to check the claim "no other default-tier test takes 7 s or more". It is unverified by me.

## Checked, no finding

- **Exemption plumbing:** `scan_hits` passes the ROOT-relative path, so the key `spikes/specgen1c/host.py` matches. Exempting by `id()` is safe because the tree stays alive for the whole of `findings`. The new unit tests cover the body skip, a module-level import, another module, and a missing function. `test_determinism -k "hidden_sources or exemption"`: 3 passed.
- **Request bytes:** `request.body` at engine-1 with thinking off equals `loop.request_body` in key order (parametrised for schema None and an object). `host.call` sends `json.dumps(body).encode("utf-8")`, which is what stage 1's `generate.Server.chat` sends. The replay's per-call check holds every request to the loop's own body.
- **Seed schedule:** the seeds sent equal the recorded `100*attempt + seed` for all 74 calls of k04 S-B3 (probe). It just isn't asserted (S3).
- **Stub server:** it binds `("127.0.0.1", 0)` and runs `ThreadingHTTPServer` on a daemon thread. Teardown is `shutdown` → `server_close` → `join`, in that order and safe. HTTP/1.0 means one connection per request. The client is sequential, so `answers.pop(0)` and `received.append` cannot race. There is no fixed port or temp path; `tests/test_isolation.py` passes. The harness plus isolation suites ran 127 passed in 3.1 s. The slowest harness test is 0.39 s. There are no sleeps and no network beyond localhost.
- **Slow marks:** they follow conftest's `_SLOW` pattern (`slow` + `skipif(not ALL_TIERS)`), each with a reason and a measured time.
