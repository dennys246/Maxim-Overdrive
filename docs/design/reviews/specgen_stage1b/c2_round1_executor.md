# Stage 1b C2 build, round 1: Executor
Reviewed: origin/main..aff9bab (phase6/specgen1b-c2).

**Executor round on `origin/main..HEAD` (aff9bab, plus the O108 and O109 decision records)**

I ran `../.venv/bin/python -m pytest -q specgen1b/tests` from `spikes/`: 418 passed, 1 failed. The failure is the expected `test_this_tree_is_the_frozen_one...` (FreezeRefused naming `instrument.py`, `instrument.yaml` and `runset.py`). My throwaway probes are in `<scratchpad>/review-exec/`. To run them from `spikes/`, set `PYTHONPATH=specgen:.:specgen1b/tests`. No API calls were made and no key was set.

### BLOCKER

**B1. `serve.py::hosted_reply` with `loop.py::run_sample`: after a refusal, the retry sends an empty assistant turn.**
- The module docstring says a refusal "is fed back like any unreadable reply". On the shipped path, a refusal before any output comes back with empty text. `run_sample` then appends `{"role": "assistant", "content": ""}`, and `hosted_request` passes it through unchanged.
- Verified with `test_refusal_retry.py`, using FakeAPI with a refusal `""` followed by CLEAN. The second request's turns are `user 'Design: a chair'`, then `assistant ''`, then `user 'That reply was not one JSON object...'`.
- From the API's documented validation (not run): an empty or whitespace-only non-final assistant message is a 400.
- What that does to a run:
  - The 400 is an `anthropic.APIError`, so the run exits 3 with "a restart resumes it".
  - On resume, `run_cell` starts again at the same sample. The refusal is likely to recur, and each time it is charged to the ledger before the 400 stops the run again.
  - `run_cell` goes through prompts in order, so one refusal that reproduces stalls C2 on that prompt. None of the remaining test prompts ever run.
- The same stall follows from any stop reason that `HostedReplyRefused` raises on (`pause_turn`, `tool_use`) and that repeats.
- `test_a_truncated_or_refused_reply_reads_as_the_loop_reads_any` checks only `check_attempt`. Nothing checks the request that follows a refusal.
- Fix, unverified: decide what a refused attempt feeds back without sending an empty assistant turn, for example ending the loop the way a truncated reply does. Then test the second request's body.

### SHOULD-FIX

**S1. `run.py::c2_host`: a run file with a torn last line can't be resumed.**
- `c2_host` calls `read_run(out)` to get the start date before `run_cell` has run `generate.repair_tail(out)`. A file left with a half-written last line (the process killed mid-write) is refused instead of repaired.
- Verified with `test_torn_resume.py`: the second `run.main` returns 2 with `run: refused: p04-test-claude-fable-5-2-C2.jsonl line 4: not strict JSON`.
- B-arm runs don't have this problem; only C2 reads the file before repairing it.
- Fix, verified: call `generate.repair_tail(out)` before `c2_host`. Patching that in (`test_torn_fixed.py`) makes the resume return 0, with all 28 tests in the module passing.

**S2. `serve.py::Spend`: the meter can count less than was spent, and the cap isn't O109's number.**
- The docstring and O109 claim the meter "never counts less than the invoice". Three paths break that:
  1. `anthropic.Anthropic(max_retries=6, timeout=900.0)` retries inside one `create`. A request that times out on the client side can still be generated and billed on the server. Up to 7 tries pass under one reservation, and only the final successful reply is charged; if all fail, none are. That is up to about 7 × $0.64 per incident.
  2. A crash between `create` returning and `charge` writing its line loses that call.
  3. A charge line torn mid-write is cut by `repair_tail`, so that call is lost too. `test_the_ledger_counts_every_call_across_a_restart...` asserts this drop as correct.
- The fix (unverified): write a worst-case reservation line before each call and settle it after, so a restart counts an unsettled call at its worst case. Also consider `max_retries=0`, or counting each try.
- The cap belongs to the ledger file, not to C2. Verified with `test_probe_edges.py::...across...`: two probes in two directories each run under their own 1.5 cap. Every probe, and any change of `--out-dir`, starts with a fresh cap. O109 says "150 US dollars for the whole C2 run".
- `--spend-cap-usd` is a free CLI value. `instrument.yaml final_test` pins the model, and C2 refuses any other, but it doesn't pin the cap: a typed 1500 is accepted and only recorded in the header.

**S3. `serve.py::hosted_request` and `loop.py::run_sample`: retries send the earlier reply's text without its thinking blocks (unverified against the live API).**
- Each retry appends only `reply.content`, the text. The skill's Fable 5.1/5.2 notes say "pass thinking blocks back unchanged ... dropping or editing them breaks the turn", though they also say blocks may be removed from the front of the history.
- I couldn't check this without an API call. If the API rejects it, every retry is a 400, and with S1's resume behaviour the run stalls on the first sample that needs a retry.
- The same applies to whether `transform_schema`'s r1 schema is within structured outputs' complexity limits.
- No test can show either. Make the probe the explicit check before the test run: run it on a slice where retries happen, and confirm attempt 2 succeeds. Say so in the README or plan step.

### NIT
- **`run.py::_run_c2`:** `--limit -1` runs 19 of 20 slice prompts (verified), and `--limit 0` runs none. Refuse limits below 1.
- **`run.py::_run_c2`:** `--probe-iteration 0` or `99` raises an uncaught `ValueError` traceback from `prompts`. It happens before any request or file (verified), so nothing is spent. `ValueError` from `hosted_request` is also outside `main`'s handled exceptions.
- **`serve.py` docstring:** "every input token is priced at the input rate ... never counts less" is wrong for cache writes, which bill at 1.25× or 2×. It holds today only because no `cache_control` is sent.
- **`serve.py::hosted_reply`:** the model check needs `message.model` to equal `claude-fable-5-2` exactly. If the API ever echoes a different spelling, every call is charged and then the run stops. The probe will show it.

### Checked and found sound
- **Pin ordering (no findings):**
  - C2 at the test checks, in order, model, `--limit`, `frozen_pack`, `choose_prompts`, the ledger, then the client. A wrong pack or model is refused before the test file is read or a client exists.
  - `_run` for b-arms calls `frozen_pack` before `choose_prompts`, `check_weights` and the server.
  - The tests would go red if the order changed: each asserts its own refusal message and an empty out-dir.
- **`runset.py` (no findings):**
  - `_one_file_per_cell` allows only the instrument's model for C2, and refuses that model for any other arm.
  - `_pinned_pack` compares `pack.key`, which is `pack.sha256` per `runcell.header`, against the pin, and skips the a3-rerun.
  - `records.WHATS` gives C2 a test split only.
  - If `_pinned_pack` were deleted, its test would fail on the message, because the made-up pack is then refused by another check with a different message.
- **Resume date (no findings beyond S1):** the date is kept across days; `engine` and `decoding` are both checked on resume (`MUST_MATCH`), so a changed cap or SDK version refuses to resume.
- **Reservation math (no findings):**
  - Reply tokens are counted at `max_tokens`, which includes thinking, at the output price. Input is the request's characters divided by two, which over-counts for ASCII JSON.
  - `test_the_reservation_is_the_calls_worst_case` sits right on the boundary (cap 0.64 against 0.64 of output), so it would go red if the input term were removed. It wouldn't catch a less conservative divisor.
- **Stop-reason mapping (no findings beyond B1):** max_tokens maps to truncated before any parse, end_turn and stop_sequence to stop, and anything else raises; all covered.
- **Probe path (no findings beyond the NITs):** the probe file isn't a run file (`read_run` refuses it), it runs once, and its ledger is written.
