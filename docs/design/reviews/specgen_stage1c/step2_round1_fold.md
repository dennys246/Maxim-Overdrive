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

## Delta 1 (on 19512bb)

Three readers worked on the fold's diff: Executor with Trust boundary, Wire integrity with Architecture, and
Determinism. Their reports are `step2_delta1_*.md`. The counts are 0 BLOCKER, 8 SHOULD-FIX and 14 NIT.

Two readers mutated the shared worktree at the same time, and each saw the other's edits. The Wire reader ran its
probes on a `git archive` export instead. The tree was clean before this fold. Later rounds give each reader its own
export.

The gate failed on 19512bb. mypy flagged `ast.AST.lineno` in the new scan code, which is fixed here. The author had
run mypy on that one file and dismissed its import noise, instead of running the gate's own `python -m mypy`.

**Round 1 statuses, as the readers set them** (Executor E, Wire W, Determinism D):

| Rows | Status |
|---|---|
| SF-1, SF-2, SF-3, F1, F2, N3, N4, A-1, A-5, A-6, A-7, A-8, S1, S2, Exec NIT 4, D N1, D N2 | fixed (E, W, D) |
| S3 | open in part (D): prompt and schema drift went unchecked. Folded below (D SF-1) |
| F3, Exec NIT 1 | fixed (E); open (W): a `/props` that isn't JSON escaped, and `except OSError` also caught local file errors. Folded below (W-2) |
| F5, Exec NIT 2 | fixed (E); open (W, and E for NIT 2): a malformed header still crashed `setting`. Folded below (W-1) |
| A-2, F4 | fixed on the request side (W). The record side is deferred (W) to step 5: the runner ships a test that thinking on and off give two pipeline digests, and that the reader refuses a local decoding without `thinking` |
| A-3, A-4, Exec NIT 3 | open (owner); stated honestly (W). Ruled in O165c: T1's first batch is calibration at engine-2, both arms run at engine-3, and the batch moves to step 5 |
| W N1, W N2, W N5, D N3, D N4 | rejection agreed (W, E, D) |

**Delta 1's findings and the fold.** Reviewers set the last column in delta 2.

| Report | Id | Finding | What was done | Reviewer status |
|---|---|---|---|---|
| D | SF-1 | Prompt and schema drift read as the server's | `setting` holds `prompts.sha256` to today's dev file and `schema_digest` to `digest(pack.schema(arm))`. Two rows. Red: each | |
| W | W-1 | `setting` crashes on a malformed header | `_at(head, path, kind)` refuses a missing value or one of the wrong type (a bool isn't an int). Seven rows, plus a `main` test (exit 2). Red: 4 | |
| E | NIT 2 | Same as W-1 | Folded with W-1 | |
| W | W-2 | `/props` escapes; `OSError` too wide | `Connection.props` parses with `calls.read_json`, which raises `CallFailed`. Exit 3 is now `CallFailed`, `URLError`, `TimeoutError`, `ConnectionError` and `HTTPException`. A missing run file is refused (exit 2). Rows: non-UTF-8, deep nesting and non-JSON `/props`. Red: 3 | |
| E | N-1 | Same as W-2 | Folded with W-2 | |
| W | W-3 | Schema presence is decided in two places | `loop_chat` refuses, in every mode, a body and a chat that disagree on whether a schema is present. Red: 2 | |
| E | SF-A | Most loop fields can be dropped with every test green | `test_compare_names_each_field_it_holds` runs over a literal field list in the test. A second test holds those lists to a recorded attempt's keys and to `replay.py`'s tuples. Red. It had survived while the list was read from `replay.py` | |
| E | SF-B | The byte check isn't tested through `main` | `test_main_stops_before_sending_a_request_that_is_not_the_loop_s`. Red: `same_as_loop=False`, and the refusal left uncaught | |
| E | SF-C | The kept call doesn't hold the seed sent | `Call.seed` is the body's seed, and `Call.record` writes it, so the reader holds the seed sent to the schedule. The replay compares `sent_seed`. Red: 4 with `seed=0` | |
| W | W-8 | `kept` carries no seed | Folded with SF-C | |
| W | W-4 | The pipeline record doesn't hold the decoding | Deferred to step 5 (A-2's record side) | |
| W | W-5 | The plan's §3 item 16 and `engine.yaml`'s comment still describe the old digest | Both now say every field but the note | |
| W | W-6 | `reasoning_chars` null passes one check, fails the next | `reasoning_chars` must be a whole number equal to `len(reasoning)`. Rows: null, `True` and `1.0` with one character of reasoning. Red. It had survived without the one-character rows | |
| E | N-4 | Same as W-6 | Folded with W-6 | |
| E | N-2 | A falsy non-mapping usage reads as unknown counts | Only a missing or null usage is unknown. Rows: `0`, `[]`. Red | |
| E | N-5 | The weights' normalisation is untested | `test_the_measured_weights_may_be_written_as_shasum_prints_them`. Red | |
| E, W, D | N-3, W-9, D N2 | `getattr`, `vars` and star-import escapes | Star import is flagged; red. `getattr` and `vars` are rejected: a string spelling is deliberate evasion, outside the scan's threat model, and matching the string would flag the scan's own table | |
| D | N1 | B47 not updated | B47 records stage 1c's part | |
| D | N3 | The reach rule flags any `.wall_clock` | Rejected: no false finding today; a new one fails loudly and is renamed | |
| W | W-7 | Replies after a loop drift are labelled "server or client" | Rejected: the docstring says the first difference names the layer | |
| W | W-9 (b) | The plan's step 2 doesn't list `chat.py` | Listed | |

The plan also takes O165c: step 2's exit test is the replay on the mini and S-3, and step 5 runs T1's first
batch. Tests: 429 stage 1c tests and the determinism and isolation scans pass. The gate's `python -m mypy` is
clean on 189 files.

**Delta 2.** Readers: Executor and Trust boundary (`step2_delta2_executor_trust.md`); Wire integrity, Architecture
and Determinism (`step2_delta2_wire_architecture_determinism.md`). Both reviewed `19512bb..16b9bc7`, each in their
own export. Their statuses for delta 1's rows are in the reports' §1: every row fixed or its rejection agreed, except
W-7 (open, its rejection reason shown false) and W-4 (deferred, trigger not placed). The fold of the new findings is
below; reviewers set the last column in delta 3.

| Report | Id | Finding | What was done | Reviewer status |
|---|---|---|---|---|
| E, W | SF-1, W2-1, W-7 | `sent_seed` repeats `seed` and names a loop drift as the server's | `sent_seed` dropped from `SERVER_FIELDS` and `replay`. `compare` walks the loop's fields first, so a drift is named before the reply it moved. `test_compare_names_the_loop_s_drift_before_the_reply_it_moved`. Red: server fields first. The seed-rule test is back to `{("seed", "stage 1b's loop")}`. The `host.call` test asserts `Call.seed` is the body's | |
| E | SF-2 | Three exit-3 types can be deleted green | The stub breaks an answer five ways: closes silently, a bad status line, a short body, a reset (zero linger) and a hang (waits on an event released at teardown; the client's `--timeout-s 0.2` ends it, about 0.35 s). Each exits 3. Red: all five with the tuple cut to `(CallFailed, URLError)`, three with `TimeoutError` and `HTTPException` dropped. The hang waits on a real socket timeout, not a fake: reviewers judge it against the no-wall-clock rule | |
| E, W | SF-3, W2-5 | The star rule narrowed the named-import rule; the suffix matches `ghost` | A named import of `wall_clock` is flagged from any module; a star import only from a module derived from `SPIKE_HOST_FUNCTIONS`' paths (`specgen1c.host`). Rows: a re-export, and a star import of another module. Red: the 16b9bc7 rule, any star, and an empty module set | |
| E | NIT-1 | A malformed `--endpoint` is a traceback or exit 3 | `_check_endpoint`: http(s), a host, a numeric port, else exit 2. Four rows, nothing sent. Red | |
| W | W2-2 | A local fault exits 1 | `except OSError` after the server's clause exits 2, "a local file". Test: the split's hash unreadable, nothing sent. Red: narrowed to `FileNotFoundError` | |
| W | W2-3 | W-4's trigger isn't on step 5 | Step 5's "Deferred here" carries it; step 2's closed open items cut to fit 2,500 words | |
| W | W2-4 | The presence check adds a key to `built` | No change: no stage 1b caller trips it; step 3 derives `built`'s key and the chat's schema from its one `constrained` value (plan step 3) | |
| W | W2-6 | B47 says "the one site" | Now "the sites ... and the conftest guard's own test" | |

Gate: `prepush: PASS 16b9bc7fc08e` on the mini, before this fold. Tests: 439 stage 1c tests and the determinism and
isolation scans pass; `python -m mypy` is clean.
