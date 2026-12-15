# Pre-push review, stage 1c step 2 harness: Wire integrity (+ Trust boundary)

Diff: `9a03c77..HEAD` (a43ae08, 3c504b3), worktree `.worktrees/specgen1c-build`. Read: the six new modules, the test
file, the determinism-scan hunk, plus outside the hunks `specgen1b/loop.py` (`request_body`, `attempt_record`,
`run_sample`, `Chat`), `specgen/generate.py` (`Reply`, `Server.chat`, `_error_type`, `sampling`, `check_server`,
`OVERFLOW_TYPE`, `FROZEN_*`), `specgen/arms.yaml`, `specgen1b/records.py` (`read_run`, `_check_header`,
`ATTEMPT_KEYS`), `specgen1b/provenance.py`, the k04 S-B3 header and first sample's attempt keys, and
`specgen1c/records.py` (`CALL_KEYS`, `check_call`, `_check_call_values`, `pipeline`). No model and no network beyond
127.0.0.1 were used; probes ran from a scratch script with `PYTHONDONTWRITEBYTECODE=1`. Tree left clean.

Counts: **BLOCKER 0, SHOULD-FIX 5, NIT 5.**

## Contract table

| Contract | Before (stage 1/1b) | After (stage 1c) | What each consumer gets |
|---|---|---|---|
| Request body, thinking off, engine-1 | `loop.request_body`: messages, seed, max_tokens (arms.yaml 4096), 5 samplers in `generate.sampling` order, `chat_template_kwargs` only when `thinking is False`, `response_format` | `request.body`: same keys in the same order; max_tokens from `engine.max_output_tokens`; `chat_template_kwargs` always | Identical bytes at engine-1/off (`json.dumps` default separators, `ensure_ascii`), proved by test and by `checked_chat`'s per-call compare. Thinking on: `enable_thinking: true` explicitly. |
| Request bytes and headers | `Server.chat`: `json.dumps(body).encode("utf-8")`, `urllib.request.Request`, `Content-Type: application/json` | `host.call` + `Connection.post`: same expression, same urllib path and header | Byte-identical, including urllib's implicit User-Agent/Content-Length (same library). |
| Reply read, 200 | `payload["choices"][0]`, `message.get("content") or ""`, `finish_reason` unchecked, `len(reasoning_content or "")`, `usage or {}` | `calls.from_answer`: same values; type-checked (`_text`, `_count`); a malformed shape is `CallFailed` except the two half-reads below | `Call.reply()` gives stage 1's `Reply` field for field for every well-formed answer. Stricter on most bad shapes; looser on non-mapping `message`/`usage` (F2). |
| Overflow | 400 + `error.type == OVERFLOW_TYPE` -> `Reply("", None, 0, None, None, True)`; other HTTP errors re-raised | same test, same constant (imported, not copied) -> `Call("", None, None, True, ...)`; other non-200 -> `CallFailed` | Same `Reply`. Error path changes type (HTTPError -> CallFailed); nothing in 1b catches either. |
| Call record | (new) | `Call.record` keys == `records.CALL_KEYS` | `check_call` accepts it (tested). `reasoning_chars` duplicates `len(reasoning)` with no reader check (N3). |
| Engine configuration | arms.yaml `engine` + `sampling.max_output_tokens` + `generate.FROZEN_N_CTX/SLOTS` | `engine.yaml` engine-1 restates all four; engine-2 new | Held equal by `test_engine_1_is_stage_1b_s_engine_and_output_cap_as_it_ran` and by `setting`'s header compare; two statements of one fact, guarded (N1). |
| `/props` check | `generate.check_server` (frozen constants) | `engine.check_server` (parametrised copy) | Same rule, two owners (N2). Non-mapping props crashes (F3). |
| Pipeline `decoding` / `engine` | (new) | `request.decoding` = 5 samplers; engine digest = entry incl. cap | Thinking on/off is in neither (F4). |
| specgen1b-run header and attempts (read by replay) | owner: `specgen1b.records.read_run` / `_check_header` / `_check_attempt` | `replay.setting` re-reads the header ad hoc via `read_jsonl`; `compare` indexes attempt fields directly | Malformed header -> traceback; header `decoding`/`frozen` not consulted (F1, F5). |
| Determinism scan | module exemptions (`SPIKE_HOST`) | `SPIKE_HOST_FUNCTIONS` by function; host.py in `MUST_SCAN_SPIKES` | Every line of host.py outside `wall_clock` is scanned; a stale name fails. Matches by `path.as_posix()`; an absolute path would not match and fails closed. OK. |

The key question, answered: yes, at engine-1 with thinking off the new client sends byte-identical bodies and
headers to stage 1's client, and reads every well-formed reply into the same `Reply`. The findings below are about
what the replay check proves and about malformed input.

## SHOULD-FIX

### F1. `specgen1c/replay.py::setting`, `::main` — the replay reruns today's loop, not the one that recorded the run, and never checks

The module says "all that is new is the client". It isn't checked. `setting` compares the header's engine, arm,
model file and pack SHA, but not the header's `decoding`, `frozen` (stage 1 and stage 1b file hashes) or
`spike_tree`. Measured on this tree against the k04 S-B3 header: `spike_tree.stage1` differs, and stage 1b's frozen
hashes differ for `loop.py`, `reply.py`, `instrument.py`, `instrument.yaml`, `outcomes.py`, `freeze.py`, `hosted.py`,
`runset.py`, `scorer.py` (k04 added in 04345be; `git diff 04345be HEAD` on loop/check/reply/protocol shows the
C2/hosted changes and `place` -> `validate`). I read those diffs: for a local B3 arm they look behaviour-neutral, so
today's run is probably fine. But nothing in the check establishes that: `checked_chat`'s byte compare holds
`request.body` to *today's* `loop.request_body`, not to the bytes stage 1b sent (1b recorded no request digest), and
`COMPARED` omits the loop's own outputs (`fed_back`, `klass`, `verdict`) that would localise a loop drift.

Failure scenario: a later edit to stage 1b's `check.py`/`feedback.yaml` changes one fed-back sentence. On the mini,
the next attempt's messages differ, the model's reply differs, and the check reports a `raw` mismatch and "the build
stops", blaming the client for a loop change. (Fail-closed, so not a BLOCKER; but the check cannot attribute its
verdict.) Probe: a header with `decoding.temperature` 0.0, or with `frozen.stage1b["loop.py"]` zeroed, passes
`setting` silently.

Fix (unverified): in `setting`, refuse a header whose `decoding` samplers and `max_output_tokens`/`thinking` differ
from `arms_yaml`'s (verified equal today: `{k: h["decoding"][k] for k in DECODING_KEYS} == request.decoding(A)`,
4096, False), and report (or refuse) frozen-file drift for the files `run_sample` reaches; add `fed_back` to
`COMPARED` so a loop drift is named as such.

### F2. `specgen1c/calls.py::from_answer` — a non-mapping `message` or `usage` is read as empty, not refused

`message = message if isinstance(message, Mapping) else {}` and `usage if isinstance(usage, Mapping) else {}`.
Probe: `{"choices":[{"message":"hi","finish_reason":"stop"}]}` -> `Call(content='', finish='stop', tokens None)`, no
error; `"message": null` likewise. The test `test_a_reply_without_content_or_usage_reads_as_empty_and_unknown`
asserts this as intended. Stage 1's client crashed on both (AttributeError), so this is a new half-read: a hostile or
broken server's answer becomes a recorded empty reply with finish `stop`, which stage 1b's loop classifies as a parse
failure and feeds back, counted as a model outcome. Every other wrong shape in this function is `CallFailed`; these
two are the exception. A *missing* `message`/`usage` mirrors stage 1 (`.get(..., {})`) and can stay.

Fix (unverified): refuse a present-but-non-mapping `message` or `usage` with `CallFailed`; change the test to assert
the refusal.

### F3. `specgen1c/replay.py::main`, `engine.py::check_server`, `host.py::Connection.props` — server and file faults end in a traceback with exit code 1, the mismatch code

`main` catches only `ReplayRefused`, `ServerRefused`, `FileRefused`. Probes: server down -> `URLError` traceback;
props a JSON list -> `AttributeError` in `check_server`; any non-200 mid-run -> `CallFailed` traceback; a 400 of
100,000 `[` -> `RecursionError` from `json.loads` in `_error_type`/`_reply_parts` (not caught there either).
An uncaught exception exits 1, the same code `main` uses for "N mismatches: the build stops", so a script or a
reader of the exit status can't tell a broken connection from a failed replay. `props()` also trusts the body as a
dict (typed `dict[str, Any]`, unchecked).

Fix (unverified): `props()` refuses a non-object; `check_server` takes a mapping only; `from_answer` catches
`RecursionError` with the JSON errors; `main` maps `CallFailed`, `URLError`/`OSError` to a named refusal with its
own exit code (e.g. 3). Tests for each.

### F4. `specgen1c/request.py::decoding` and `records.pipeline` — thinking on/off is in the request but in no pipeline part

`request.body` takes `thinking` as its own argument; `request.decoding` (what a pipeline's `decoding` part is meant
to hold, per its docstring) is the five samplers only; the engine digest has the cap but not thinking. Brief §9: a
sample's key is (step, pipeline, prompt set, prompt, seed), pipeline = digest of pack, texts, model, arm, decoding,
engine. T1 compares the same pipeline with thinking on and off. Unless the arm's name carries thinking (no stage 1c
arm table exists yet to check), the two runs share pipeline digests and sample keys: a scorer or a resume (`done`)
would treat thinking-on samples as already-run thinking-off ones. Not reachable in this diff (no runner calls
`pipeline` yet), so SHOULD-FIX rather than BLOCKER, but the contract between `request` and `records` is set here.

Fix (unverified): make thinking part of `decoding` (e.g. `decoding()` returns the samplers plus `thinking`, and
`body` reads it from there), so the one value that shapes the request is the one the digest covers.

### F5. `specgen1c/replay.py::setting`, `::replay`, `::compare` — a stage 1b run is read around its format's owner

The specgen1b-run format's reader is `specgen1b.records.read_run` (`_check_header`, `_sample_key`,
`_check_attempt`). `main` uses bare `read_jsonl` and `setting` re-checks a subset by hand. Probes: `model` a string
-> `AttributeError`; `pack.number` "4" -> `ValueError` from `:02d`; `run` a string -> `AttributeError`; a sample
without `key` -> `KeyError`. `compare` indexes `reasoning_chars`, which `ATTEMPT_KEYS` doesn't require, so a valid
1b run whose attempts lack it -> `KeyError` (verified with `compare` directly). Two readers of one format is the
one-owner rule's failure mode, and the hand copy is the weaker one. Fix (verified in part: `read_run` on k04 S-B3
returns the header and 20 samples): read with `read_run`, then apply `setting`'s replay-specific checks; refuse an
attempt lacking a `COMPARED` field by name.

## NIT

- **N1** `engine.yaml::engine-1` restates arms.yaml's `llama_cpp`, `server_flags`, `max_output_tokens` and
  generate's `FROZEN_N_CTX/SLOTS`. Guarded by a test and by `setting`, so drift is caught; the comment could name that
  test as the guard.
- **N2** `engine.py::check_server` is a parametrised copy of `generate.check_server` (stage 1 is read-only, so a copy
  is defensible); its docstring says so, which is enough. Note the build check compares `str(props.get(...))`, so a
  missing `build_info` reads as `''` (refused, fine).
- **N3** `calls.py::Call.record` writes both `reasoning` and `reasoning_chars`; `records._check_call_values` doesn't
  hold `reasoning_chars == len(reasoning or "")`, so a record can disagree with itself. Brief §6's T1 gate reads
  `reasoning_chars`.
- **N4** `replay.py::checked_chat` takes `schema` from the built body and feeds it back, so the byte check is
  tautological for `response_format`; it proves key order, cap, samplers and thinking only. Say so in the docstring
  (commit message says "byte for byte", which is true but covers less than it reads).
- **N5** `host.py::Connection` reads answers with unbounded `r.read()` and a 1,800 s timeout; an oversized answer
  is held whole in memory. Same as stage 1; acceptable on localhost/Tailscale, worth a sentence.

## Commit-message claims

- 3c504b3 "At engine-1 with thinking off it is stage 1b's loop.request_body byte for byte": true (test + runtime
  check). "its record is the one records.check_call reads": true (tested). "the whole k04 S-B3 run (20 samples, 74
  calls) replayed ... identical": true, but the stub answers in sequence and ignores the request, so it proves the
  read path and the loop's attempt counts, not that requests equal what 1b sent (see F1). "The mini run against the
  real server is still to do": stated, good.
- The scan claims (exemption by function, module-level `import time` caught) match the two new tests in
  `tests/test_determinism.py`; I did not re-run the mutations.
- a43ae08: five `slow` marks with times, each also `skipif(not ALL_TIERS)`; not re-measured.

## Trust-boundary coverage

Tested rejections: engine entry shapes (10 cases), file header/names, `/props` mismatches (5), answer shapes (12),
wall time (3), header refusals (8), prompt outside pool, request mismatch. Untested/unrefused: F2, F3, F5 paths;
`RecursionError`; props non-object.
