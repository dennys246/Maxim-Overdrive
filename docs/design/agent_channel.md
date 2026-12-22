# The agent channel: the host and its NPC workers (design, v1, 2026-12-19)

**Status:** split out of `npcs_and_sem.md` §6.6 by agent line part 0 (O241), whose review is
`reviews/agents_design/`; that round's finding ids (Exec, Arch, Wire, TB3, ATR, DET) are cited where they bound a
rule. The `codec.kinds` marker part 0's brief looked for in `npcs_and_sem.md` is here (§6).

**What it owns** (one owner per contract, B36): the channel's modules, the worker process and its environment,
framing and encodings, the codec's kinds and their fields, its error codes, the pid check, what is a value refusal and
what a protocol violation, how a hung or dead worker ends, and the channel's tests. What an agent does with what it
receives (the barrier, propose-receipt-settle, thoughts and their phases) is `npcs_and_sem.md` §6's; the log records
the channel writes are `boundaries.md` §6.2's; the identity fields (`session_id`, the run seed, `PYTHONHASHSEED`)
are `boundaries.md` §6.3's; what a worker may import is `boundaries.md` §8.1's.

## 1. Modules

`simcore.host.agent_channel` is the host side and the gate: nothing from Maxim reaches the host in process
(`boundaries.md` §5.2). `simcore.host.agent_worker` is the worker's entry, a gate too: its rows are its argv (`--fd`, `--limits`)
and every frame it receives, decoded through `agent_channel`'s codec. It is the module that joins
`maxim-through-adapters`' `allowed_importers` (`boundaries.md` §8.1). Both sit in the host layer, outside the sealed set
(`boundaries.md` §3).

## 2. The process (Exec B1, TB3-B1)

`subprocess.Popen([sys.executable, "-s", "-P", "-m", "simcore.host.agent_worker", "--fd", <n>, "--limits",
<nofile>,<fsize>,<as>], env=<allowlist>,
cwd=<agent home>, stdin=DEVNULL, stdout=DEVNULL, stderr=PIPE, close_fds=True, pass_fds=(<n>,),
start_new_session=True)` over a `socket.socketpair()`; `--limits` carries `data/agents/worker.yaml`'s rlimits
(O254). The host closes its child end at once and reaps within bounds, killing its process group if it hangs or its
stderr outlives it (ATR-N1). The pump drains stderr into a 64 KiB ring per agent, oldest bytes dropped, never
written to disk, cleared by a purge.

- Never `-I`: it implies `-E`, which ignores `PYTHONHASHSEED` (ATR-B1). `-s -P` keeps the agent home, which the
  model can write, off `sys.path`.
- Never `multiprocessing`: its `Connection.recv()` unpickles. The scans ban `multiprocessing`, `pickle`, `marshal`
  and `shelve` in `simcore.host` and `simcore.adapters`.

## 3. The environment is an allowlist, not a scrub

`PYTHONHASHSEED` (`boundaries.md` §6.3's agent fields); `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
`MKL_NUM_THREADS` = 1; `LANG=C.UTF-8`; a minimal `PATH`; and `HOME`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`,
`XDG_DATA_HOME`, `TMPDIR` and `HF_HOME`, each under the agent home, since an unset `HOME` falls back to the real one
(ATR-B2). No keys, no `MAXIM_*`, and no `TZ`: the worker keeps the machine's zone, so OD-A20's divergence shows in
shipped play (`npcs_and_sem.md` §12.2).

Before importing Maxim the worker sets **hard** limits (soft equal to hard, so it can't raise them): `RLIMIT_NOFILE`,
`RLIMIT_FSIZE` above the home budget, and `RLIMIT_AS` where the OS allows it (macOS refuses it:
`known_gaps/real-npcs-run-on-macos-and-linux-only.md`). It engages Maxim's offline latch before it processes its
first frame.

## 4. Framing and encodings

A 4-byte big-endian length, then that many bytes of one strict-JSON object (`boundaries.md` §9.1: integers only, no
repeated keys), its length checked against the largest kind's ceiling before allocation and against its own kind's once
decoded.

- A float64 crosses as its IEEE-754 bits in 16 lowercase hex; bytes as padded base64 (RFC 4648 §4); a digest as its
  `sha256/…:<hex>` string, a `BoundFrame`'s digests included; a dataclass as an object keyed by its field names.
- A thought id is `[tick, actor_id, n]`, `n` its request's index in `requests`; a request id is `[thought_id,
  cycle]`, ordering the cache's occurrences (`inference_placement.md` §4.2).
- Every frame carries `codec_version` (1), `kind` and `actor_id`.

## 5. Pairing and order

**One message outstanding per worker,** each answered by its reply kind in §6 or by `error`. A frame answering
nothing or a kind sent the wrong way is a protocol violation. EOF, a broken pipe or a reset connection before
shutdown is acknowledged ends the agent as `crashed`, found after every whole frame already received is read. Within
tick T's step 5 (`sem_stimuli.md` §4.1), each agent's messages go in §6's order column; workers run concurrently and
only their replies merge in actor order.

## 6. The kinds

<!-- contract: codec.kinds: load hello step step_output resume pending thought_output settle consolidate save purge shutdown ack error | not: -->
| Kind | Direction, reply | Fields (each closed; a change bumps `codec_version`) |
|---|---|---|
| `load` | to worker, first on every spawn; `hello` | `npc_key`; `session_id`; `run_seed` (`boundaries.md` §6.3, below 2⁵³); `next_seq`; `envelopes` (`inference_placement.md` §2.1's, by function); `registry_digest`, `bindings_digest`; `snapshot` (the home snapshot's digest, or null fresh); `bodies` (`[{thought_id, body}]` from the `ack` that took `snapshot`); `purges` (`[{source_actor, source_session}]` logged after the snapshot, applied before `hello`) |
| `hello` | to host | `pymaxim`; `seal` (the roster's digest); `hash_probe` (the hash of a fixed string, equal to a reference child's spawned once per lineage under its seed); `threads` (`[[name, count]]`, the baseline) |
| `step` | to worker, 4th at T; `step_output` | `now_tick` (equal to `frame.tick`), `dt_ticks`, `next_seq`, `frame` (the actor's own `BoundFrame`, never the world; ATR-S9), `heard` (arrivals, `npcs_and_sem.md` §5.2) |
| `step_output` | to host | `intents`, `requests` (`[{kind, trigger}]`: the thought kind and the input it answers, §7), `writes`, `checks` |
| `resume` | to worker, 3rd, per reply landing at T, by thought id; `pending` or `thought_output` | `thought_id`, `next_seq`, `reply`: null to start, `{complete: text}`, `{cancelled: {prefix}}` or `{truncated: {prefix, reason}}` (`inference_placement.md` §2.6's reasons) |
| `pending` | to host | `thought_id`, `cycle`, `request` (`inference_placement.md` §2.1's canonical request), `checks` |
| `thought_output` | to host | `thought_id`, `outcome` (`done` or `abandoned`), `intents`, `writes`, `checks` |
| `settle` | to worker, 2nd, the receipts merged since its last; `ack` | `receipts` (`[[seq, pid, kind]]`, `sem_stimuli.md` §6.2), `writes` (gated, canonical order) |
| `consolidate` | to worker, 4th, asleep, in place of `step`; `ack` | `units` (this tick's, `npcs_and_sem.md` §6.1) |
| `save` | to worker, 5th, if commanded at T (a save any worker fails is refused whole); `ack` | none: the home is snapshotted atomically (write, then rename) |
| `purge` | to worker, 1st, if commanded at T; `ack` | `source_actor`, `source_session` |
| `shutdown` | to worker; `ack`, then EOF | none |
| `ack` | to host | `of`; for `save` and `purge`, `snapshot` and `bodies` (each within its cap: an over-cap body ends its thought as `npcs_and_sem.md` §4.7's budget failure and is left out, so a guest never blocks a save); for `purge`, `purged` (`{store: count}`); `checks` |
| `error` | to host, in place of a reply | `code` |

## 7. Nested values

- **An intent** is `{kind, params, target, apply_us, pid}`, the fields of `boundaries.md` §6.2's record a worker may
  set: its params raw, as a client's (`tile_and_client.md` §3.2), made canonical at stage 1, and its pid (§9). The
  host stamps the rest, its seq being `next_seq` plus the intent's index across the reply, so a reply of n intents
  advances the counter by n.
- **A write** is `{store, payload, provenance}`: `store` a Maxim store's name, `payload` base64 within the write budget
  (its schema is OD-A18's; the host never decodes it), `provenance` a list of the `speaker`s (below) it draws on. A
  recall is a write to its store.
- **A request's `trigger`** is `{tick, source, index}`: the delivery tick, `heard`, `receipts` or `frame`, and the
  item's index there (0 for `frame`). One naming nothing the host delivered is a protocol violation, so the per-input budget (`npcs_and_sem.md` §4.7) counts real inputs.
- **An arrival** is `{tick, offset_us, speaker, text, addressed}`, stamped by the host: `speaker` is the speech
  record's `[actor_id, session_id, seq]` (`boundaries.md` §6.2, §6.3), provenance only, never rendered into a prompt
  or memory text; `addressed` is a boolean, false until a speech record names a listener (OD-C24). The speaker's
  class stays in the host (`npcs_and_sem.md` §5.2).
- **A purge** also drops every held write whose provenance names its source before the next `settle`, and O26's
  reach includes every stored save, so neither an older save nor a restart brings the words back.
- **`checks`** is `{threads: [[name, count]], doors: {door: count}, bites: count}`, names ASCII of at most 64 bytes, as
  are a write's and `purged`'s store names. `hello` and `checks` are self-attested: they detect drift,
  not compromise.

## 8. Error codes

<!-- contract: codec.errors: bad_frame wrong_kind version frame_order bindings_mismatch registry_mismatch snapshot_unreadable body_unknown | not: BoundFrame npc_key protocol build hello pymaxim seal hash_probe sem_stimuli.md -->
The host checks every `BoundFrame` before sending it (its tick rises, its `npc_key` is the channel's) and stops loudly
if its own frame fails, as on a non-finite core value (`sem_stimuli.md` §4.3); so it never sends one a worker may call
out of order. `bad_frame`, `wrong_kind`, `version` and `frame_order` end the agent as `protocol`; `bindings_mismatch`,
`registry_mismatch`, `snapshot_unreadable`, `body_unknown` as `build`, as does a `hello` whose `pymaxim`, `seal` or `hash_probe` differs from the host's. A code is
the worker's word alone.

## 9. The pid

The pid is Maxim's frozen `PhysicalEventId` (`agent_id`, `session_id`, `seq`; join form
`"{agent_id}:{session_id}:{seq}"`, `docs/plans/autonomic_layer.md:325-335` at Maxim `c4d5e637f`), or null. No release
mints one (`EventSequencer` is G17's), so real Maxim sends null; the double mints one (`npcs_and_sem.md` §6.4).

A non-null pid must be at most 128 bytes, its `agent_id` the channel's `npc_key`, its `session_id` the host's for this
life, and its `seq` ASCII digits with no sign or leading zero, below 2⁵³, rising within the life (the pid's seq, not `boundaries.md` §6.2's record seq); else it is a protocol
violation. Until OD-A7 makes Maxim's agent id the `npc_key` (`npcs_and_sem.md` §3.4), a real pid fails, so G17's pids
wait on OD-A7. The host copies a pid, never mints one. Receipts and events join their intent by `(actor_id, record seq)`.

## 10. Untrusted input, and what is fatal

**Everything from the worker is untrusted input.** Stage 1 (`simcore.core.intents`, the guest-text gate, the
memory-write gate) runs in the host on decoded values; an `Entity` target arrives as a stable id, re-checked there.
Continuation bodies are bytes the host stores and returns, never decodes.

**What a guest can steer is never fatal (ATR-S3).** An outcome a guest can reach through content or length is a value
refusal and the agent lives:
- an intent stage 1 refuses gets its receipt;
- a refused speech chunk ends the reply as `truncated`;
- a write over its budget, or past the home's cap until consolidation frees room, is refused and counted;
- a model door returns its refusal value, never raising into Maxim;
- a `pending` past its kind's cycle cap, or whose request exceeds its function's envelope (`inference_placement.md`
  §2.1), ends its thought as §4.7's budget failure (`npcs_and_sem.md`);
- a frame's ceiling is at least the sum of its fields' value budgets, so in-budget values never meet it.

Speech is the host-delivered text alone, so no worker reply can contradict it.

**Protocol violations** are what only a broken or hostile worker sends: framing, an unknown kind, field or version, a
frame answering nothing, the wrong actor, a frame over its kind's ceiling, a pid
failing §9's check, a reply contradicting the host header (beyond the caps above, which are refusals), or a thread or bite mismatch (`sem_stimuli.md` §4.4). They
end the agent as `agent_failed(protocol)`.

## 11. A hung or dead worker never freezes the world (Arch S6, TB3-S10, DET-S4)

<!-- contract: agent_failed.reasons: hung crashed protocol build | not: `agent_failed(npc, reason)` agent_ready data/agents/thought_budget.yaml sem_stimuli.md agent_down boundaries.md hello thought_cancelled npcs_and_sem.md -->
A worker that doesn't answer within its kind's ceiling (`data/agents/thought_budget.yaml`), exits, or commits a protocol
violation is killed. The host logs `agent_failed(npc, reason)` (closed and append-only: `hung`, `crashed`, `protocol`, or `build` for a refused
build or binding table, `sem_stimuli.md` §3.2), treats the NPC as parked and inert (its body halts; tissue goes on),
cancels its thinking-lane requests, logs each open thought `thought_cancelled`, so a restart resumes none, settles its
unlogged intents as `agent_down`, and flags the run tier 3. Restarts per NPC are capped by `data/agents/thought_budget.yaml`; past the cap the NPC stays inert. A restart spawns a
fresh worker on the last snapshot (never
the live, possibly torn home; ATR-S8), as a new life (`boundaries.md` §6.3). Every spawn, a join's, a restore's or a
restart's, is logged `agent_ready` once `hello` passes (`sem_stimuli.md` §4.5). A restart loses what the NPC lived since
that snapshot (`npcs_and_sem.md` §12.2).

## 12. A container, not a sandbox (TB3-S6, TB3-S7)

- The worker runs as the user and can read what the user can, the per-install HMAC key guarding agent homes included,
  so it could forge a home a later load trusts (ATR-N7). It contains Maxim's default paths; a hostile process needs
  an OS sandbox (O30), which no platform has yet, so guest sessions with real NPCs are refused everywhere until it
  lands (roadmap Phase 4).
- **The host never latches itself (TBR-4):** it refuses to start with `MAXIM_OFFLINE` set. Who imports `maxim` is
  `boundaries.md` §8.1's; a test asserts `maxim` is absent from the host's `sys.modules`.

## 13. Partial sends and cost

- **A partial send is normal:** the remainder waits in a per-channel outbox; a reply merges only when whole, and one
  partial at its ceiling is discarded with the `hung` record.
- **Cost (Exec S4):** a round trip per park, 0.2–0.8 wall seconds per second at 20 NPCs × 200 ticks × 50–200 µs,
  budgeted in B5; only agents due this tick (`npcs_and_sem.md` §2.1) get one. Inlining agents would undo O13 (Arch
  N1).

## 14. Tests [now]

Golden frames for every kind and every refusal; a planted pickle frame refused unread; a frame from the wrong actor,
an unsolicited frame and EOF before `ack` each end the agent; the double runs behind this channel in a spawned worker,
so every [now] determinism test exercises the shipped path (DET-S3).
