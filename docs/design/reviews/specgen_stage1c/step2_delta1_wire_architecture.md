# Stage 1c step 2, delta round 1: Wire integrity and Architecture

Diff: `git diff 3c504b3..19512bb` (the fold commit). Read: the commit message, the fold table, round 1's Architecture
and Wire reports, the six harness modules at 19512bb, the tests, the scan change in `tests/test_determinism.py`,
`specgen1c/records.py`, `seeds.py`, stage 1b's `loop.py`, `records.read_run`, `strict.read_jsonl`, stage 1's
`generate.sampling` and `check_server`, plan steps 2 to 5 and §3 item 16, and brief §6, §9.

**How I ran things.** While I was reviewing, the worktree's `spikes/specgen1c/replay.py` changed on disk without a
commit (`OSError` removed from `main`'s second `except`). It looks like another reader's mutation. So I ran every probe
against an export of 19512bb (`git archive 19512bb ... | tar -x` into my scratchpad, plus k04's S-B3 run file and
`data/`). In that export, `test_specgen1c_harness.py` and `test_specgen1c_records.py` pass (151 passed). The scan's
new tests in the worktree also pass (27 passed; that file is unchanged from 19512bb). I called no model and used no
network beyond 127.0.0.1. I did not open the sealed paths.

Counts (new findings in the delta): BLOCKER 0, SHOULD-FIX 4, NIT 5.

## Reviewer status of the fold table rows I checked

| Id | Reviewer status | Reason, read from the tree |
|---|---|---|
| A-1 | fixed | `chat.loop_chat` is the one public adapter. It builds with `request.body`, returns `(reply, wall_s)` to the loop, appends each `Call` to `kept`, and the replay is its shipped caller. Pairing `kept` with the attempts is still positional; see W-8 (NIT). |
| A-2 | deferred (record side), trigger: step 5's `runset.py` | The request side is fixed: `decoding` carries `thinking`, and `body` refuses a decoding without it (I read the code and the 16-red claim is plausible). A-2's failure scenario was "nothing refuses this", and that is still true at the record: `records._check_pipeline` holds `decoding` only to "a mapping". The records test's own `PIPE` uses `decoding={"temperature": 0.7}`, which has no thinking, and it is accepted. See W-4. |
| F4 | same as A-2 | — |
| A-3 | open (owner) | Neither code nor plan was folded. Plan §3 has no item for engine-2's numbers yet. The fold table and the commit both say "open for the owner", which is honest. I cannot check the hand-off text: it is not in the tree. |
| A-4 | open (owner) | The commit now lists what is undone: the replay on the mini, S-3, T1's first batch, and the cap under A-3. That is honest and complete against A-4's list. The plan text is unchanged (step 2 still gives no state). That is fine while the owner decides where the first-batch check lives. |
| A-5 | fixed | `decoding` is `generate.sampling(...)` plus thinking. `DECODING_KEYS` still spells out the five sampler names, but `body` refuses a key-set mismatch, so a drift fails loudly. |
| A-6 | fixed (code); NIT W-5 on the plan's wording | `digest` drops `what`. Plan §3 item 16 still says "the digest of its mapping", and the code digests a different mapping (it adds `name` and drops `what`). |
| A-7 | fixed | `--weights-sha256` must equal the header's `model.weights_sha256` (exit 2 otherwise, tested). |
| A-8 | fixed | `main` reads `host.wall_clock` at the call. The conftest makes it raise in every stage 1c test, and the pragma states its reason. |
| F1 | fixed | The header's decoding is held to engine-1 with thinking off and the 4096 cap. `LOOP_FIELDS` are compared and labelled "stage 1b's loop". Frozen-file drift is not reported at run time, but the fold measured it as neutral for today's tree. |
| F2 | fixed | `_reply_parts` refuses a missing, null or non-mapping message and a non-mapping usage, and a null usage stays unknown, as in stage 1. |
| F3 / Exec NIT 1 | open | This is fixed for chat replies (`calls._json`) but not for `/props`: a non-UTF-8 or deeply nested `/props` still ends in a traceback, exit 1. `OSError` is also caught around local file reads, so a local fault is reported as "the server failed". Both measured; see W-2. |
| F5 / Exec NIT 2 | open | `read_run` is used now, but `setting` reads header keys that `read_run` doesn't shape-check. Three malformed headers crash with exit 1 instead of being refused with exit 2 (measured; see W-1). The fold's claim "A malformed header is refused (exit 2)" holds only for what `read_run` checks. |
| N1 | rejected (agree) | Round 1 itself called it guarded by a test. The reason given is sound. |
| N2 | rejected (agree) | Stage 1 is read-only, and this check reads an entry, not arms.yaml. |
| N3 | fixed; NIT W-6 | The refusal is in place and the only writer (`Call.record`) always satisfies it. |
| N4 | fixed | The arm's schema is given from `s.pack.schema(a)`, not read back, and `test_the_byte_check_compares_the_arm_s_schema_too` covers it. |
| Exec NIT 3 | open (owner, with A-3) | Honest. |

The fold table's "fixed" on F3, F5 and NIT 2 overstates what was done. On A-2 and F4 it overstates the record side.
`request.py`'s docstring says "a run's pipeline ... names it", but nothing makes it do so.

## Contract table (contracts the fold changed)

| Contract | Before (3c504b3) | After (19512bb) | Consumers, and what each gets |
|---|---|---|---|
| `request.decoding` | 5 samplers from arms.yaml | `{**generate.sampling(arms), "thinking": bool}`, keyword-only `thinking` | `chat.loop_chat` → `body` (refuses any other key set). `replay.setting` compares the header's `decoding` on these 6 keys plus `max_output_tokens`. `records.pipeline` holds whatever mapping a runner passes, and its reader checks only that it is a dict (W-4). No runner exists yet, so no record holds it today. |
| `request.body` signature | `(*, messages, seed, engine, decoding, thinking, schema)` | `(*, messages, seed, engine, decoding, schema)`; thinking read from `decoding` | Callers: `chat.loop_chat` and the tests only (grepped). At engine-1 with thinking off it is still byte-identical to `loop.request_body` (the replay's per-call `json.dumps` compare enforces it). |
| `chat.loop_chat` and `kept` | (new) | Returns a `loop.Chat`. It reads only `built["messages"]` and `built["seed"]`. `kept` gets one `Call` per successful call, in order, with no seed, attempt or role | Replay: `kept` is shared across all samples and never read. Steps 3 to 5 must pair `kept[i]` with the loop's `attempts[i]` by position (W-8). The caller's `schema` overrides the loop's own schema choice unless `same_as_loop` is set (W-3). |
| `replay.main` CLI | `--endpoint --run`; exit 0/1/2; faults were tracebacks | adds `--weights-sha256` (required) and `--timeout-s` (default 1800); exit 0 identical, 1 mismatches, 2 refused, 3 server failed | Exit 1 is also Python's code for an uncaught exception, and three header shapes plus two `/props` shapes still reach one (W-1, W-2). A local `FileNotFoundError` exits 3 (W-2). An argparse error exits 2, the "refused" code (NIT, within W-2). |
| `records._check_call_values` | `reasoning_chars` a count or null | also `reasoning_chars == len(reasoning or "")` | Writer: `Call.record` (always consistent). Fixtures: `test_specgen1c_records.py`'s call has `reasoning: None, reasoning_chars: 0` and passes. `_support1c.py` has none. Committed stage 1c run files: none exist. Nothing breaks. A null `reasoning_chars` is now always refused (W-6). |
| `Engine.digest` | digest of `asdict` (with `name` and `what`) | digest of `asdict` without `what` | No committed record holds an engine digest, so no stored value moves. It disagrees with plan §3 item 16's "digest of its mapping" and with `engine.yaml`'s "an edited entry is another pipeline" (W-5). |
| `Connection.props` | `dict[str, Any]` (an unchecked cast) | `object` | Only caller: `replay._checked` → `engine.check_server(object)`, which now refuses a non-mapping. The JSON parse itself is unguarded (W-2). |
| `SPIKE_HOST_CALLERS` | (new) | `replay.py::main`, plus the conftest guard's own test | `_clock_references` flags every `.wall_clock`, `from … import wall_clock` and in-module bare name outside those bodies. `_clock_shape` holds the exempt body. Steps 3 to 5's runners will each need an entry. That is by design and fails closed. A string reach escapes (W-9). |

## SHOULD-FIX

### W-1. `replay.py::setting`: header keys that `read_run` doesn't check crash, exit 1 (the "mismatches" code)
`read_run` checks the header's run, pack key, model id and arm. It does not check that `decoding` is a mapping, that
`pack.number` is an integer, or that `model.file` exists. `setting` indexes all three.

Measured against the 19512bb export (probe: k04 S-B3's header with one field broken, closed port):
`decoding: [1]` raises an uncaught `AttributeError`; `pack.number: "4"` raises an uncaught `ValueError` (`:02d`);
a missing `model.file` raises an uncaught `KeyError`. Run as `python -m specgen1c.replay`, each exits 1.

Failure scenario: on the mini, a run file written by an older stage 1b writer, or edited by hand, makes the check
print a traceback and exit 1. A wrapper, or the hand-off, that reads the exit code records "mismatches: the build
stops", which blames the client and the server for a malformed file. The fold claims "a malformed header is refused
(exit 2)".

Fix (unverified): at the top of `setting`, hold the keys it reads to their shapes (decoding a mapping, pack number a
whole number, model file and weights text) and raise `ReplayRefused` otherwise. Add one row per key to
`test_main_refuses_a_run_or_weights_it_cannot_replay`.

### W-2. `replay.py::main`, `host.py::Connection.props`: the "server failed" code is both too narrow and too wide
- **Too narrow.** `props()` is a bare `json.loads`. `main` catches only `json.JSONDecodeError`. A `/props` of
  `b"\x80abc"` raises `UnicodeDecodeError`, and 200,000 nested brackets raise `RecursionError`. Both are uncaught,
  exit 1 (measured with a stub on port 0 against the export). `calls._json` already handles all three, but
  `props` doesn't use it. `http.client.HTTPException` (IncompleteRead, BadStatusLine) is not an `OSError` either.
- **Too wide.** `except OSError` wraps `_checked` and `replay`, which read local files (`protocol.load_arms`,
  `load_instrument`, `prompts.tuning_pool`, the game data). Measured: in my first export, which lacked `data/`, the
  replay printed `replay: the server failed: no game data (installed, then checkout) ...` and exited 3.

Failure scenario: on the mini clone a missing or unreadable data file reads as a server fault, and the operator
restarts llama-server instead of fixing the clone.

Fix (unverified): make `host.Connection` the one place transport faults become `CallFailed`. It should catch
`OSError`, `http.client.HTTPException`, and the props parse through `calls._json`. `main` would then catch `CallFailed`
for exit 3 and no longer catch `OSError`. A local `OSError` would still end in a traceback, but not labelled as the
server. If it should be a refusal, catch it in `_checked` as `ReplayRefused`.

### W-3. `chat.py::loop_chat`: "is the server constrained" is stated twice, and only the replay ties the two together
Stage 1b's `run_sample(constrained=...)` decides whether the loop's body carries `response_format`, and it passes the
same flag to `check_attempt(grammar=...)`. `loop_chat` ignores the body's `response_format` and sends the caller's
`schema`. Only `same_as_loop` compares the two, and the docstring says every caller but the replay leaves it off.

Failure scenario: plan step 3 requires that "`insert`'s `grammar` and step 1's are the call's one `constrained`
value". A step 3 runner calls `run_sample(constrained=False)` with `loop_chat(schema=pack.schema(arm))`. The server
then decodes under the schema while the loop judges the reply as unconstrained (or the reverse). The record carries
neither fact, so the comparison of the two arms is silently wrong.

Fix (unverified): in `chat`, refuse when `("response_format" in built) != (schema is not None)`, always and not only
under `same_as_loop`. With `same_as_loop` the full byte compare stays as it is. The cost is one line and one test row.

### W-4. `records.py::_check_pipeline`: the record does not hold the decoding that A-2 put thinking into
After the fold, thinking is in `request.decoding`. But `records.pipeline` digests any mapping and the reader checks
only `isinstance(..., dict)`. Nothing ties the decoding passed to `pipeline` to the one passed to `loop_chat`.
Evidence: `test_specgen1c_records.py::PIPE` is built with `decoding={"temperature": 0.7}` and is accepted.

Failure scenario: A-2's original one. A T1 runner passes `generate.sampling(arms)` to `pipeline` and
`request.decoding(..., thinking=on)` to `loop_chat`. The thinking-on and thinking-off batches then share one pipeline
digest. If they run on the same prompts and seeds, their sample keys collide.

Fix (unverified): for a local arm, have `_check_pipeline` hold `decoding` to `request.DECODING_KEYS` with a bool
`thinking`, and have the runner build both from one value. Brief §7's hosted lane has "the provider's decoding ...
thinking at the pinned effort", so the check needs a hosted shape too. That is why I set A-2 to deferred to step 5
(`runset.py`), not open. The trigger: the runner's first commit carries a test that thinking on and off give two
pipeline digests, and a test that the reader refuses a local decoding without `thinking`. Until then, `request.py`'s
docstring sentence "a run's pipeline ... names it" should read as intent, not as a guarantee.

## NIT

- **W-5** `engine.py::Engine.digest`, plan §3 item 16, `engine.yaml` header comment. The plan says "the digest of its
  mapping", but the code digests the dataclass (with `name`, without `what`). The yaml says "an edited entry is
  another pipeline", but editing `what` is not one any more. State the digested mapping once, in plan §3 (its owner).
  A word swap keeps the plan's budget. Then fix the yaml comment.
- **W-6** `records.py::_check_call_values`. `_count` still allows a null `reasoning_chars`, and the next line always
  refuses it, so the message "whole numbers or null" is half dead. It is harmless for today's one writer. If the
  hosted lane ever returns a reasoning token count with no text, this invariant will refuse that record. Revisit at
  step 6.
- **W-7** `replay.py::Mismatch.source` labels each field by its kind, not by cause. On the real server, a loop drift at
  attempt k changes attempt k+1's `raw`, and that is labelled "the server or the client". The module docstring says
  so, and the print order shows it. A one-line note in the summary would help ("server fields after a loop mismatch
  follow from it").
- **W-8** `chat.py::loop_chat` `kept`. It holds a `Call` with no seed. In the replay, `kept` is shared across samples
  and never read, so the shipped path exercises none of "kept whole" (only the unit test does). A runner must slice
  it per sample and pair it with `attempts` by index. Keeping `(seed, Call)` would let a runner assert
  `attempts[i]["seed"] == seed`, and `Call.record` needs the seed anyway.
- **W-9** `tests/test_determinism.py::_clock_references`. `getattr(host, "wall_clock")()` and
  `vars(host)["wall_clock"]` give no finding (verified: `findings(...) == []` for both). Only a deliberate evasion
  would do this, so it is noted, not asked for. Also NIT: plan step 2's file list doesn't name `chat.py`, and it still
  describes `request.py` as taking "thinking on or off" apart from the decoding.

## Architecture questions asked

- **Is `chat.py` the right owner and shape for steps 3 to 5?** Mostly yes. Step 3's T2 geometry loop is
  `run_sample` and fits directly. Step 3's list call and step 4's round call are their own loops, and they can call
  the returned `chat` with a `{"messages", "seed"}` mapping, since only those two keys are read, one `loop_chat` per
  grammar. So nothing needs to route around it. Two caveats: the name and the `built` parameter suggest a stage 1b
  body only, and W-3's second schema statement is the one way a runner can silently diverge. The `seeds.call_seed`
  list offset composes with `retry_seed` (10000 + s + 100·attempt), so a list loop on `run_sample`-style seeds gets
  the schedule's seeds.
- **Anything stated twice?** The sampler key list (`DECODING_KEYS` against `generate.sampling`) is guarded by a loud
  refusal. The constrained flag is not guarded (W-3). The engine digest's mapping differs between plan and code (W-5).
  The exit codes are stated once, in the replay's docstring.
- **Is the server-field / loop-field split sound?** Yes, for attribution at the first difference.
  `reasoning_chars`, `finish`, `context_overflow` and the tokens all come from the reply through `Reply`, and `seed`,
  `fed_back`, verdicts and faults come from today's loop. The split can't attribute the replies after a loop drift
  (W-7), and the docstring admits that. `wall_s` is correctly left out.

Proposed fixes are unverified except where marked. I verified the measurements: the W-1 and W-2 probes
(`probe1.py` and `probe2.py` in my scratchpad, run against the 19512bb export) and W-9 (`findings` called on two
sources).
