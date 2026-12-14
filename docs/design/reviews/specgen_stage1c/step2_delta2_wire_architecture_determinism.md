# Stage 1c step 2, delta round 2: Wire integrity, Architecture and Determinism

Reader: Wire integrity with Architecture and Determinism. Delta: `git diff 19512bb..16b9bc7`. Every probe ran on a
`git archive 16b9bc7` export (`<scratchpad>/d2_wire`), and each proposed fix was tried on a second export
(`<scratchpad>/d2_fix`). Nothing was written to the worktree.

**Counts: 0 BLOCKER, 2 SHOULD-FIX, 4 NIT.**

What I ran:
- `pytest spikes/specgen1c/tests tests/test_determinism.py tests/test_isolation.py`: 623 passed. Stage 1c alone: 429.
- The gate's `python -m mypy`: clean on 189 files. `ruff check spikes/specgen1c tests/test_determinism.py`: clean.
- `replay.setting` on all 30 committed non-test stage 1b run files. The 28 local B-arm runs (k01 to k04, plus
  k04-paired-p02) are accepted. The 2 A3 runs are refused, which is correct. So the new prompts and `schema_digest`
  holds don't falsely refuse a real run. Stage 1b's `runcell.header` writes `digest(dict(pack.schema(a)))` and the
  dev file's SHA-256, which is exactly what the replay recomputes.
- An offline replay of three real runs (k04 R-B0, k04 S-B3, k01 S-B0; 159 attempts), through `replay.replay` with
  a fake server that answers each request with the recorded reply. Result: 0 mismatches. The strict
  `zip(attempts, kept[before:])` and `sent_seed` hold on real data.
- Probes for the findings below: `probe_seed.py`, `probe_exit.py`, `probe_setting.py` and `probe_replay.py`, all in
  `<scratchpad>`.

## 1. Reviewer status of delta 1's rows in my scope

| Id | Status | Reason (read from the tree at 16b9bc7) |
|---|---|---|
| D SF-1 | fixed | `setting` holds `prompts.sha256` to `protocol.sha256_file(dev)` and `schema_digest` to `digest(dict(pack.schema(arm)))`. These are the same recipes stage 1b's `runcell.header` and `choose_prompts` use. The prompts the replay sends come from `prompts.tuning_pool()`, which is `load_prompts("dev")`, the same file. All 28 real B runs pass. Drift in prompts, schema and pack now refuses before anything is sent. |
| W-1 | fixed | `_at(head, path, kind)` refuses a missing value or one of the wrong kind, with bool excluded from int, for every header value `setting` and `_pack` read. Delta 1's three shapes (`decoding: [1]`, `pack.number: "4"`, a missing `model.file`) each hit an `_at` refusal, exit 2. Every `head[...]` left in an error message comes after an `_at` that proved its key is present. |
| W-2 | fixed, with a residual raised as W2-2 | `props` parses with `calls.read_json`, so non-UTF-8, deep nesting and non-JSON all become `CallFailed`. `HTTPException` is caught. `OSError` is no longer caught, so a local fault doesn't read as the server's. This is the fix W-2 proposed. Its accepted cost, a traceback, still ends in exit 1, the "mismatches" code (W2-2). |
| W-3 | fixed, contract change noted as W2-4 | The refusal is unconditional and comes before `same_as_loop`'s byte check. Stage 1b's `run_sample` sets `response_format` iff `constrained`, so a matched caller never trips it. |
| W-4 | deferred, with the trigger not placed (W2-3) | Reason: the record side needs step 5's runner and a hosted shape. Trigger: step 5's `runset.py` first commit, with a test that thinking on and off give two pipeline digests, and that the reader refuses a local decoding without `thinking`. The deferral is recorded only in the fold table and the commit message, not in plan step 5's "Deferred here" (W2-3). |
| W-5 | fixed | Plan §3 item 16 says "the digest of its fields but its note". `engine.yaml`'s header says "every field but the prose note `what`". `Engine.digest` digests `asdict` minus `what` (name included). All three agree. |
| W-6 | fixed | `type(...) is int` and equal to `len(reasoning or "")`. The only writer, `Call.record` through the property, always satisfies it. The records fixture (`reasoning: None, reasoning_chars: 0`) passes. The null, `True` and `1.0` rows use one character of reasoning, so a flag can't pass by equalling 0 or 1. My delta 1 caveat about a hosted lane that reports a reasoning count with no text still stands for step 6. It is untracked, but it isn't a step 2 defect. |
| W-7 | open | The rejection says the first difference names the layer. It doesn't for the case the docstring itself names, a changed seed rule. `compare` iterates `(*SERVER_FIELDS, *LOOP_FIELDS)` within an attempt, so at the attempt where the seed changes, `raw` (and now `sent_seed`) prints before `seed`, labelled "the server or the client". Measured; see W2-1. |
| W-8 | fixed | `Call.seed` is `body["seed"]`, set in `host.call`. `Call.record` writes it, and `records.check_call` holds it to the schedule. |
| W-9 (b) | fixed | Step 2's file list names `chat.py`, and `request.py` is "a body from messages, seed, engine and a decoding that names thinking on or off". |
| N-3 / W-9 / D N2 | star import fixed. The rejection of `getattr` and `vars` is agreed | `from …host import *` is flagged (row added, scan green on the repo). I agree that a string spelling is deliberate evasion. The new module test narrows the import rule (W2-5, NIT). |
| D N1 | fixed, with a NIT (W2-6) | B47 records stage 1c's part, `lands_with` and the status stays open for `serve.py`. Its text says "the one site", but `SPIKE_HOST_CALLERS` names two. |
| D N3 | rejection agreed | `grep wall_clock` over the repo: the only Attribute or ImportFrom reaches are inside `replay.py::main` and the guard's own test. Elsewhere the name appears only in a string or as a local `Name` in another module, and the scan passes. A future false finding fails loudly. |

## 2. Contract table (contracts the fold changed)

| Contract | Before | After | Every caller and reader, and whether it holds |
|---|---|---|---|
| `calls.Call.seed` | none | a required positional field, last | Constructed only in `calls.from_answer`, at 2 sites, both passing `seed`. No test builds `Call(...)` positionally. It holds. |
| `Call.record(*, role, round_, attempt)` | took `seed=` | the seed is `self.seed` | The callers are 2 test sites. No runner exists yet, and a future runner that passes `seed=` gets a `TypeError`, which is loud. It holds. |
| `calls.from_answer(..., seed: int, ...)` | none | required, keyword-only | `host.call` passes `body["seed"]`, which `request.body` always sets, and the tests pass it. It holds. |
| `calls.read_json` | private `_json` | public, raises `CallFailed` | `_reply_parts`, `_error_type` (which catches `CallFailed`) and `host.Connection.props`. It holds. It accepts `NaN` and repeated keys, which is fine for `/props` because `check_server` holds the values. |
| `host.Connection.props` | `json.loads` | `read_json`, which returns `object` | The one caller is `replay._checked`, then `engine.check_server(object)`, which refuses a non-mapping. Transport faults raise `URLError`/`HTTPError`/`TimeoutError`/`HTTPException`, all of them exit 3. It holds. |
| `replay.main` exit codes | 0/1/2/3, with `OSError` as 3 | 0 identical, 1 mismatches, 2 refused, 3 server | A local `OSError`, a `ValueError` (a strict `zip` mismatch, or `from_answer` on a backward clock) or anything else uncaught exits 1, the mismatches code (W2-2). |
| `replay.SERVER_FIELDS` with `sent_seed` | six server fields | adds `sent_seed` | On the replayed side `sent_seed == c.seed == ours["seed"] == built["seed"] == attempt["seed"]`, because `same_as_loop` already proved `ours == built`. On the recorded side it is `r["seed"]`. So it differs exactly when the loop field `seed` differs, adds no detection, and prints first under the wrong label (W2-1). |
| `records._check_call_values` `reasoning_chars` | a count or null, equal to the length | an `int` equal to `len(reasoning or "")` | The writer, `Call.record`, always passes. The records fixture passes, and 429 tests are green. Stage 1b's records are read by stage 1b's own checker, so they are unaffected. It holds. |
| `chat.loop_chat`'s schema-presence refusal | none | refuses when `("response_format" in built) != (schema is not None)` | Stage 1b's `run_sample` builds `response_format` iff `constrained`, so it trips only on a real mismatch. Steps 3 and 4 change: delta 1's answer that "only `messages` and `seed` are read" is no longer true (W2-4). |

## 3. Findings

### SHOULD-FIX

**W2-1. `spikes/specgen1c/replay.py::compare`, `SERVER_FIELDS`: a seed-rule drift prints first as "the server or the client", and `sent_seed` adds a second wrong-labelled line without adding detection.**
`compare` walks `(*SERVER_FIELDS, *LOOP_FIELDS)` for each attempt. When stage 1b's retry-seed rule changes at attempt
k, that attempt's request carries the new seed, so on the real server its `raw` differs at the same attempt. `raw`,
and now `sent_seed` (last in `SERVER_FIELDS`), print before `seed`. The module docstring names "a changed seed rule"
as exactly the case the loop label is for, and W-7 was rejected on the claim that the first difference names the
layer.

I measured it with `<scratchpad>/probe_seed.py`: `protocol.retry_seed` patched to add 7 on retries, and k04 R-B0
replayed through a fake server that answers by position. The first lines printed are
`b39 1 sent_seed the server or the client 100 107`, then `b39 1 seed stage 1b's loop 100 107`. A real server would
also put `raw` first.

`sent_seed` can't catch anything `seed` doesn't. Under `same_as_loop` the body sent is byte-identical to the loop's,
so the seed sent is the loop's attempt seed.

Failure scenario: on the mini, a stage 1b seed drift stops the build, and the first line points the operator at the
server or the client.

Fix, verified on `<scratchpad>/d2_fix`: iterate `(*LOOP_FIELDS, *SERVER_FIELDS)` in `compare`. After the change the
probe prints `seed (stage 1b's loop)` first, and the 429 stage 1c tests pass. No test holds the order today, so one
should: a seed drift's first mismatch is `seed`. Also drop `sent_seed` from the replay, or move it to `LOOP_FIELDS`
(unverified). Its guarantee lives where SF-C put it, in `Call.record` and `records.check_call`. W-7 then becomes
fixed, not rejected.

A smaller case of the same kind: an instrument `retries` drift shows as the `attempts` field, which isn't in
`LOOP_FIELDS` and so is labelled server. `setting` doesn't compare the header's `decoding.retries` with
`load_instrument().retries`.

**W2-3. `docs/design/research/specgen_spike/stage1c_plan.md` step 5: W-4 / A-2's deferred record-side check isn't on the step it's deferred to.**
Plan step 5's "Deferred here" carries the other review deferrals (N-5, F1, D12, C4/A8). The W-4 deferral, the
pipeline record holding `thinking`, with a test that on and off give two digests, is written only in the fold table
and the commit message. `request.py`'s docstring still states "thinking-on and thinking-off runs are two pipelines,
never one sample key" as fact.

Failure scenario: step 5's builder works from the plan's checklist. Their runner passes `generate.sampling(arms)` to
`records.pipeline` and `request.decoding(..., thinking=True)` to `loop_chat`. T1's two arms then share one pipeline
digest and their sample keys collide. That is A-2's original failure, and nothing on the step's list asks for the
test.

Fix, unverified: one clause in step 5's "Deferred here", "the pipeline's decoding names `thinking`, and on and off
give two digests (A-2's record side, W-4)". The plan is at 2,497 words, so cut the same number elsewhere. In step 2,
"Stage 1b's open items" is closed and can shrink.

### NIT

**W2-2. `replay.py::main`: an uncaught local fault exits 1, the "mismatches" code.** With `OSError` no longer
caught, a missing or unreadable local file is a traceback and exit 1. Measured with `<scratchpad>/probe_exit.py`:
`protocol.SPLITS["dev"]` pointed at a missing file gives `FileNotFoundError` and exit 1. This is W-1's scenario (exit
1 read as "the build stops") moved from the header to the clone. A visible traceback makes it a NIT, not a
SHOULD-FIX.

Fix, verified on `d2_fix`: after the exit-3 clause, add
`except OSError as exc: print("replay: refused: ..."); return 2`. The server's `OSError` subclasses (`URLError`,
`TimeoutError`, `ConnectionError`) are caught first and still exit 3. The probe then exits 2, and 429 tests pass.

**W2-4. `chat.py::loop_chat`: the presence check adds a key to the `built` contract and checks only presence.**
Delta 1's architecture answer said step 3's list call and step 4's round call could pass `{"messages", "seed"}`.
After the fold, a constrained list or round call must also carry a `response_format` key, which `loop_chat` never
reads (it sends its own `schema`). Outside `same_as_loop`, a `built` whose `response_format` names another schema
passes.

No legitimate stage 1b caller trips it: `run_sample` sets the key iff `constrained`. So this is a contract note, not
a bug. Step 3 should derive the `built` key and the chat's `schema` from its one `constrained` value. The plan step 3
line "`insert`'s `grammar` and step 1's are the call's one `constrained` value" covers the intent. The docstring
states the rule.

**W2-5. `tests/test_determinism.py::_clock_references`: the import rule now hard-codes the module name.**
`(node.module or "").endswith("host")` applies to named imports too, not only `*`. Before the fold, an import of
`wall_clock` from any module was flagged. Now only imports from a module ending in `host` are flagged. Any later
`SPIKE_HOST_FUNCTIONS` entry in a module not named `*host` would be unguarded against `from that.module import fn`,
which fails open.

The suffix also matches `ghost` and `localhost`. There is no such star import in the repo today, and the scan is
green.

Fix, unverified: keep `a.name in names` for any module, and limit only `"*"` to modules whose last component is the
stem of a `SPIKE_HOST_FUNCTIONS` key.

**W2-6. `docs/standards_backlog/B47-*.md`: "`SPIKE_HOST_CALLERS` names the one site that may reach it: `replay.py::main`".**
The table names two sites. The second is `test_specgen1c_harness.py::test_no_test_reaches_the_real_clock`, the
guard's own proof. Say "one runner site, and the guard's own test".

## 4. Architecture

- **O165c** states the ruling honestly. T1 split across engine-2 and engine-3 was against brief §6's "one versioned
  engine configuration" per step, and the ruling resolves it: calibration only, never judged, both arms at engine-3.
  It says the engine-2 numbers are the author's and provisional, and that the mini's memory at 32k is unmeasured, so
  it doesn't pass them off as owner-ruled. It cites A-3 and A-4.
- **One owner.** The step rules live in plan steps 2 and 5. The decision record carries the ruling and cites the
  plan. The cap rule ("99th percentile rounded up to 1,024") appears in brief §6, plan step 5 and O165c. The plan's
  copy is older than this fold (it moved from step 2), so this fold doesn't add a restatement.
- **Budget.** `wc -w` on the plan gives 2,497 of 2,500, which matches the commit's claim. W2-3's clause needs a cut.
- **Can step 2 close on what it lists?** Yes. The exit test is now the replay on the mini plus S-3, the tokenizer
  check, which also needs the mini's pinned tokenizer. Both are runnable there with the shipped code. My offline
  replay of real runs at 0 mismatches is evidence the harness is ready for the mini run, though not the run itself.
  Both are still undone, and the commit says so.
- **engine.yaml.** Engine-2's `what` was edited. No run names engine-2 yet, and `what` is outside the digest, so the
  "never edited once a run names them" rule isn't broken.

## 5. Determinism

- **Star-import and reach rules.** No false finding anywhere in the repo: the scan and isolation tests pass. The
  new narrowing is W2-5.
- **Drift detection.** Prompts, pack and schema are held by hash before anything is sent. Real runs pass, and an
  offline replay of real runs gives 0 mismatches. Feedback drift is attributed correctly: attempt k's `fed_back`
  differs before attempt k+1's `raw`. Seed-rule drift and retries drift are not (W2-1).
