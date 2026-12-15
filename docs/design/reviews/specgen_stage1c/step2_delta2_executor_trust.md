# Stage 1c step 2, delta 2: Executor and Trust boundary

Reviewed `git diff 19512bb..16b9bc7` from a `git archive 16b9bc7` export
(`<scratchpad>/d2_exec`), run with the worktree's interpreter, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`.
I mutated only the export, restored each file and diffed it against `16b9bc7` afterwards. Nothing was written to the
worktree. I ran no model and used no network beyond 127.0.0.1.

Baseline on the export: `spikes/specgen1c/tests` + `tests/test_determinism.py` + `tests/test_isolation.py` give
623 passed. `python -m mypy` reports "no issues found in 189 source files", and ruff is clean on the touched files.

Shipped-path check: `replay.setting` accepts the header of every committed B-arm dev run, 28 of 28 under `runs/k01` to
`runs/k04-paired-p02`. It refuses the two A3 runs as non-B, which is correct. So the new prompts-SHA and schema-digest
checks match how `specgen1b/runcell.py` writes the header (`digest(dict(schema))`, `sha256_file(SPLITS["dev"])`).
I read no `runs/test*` file and did not touch the sealed directory.

**Counts: 0 BLOCKER, 3 SHOULD-FIX, 1 NIT.**

## 1. Reviewer status for delta 1's rows

| Id | Status | Evidence (read from the tree, mutated in the export) |
|---|---|---|
| D SF-1 | fixed | `setting` holds `prompts.sha256` and `schema_digest`. Turning off each check fails its row. Real headers pass (28/28). |
| W-1 | fixed | `_at` is used for every header value `setting` reads. Turning off the bool-as-int check fails the `pack.number is bool` row. The `main` test exits 2 on a missing `weights_sha256`. |
| E NIT 2 | fixed | Same as W-1. |
| W-2 | fixed | `/props` now goes through `read_json`. Reverting to `json.loads` fails the `\xff` row. A missing run file exits 2, and turning off the `is_file` check fails the test. An unreadable file exits 2 (`PermissionError` through `read_jsonl`), not 3. The narrowed exit-3 tuple has untested members: see SF-2 (new). |
| E N-1 | fixed | Same as W-2. |
| W-3 | fixed | Turning off the presence check in `chat.py` fails `test_a_chat_and_a_loop_that_disagree_on_the_schema_are_refused_in_every_mode`. |
| E SF-A | fixed | Dropping `klass` from `replay.LOOP_FIELDS` fails 2 tests. The lists are literals in the test. |
| E SF-B | fixed | `test_main_stops_before_sending_a_request_that_is_not_the_loop_s` fails when the byte check is off, and fails when `NotTheLoopsRequest` is removed from `main`'s refusals. |
| E SF-C | fixed on the record side | `Call.seed` is `body["seed"]` and `Call.record` writes it. A mutation to `seed=0` in `host.call` is red. The replay's `sent_seed` comparison this fold added guards nothing and mislabels a drift: see SF-1 (new). |
| W-8 | fixed | Same as SF-C. |
| W-6 | fixed | Removing `type(...) is not int` fails the `True` and `1.0` rows that have one character of reasoning. |
| E N-4 | fixed | Same as W-6. |
| E N-2 | fixed | Reverting to `usage or {}` fails the `usage=0` row. |
| E N-5 | fixed | Removing `.strip().lower()` fails `test_the_measured_weights_may_be_written_as_shasum_prints_them`. |
| N-3 / W-9 / D N2 | fixed (star import); rejection of `getattr`/`vars` agreed | Unflagging the star import fails its row. I agree with the rejection: the scan guards against an accidental reach, not deliberate evasion. The fold also narrowed the named-import rule without saying so: see SF-3 (new). |

## 2. New findings

### SF-1 (SHOULD-FIX): `spikes/specgen1c/replay.py::replay` and `SERVER_FIELDS`: `sent_seed` repeats `seed` and blames the server for a loop drift

On the replay path, `sent_seed` can never differ from `seed` on its own:

- The replayed side is `c.seed`, which is `body["seed"]`, which is `built["seed"]` (with `same_as_loop` the body is byte for byte the loop's), which is the attempt's `s`, which is `attempt["seed"]`.
- The recorded side is `r.get("seed")`.

So `sent_seed` mismatches exactly when `seed` does. The difference is the label: `sent_seed` sits in `SERVER_FIELDS`, so its source is "the server or the client". `compare` walks `SERVER_FIELDS` before `LOOP_FIELDS`, so for a stage 1b seed-rule drift the first line the operator reads blames the server.

Probe: `retry_seed` patched to +1, a stub serving the run's recorded replies, `main`:

```
replay: f16 attempt 0: sent_seed (the server or the client): 0, now 1
replay: f16 attempt 0: seed (stage 1b's loop): 0, now 1
```

This contradicts the module docstring ("the server's (`SERVER_FIELDS`): what the reply was"). It also contradicts W-7's rejection reason, "the first difference names the layer", which is now false for this drift. `test_a_changed_seed_rule_is_named_as_stage_1b_s_drift` now asserts the wrong label as expected behaviour.

The plumbing is also unguarded. Mutating `"sent_seed": c.seed` to `"sent_seed": attempt["seed"]` leaves all 205 harness, records and rounds tests green, because `test_compare_names_each_field_it_holds` tests `compare` alone. SF-C's real fix is on the record side, where `Call.record` writes the wire seed and the reader holds it to the schedule. That part works and is guarded (the `host.call` `seed=0` mutation is red).

**Fix (unverified):** drop `sent_seed` from `replay.SERVER_FIELDS`, from the two list comprehensions in `replay` and from the test's literal list. Restore the seed-rule test to `{("seed", "stage 1b's loop")}`. If a check that the wire seed is the loop's is still wanted, it already exists before sending: the byte check.

### SF-2 (SHOULD-FIX): `spikes/specgen1c/replay.py::main`: three of the five exit-3 exception types can be deleted with every test green

The only server-failure tests are a 500, which gives `CallFailed`, and a closed port, which gives `URLError`. Removing `TimeoutError`, `ConnectionError` or `http.client.HTTPException` from the tuple leaves 205 tests green each time. The diff-cover gate can't see this, because the tuple is one covered line.

All three are reachable on the shipped path. urllib's `do_open` wraps only `h.request`'s `OSError` in `URLError`; `getresponse` and `read` errors propagate raw. Probes, with a stub on 127.0.0.1 and `--timeout-s 0.3`, through `replay.main`, with the tuple cut to `(CallFailed, URLError)`:

| Stub behaviour on POST | Real-world equivalent | Today | With the tuple cut |
|---|---|---|---|
| closes without answering | llama-server killed or OOM mid-generation | exit 3 | traceback `RemoteDisconnected` (a `ConnectionError`) |
| writes `garbage\r\n\r\n` | — | exit 3 | traceback `BadStatusLine` (an `HTTPException`) |
| `Content-Length: 100`, sends 2 bytes | — | exit 3 | traceback `IncompleteRead` (an `HTTPException`) |
| never answers | the 1800 s timeout | exit 3 | traceback `TimeoutError` |

These are the most likely real failures on the mini, and they are exactly what W-2 asked to report as exit 3.

**Fix (failure modes and reachability verified by the probes above; the test itself is not written):** add stub modes to the `stub` fixture that close the connection without answering and that write a bad status line, plus a short-body row. For `TimeoutError`, monkeypatch `host.Connection.post` to raise `TimeoutError` rather than waiting on a socket. Parametrize `test_main_says_when_the_server_fails_apart_from_a_mismatch` over them.

### SF-3 (SHOULD-FIX): `tests/test_determinism.py::_clock_references`: adding the star-import rule silently narrowed the named-import rule

At 19512bb, any `from X import wall_clock` was flagged. At 16b9bc7 the new `(node.module or "").endswith("host")` condition applies to every name, not just `*`. So `from specgen1c.runner import wall_clock` (a re-export through any module, including an allowed caller) is no longer flagged.

Checked by calling `_clock_references` on `spikes/specgen1c/calls.py` sources:

- `from specgen1c.runner import wall_clock`: `[]` at 16b9bc7.
- `from specgen1c.host import *`: flagged.

The commit message says only that the star import is flagged. That makes this a guard weakened without being stated.

**Fix (verified):** replace the condition with
`any(a.name in names or (a.name == "*" and (node.module or "").endswith("host")) for a in node.names)`.

With it, the re-export is flagged, `from specgen1c.host import *` is flagged, `from specgen1c.calls import *` is not, and `tests/test_determinism.py` passes (120). Add the re-export spelling as a row of `test_the_exempt_clock_is_reached_only_where_the_scan_allows` so the narrowing can't come back unseen.

### NIT-1: `spikes/specgen1c/replay.py::_checked`: a malformed `--endpoint` is a traceback or a wrong exit code

- `--endpoint foo` ends in a `ValueError: unknown url type: 'foo/props'` traceback.
- `--endpoint http://127.0.0.1:notaport/` exits 3 ("the server failed: nonnumeric port"), because `InvalidURL` is an `HTTPException`. It is an operator error, not a server failure.

This was pre-existing under the old `OSError` handler. It is operator input, not server or run input, hence a NIT.

**Fix (unverified):** in `_checked`, parse the endpoint with `urllib.parse.urlsplit` and refuse (exit 2) unless the scheme is http or https and `.port` parses.

## 3. What I checked and found sound

- `_at` refuses a missing value, a wrong type, and a bool where an int is expected. The `head['run']` and `head['engine']` used in error messages are read only after `_at` has passed them.
- `read_run` validates `attempts` (a non-empty list of mappings with `ATTEMPT_KEYS`) and the scored index. Malformed attempts (`3`, `[1]`, `None`) are refused, exit 2 with no request sent, so `replay`'s `{**r, ...}` can't crash.
- A non-UTF-8 run file and an unreadable run file both exit 2.
- `zip(attempts, kept[before:], strict=True)` is sound: `loop.run_sample` makes exactly one chat call per attempt (`specgen1b/loop.py`).
- `loop_chat`'s presence check is symmetric and runs before any send in both modes, so steps 3 to 5 with `same_as_loop=False` get it too. An unconstrained run (C2) must pass `schema=None`, and the refusal says so.
- `Call.record` dropped its `seed` parameter, and no caller outside the tests used it.
- The `engine.yaml` text edit is to `what` only, which the digest excludes, so pipelines are unchanged.
- The records rows `None`, `True` and `1.0` with one character of reasoning are all red without the type check.
