# Agent line part 0, round 1: Wire integrity

Lens: Wire integrity. Date: 2026-12-19. Read against the working tree of `phase1/agents-design` (uncommitted, against
`origin/main` `eff62f1a`): `npcs_and_sem.md` §5.2, §6.2–§6.6, §7.3; `sem_stimuli.md` §3.2, §4.2–§4.5, §5, §6.2;
`sim_core.md` §14; `boundaries.md` §5.3, §6.1–§6.3, §7, §9.1. Compared with code: `src/simcore/core/intents.py`,
`src/simcore/host/intent_log.py`, `src/simcore/protocol/strict_json.py`, and `phase1/bodies-state`'s
`src/simcore/core/lines.py` and `refusals.py`. Nothing was run except reads; every proposed fix below is **unverified**.

Counts: 5 BLOCKER, 9 SHOULD-FIX, 5 NIT.

## BLOCKER

**W-B1. `npcs_and_sem.md` §6.6 "The codec": the step frame can't be encoded by the codec it names.** The codec sends
"closed-schema JSON through the strict decoder (`boundaries.md` §9.1)". §9.1 and the one implementation hold the
server's JSON to integers only (O62): `strict_json.encode` (lines 121–125) raises on any float, and its module
docstring says the design keeps floats off the server's JSON. Yet `step` carries a `BoundFrame` whose `value` is
`NDArray[float64]` and whose `registry_digest` and `bindings_digest` are `bytes` (`sem_stimuli.md` §4.2), and `ack`
carries `body`, "the continuation bodies' bytes". JSON has no bytes and the named encoder has no floats. Meanwhile
`sem_stimuli.md` §4.3 says "the decoder refuses NaN, ±Infinity and `1e400`", which presumes floats do cross.
Failure: part 2 builds the host side of `step` on `strict_json.encode` and the first frame raises `ValueError`; or it
adds a second encoder with floats and hex/base64 of its own choosing, outside any owner, and the "whole field set"
this part promises is decided in code. Determinism also hangs on it: whether a float64 crosses as shortest-repr text
(exact) or as a scaled integer (quantized) changes what the agent perceives. Fix (unverified): state the channel's
number and bytes encodings at §6.6 (e.g. integers at a stated scale per bound row, or floats by shortest repr with a
second encoder named; digests and bodies as lowercase hex or base64 with their size caps after encoding).

**W-B2. §6.6 codec `load`, `resume`, `ack`: the continuation body goes to the host and never comes back.** "The
agent-owned body ... reaches the host only as `ack.body` for saving"; "The continuation body is bytes the host stores
and returns, never decodes." No to-worker kind carries it: `load` has `snapshot` (a digest) only, and `resume` has
`thought_id` and `reply`. A field the host reads but can never send back. Also `ack.body` is one field for "the
continuation bodies" (plural, one per open thought) with no key to a `thought_id`. Failure: save mid-thought, restore;
the host holds the header (thought id, landing tick, `held_reply`) and sends `resume(thought_id, complete(text))` to a
worker that has no body for that thought, so it can't continue; the [now] resume-equivalence test (DET-S5, DB-S4) and
the restart path (ATR-S8) cannot be built to this field set without a later part adding a field, which the brief
forbids. If the body instead lives in the snapshot on disk, then `ack.body` is a field sent that nothing needs, and
the host's "stores and returns" is false; either way the set doesn't close. Fix (unverified): `load` gains `bodies`,
each `{thought_id, body}`, and `ack` for `save` returns the same shape; or delete `ack.body` and say the snapshot holds
it.

**W-B3. `sim_core.md` §14 "The agent fields", `npcs_and_sem.md` §6.6 hung-or-dead bullet, `sem_stimuli.md` §4.5:
what a restart does to `segment` and `session_id` contradicts itself, and both readings break the pid check.** §6.6:
restarting a worker "is a host control record that opens a new log segment (O45)". §4.5's table: a restart logs
`agent_ready`, nothing else. §14: `segment` is a header field, "one more per restore", and every NPC's `session_id` is
derived from `{root_id, segment, npc_key}`. The code agrees with §14: `root_id` and `segment` are header fields
(`intent_log.py:154–155`), and lane chains restart "from 32 zero bytes per segment". Failure, reading (a), a worker
restart bumps the log's segment: every NPC's derived `session_id` changes, so NPC B, still alive and loaded with the
old one, sends its next pid with a `session_id` that "isn't the host's", a protocol violation, and the host kills a
healthy agent; every lane chain also resets mid-log. Reading (b), it doesn't: the restarted agent's sequencer resumes
from the snapshot's high-water seq (§6.6 "Replay ids"), below seqs already logged under the same `session_id`, so its
first pid fails "seq doesn't rise" and it is killed again: a restart loop, and pid collisions with logged pids, which
O44's floor test exists to catch. Also unstated: how `root_id` is minted (it is `Opaque(64)` in code, passed in by the
recorder's caller); if two lineages can share one, two games' NPCs mint equal pids. Fix (unverified): give each agent
incarnation its own term in the derivation (e.g. an incarnation count logged on `agent_ready`), keep `segment` a
world-restore count only, and state `root_id`'s mint (fresh random per construction, recorded) at §14.

**W-B4. §6.6 codec `step_output.intents`: "each `boundaries.md` §6.2's record less the ticks the host stamps" doesn't
say which fields the worker sends, and the receipt key ruled here depends on it.** The §6.2 record holds
`schema_version`, `kind`, `actor_id`, `seq`, the three ticks, `apply_us`, `params`, `target`, `invocation`. Open
questions a builder has to answer by guessing: (1) **`seq`**: §6.2 says "the record's `seq` is the client message's
(`tile_and_client.md` §3.3)", a client rule; nothing says the worker mints NPC seqs, that they must rise, or within
what scope (per actor, per incarnation, per lineage). The ruling keys a receipt by `(actor_id, seq)`, "never the pid",
and the pid is null for real Maxim until G17, so `seq` is the only join between an intent and its receipt. If the host
mints it, the worker never learns it and real Maxim can't attribute any receipt. (2) **`actor_id`**: §6.1 says
identity is "stamped from the channel, never read from the payload", yet the record carries it. (3) **`apply_us`**:
not a tick, so by the sentence the worker sends it, and `boundaries.md` §7 says `StepOutput` carries intents "(with
`apply_us`)"; who chooses it and its check are unstated. (4) **`params`** in §6.2 is "the typed canonical form after
stage 1", which a worker can't produce (stage 1 runs in the host). (5) **`schema_version`**: which record version
the worker must send under codec v1. (6) A stage-1-refused intent whose `seq` is itself malformed "gets its refusal
receipt" (§6.6, ATR-S3), keyed by a seq it doesn't have. Fix (unverified): a field list for the intent in
`step_output` and `thought_output` (kind, seq, raw params, target, invocation), with seq's minter and rise rule, and
which record fields the host stamps.

**W-B5. §6.6 codec table: the top-level field names close, the values inside them don't.** The brief's job is that
"no later part adds a field". These fields have no shape at any owner: `step_output.requests` (a thought request's
fields; how it joins the `thought_id` the host mints, see W-S2), `writes` (a memory write's fields, its provenance set
of `(actor, session, index)`, §6.6 "Memory provenance"), `retrievals` (trace ids, the modelled stamp), `checks`
(thread names, per-door counts, value bites: keys and types), `speak` and `speech` (text only, or chunks with
stamps?), `resume.reply`'s variants (how `complete(text)`, `cancelled(prefix)`, `truncated(prefix, reason)` are tagged
in JSON, and `reason`'s vocabulary, `inference_placement.md` §2.6 or another), `thought_id` (the host's `(tick, actor,
n)`, `boundaries.md` §6.1: a triple, a string, an integer?), `ack.purged` (record ids of what type), `hello.pymaxim`
and `threads` (a multiset in JSON), `load`'s "function envelopes", and the framing itself (length prefix width, byte
order, the per-kind byte ceilings "sized before allocation" checks). Failure: parts 2, 3 and 8 each pick shapes; the
golden fixtures part 2 commits then fix them by accident, and a later part needing provenance or a door count adds a
nested key and has to bump `codec_version`, the case this part exists to prevent. Fix (unverified): one nested schema
per value at §6.6 (or a linked owner per value), each with its version rule.

## SHOULD-FIX

**W-S1. §6.6 `error`: "`code`, from the codec's closed vocabulary" names a vocabulary that exists nowhere,** and what
the host does on receiving `error` is unstated. The worker is told to refuse things (a `bindings_digest` mismatch,
`sem_stimuli.md` §3.2; a `BoundFrame` whose `tick` doesn't rise or `npc_key` differs, §4.2; an unknown
`BoundFrame.schema_version`), and the host refuses `hello` values (a `hash_probe` mismatch) but nothing says what a
`pymaxim` or roster-seal mismatch in `hello` does. Failure: a binding mismatch at spawn could be logged as
`agent_failed(protocol)`, `(build)` or `(crashed)`, depending on who writes the handler; the closed reasons in
`lines.py::FAILURE_REASONS` are digest members (O221 R3), so the choice moves digests. Fix (unverified): list the codes
and map each, and each refused `hello` value, to one `agent_failed` reason.

**W-S2. §6.6 codec: no correlation rule.** No frame has a sequence or reply id; `ack.of` names a kind, not a request.
That is safe only if the channel is strictly one request outstanding, reply before the next send, and that is never
stated (only that calls "run serialised in its worker", §6.3). Unstated pairs: `consolidate` and `shutdown`'s replies
(is `shutdown` acked, and is the EOF after it `crashed`, §4.3's rule?); which of `pending`/`thought_output` answers
`resume`. And `step_output.requests` is a list with no ids while the host mints each `thought_id` as `(tick, actor,
n)`: whether `n` is the request's list index is unsaid, so with two requests in one step the worker can't tell which
thought a `resume(thought_id, null)` starts. Fix (unverified): a pairing table (each to-worker kind, its one reply
kind) plus "one outstanding frame per channel", and `n` = index in `requests`.

**W-S3. `sem_stimuli.md` §4.2 `BoundFrame.receipts` and §6.6 `settle.receipts`: one receipt, two delivery paths, no
rule between them.** §6.2 says a receipt arrives "in the first delivery after the merge"; the step frame carries
"every receipt since the last delivery"; `settle` carries `receipts` too, and §6.4 says each is credited exactly once,
through `settle`. Nothing says whether a receipt goes in both, which comes first, or which one the agent books.
Failure: the double treats the frame's copy as a percept and `settle`'s as credit, while real Maxim's bridge, seeing a
tool outcome twice, books twice; the "credited exactly once" test can pass on the double and fail on Maxim.

**W-S4. §6.6 `step_output.speak` and the `writes`/`retrievals` split don't agree with their own text.** `boundaries.md`
§6.1 and `npcs_and_sem.md` §5.2: an NPC speaks "only through a thought", yet `step_output` has a `speak` field
(`thought_output` calls it `speech`). If it is the P0 filler path, fillers are `floor_event` host records with an empty
proposition (§5.1, BD-6), not speech. Separately, `thought_output` carries `retrievals` apart from `writes`, `step_output`
has no `retrievals`, and `settle` carries only `writes`, yet "a recall returns a `retrieval` write ... applied at
`settle`" (BF3-6). Either retrievals are writes (drop the field) or `settle` lacks one.

**W-S5. `sim_core.md` §14 "Versions": log v3's change list is incomplete and partly wrong against the code.** (1)
`root_id` and `segment` are already v1 header fields (`intent_log.py:154–155`), so they aren't v3's. (2) v3 must say
what a migrated v2 `join` gets for the new `lanes` (absent, `[]` or null; `lines.py`'s `Join` has no such field). (3)
`boundaries.md` §6.3 adds `unicodedata.unidata_version` to the environment, a closed schema (`intent_log.py:81–95`)
with no such field, and no version line names the change. (4) `boundaries.md` §6.2 now accepts a non-null
`invocation` that passes the pid check where the record (`intents.py:185–216`, record v0) refuses every non-null; that
is a record-format change with no record `schema_version` bump stated. (5) The pid check is stateful (the channel's
`npc_key`, the host's `session_id`, a rising seq) but `not_a_pid` is a record-level refusal; nothing says how the log
reader re-derives that state on replay, or whether it re-checks at all.

**W-S6. `sim_core.md` §14 per-NPC lanes against §14's own first bullet.** The existing text: a published line's
`lanes` hashes "every chain in header order", and `lane_chains` names "exactly the header's lanes". The new text adds
lanes declared on `join` lines and covered "from the join's tick". Both sentences stand; a reader must break one.
Unstated: where join lanes sort among header lanes; what `leave` does to a lane; and a rejoin (new `actor_id`, same
`npc_key` per `boundaries.md` §6.2) names a lane identically, so one log holds two lanes of one name, or one chain
spanning two bodies.

**W-S7. `npcs_and_sem.md` §5.2 arrival record: `addressed` reads a field no format sends.** It comes "from the world's
named listener (O199)", but O199 is slice 2's spike (`say` names its listener); no design's `speak` record,
`step_output.speak` or `thought_output.speech` carries a listener, and `addressed`'s type (bool, or a name) isn't
stated against Maxim's signature. Failure: the worker builds `addressed` from nothing, the inference lesson 79 forbids.

**W-S8. `sem_stimuli.md` §4.2 `StimulusEvent.caused_by` keys by pid while receipts now key by seq.** Events carry "the
NPC's own pid or null"; `tile_and_client.md` §3.1 says `cause` is `(actor_id, seq)` and the adapter maps it to the pid.
With real Maxim's pid null until G17, every event its own act causes arrives with `caused_by` null, so §6.6's staleness
rule ("a non-self-caused event on a tracked right") treats the NPC's own act as foreign and stales its own reply, once
events have a producer. One join key for both, or say events carry the seq too.

**W-S9. `boundaries.md` §6.1 `record.kinds` and §6.2's ordering key against §6.6's logged records.** §6.6 logs
`model_door_refused(npc, door)` ("The model has more doors"); it isn't in the closed `record.kinds`. The restart "host
control record" has no kind either (W-B3). `kind_rank` (§6.2) assigns no rank to `floor_event`, `reply_landed`,
`thought_cancelled`, `thought_failed` or `speak`, so their key isn't defined. The README's ledger says Exec S3 ("record
kinds not in the log") is folded into `sim_core.md` §14; §14 holds no record kinds. Status for Exec S3 and DB-S2, from
the tree: **open**.

## NIT

**W-N1.** `sim_core.md` §14: "`sha256/c14n-1` over `{root_id, segment, npc_key}`" reads as a set; name the mapping's
keys and types (segment an integer), and say "the hex after the scheme prefix".

**W-N2.** §6.6 deleted "message kinds are closed per direction"; the table's Direction column implies it, but the
violation list ("an unknown kind, field or version") doesn't cover a known kind sent the wrong way (a worker sending
`load`). Name it.

**W-N3.** §6.6 `purge(source_actor, source_session)`: `source_session` is a client session for a guest and something
else for an NPC source; it isn't the pid's `session_id`. Say which id space.

**W-N4.** `step.now_tick` and `BoundFrame.tick` both carry the tick; no rule for their disagreeing.

**W-N5.** `sem_stimuli.md` §6.2 adds `superseded` and `agent_down` to the receipt kinds while saying kind additions
are receipt-vocabulary bumps; say they are v1's (no receipt has shipped), and where an undelivered `agent_down` is
recorded (the bound lane, the log, or neither).

## Fold-ledger statuses for this lens (reviewer-set, from the tree)

| Finding | Status |
|---|---|
| ATR-S9 step frame | fixed at the field level; its encoding is W-B1 (open) |
| ATR-N2 `hello` | fixed as a kind; its refusal rules W-S1 (open) |
| ATR-S6 `purge` fields | fixed; W-N3 |
| Exec S2 header's save location | fixed |
| Exec N4 `think(thought_id, …)` | fixed; `thought_id`'s form W-B5 (open) |
| Exec S3, DB-S2 record kinds | open (W-S9) |
| pid shape and null | fixed as text; its scope across restarts W-B3 (open) |
| Receipt key `(actor_id, seq)` | fixed as a ruling; seq's minter W-B4 (open) |
| `BoundFrame` retention | fixed (`sem_stimuli.md` §4.2) |
| Intent log's agent fields | open (W-B3, W-S5, W-S6) |
