# Stage 1c step 2, round 1: fold

Round 1 reviewed `9a03c77..3c504b3` with four readers: Executor, Architecture, Wire integrity with Trust boundary, and
Determinism and replay with Concurrency. Each report is `step2_round1_<lens>.md`. The counts are 0 BLOCKER, 15
SHOULD-FIX and 17 NIT.

Each "red" below was run. The mechanism was mutated in the tree, the named tests were run with
`PYTHONDONTWRITEBYTECODE=1`, and the file was restored. The proposed statuses are **the author's**. The delta round's
readers set the reviewer status column.

A check the fold ran first: the k04 S-B3 run predates stage 1b's second freeze, and ten of its frozen files have
changed since (`loop.py`, `check.py`, `reply.py`, `instrument.yaml` among them). Today's loop was rerun over the
run's recorded replies, and all 74 attempts came out identical in every field, `fed_back`, verdicts and faults
included. So the replay check can pass on this tree.

| Report | Id | Finding | What was done | Author's proposal | Reviewer status |
|---|---|---|---|---|---|
| Arch | A-1 | Steps 3 to 5 can't use the harness: the loop's body, a thinking text lost in `Reply` | New `chat.py::loop_chat`. Stage 1b's loop builds the conversation; the request is `request.body`'s (engine cap, decoding); every `Call` is kept whole in `kept`. The replay is its first caller, with `same_as_loop`. Test `test_the_loop_chat_keeps_every_call_whole_with_stage_1c_s_request` checks the thinking text, the cap and thinking on | fixed | |
| Arch | A-2 | Thinking is in no pipeline part | `thinking` is a key of `request.decoding`, which the pipeline holds; `body` refuses a decoding without it. Red: 16 tests with thinking out of the decoding | fixed | |
| Wire | F4 | Same as A-2 | Folded with A-2 | fixed | |
| Arch | A-3 | engine-2's numbers and engine-3 split T1 | Asked of the owner: see the hand-off. Not folded in code | open (owner) | |
| Arch | A-4 | The commit and plan don't say what is undone; T1's first batch needs step 5's runner | Asked of the owner with A-3. The fold commit lists what is undone | open (owner) | |
| Exec | SF-1 | `main`'s server check has no test | `test_main_refuses_a_server_that_is_not_engine_1_before_any_request` (slots, build, a non-mapping `/props`; no request sent). Red: 4 tests with the check skipped | fixed | |
| Exec | SF-2 | Half the compared fields can go | Each server field moves once (`test_each_server_field_that_moves_is_a_mismatch_named_by_it`, `test_thinking_where_none_was_recorded_is_a_mismatch`, overflow in `test_compare_names_...`). Red: 2 tests with three fields dropped | fixed | |
| Exec | SF-3 | Frozen drift gets blamed on the client | `LOOP_FIELDS` (seed, verdicts, faults, `fed_back`) are compared and named "stage 1b's loop". The header's decoding is held to engine-1's. Today's drift is measured as neutral (above). Red: seed and `fed_back` each | fixed | |
| Wire | F1 | Same as SF-3 | Folded with SF-3 | fixed | |
| Det | S3 | Seeds not asserted | `seed` is in `LOOP_FIELDS`. The identical test asserts the 74 seeds sent. `test_a_changed_seed_rule_is_named_as_stage_1b_s_drift` uses the reviewer's probe. Red | fixed | |
| Wire | F2 | A non-mapping `message` or `usage` read as empty | `calls._reply_parts` refuses a missing, null or non-mapping message and a non-mapping usage; a null or missing usage stays unknown counts, as stage 1 reads it. Four rows. Red: 3 tests | fixed | |
| Wire | F3 | Server faults end in a traceback with exit 1 | `main` exits 3 on `CallFailed`, `OSError` (URLError, timeouts) and a non-JSON `/props`; `check_server` refuses a non-mapping `/props`; `_json` turns a `RecursionError` into `CallFailed`. `test_main_says_when_the_server_fails_apart_from_a_mismatch` covers a 500, a non-JSON `/props` and a closed port. Red | fixed | |
| Exec | NIT 1 | Same as F3 | Folded with F3 | fixed | |
| Wire | F5 | A stage 1b run read around its reader | `_checked` reads with `specgen1b.records.read_run`, and `compare` uses `.get` for keys the format doesn't require. A malformed header is refused (exit 2) | fixed | |
| Exec | NIT 2 | A malformed header crashes | Folded with F5 | fixed | |
| Det | S1 | Tests read the real clock | `main` takes `clock` and reads `host.wall_clock` at the call. The real-clock test is gone. `spikes/specgen1c/tests/conftest.py::_no_real_clock` makes the real clock raise in every stage 1c test. Red with the guard off | fixed | |
| Arch | A-8 | Same as S1 | Folded with S1. `wall_clock` is `pragma: no cover` with its reason | fixed | |
| Det | S2 | The exemption's escapes (`call()` calling `wall_clock()`, a global, returning the function) | `tests/test_determinism.py`: `_clock_shape` holds the exempt body to a docstring, `import time` and `return time.monotonic()` or `perf_counter()`. `_clock_references` flags each reach of an exempt clock outside `SPIKE_HOST_CALLERS`: `replay.py::main`, and the guard's own test. Nine new rows. Red: 4 and 5 tests with each rule off; a `wall_clock()` call added to `host.call` fails the real-tree scan | fixed | |
| Exec | NIT 4 | The whole body is exempt | Folded with S2: the body may only read the clock | fixed | |
| Arch | A-5 | `decoding` restates `generate.sampling` | `request.decoding` is `generate.sampling` plus thinking | fixed | |
| Arch | A-6 | The digest covers prose | `Engine.digest` leaves out `what`. Red | fixed | |
| Arch | A-7 | No weights check | `--weights-sha256` (measured on the mini) must be the header's. Red | fixed | |
| Wire | N4 | The schema fed back into the byte check | `loop_chat` takes the arm's schema (`pack.schema(arm)`). `test_the_byte_check_compares_the_arm_s_schema_too`. Red; it survived until that test was added | fixed | |
| Wire | N3 | `reasoning_chars` not held to `reasoning` | `records._check_call_values` refuses a mismatch. A new row. Red | fixed | |
| Det | N1 | urllib follows proxies for 127.0.0.1 | `Connection` opens with an empty `ProxyHandler`. `test_the_connection_ignores_a_proxy_in_the_environment`. Red | fixed | |
| Det | N2 | 1,800 s default in tests | `--timeout-s`; the tests use 10 s | fixed | |
| Exec | NIT 3 | The room check is weaker than "longest prompt plus cap" | With A-3: that rule depends on the call kinds a step runs, so it is checked when an entry is added for a step | open (owner, with A-3) | |
| Wire | N1 | engine-1 restates arms.yaml | Kept: engine-1 is stage 1b's configuration as an entry of this format, and `test_engine_1_is_stage_1b_s_engine_and_output_cap_as_it_ran` holds it to arms.yaml | rejected | |
| Wire | N2 | `check_server` copies `generate.check_server` | Kept: stage 1 is read-only, and this one checks an entry, not arms.yaml | rejected | |
| Wire | N5 | Unbounded `read()` | Kept: the server is the owner's own llama-server on the mini, and a reply is bounded by the engine's cap. Revisit for the hosted lane | rejected | |
| Det | N3 | The scorer tests' own `ALL_TIERS` | Kept: spike tests set their own path and read the switch themselves; it is stage 1b's pattern | rejected | |
| Det | N4 | Measured times | Noted: the two scorer tests measured 9.3 s and 7.6 s on the reviewer's run, against 14.8 s and 10.8 s here; both still go `slow` | rejected | |

Tests: 391 stage 1c tests and the determinism and isolation scans pass. mypy strict is clean apart from stage 1b's
known jsonschema stub error. Stage 1c's modules are at 100% line and branch coverage.

Still undone in step 2:
- the replay check against the real server on the mini;
- S-3's tokenizer check;
- T1's first-batch check and the cap (A-3, A-4).
