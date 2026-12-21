# Agent line part 0, delta 1: Wire integrity lens (2026-12-19)

Read: `docs/code_review.md`; my `round1_wire.md`; `fold.md` and the README's "Round 1" and "Open owner questions";
`git diff 463191d0 c727f2c1 -- docs/`; `agent_channel.md` whole; outside the hunks, `boundaries.md` §5.3, §6.1–§6.3,
§7.1, §9.1, `sem_stimuli.md` §3.2, §4.1–§4.5, §5, §6.2, `sim_core.md` §14, `npcs_and_sem.md` §5.2, §6.4, §6.6,
`npc_inspector.md`, `inference_placement.md` §2.6; O241–O243. Code compared: `src/simcore/protocol/strict_json.py`
(`JSON_INT_MAX`), `src/simcore/core/digest.py`, `src/simcore/host/intent_log.py`. Ran
`.venv/bin/python scripts/lint_standards.py --base origin/main` (PASS, 0 findings) and `wc -w` (`agent_channel.md`
1,823 words). Every proposed fix below is **unverified** unless it says otherwise.

Counts, new findings: **2 BLOCKER, 6 SHOULD-FIX, 5 NIT**, all **contract** (none is mechanism-only). Round-1 findings:
14 fixed, 5 open (W-S1, W-S5, W-S7, W-N1, W-N5), all narrowed. No round-1 BLOCKER is open.

## Round-1 findings: status from the tree (reviewer-set, O25)

| Id | Status | Evidence |
|---|---|---|
| W-B1 | fixed | `agent_channel.md` §4: floats as 16-hex IEEE-754 bits, bytes as base64, digests as strings, strict JSON integers only. Two residues are new findings N-B1 (an integer above 2⁵³) and N-S5 (a `bytes`-typed digest) |
| W-B2 | fixed | §6 `load.bodies` `[{thought_id, body}]`; `ack.bodies` for `save` and `purge`; `npcs_and_sem.md` §6.6 continuation bullet agrees |
| W-B3 | fixed | `boundaries.md` §6.3: a restart opens no segment; `life` in the `session_id` derivation; `root_id` from the OS's random source, logged; O243. The fix rests on when `agent_ready` is logged, which is unstated for a first spawn and a restored one: N-B1's sibling, N-B2 |
| W-B4 | fixed | §7 "An intent" `{kind, params, target, apply_us, pid}`, params raw, host stamps the rest; `boundaries.md` §6.2 NPC seq from a host counter; §6 `next_seq` on `load`, `step`, `resume`; frame `actor_id` checked, not trusted (§4, §10) |
| W-B5 | fixed | §6 and §7 shape every top-level value: framing, `requests`, writes and provenance, arrivals, `checks`, `resume.reply` tags, thought and request ids, `ack.purged`, `hello.threads`. Three leaf types are still unstated (`requests[].trigger`, `checks.bites`, `arrival.speaker`/`addressed`); folded into N-S5 rather than kept open as a BLOCKER, since the containers are closed and a leaf type is a golden-fixture decision part 2 makes once |
| W-S1 | open | §8 lists the codes and maps each to `protocol` or `build`. A refused `hello` value (a `hash_probe`, `pymaxim` or `seal` mismatch) still maps to no `agent_failed` reason anywhere (`agent_channel.md` §6, §10, §11; grep for `hash_probe` finds only §6) |
| W-S2 | fixed | §5 one message outstanding, reply kind per row in §6, `n` the request's index (§4) |
| W-S3 | fixed | `sem_stimuli.md` §4.2 (`receipts`: "a percept, never credit") and §6.2 ("Credit comes from `settle`'s copy alone") |
| W-S4 | fixed | §6 `step_output` has no `speak`; §7 "A recall is a write"; `npcs_and_sem.md` §6.6 BF3-6 bullet. `boundaries.md` §7.1 still lists `speak` acts: N-S6 |
| W-S5 | open | (1) fixed: `root_id`/`segment` now owned by `boundaries.md` §6.3 and noted as header v1's. (2) fixed: `sim_core.md` §14 "`join`s get `lanes` `[]`". (4) fixed in `boundaries.md` §6.2 (record v2). (5) fixed: the log reader checks grammar only. **(3) open:** `boundaries.md` §6.3 adds `unicodedata.unidata_version` to the environment and `sim_core.md` §14's version list names no change for it; the author's claim says it "rides the agent fields' version, not stated", and that version itself has no number (§14: "the agent fields' version migrates its predecessor"). Record v2 is also absent from §14's list. Severity now NIT |
| W-S6 | fixed | `sim_core.md` §14 "Standing lanes: the header's, plus each per-NPC lane from its applied `join` to its `leave`", chains in name order, a lane's chain from zero at entry; `boundaries.md` §6.2 lane names `npc_key:events`, `npc_key:bound` |
| W-S7 | open | `agent_channel.md` §7 and `npcs_and_sem.md` §5.2 now say the host stamps `addressed`, so the worker no longer infers it. Still no format carries a listener for the host to stamp it from (no `speak` record field, no request field; O199 is slice 2's spike, not a field), and its type (bool or a name) is unstated |
| W-S8 | fixed | `sem_stimuli.md` §4.2 `caused_by` is `(actor_id, seq)` or null; `agent_channel.md` §9 last sentence. The receipt's own `caused_by` lost its meaning in the same edit: N-S1 |
| W-S9 | fixed | no new record kind (`model_door_refused` is a `checks` count, `npcs_and_sem.md` §6.6; a restart logs only `agent_ready`); `boundaries.md` §6.2 ranks speech 30 and the thought, floor and landing records 35. The key's remaining fields for rank 35 are unstated: N-S3 |
| W-N1 | open | `boundaries.md` §6.3 now says "first 32 hex digits after the prefix"; the mapping's key types (`segment`, `life` integers, `root_id` a string) are still unstated (author: left) |
| W-N2 | fixed | `agent_channel.md` §5 "a kind sent the wrong way" |
| W-N3 | fixed | `boundaries.md` §6.3 defines a player's session id as a memory source |
| W-N4 | fixed | §6 `step`: "`now_tick` (equal to `frame.tick`)" |
| W-N5 | open | author: cut for budget, no trigger given; `sem_stimuli.md` §6.2 still doesn't say the two kinds are v1's |

Round 1's fold-ledger rows for this lens: Exec S3 and DB-S2 (record kinds) now **fixed** (as W-S9); "Intent log's agent
fields" now **fixed** (W-B3, W-S6), apart from W-S5 (3).

## New findings

### BLOCKER

**N-B1. `agent_channel.md` §6 `load.run_seed` against §4 and `boundaries.md` §6.3, §9.1: the run seed can't cross
the codec.** Contract. §6.3 defines the run seed as "the integer of the first 32 [hex digits] over `{root_id}`": a
128-bit integer. §4 frames every message as strict JSON per §9.1, whose integers are pinned below 2⁵³
(`strict_json.py:31`, `JSON_INT_MAX = 2**53 - 1`, O59). Failure: the first `load` of the first NPC raises at encode or
is refused at decode, so no worker ever starts; or the builder truncates or stringifies it ad hoc, and the double and
the host disagree on the seed, so every [now] determinism test runs on a seed nobody specified. (The log header can
hold it: `digest.py` allows a 600-digit integer; the channel can't.) Fix (unverified): carry `run_seed` as its 32 hex
digits, a string, in `load`; or state the seed as the 32 hex digits and let `SeedSequence` take the integer worker-side.

**N-B2. `boundaries.md` §6.3 "life", `sem_stimuli.md` §4.5's table, `agent_channel.md` §11: whether `agent_ready` is
logged at a first spawn and at a restored spawn is unstated, and the `life` fix depends on it.** Contract. `life`
"counts earlier `agent_ready` lines for its actor in the segment". The only text that says an `agent_ready` is logged is
for a restart (§11, §4.5's restart row); §4.5's `join` row logs `join` only; the "not ready" row is ambiguous; a
restored segment's spawn logs nothing stated. (§4.4's thread baseline "taken at `agent_ready`" implies one per spawn,
but nothing says it.) Failure, restored case: a save is loaded, segment 1 opens, NPC A's worker spawns with `life` 0
and logs no `agent_ready`; A crashes; the restart counts zero earlier `agent_ready` lines and gets `life` 0 again, the
same `session_id`; its sequencer resumes from the snapshot's high-water seq (`npcs_and_sem.md` §6.6 "Replay ids"),
below pids already logged under that `session_id`, so W-B3's collision returns. The same holds at construction if
the first spawn logs none. Fix (unverified): "every spawn whose `hello` passes logs `agent_ready`, first spawn and
restored spawn included", in §11 (the channel's owner), and the `join` row of §4.5 says so.

### SHOULD-FIX

**N-S1. `sem_stimuli.md` §6.2 receipt `(seq, caused_by, kind)`, `agent_channel.md` §6 `settle.receipts`, against
`npcs_and_sem.md` §6.4: a receipt's `caused_by` no longer has a definition.** Contract. Before the fold,
`npcs_and_sem.md` §6.6 said each receipt and event an intent causes carries the pid "as `caused_by`". The fold deleted
that sentence and redefined an event's `caused_by` as `(actor_id, seq)` (§4.2), but §6.2 still cites "`caused_by`,
`npcs_and_sem.md` §6.6" for receipts, and §6.4 still says "a receipt of an intent sent with a pid carries it". So a
receipt's `caused_by` is either the pid (a join-form string or null) or `[actor_id, seq]`, the latter redundant with
the receipt's own `seq`. Failure: part 2's golden `settle` frames pick one; the double, which mints pids, reads the
other; GL3.B2's pid join (OD-EA16, "a receipt of an intent sent with a pid carries it") has no field if it was
`[actor_id, seq]`. Fix (unverified): name the receipt's middle field `pid` (copied, null when sent null) and say so in
§6.2, leaving `caused_by` to events.

**N-S2. `agent_channel.md` §11, §8 `body_unknown`, §6 `load.bodies`: what ends a thought that is open when its agent
fails is unstated.** Contract (which record and reason are logged). §11 cancels the thinking-lane requests and settles
unlogged intents as `agent_down`; it logs no `thought_cancelled` or `thought_failed` for the open thought, and
`inference_placement.md` §2.6's closed `thought_failed` reasons have none for a dead agent (`reloaded` is the nearest,
undefined for this). The host header still holds the thought. Failure: the restart loads the last snapshot, whose
`bodies` predate the thought; at its landing tick the host sends `resume(thought_id, …)`; the worker answers
`body_unknown`, which §8 maps to `agent_failed(build)`; the next restart does the same: a restart loop, and a thought
the log can't explain (`boundaries.md` §6.2: "the world never waits on a thought the log can't explain"). Fix
(unverified): §11 ends every open thought of a failed agent as a logged `thought_failed` with a named reason (an
existing one or a vocabulary addition at `inference_placement.md` §2.6), and `load.bodies` names only thoughts the host
header still holds.

**N-S3. `boundaries.md` §6.2 ordering key for rank 35 (and speech's 30): the key's `apply_us` and `seq` for host
records are unstated, so records tie.** Contract. The key is `(apply_tick, kind_rank, apply_us, actor_id, seq)`. Joins
and lifecycle lines get `0, actor_id, 0` and "one per kind, actor and tick at most", so they never tie. The thought,
floor and landing records (`thought_cancelled`, `thought_failed`, `floor_event`, `reply_landed`) have no such rule:
two thoughts of one NPC cancelled in one tick, or a `reply_landed` and a `floor_event` of one actor at one tick, share
`(T, 35, ?, actor, ?)`. Failure: "the log is written in that order, so a replay never sorts" leaves their order to
whatever the writer iterates, and a rerun that feeds `floor_event` and `reply_landed` (§6.3) may feed them in another
order than the recording. Fix (unverified): key host thought records by the thought id's `n` (and the floor record by
a per-actor per-tick index), stated beside the ranks.

**N-S4. `npcs_and_sem.md` §5.2 "Its receipt", `boundaries.md` §6.2 NPC seq, `agent_channel.md` §7: a speech record's
seq and its receipt reach the worker unexplained.** Contract. Speech is now "the host-delivered text alone" (§10), so
the host, not the worker, emits an NPC's `speak` record, and an NPC record's `seq` comes from the host's per-actor
counter. Nothing says whether a `speak` takes a seq from that counter (between the `next_seq` the host sent and the
next one), or whether its receipt is delivered to the worker in `settle`. Failure: if it takes a seq and its receipt
is delivered, the worker receives `[seq, …]` for a seq it never sent, which it can't map to any pid or intent ("which
the worker maps to the pid it sent", `npcs_and_sem.md` §6.6), and the double and real Maxim handle the orphan
differently; if it takes no seq, `(actor_id, seq)` doesn't name the speech record and its receipt has no key. Fix
(unverified): state that a `speak` takes the next counter value and its receipt is not sent to the worker (or is,
with a kind the worker can recognise), at §7 of the channel.

**N-S5. `agent_channel.md` §4, §6–§7 against `sem_stimuli.md` §4.2: how the frozen frame types cross is unstated, and
one rule contradicts their types.** Contract. `BoundFrame.registry_digest` and `bindings_digest` are typed `bytes`;
§4 says bytes cross as base64 and a digest as a `sha256/…:<hex>` string, so the same field has two encodings. Nor is
it said whether `BoundFrame` and `StimulusEvent` cross as objects keyed by field name or as arrays in field order
(`settle.receipts` is an array of arrays, so both styles are already in use), nor how `BoundFrame.value` (an array)
crosses (an array of 16-hex strings, presumably). Leaf types still unstated (W-B5's remainder):
`requests[].trigger` ("the input it answers": a seq, an arrival index, a tick?), `checks.threads` and `checks.bites`,
`arrival.speaker` (an `npc_key`, an actor id, a display name?) and `addressed`. Failure: part 2's goldens pin one
reading, the Godot-free double another, and a part that needs the other reading bumps `codec_version`, the outcome
part 0 exists to prevent. Fix (unverified): one sentence in §4 (dataclasses as objects keyed by field name; a digest
field is a digest string whatever its in-process type) and a type for each named leaf.

**N-S6. `boundaries.md` §7.1 "`StepOutput` is a frozen value: intents (with `apply_us`), `speak` acts, thought
requests, and memory writes" contradicts `agent_channel.md` §6 `step_output`.** Contract (the field set of a frozen
type). The codec dropped `speak` (W-S4); §7.1, outside the hunks, still lists it, and omits `checks`. Failure: the
`StepOutput` dataclass built from §7.1 has a `speak` field the codec can't carry and lacks one it does; the encoder
either drops data silently or the gate refuses every frame with it. Fix (unverified): §7.1 links to
`agent_channel.md` §6 instead of listing the fields.

### NIT

**N-N1. Stale pointers to `npcs_and_sem.md` §6.6 for content that moved to `agent_channel.md`** (one owner per
contract): `boundaries.md` §5.3's agent-homes row ("its working directory and environment as `npcs_and_sem.md` §6.6
sets them", now §2–§3); `boundaries.md` §6.1's host-records row (`agent_ready`, `agent_failed`, now §11);
`sem_stimuli.md` §4.5 ("The `agent_ready` and `agent_failed` records are `npcs_and_sem.md` §6.6's", while
`agent_channel.md` §1 says the records are `boundaries.md` §6.2's and §11 holds the reasons: three named owners);
`npc_inspector.md` ("a field of the codec's step output (`npcs_and_sem.md` §6.6 …)" and "§6.6's barrier budget"; its
§3 restart sentence is owner question 8); `inference_placement.md` §2.6 ("the `Reply` variants, as `npcs_and_sem.md`
§6.6 defines them", now `agent_channel.md` §6 `resume.reply`).

**N-N2. `sem_stimuli.md` §4.3 "The decoder refuses NaN, ±Infinity and `1e400`"** now describes JSON text that never
carries a float (§4's hex encoding). A 16-hex value can hold a NaN or infinity bit pattern, and no text says the
worker refuses one. Say that the worker refuses a non-finite decoded value.

**N-N3. `boundaries.md` §6.1** still calls `(tick, actor, n)` "a thought request id" and says "the thought request id is
a separate id space"; `agent_channel.md` §4 calls the triple the thought id and gives "request id" to
`[thought_id, cycle]`. One name per id.

**N-N4. Two counters named `seq`.** The record's `seq` (the host's counter, `boundaries.md` §6.2) and the pid's `seq`
(Maxim's `EventSequencer`, rising within the life, `agent_channel.md` §9; its high-water saved in the agent home,
`npcs_and_sem.md` §6.6) are different numbers. O243's "O44's high-water floor holds by construction" is true of the
first only; the pid's uniqueness rests on `life` (N-B2). Name them apart (e.g. "the record seq" and "the pid's seq").

**N-N5. `agent_channel.md` §5** "EOF before shutdown is acknowledged is a protocol violation (`crashed` for EOF)" reads
as two reasons for one event; say EOF is logged `crashed`.

## Open BLOCKERs

Round 1: none open. New: **N-B1** (run seed above 2⁵³ in `load`) and **N-B2** (`agent_ready` at first and restored
spawns, on which `life` rests); both are contract, each a one-sentence fold.

## Status check (2026-12-20)

HEAD `0b78789c`, read from the tree (`git diff c727f2c1 0b78789c -- docs/`); statuses only.

| Finding | Status | Evidence |
|---|---|---|
| N-B1 | fixed | `boundaries.md` §6.3: run seed its own input below 2⁵³; `agent_channel.md` §6 `load.run_seed` "below 2⁵³" |
| N-B2 | fixed | §6.3 and `agent_channel.md` §11: every spawn whose `hello` passes logs `agent_ready`; `sem_stimuli.md` §4.5 join row. (the "not ready" row's `agent_ready` only overcounts `life`) |
| N-S1 | fixed | `sem_stimuli.md` §6.2 receipt `(seq, pid, kind)`; `agent_channel.md` §6 `settle.receipts` `[[seq, pid, kind]]` |
| N-S2 | open | `agent_channel.md` §11 now logs a failed agent's open thoughts `thought_cancelled`, but `boundaries.md` §6.1's authority row allows `thought_cancelled` only "from world events in `cancel_on`" (`npcs_and_sem.md` §4.3's list has no agent failure): the fold's text contradicts the emitter rule |
| N-S3 | open | `boundaries.md` §6.2: rank 35 "ties break by thought id", but `floor_event(npc, kind, tick, cause)` (`npcs_and_sem.md` §6.6) carries no thought id, so two floor events, or a floor event and a `reply_landed`, of one actor in one tick still tie |
| N-S4 | fixed | `boundaries.md` §6.2: an NPC's `speak` takes the next seq; its receipt stays host-side |
| N-S5 | fixed | `agent_channel.md` §4: digests as strings, `BoundFrame`'s included; dataclasses keyed by field name; §7 types `trigger`, `checks`, `speaker`, `addressed` |
| N-S6 | open (NIT) | `boundaries.md` §7.1 drops `speak`, but still restates the field list rather than linking `agent_channel.md` §6, and omits `checks` |
| N-N1 | open | Fixed: §5.3 row, `sem_stimuli.md` §4.5, `npc_inspector.md`. The fold re-points `boundaries.md` §6.1's host-records row (`floor_event`, `reply_landed`) to `agent_channel.md` §11, which defines neither (`npcs_and_sem.md` §6.6 does); `inference_placement.md` §2.6 still cites `npcs_and_sem.md` §6.6 for `Reply` variants |
| N-N2 | fixed | `sem_stimuli.md` §4.3: the decoder refuses 16-hex bits encoding NaN or ±Infinity |
| N-N3 | open | `boundaries.md` §6.1 still says "thought request id" and "a separate id space" (author: left, DD-N6) |
| N-N4 | open | no change; two counters still both `seq` |
| N-N5 | fixed | `agent_channel.md` §5: EOF, broken pipe or reset before shutdown ends the agent `crashed` |
| W-S1 | fixed | `agent_channel.md` §8: a `hello` whose `pymaxim`, `seal` or `hash_probe` differs ends the agent as `build` |
| W-S5 | fixed | `sim_core.md` §14: v3 names the agent fields, record v2 and `unidata_version`, migrating v2 |
| W-S7 | fixed | `agent_channel.md` §7: `addressed` a boolean, false until a speech record names a listener (OD-C24) |
| W-N1 | fixed | `boundaries.md` §6.3: "(strings, then integers)"; `root_id` 32 lowercase hex |
| W-N5 | open | `sem_stimuli.md` §6.2 unchanged since delta 1; where an undelivered `agent_down` is recorded is still unstated (author: left) |

Counts: delta 1's 13 findings, 7 fixed, 6 open (N-S2, N-S3, N-S6, N-N1, N-N3, N-N4), none deferred or rejected; no
BLOCKER open. Round 1's five open rows: 4 fixed, 1 open (W-N5). N-S2 and N-N1 are open on defects the fold's own text
introduced.
