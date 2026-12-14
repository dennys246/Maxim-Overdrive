# Stage 1c step 2, pre-push review: Architecture lens

Diff: `git diff 9a03c77..HEAD` (a43ae08, 3c504b3), on phase6/specgen1c-step3. Read: the charter's Architecture lens,
stage1c_plan.md (all of it), brief §6 and §9, the six new modules and their tests, the determinism-scan change, stage 1b's
`loop.py` and `serve.py`, stage 1's `generate.Server`, `generate.check_server` and `generate.sampling`, and
`specgen1c/records.py` (`CALL_KEYS`, `pipeline`, `check_call`). Nothing was run beyond reading and grep. No model and
no network.

Counts: BLOCKER 0, SHOULD-FIX 4, NIT 4.

## SHOULD-FIX

### A-1. The harness has no path from stage 1b's loop to a stage 1c call record, so steps 3 to 5 must route around it
`host.py::call`, `calls.py::Call.reply`, `replay.py::checked_chat`

The plan names `loop.run_sample` as the geometry loop that step 2 reuses, and step 2's own exit test includes T1's
first batch (thinking on). `run_sample` takes a `loop.Chat` that returns stage 1's `generate.Reply`, and it builds every
request body itself through `loop.request_body`. That function takes stage 1b's cap from arms.yaml (4096) and sets
`enable_thinking` from arms.yaml (`False`). As a result:

- Thinking on, and the engine's cap, can only reach the server if a chat adapter throws away the loop's body and builds
  another one. That is what `checked_chat` does, but `checked_chat` is private to the replay, has `thinking=False` hard
  wired, and refuses any body that differs from the loop's, which is exactly what a thinking-on body does.
- `Call.reply()` turns a call into a `Reply`, which carries only `reasoning_chars`. `run_sample` builds its attempt
  records with `attempt_record`. Those records have no `reasoning`, `messages_digest`, `role` or `round`, all of which
  `records.CALL_KEYS` requires. Brief §6 says the thinking text is "recorded in full". The only way left to get it
  into a record is for each runner to hold a list of the `Call`s on the side and zip it with `run_sample`'s attempts by
  position.

Failure scenario: steps 3 and 5 each write their own rebuilding adapter and a side list of `Call`s. If an attempt is
ever skipped or the loop ends early, the zip by position pairs a reasoning text with the wrong reply. The repeated
adapter is also the "fix that has to be repeated at each call site" that the band-aid rule names.

Fix (unverified): give the harness one public adapter that steps 3 to 5 share, with the replay as its first caller.
One possible shape is `host.chat(post, *, engine, decoding, thinking, clock, sink)`. It would build the body with
`request.body` from the loop's messages, seed and schema, return `(c.reply(), c.wall_s)` to the loop, and append the
`Call` to `sink`. The replay's byte check would then be an option of that adapter, not a separate closure. If the author
prefers to defer this to step 3, the plan's step 3 needs to say so. Step 3 cannot inherit it silently.

### A-2. Thinking is not part of a pipeline, but T1 is a comparison of thinking on against thinking off
`request.py::decoding`, `request.py::body`, with `records.py::pipeline`

Brief §2 sets T1 as "the same pipeline with thinking off" against thinking on. Brief §9 makes the pipeline the digest
of pack, texts, model, arm, decoding and engine configuration. `request.decoding` takes only the five samplers. It
drops the `thinking` key that stage 1's arms.yaml keeps under `sampling`, and that `loop.request_body` reads. Then
`request.body` takes `thinking` as a free boolean that nothing ties to any part of the pipeline.

Failure scenario: a runner records arm `B3` and sends `thinking=True` for one batch and `thinking=False` for another.
Both batches get the same pipeline digest, so they share a sample key and the scorer cannot tell T1's two arms apart.
Nothing refuses this. The same applies to the cap: `request.body` reads `engine.max_output_tokens`, but nothing checks
that the engine passed in is the one whose digest the header's pipeline holds.

Fix (unverified): put `thinking` into the pipeline in one of two ways. Either it goes into the decoding mapping that
`records.pipeline` digests (`request.decoding(arms_yaml, thinking=...)`), or it becomes a field of a stage 1c arm that
`request.body` reads instead of a boolean argument. Either way, `body` should take the engine and the decoding as the
pipeline names them, so the request cannot drift from the record. This is a contract question, and it belongs in plan
§3.

### A-3. engine-2's numbers are build choices the owner has not ruled on, and plan §3 does not list them
`engine.yaml::engine-2`

Plan §3 says it "lists every choice the build made where the brief is silent ... each ruled by the owner". Brief §6
fixes the rule: the context holds the longest prompt plus the cap, and the cap is the 99th percentile measured on T1's
first batches. It does not fix the provisional cap or context for those first batches. The values `-c 32768`,
`max_output_tokens 20480` and `--parallel 1` are the author's own choices. The 20,480 is not derived from anything the
diff states, apart from "fits under 32,768 with 10,082 to spare". Plan §3 has no entry for any of them.

engine-2's `what` also says "the cap measured on it is the next entry's". That means T1's later batches run at
engine-3, which is a different pipeline from the first batch. This conflicts with brief §6, "Each step's arms ... run
under one versioned engine configuration". The plan does not say whether first-batch samples are discarded, rerun or
counted.

Failure scenario: T1's first batch runs at engine-2 and the cap lands in engine-3. T1's judged samples are then split
across two pipeline digests, or the first batch is quietly dropped, and neither outcome has an owner ruling.

The context size may also matter. The mini's memory at a 32k KV cache is not measured anywhere in the diff. A server
that will not start at `-c 32768`, or that the author lowers on the day, would force an edit to an entry that the
header says is "never edited once a run names" it.

Fix: put the provisional cap and context, and what happens to first-batch samples, to the owner as a plan §3 item
before T1's first batch runs.

### A-4. The commit message and the plan do not say which parts of step 2's exit test are still undone
Commit 3c504b3; `stage1c_plan.md` step 2

The commit says only "The mini run against the real server is still to do". Step 2's exit test has three more parts,
and none of them is done or mentioned:

1. T1's first-batch check (`reasoning_chars` > 0 and a reply that parses, for every thinking-on attempt).
2. The cap, the 99th percentile rounded up to 1,024, recorded in `engine.yaml`.
3. The deferred S-3 item (does a grid row merge into tokens that hide cells, under the pinned tokenizer).

The diff also contains no code that can run T1's first batch. There is no T1 runner, and the plan's runner
(`runset.py`) is step 5. So step 2's exit test depends on step 5 as the plan is ordered now. The plan text was not
changed either: step 1 still says "(this piece, built)", and step 2 says nothing about its state.

Failure scenario: a reader of the hand-off takes step 2 as closed once the replay passes on the mini. Steps 3 and 4
then start on a T1 that was never checked and with no measured cap.

Fix: the hand-off and the commit body should name all four open parts. The plan should either give step 2 a minimal
T1-batch command or move the first-batch check, the cap and S-3 to the step that has a runner, with the owner's
agreement.

## NIT

### A-5. `request.py::decoding` restates `generate.sampling`
`DECODING_KEYS` is the same five keys, read from the same `arms_yaml["sampling"]`, as `generate.sampling`, so that rule
now has two copies. Fix (verified by reading both): `return generate.sampling(arms_yaml)`. If A-2's fix adds thinking,
it can be added on top of that call.

### A-6. Engine.digest covers prose and the name
`engine.py::Engine.record` digests `asdict(self)`, which includes `name` and the prose `what`. Plan §3 item 16 calls
the engine's part of the pipeline "the `sha256/c14n-1:` digest of its mapping". The YAML mapping has no `name`, and
editing a description would split a pipeline. The file's rule "never edited once a run names them" mostly covers this.
Still, state which mapping is digested in plan §3, or leave `what` out.

### A-7. The replay does not check the weights
`replay.py::main` checks the build, the model file name, the context and the slots, but not the weights' SHA-256, which
stage 1b's runs checked against `freeze.sha256` (`generate.check_weights`). If the file name matches but the weights
differ, the result is a mismatch, and the build stops for a reason the check would attribute to the client. Either add
the weights check to the mini run's procedure or name this gap in the hand-off.

### A-8. A test reads the real clock
`test_specgen1c_harness.py::test_the_wall_clock_moves_forward` and the replay `main` tests call `host.wall_clock`. Each
assertion is deterministic, but these tests run exempt code, which is the case B47 tracks. That is acceptable for a
two-line function. Mention it in the hand-off as a known use, not as a new pattern.

## Checked and found sound

- **Clock only in the host, exemption by function (O157 (4)).** `host.call` takes `clock` as a required keyword.
  `calls.py` reads no clock. `time` is imported only inside `wall_clock`. `tests/test_determinism.py::_exempt_nodes`
  skips only the body statements of the named module-level functions and asserts that each named function exists, so
  an exemption cannot outlive its code. `host.py` is added to `MUST_SCAN_SPIKES`, not `SPIKE_HOST`. The two new tests
  cover a read elsewhere in the module, a module-level import and another module. The plan says "only its entry point
  is exempt". The exempt function is the clock itself, not a CLI entry, which is a narrower and better reading, but
  the plan's wording should match it.
- **Layering and one job per module.** engine (configuration and `/props` check), request (body), calls (answer to
  record, no IO), host (connection and clock) and replay (orchestration) each have one reason to change. The
  `Connection` duplicates `generate.Server`'s transport, but only so that the raw answer and `reasoning_content`
  survive, which `Server.chat` drops. That is justified, and the docstrings say so.
- **Versioned format.** `engine.yaml` is `specgen1c-engine` v1, read through stage 1b's strict YAML gate with exact keys
  and a version check. Its flags must agree with its `n_ctx` and `slots`, and the cap must be smaller than the context.
- **engine-1 against stage 1b.** The tests hold it to arms.yaml's build, flags and cap, to `FROZEN_N_CTX` and
  `FROZEN_SLOTS`, and to the k04 run header. That restatement has a test as its guard.
- **The replay's soundness.** It refuses runs that are not tuning runs (the sealed test set cannot be replayed), checks
  the pack by SHA-256, refuses before sending a body that is not byte for byte the loop's, and compares raw, finish,
  overflow, tokens and the number of attempts. With the stub answering the recorded replies, the 74-call k04 run
  checks that the request sequence reproduces. It cannot check model identity; that is the mini run's job, and the
  commit says so.
- **The commit claims I checked.** "Stage 1b's freeze hashes only its top-level files" is true:
  `specgen1b/freeze.py:51` globs `*.py` and `*.yaml` in its own directory only.
