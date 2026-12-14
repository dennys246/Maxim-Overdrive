# Executor review: stage 1c step 2 (9a03c77..HEAD: a43ae08, 3c504b3)

Reader: Executor. Tree: phase6/specgen1c-step3 at 3c504b3, worktree .worktrees/specgen1c-build. Left clean (`git status` empty after every mutation).

## What I ran

- `pytest spikes/specgen1c/tests` with branch coverage: 366 passed in 12 s; every specgen1c module at 100% lines and branches (only conftest.py's pre-existing 9->exit is short).
- mypy strict on spikes/specgen1c: the one expected jsonschema-stub error in specgen1b/reply.py, nothing else.
- ruff on spikes/specgen1c and tests/test_determinism.py: clean.
- Determinism scan, `-k "hidden_sources or exemption"`: 3 passed.
- Mutations, each restored by copying the saved file back and checking `git status`; results below.

## Findings

### SHOULD-FIX 1: replay.py::main, the server check is on the shipped path but no test fails without it

Mutation: in `main`, swap `build = check_server(conn.props(), s.engine, s.model_file)` for `build = "x"`. Result: **53 of 53 harness tests pass.**

Failure scenario: a later edit drops or bypasses the `/props` check in `main`, for example while reworking the CLI for step 3's runners. The replay check on the mini then runs against whatever server is listening: another build, another model file, or `-c 32768`. Wrong output: either a false "identical" verdict for a configuration that isn't engine-1, or a false "build stops" blamed on the client. `check_server` is tested on its own (`test_a_server_is_held_to_its_engine_entry`), but its use by the entry point is not. The commit lists the mechanisms it proved by mutation, and this one is not among them.

Fix (unverified): in a `main` test, point the stub's `/props` at a wrong `build_info` or `total_slots`, then assert exit 2, "refused" on stderr, and `received == []`. This only needs PROPS to be per-stub or patched.

### SHOULD-FIX 2: replay.py::COMPARED, half the compared fields can be dropped with every test green

Mutation: `COMPARED = ("raw", "finish", "completion_tokens")`, which drops `context_overflow`, `reasoning_chars` and `prompt_tokens`. Result: **53 of 53 pass.**

Failure scenario: the server on the mini ignores `enable_thinking: false`. That can happen with a template change, or with a build whose `--jinja` handling differs. It then emits `reasoning_content`, but the final `content` comes out the same. `reasoning_chars` goes from 0 to more than 0, and with the field dropped the verdict is still "identical". `reasoning_chars` is exactly the field that proves thinking stayed off at engine-1, and §6's next check (thinking-on attempts must have `reasoning_chars` > 0) depends on the client reading it correctly. Likewise, a `prompt_tokens` shift is the cheapest sign that the prompt bytes or the template changed.

The stub always answers `reasoning_content: None` with the recorded token counts, so no test can tell these fields apart.

Fix (unverified): extend `test_a_changed_reply_is_a_mismatch_named_by_its_field` so it moves each of the six fields once (`reasoning_content: "x"`, `prompt_tokens + 1`, and a 400 overflow answer for `context_overflow`). Then assert one mismatch per field.

### SHOULD-FIX 3: replay.py::setting, the header's frozen instrument and prompt hashes go unchecked, so a stop can be blamed on the wrong layer

`setting` holds the header's engine, arm, model file, split and pack SHA-256. It does not check:
- `frozen.stage1b`, the per-file hashes of loop.py, check.py, feedback.yaml, instrument.yaml and the rest;
- `frozen.stage1`, which includes arms.yaml;
- `prompts.sha256`;
- `decoding`;
- `schema_digest`.

Yet `replay` rebuilds every request from the current `loop.run_sample`, `check_attempt`, feedback sentences and tuning pool. Stage 1b's own `run.py` refuses a tree that isn't frozen (`freeze.check`). `replay.main` does not.

Failure scenario: a stage 1b instrument file drifts, say a feedback sentence in feedback.yaml or a check that classifies differently. Attempt 1's fed-back message then differs, so the retry request differs and the reply differs. `main` prints "N mismatches: the build stops (brief §6)". The stop is safe, because no false "identical" verdict comes out of this path. But it points the investigation at stage 1c's client, which the check is meant to clear. The plan reads it as "identical replies, or the build stops", so a misattributed stop costs a mini session.

Fix (unverified): in `setting`, first call `freeze.check(specgen1b.HERE)`. Then compare `head["frozen"]` with the current manifest's per-file hashes, and `head["prompts"]["sha256"]` with the tuning pool's hash, raising `ReplayRefused` naming the file. I did not confirm that the k04 header's `frozen` equals today's manifest. Run that before folding: if it differs, the replay check already cannot pass on this tree.

### NIT 1: replay.py::main, a failed call or an unreachable server exits 1, the same code as "mismatch"

`main` catches only `ReplayRefused`, `ServerRefused` and `FileRefused`. Three failures escape:
- `calls.CallFailed` (a 500 or a malformed answer mid-run);
- `urllib.error.URLError` (wrong endpoint, server down) from `conn.props()` or `post`;
- `TimeoutError`.

Each escapes as a traceback with exit status 1, the status the docstring gives to "mismatches: the build stops". A wrapper or a person reading only the exit status takes a dead server for a failed replay. Fix (unverified): catch `CallFailed` and `URLError`/`OSError`, print "replay: failed: …", and return a distinct status (3), with a test using a stub that answers 500.

### NIT 2: replay.py::setting, malformed header values crash instead of being refused

- `head.get("model", {}).get("id")` raises `AttributeError` when `model` is null or a string.
- `f"pack_{pack_head.get('number', 0):02d}.yaml"` raises `ValueError` or `TypeError` when `number` is a string or null.
- `head["model"].get("file")` has the same problem as the first.

The header is our own record, so the risk is low. But the function is otherwise written as a refusal gate, and these escape `main`'s except clause as tracebacks.

### NIT 3: engine.py::_entry, the "room" check is weaker than the commit's word "cap-room"

`_entry` only refuses `max_output_tokens >= n_ctx`. Brief §6's rule is "longest prompt of their call kinds plus the cap". That rule is held only for engine-2 by a test with a literal 10,082 (`test_engine_2_holds_the_longest_r_prompt_and_its_output_cap`). An engine-3 with `-c 24576` and cap 20,480 would load without complaint, and nothing would test it unless someone adds a test.

Fix (unverified): either record the longest prompt per entry in engine.yaml and check `prompt + cap <= n_ctx` in `_entry`, or make the existing test loop over every entry from engine-2 on.

### NIT 4: tests/test_determinism.py::_exempt_nodes, the exemption is the whole function body, not just the clock

Every node in `wall_clock`'s body is skipped, so `random.random()` or `datetime.now()` added there would also pass the scan. The function is three lines and named by the scan, so review sees it. Stating "the whole body is exempt" in the `SPIKE_HOST_FUNCTIONS` comment is enough. This is not a defect in the mechanism as built.

## Checked, nothing found

- **request.py::body.** At engine-1 with thinking off it matches `loop.request_body` byte for byte. Both start messages, seed, max_tokens, then the five samplers in `generate.sampling`'s order, then `chat_template_kwargs`, then `response_format`. arms.yaml's `thinking: off` loads as `False`; the header's `decoding.thinking` is `false` too. The parametrised test covers schema None and present, and `checked_chat` compares the bytes before every send. Thinking on sends `enable_thinking: true` and the engine's cap (tested).
- **calls.py::from_answer.** It matches `generate.Server.chat`'s reading on the replay path: content `or ""`, an overflow reply as an empty call with `reasoning_chars` 0, and usage `None` when absent. It is stricter where it should be: non-text fields, negative or bool counts, non-JSON, and no choices all raise `CallFailed`. Every rejection branch has a test, and the `wall_s` guard goes red when deleted (3 red; verified).
- **host.py.** `call` reads only the clock it is given (the fixed-clock test asserts 2.5 s). `Connection.post` returns HTTPError statuses instead of raising, closing the error response. Both are exercised against the localhost port-0 stub.
- **engine.py.** Every refusal in `_entry` and `read_engines` is parametrised. `_flag` refuses a missing, repeated or trailing flag. `check_server` covers build, model file, context (including a missing `default_generation_settings`) and slots. engine-1 equals arms.yaml's engine and cap and the k04 header's engine and runtime.
- **The shipped replay path.** `main` → `setting` → `check_server` → `replay` → `loop.run_sample` → `checked_chat` → `host.call`. It runs end to end on k04 S-B3 (20 samples, 74 POSTs, every queued answer consumed). Mismatch reporting returns 1 and names the field. A test-split header is refused before any request.
- **The determinism scan.** The exemption is keyed by path and function name, and asserts the named function exists. The two new tests cover a clock call elsewhere in the module, a module-level import, another path and a missing function.
- **a43ae08.** The five tests are marked `slow` and skipped without `MAXIM_OVERDRIVE_ALL_TIERS`. `freeze.frozen_files` and `provenance.spike_tree` glob only top-level files of spikes/specgen1b, so editing `tests/test_specgen1b_scorer.py` touches neither the freeze manifest nor `spike_tree`, as the commit says. I did not re-measure the durations.
- **The real-server exit test.** As the commit says, it has not run. One thing about it, not a code defect: llama-server's prompt cache (`cache_prompt`, on by default) can change logits slightly with the slot's prior contents. Running the check on a freshly started server, in the run file's sample order as the original run did, makes "identical" a fair bar. Recording that in the run note would be prudent.

## Counts

BLOCKER 0, SHOULD-FIX 3, NIT 4.
