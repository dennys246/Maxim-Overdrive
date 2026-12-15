# Stage 1c step 2, delta round 1: Executor and Trust boundary

Reader: Executor with Trust boundary. Delta: `3c504b3..19512bb` (the fold commit). Worktree
`.worktrees/specgen1c-build`, branch `phase6/specgen1c-step3`. I left it clean: `git status` was empty after every
mutation run, and I restored each file by copying it back.

## What I ran

- `pytest spikes/specgen1c/tests` with branch coverage: 392 passed. Every stage 1c module is at 100% lines and
  branches. The only short branch is conftest.py's `9->12`, which predates the fold.
- mypy strict on spikes/specgen1c: only the expected jsonschema stub error (specgen1b/reply.py:23).
- ruff check and ruff format on spikes/specgen1c and tests/test_determinism.py: clean.
- Determinism scan (`-k "exempt or hidden_sources or caller or clock"`): 27 passed. tests/test_isolation.py: 74
  passed.
- 26 mutations, each restored. Results are in the findings and the status table.
- Probes (scratchpad scripts, nothing committed) of `setting` on malformed headers, of `calls.from_answer` on
  malformed answers, of `main` against a localhost stub serving a malformed `/props`, and of the scan's reach rule.
- **Not run:** `python -m specgen1c.replay` against a real llama-server. There is none here, and the fold says that
  check is still undone. So none of the fold's claims about the shipped path were measured on a real server. Every
  shipped-path result below comes from the localhost stub.

## Reviewer status of the fold table rows in my scope

| Id | Reviewer status | Evidence from the tree |
|---|---|---|
| Exec SF-1 | fixed | Mutation `check_server(...)` → `"x"` in `_checked`: 4 red. The test asserts `received == []`. |
| Exec SF-2 | fixed | All six `SERVER_FIELDS` move in a test: raw, finish, both token counts (parametrised), reasoning_chars (thinking test) and context_overflow (compare test). |
| Exec SF-3 | fixed | The header's decoding is held to engine-1's (mutation: 2 red). `seed` (mutation: 1 red) and `fed_back` (author's red) are compared and tagged "stage 1b's loop". Gap: seven of the nine `LOOP_FIELDS` are untested; see new SF-A. |
| Wire F1 | fixed | As SF-3. |
| Det S3 | fixed | The identical test asserts the 74 seeds sent. The seed-rule probe is a test, and dropping seed turns it red. |
| Exec NIT 1 | fixed | Exit 3 on `CallFailed`, `OSError` and `JSONDecodeError`. Mutations: dropping OSError, dropping JSONDecodeError and returning 2 are each red. Residue: a non-UTF-8 or deeply nested `/props` still crashes; see new N-1. |
| Wire F3 | fixed | As NIT 1. `_json` catches RecursionError (mutation: red). Same residue, N-1. |
| Exec NIT 2 | **open** | `setting` still crashes on 7 malformed header shapes that `read_run` doesn't check (table below). The commit's and fold's "A malformed header is refused (exit 2)" is overstated. |
| Wire F5 | fixed | `_checked` reads with `specgen1b.records.read_run`. A missing or unreadable file becomes `FileRefused` (exit 2), and `compare` uses `.get`. What `read_run` doesn't type is NIT 2. |
| Exec NIT 3 | open (owner, with A-3) | Agreed: the room rule depends on the call kinds of a step. The trigger is engine-3's entry or A-3's ruling. |
| Exec NIT 4 | fixed | `_clock_shape` holds the body to a docstring, `import time` and `return time.monotonic()` or `perf_counter()`. Mutation `if False:`: 4 red. |
| Wire F2 | fixed | A missing, null or non-mapping message and a truthy non-mapping usage raise `CallFailed`. Mutation dropping the usage check: red. Residue: a falsy non-mapping usage passes; see N-2. |
| Wire F4 / Arch A-2 | fixed | `body` refuses a decoding without a bool `thinking`. Mutation: red ("DID NOT RAISE"). |
| Wire N3 | fixed | Mutation on `records._check_call_values`: red. Message wording: N-4. |
| Wire N4 | fixed at the unit level | `test_the_byte_check_compares_the_arm_s_schema_too` is red if the schema is read back. But turning `same_as_loop` off on the replay path is green; see new SF-B. |
| Wire N5 | rejected (agreed) | The server is the owner's llama-server on the mini, with a timeout. Revisit when the hosted lane reads through `host`. |
| Det S1 / Arch A-8 | fixed | Turning the conftest guard off makes `test_no_test_reaches_the_real_clock` red. `main` reads `host.wall_clock` at the call, so the patch is seen. |
| Det S2 | fixed | Reach rule off: 5 red. Callers not allowed: 2 red. Escapes remain; see N-3. |
| Det N1 | fixed | Dropping `ProxyHandler({})`: 1 red. |
| Arch A-6 | fixed | Read: `digest` leaves out `what`, and a test holds it. |
| Arch A-7 | fixed | Wrong weights: exit 2, and nothing is sent (tested). The `.strip().lower()` normalisation is untested; see N-5. |

## New findings

### SHOULD-FIX A: replay.py::LOOP_FIELDS, seven of the nine loop fields can be dropped with every test green

Mutation: `LOOP_FIELDS = ("seed", "fed_back")`, which drops klass, verdict, m1_pass, passes, faults, step5_ran and
diagnostics. Result: 392 passed. This is the same gap as round 1's SF-2, now on the loop half. The fold states
verdicts and faults "are compared", but no test can see whether they are.

Failure scenario: today's `check.py` (one of the ten frozen files changed since k04) classifies a final attempt
differently. Take the last retry, for example: pass becomes fail, or a different fault list. The loop ends there
either way, so there is no `fed_back` and no extra attempt. With those fields trimmed in a later edit, the replay
prints "identical" over a drifted stage 1b scorer. That is exactly the drift SF-3 set out to name.

Fix (unverified): parametrise a `compare()` test over every name in `(*SERVER_FIELDS, *LOOP_FIELDS)`. Move that one
field in a copy of an attempt, and assert one mismatch naming it, with the expected `source`. It is cheap, and it
pins both tuples.

### SHOULD-FIX B: replay.py::replay, the byte check on the shipped path has no test

- Mutation `same_as_loop=True` → `False` in `replay`: 392 passed.
- Mutation dropping `NotTheLoopsRequest` from `main`'s refusal tuple: 392 passed. A drift would then end in a
  traceback with exit 1, the "mismatch" code.

`loop_chat`'s check is tested only by calling `loop_chat` directly. This is round 1's SF-1 pattern again: the
mechanism exists, but its use by the entry point does not.

Failure scenario: step 3's rework of the replay or chat call sites drops the flag. Afterwards `request.body` drifts
in a way llama-server ignores, such as key order or an added default sampler. The replay still says "identical",
though the bytes sent are no longer stage 1b's. "The bytes sent are the same" is the premise of the brief §6 check.

Fix (unverified): a `main` test that monkeypatches `request.body` to add a key, then asserts exit 2, "refused" on
stderr and `received == []`. That one test covers both mutations.

### SHOULD-FIX C: chat.py::loop_chat, the kept Call doesn't hold the seed that was sent, so a record's seed is the runner's claim

`Call` keeps the messages' digest and the thinking text, but not the seed sent (`built["seed"]`).
`Call.record(seed=...)` takes the seed as an argument, and `records.check_call` holds it to the schedule. Nothing
holds it to the wire. Mutation: in `loop_chat`, send `built["seed"] + 1` whenever `same_as_loop` is off. Result: 392
passed. `test_the_loop_chat_keeps_every_call_whole_...` doesn't assert the seed sent.

Failure scenario: step 3's runner drives a list call through `loop.run_sample` with base `s` instead of
`10000 + s`. The server is sent the geometry seeds, the record says `seeds.call_seed(s, "list", ...)`, and every
check passes. The run file then misstates the seed of every list call. That breaks the brief §7 schedule's purpose,
disjoint and reproducible seeds, without a trace.

Fix (unverified): keep the seed sent on `Call`, or have `record()` take it from the Call, and make the run writer
refuse a seed that isn't the schedule's. Assert the seed sent in the loop-chat test. This can be deferred to step 3,
whose runner is the first caller with roles, but only with that step as its trigger.

### NIT 2 (open, restated with evidence): replay.py::setting, malformed header values crash

Probe: each case below is `setting(<k04 head with one edit>, arms_yaml)`. Through `main`, each one escapes the
except clauses: a traceback, exit 1, the same code as "mismatches: the build stops".

| Edit | Result |
|---|---|
| `decoding: null` or `[]` | AttributeError |
| `model.file` missing | KeyError |
| `model.weights_sha256` missing | KeyError |
| `pack.number` missing | KeyError |
| `pack.number: "4"` | ValueError |
| `pack.number: null` | TypeError |
| `pack.sha256` missing | KeyError |

`read_run` types only `pack.key`, `model.id`, `arm` and `run`. `setting` reads `decoding`, `model.file`,
`model.weights_sha256`, `pack.number` and `pack.sha256` raw. The header is our own record, so the risk stays low and
the severity stays NIT. But the fold's text claims a malformed header is refused, and it isn't.

Fix (unverified): type those five keys at the top of `setting`, or catch `(KeyError, TypeError, ValueError,
AttributeError)` around the header read only and raise `ReplayRefused`. The first is cleaner. Add parametrised rows.

### NIT N-1: host.Connection.props / replay.main, a non-UTF-8 or deeply nested /props crashes

Probe: a localhost stub serving `/props` as `b"\xff\xfe\xfd"` gives an uncaught `UnicodeDecodeError` (a
`ValueError`, not a `JSONDecodeError`). Serving `b"[" * 200000` gives an uncaught `RecursionError`. Both exit 1, the
mismatch code.

`calls._json` already handles both, but `props()` calls `json.loads` itself. Fix (unverified): read `/props`
through the same strict reader, raising `CallFailed`, so `main` exits 3. Add two rows to
`test_main_says_when_the_server_fails...`.

### NIT N-2: calls._reply_parts, a falsy non-mapping usage reads as unknown counts

`payload.get("usage") or {}` accepts `0`, `false`, `""` and `[]` as "no usage" (probed: each is accepted, with null
counts). The docstring says only "missing or null". This mirrors stage 1's `generate` (`usage = payload.get("usage")
or {}`), which is defensible. Either make the docstring say "missing or empty", or test `usage is None` explicitly.

### NIT N-3: tests/test_determinism.py::_clock_references, three spellings escape the reach rule

Probed with `findings(Path("spikes/specgen1c/calls.py"), src)`. Each returns `[]`:
- `getattr(host, "wall_clock")()`
- `from specgen1c.host import *` followed by a bare `wall_clock()`
- `vars(h)["wall_clock"]`

The conftest guard still catches any of them reached from a test, but shipped code isn't run under it. This is a
tripwire, and review sees these spellings. Either name them in the scan's comment as known limits, or flag star
imports of a module in `SPIKE_HOST_FUNCTIONS` and string constants equal to an exempt name.

### NIT N-4: records.py::_check_call_values, the earlier message still says reasoning_chars may be null

The new rule refuses `reasoning_chars: null`, since `None != len("")`. But the preceding check's message still reads
"reasoning_chars and token counts are whole numbers or null". `Call.reasoning_chars` is never null, so say "whole
numbers" for reasoning_chars and "whole numbers or null" for the token counts.

### NIT N-5: replay.py::_checked, the weights normalisation is untested

Mutation `.strip().lower()` → nothing: 392 passed. A weights hash pasted from `shasum` with a trailing newline or in
upper case is the case it exists for. Add one `main` row with `WEIGHTS.upper() + "\n"`.

### Not a code defect: the default clock on the shipped path

Replacing `clock or host.wall_clock` with a constant clock in `main` stays green. That is inherent: the real clock is
`pragma: no cover` by design, and tests must not read it. The real-server run on the mini is the only check that
`wall_s` is real. That run should note a nonzero, plausible `wall_s` in its result.

## Checked, nothing found

- `chat.loop_chat`'s shape for steps 3 to 5. It returns stage 1b's `Chat` (mypy clean against `loop.Chat`). It
  sends `request.body` with the engine's cap and the decoding's thinking, and appends a whole `Call` only after a
  successful call: a `CallFailed` appends nothing. With thinking on, `reply().reasoning_chars` is fed to the loop, and
  the text is kept (tested).
- `check_server` with a non-mapping `/props` is refused, and the mapping guard's mutation is red. A non-200 `/props`
  is an `HTTPError` (an `OSError`), so it exits 3.
- `calls.from_answer` on malformed answers (probed): list content, int finish, NaN or float token counts, a string
  message, non-UTF-8 and nesting past the stack (as 200 and as 400) all raise `CallFailed`.
- A missing or unreadable run file exits 2: `read_jsonl` turns `OSError` into `FileRefused`, so it is not
  misattributed as a server failure.
- The new tests bind port 0 on 127.0.0.1. The closed-port "dead" servers are bound and closed before use, and
  test_isolation passes.

## Counts

BLOCKER 0, SHOULD-FIX 3 (A, B, C), NIT 6 new (N-1 to N-5, plus NIT 2 restated as open). Reviewer statuses: 19 rows
fixed, 2 open (NIT 2; NIT 3 with the owner), 1 rejection agreed (N5).
