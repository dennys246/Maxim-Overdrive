# Round 1, Architecture lens: agent line part 0

**Lens:** Architecture: one owner per contract, layering, separation of concerns, band-aids, word budgets, and
contradictions with accepted text. **Date:** 2026-12-19. **Read:** the uncommitted tree on `phase1/agents-design`
against `origin/main` (`eff62f1a`): the diff to `npcs_and_sem.md`, `boundaries.md`, `sem_stimuli.md`, `sim_core.md`,
`checklists.md`, `roadmap.md` and `known_gaps/`, the README's claims, `reviews/npcs_v3_1/architecture_trust.md`,
`reviews/agents_audit/audit.md` §3, `contracts.md` and the O43/O45 records.

**Ran:** `scripts/lint_standards.py --base origin/main` printed `PASS (0 finding(s))`. Word counts against
`origin/main`: `npcs_and_sem.md` 15,803 → 15,801; `boundaries.md` 10,643 → 10,636; `sem_stimuli.md` 5,885 → 5,882;
`sim_core.md` 3,755 → 3,848 (+93); `checklists.md` 16,541 → 16,459; `roadmap.md` 15,958 → 16,031 (not a design). No
other design document changed. Fixes proposed below are **unverified** unless marked.

Counts: 3 BLOCKER, 7 SHOULD-FIX, 6 NIT.

## BLOCKER

### A-B1. The log's agent fields split two formats across two owners, and `sim_core.md` §14 now contradicts itself (`sim_core.md` §14 "The agent fields"; `boundaries.md` §6.2 "`join` and `leave` lines", §6.3)

`sim_core.md` §14 delegates "Record, header and key" to `boundaries.md` §6.2 and §6.3. Those sections own the
log's header and its `join` line. The fold puts two header fields (`root_id`, `segment`) and one new `join` field
(`lanes`, each `{name, key}`) in `sim_core.md` §14. `boundaries.md` §6.3 links to them, but §6.2 still lists a
`join`'s whole content ("the tick, id, `body_key`, archetype, spawn, the body instance inline … and the binding table
or null") with no `lanes` and no link. Two documents now state the `join` line's fields, and the one the format's
reader is pointed at is incomplete.

The new bullet also contradicts the bullet above it in the same section. That bullet says `lane_chains` names
"exactly the header's lanes", `lanes` hashes "every chain in header order", and chains start "from 32 zero bytes per
segment". The new bullet says tick lines' `lanes` and `lane_chains` "cover" per-NPC lanes "from the join's tick".
Per-NPC lanes are never in the header, since they arrive on `join` lines.

*Failure scenario:* part 4 builds the tick line from the first bullet, as written. A per-NPC lane that joins at tick
40 is absent from `lane_chains`, because it isn't a header lane. Or it is included, and then nothing says where its
chain starts (zero bytes at the join? at the segment?) or where it sorts among header lanes. Replay and recorder
disagree, and a reader of `boundaries.md` §6.2 writes a `join` decoder that refuses the `lanes` field as an unknown
key, since the gate contract closes key sets. This is the brief's central deliverable: "every format's whole field
set, stated at its one owner".

*Fix (unverified):* state the `join` line's `lanes` field in `boundaries.md` §6.2's `join` bullet. Leave
`sim_core.md` §14 owning the `session_id` derivation and the tick line's chain rule, rewritten so that it says how a
lane added by a `join` enters `lanes`, its sort position and its chain's start. If the brief's premise that §14 owns
"the log format" is wrong (it delegates record and header), say so to the owner rather than split the header.

### A-B2. The codec's "whole field set" has no carrier for three things the design needs, so a later part must add a field (`npcs_and_sem.md` §6.6 codec table, §5.2 arrival record; `sem_stimuli.md` §4.2)

The codec says "no later part adds a field", and that freeze is the brief's exit (item 2). Three flows have no
field:

1. **Heard speech.** §5.2 settles the arrival record (`text`, `source`, `origin`, `addressed`, and the speaker
   behind `origin`'s mapping), and the README lists it as settled. Nothing carries it to the worker. `step` carries
   `now_tick`, `dt_ticks` and `frame`. The `BoundFrame` carries `value`, `events` and `receipts`, and a
   `StimulusEvent` is `(tick, offset_us, kind, site_id, local_id, value, caused_by)`, with no text and no speaker.
   The provenance lower bound ("the percepts sent for it") has the same gap.
2. **The continuation body on load.** "The continuation body is bytes the host stores and returns", and `ack` (for
   `save`) carries `body`. But `load`'s fields (`npc_key`, `session_id`, envelopes, two digests, `snapshot`) have
   none to return it. Resume equivalence across save and load (DET-S5, a [now] test) then has no wire path.
3. **`error`'s code** is "from the codec's closed vocabulary", which has no members anywhere in the tree.

*Failure scenario:* part 3 freezes the codec at version 1 with goldens. Phase 4's first conversation, or part 11's
restore, has to add a `step` field, a new kind or a `load` field. That is the "later part adds a field" the brief
forbids, and it bumps `codec_version` after the goldens are frozen.

*Fix (unverified):* name the carrier for each (a `step` field or kind for arrivals, `load.body`, and the `error`
vocabulary under a `contract:` marker), or record each as an owner-accepted exception to the freeze.

### A-B3. Exec S5 (the channel has no module, and the sealed set bans what it needs) is a contract, but it was left to part 2 (`boundaries.md` §3 "A second sealed set", §5.2, §5.3 worker-channel row, §8.1; `npcs_and_sem.md` §1, §6.6)

`boundaries.md` §3 and `npcs_and_sem.md` §1 (accepted, O204) put "`engine.adapters.agents` minus one named host-only
module (wall timeouts)" under the core's banned list: `os`, `sys`, `io`, `json`, `pathlib` and `time`. `boundaries.md`
§8.1 puts "the worker process … agent-state save" in that same package. The fold now spells out what that code does:
`subprocess.Popen`, `socket.socketpair()`, length-prefixed JSON frames, `RLIMIT_*` from the worker, a stderr file,
and an atomic write-then-rename snapshot. The §5.3 "worker channel" row still names a contract but no gate module,
unlike every neighbouring row, and §5.2 allows a transport receive only in a registered gate module. The README files
Exec S5 as "left to part 2".

Which modules are sealed, and which module is the registered gate, is contract. The import contracts, the AST scan,
the gate registry and `maxim-through-adapters`' `allowed_importers` all depend on it. That makes it neither a
mechanism nor a test (CLAUDE.md, "A design document holds the contract"; "contract blockers fold").

*Failure scenario:* exactly Exec S5's. Part 2 puts the spawner in `adapters/agents/`, the scan goes red, and the
"fix" widens the one exemption. Or the codec goes outside the registry and escapes 100% branch coverage. Part 3 then
inherits whichever was chosen.

*Fix (unverified):* name the host-side channel module and the worker entry module, give each its layer, register the
decoder in §5.2/§5.3, and list both as named exemptions from the second sealed set, in `boundaries.md` §3 (one owner;
`npcs_and_sem.md` §1 links).

## SHOULD-FIX

### A-S1. Budget breaches now have three contradictory outcomes, and one makes NPC death guest-triggerable again (`npcs_and_sem.md` §4.7 vs §6.6 "A protocol violation ends the agent", `agent_failed.reasons`)

§4.7 says "Exceeding **any** cap ends the thought as `thought_failed(reason=budget)`", and it lists memory-write
bytes, continuation-body bytes and agent-home bytes. §6.6 says a byte budget breach is `agent_failed(protocol)` (the
NPC is killed), and a "write over budget" is a value refusal that gets a receipt or `thought_failed(validation)`.

*Failure scenario:* ATR-S10's own scenario. A long guest conversation grows the transcript in the continuation body
past its byte budget, and under §6.6 the NPC is killed and inert until a restart. A guest can repeat this, which is
ATR-S3's "switch an NPC off by talking to it", reintroduced by the S10 fold. Under §4.7 the same breach is a thought
failure. Part 3's error mapping and part 9's tests will pick different sections.

§6.6's "where it and an earlier section differ, it wins" is what lets this stand. It is a precedence rule standing in
for one owner, so a contradiction it settles never shows in the text. *Fix (unverified):* choose one outcome per cap,
stated once, and cut the precedence sentence once the earlier sections are re-pointed (DB-S10 claims they are; this
one isn't).

### A-S2. `model_door_refused(npc, door)` is a new log record kind outside the record vocabulary (`npcs_and_sem.md` §6.6 "The model has more doors"; `boundaries.md` §6.1 `record.kinds`)

§6.6 newly says each sentinel call is "logged as `model_door_refused(npc, door)`". The `record.kinds` marker
(`intent speak control thought_cancelled thought_failed join leave agent_ready agent_failed floor_event reply_landed`)
doesn't hold it, and neither do the log's v3 agent fields. *Failure scenario:* part 3 emits it, and the log reader,
which closes kinds, refuses the log. Or it isn't logged, and §6.6's claim is false. The lint can't see this, because
the mention is under the restatement threshold. *Fix (unverified):* add it to `boundaries.md` §6.1, or make it a
`checks` counter that isn't logged.

### A-S3. `step_output`'s intent field set is defined by subtraction, and its `seq` has no rule for NPCs (`npcs_and_sem.md` §6.6 codec; `boundaries.md` §6.2, §7.1; `sem_stimuli.md` §6.2)

An intent in `step_output` is "`boundaries.md` §6.2's record less the ticks the host stamps, with its `pid`".
Nothing says which ticks those are. `boundaries.md` §7.1 says `StepOutput` intents carry `apply_us`, and
`npcs_and_sem.md` §9 says agent events carry an integer `apply_us`, while the client row refuses `apply_us` and §7.3
strips it from cognition. The receipt key is now `(actor_id, seq)`, "never the pid", but "the record's `seq` is the
client message's" (§6.2), and no rule says who assigns an NPC's `seq` or that it rises.

*Failure scenario:* after `agent_failed` and a restart from the last snapshot, the worker's own counter reissues seqs
already logged after the snapshot. Two records in one lineage share `(actor_id, seq)`. Receipts keyed on it collide,
and the ordering key `(…, actor_id, seq)` can tie. The pid survives restarts only because O45 put the segment into
`session_id`, and `seq` has no such guard. *Fix (unverified):* list the `step_output` intent's fields explicitly, and
state `seq`'s source for NPCs (host-stamped, or worker-owned and rising across segments, checked).

### A-S4. Receipts reach the worker twice, with no rule between the two paths (`sem_stimuli.md` §4.2 `BoundFrame.receipts`, §6.2; `npcs_and_sem.md` §6.6 `settle.receipts`, §6.4)

`BoundFrame.receipts` carries "every receipt since the last delivery", and `settle` also carries `receipts`. §6.4
says each receipt is "credited exactly once, through `settle`". Nothing says whether the two are the same set,
whether the frame's copy may reach Maxim's tool path, or which one the worker treats as the pid's terminal outcome.
*Failure scenario:* the worker publishes the frame's receipt as a percept and also books it on `settle`, so it is
double-credited. Or part 9 delivers only one of them and the other side's test is vacuous. *Fix (unverified):* say in
`sem_stimuli.md` §6.2 (the owner) which path carries credit and what the other one is for.

### A-S5. §6.4 contradicts the receipt key it now links to (`npcs_and_sem.md` §6.4 "Every minted pid settles exactly once")

§6.4 still says "no receipt arrives without a minted pid". The fold makes receipts keyed by `(actor_id, seq)`, with
`caused_by` null for real Maxim until G17, so every real-Maxim receipt arrives without one. *Failure scenario:* part
9 writes the invariant test as worded, and it is red for every real-Maxim intent, or it gets scoped silently. *Fix
(unverified):* scope the clause to minted pids.

### A-S6. Stale pointers to the moved `session_id` owner (`roadmap.md` Phase 4 "Save format v1"; decision records O43, O45)

`roadmap.md` line 460 still reads "`session_id` is `npcs_and_sem.md` §6.6's (O43, O45)", and the line is inside a
Phase 4 list this part touched. O43's and O45's `owner_section` still name `npcs_and_sem.md` §6.6, but the derivation
now lives in `sim_core.md` §14. *Failure scenario:* save v1's author follows the roadmap to §6.6 and finds only a link.
The decision index tells a reviewer the wrong owner. *Fix:* re-point the roadmap line in this branch, and give the
records' `owner_section` to the owner, since `decisions/` isn't in the brief's file list.

### A-S7. `sim_core.md` grew by 93 words (O22), and the README asks the owner to accept it instead of cutting (`sim_core.md` §14)

O22: "an existing design document doesn't grow … cut or move text rather than raise a limit". The README's open
question 2 asks for an exception. This is not silent, which is good, but the rule offers no exception path, and the
text is cuttable: A-B1's fix moves the `join` field to `boundaries.md` (which shrank by 7), and the derivation
sentence can lose its rationale clause. *Failure scenario:* the owner accepts, and the next design session cites it
as precedent. *Fix:* cut to ≤ 3,755 words in this branch.

## NIT

- **A-N1** (`boundaries.md` §5.3, §7, §8.1; `npcs_and_sem.md` §6.2, §6.6): module names are now mixed. Folded text
  says `simcore.core.intents`, `simcore.core.text.player_text`, `simcore.adapters.agents` and
  `simcore.protocol.encoding`. Unchanged rows beside them say `engine.text.player_text`, `engine.adapters.agents`
  and `engine.host` (the guest-text row is the gate §6.6 points to). `npcs_and_sem.md` itself uses both names for one
  package (line 57 and line 626). §2.2's O24 note covers `engine.*` as working names, but its mapping has no
  `engine.text`. Pick one form inside the folded sections.
- **A-N2** (`boundaries.md` §8.1): "the gate pins 2.6" is false (`constraints/py3.1{2,4}.txt` pin import-linter
  2.17), and it now contradicts `sem_stimuli.md` §7.3's lock-135 A3 fold.
- **A-N3** (`sem_stimuli.md` §11.2): Q7 (whether the embedded build opens the Maxim session in build or at first
  step) is deleted with no answer recorded. §4.4 still assumes the session opens before `agent_ready`. Say where it
  was answered, or keep it.
- **A-N4** (`sim_core.md` §14 "Versions"): "v3 (the agent fields)" pins a version number that step 7 and 5b's log
  changes also bump. The audit's rule ("takes its log version from `main` at merge") makes the number wrong if step 7
  merges first. Name the change, not the number.
- **A-N5** (`audit.md` §3 cites `checklists.md` by line number): this branch inserts 9 lines at about line 590 and
  removes about 13 lines later, so every citation past line 590 shifts. They had already drifted on `main`, so this is
  pre-existing fragility, but this branch worsens it.
- **A-N6** (`npcs_and_sem.md` line 1; `checklists.md` part 0 state; douse Known gap): the title still reads
  "v3.4, 2026-11-19" under a v3.5 status line. The checklist's state paragraph restates the Unicode ruling instead of
  linking to §6.6. "No run inside the window may seed lived NPC memory" (D-BF5) is a rule whose only home is a Known
  gap, with no check or backlog row.

Layering otherwise holds. No folded text makes a lower layer call a higher one, and the arrival-origin mapping and
`purge` are agent-side values that keep the host as the only writer.

## Ledger statuses (`reviews/npcs_v3_1/architecture_trust.md`, read from the tree)

| Finding | Status | Reason |
|---|---|---|
| ATR-B1 | fixed | §6.6 spawns with `-s -P`, never `-I`. `PYTHONHASHSEED` is pinned per log lineage and in the header (`boundaries.md` §6.3), with `hello`'s hash probe |
| ATR-B2 | fixed | §6.6 allowlist sets `HOME`, the three XDG variables, `TMPDIR` and `HF_HOME` under the agent home; no keys, no `MAXIM_*` |
| ATR-S1 | fixed | stdin and stdout go to DEVNULL and stderr to a bounded file in the agent home. The three-stream test is a mechanism for part 2 |
| ATR-S2 | fixed | Host-delivered speech is authoritative and a contradicting `ThoughtOutput.speech` is a protocol violation (§6.6). The reply bytes are gated as `inference_gateway.md` §9's "gateway channel, in both directions", which `boundaries.md` §5.3 points to. The README's description (model-door sentinels) is ATR-S4's fold, not this one |
| ATR-S3 | fixed | §6.6 separates protocol violations from value refusals. A-S1 reopens the outcome for byte budgets; that is tracked under ATR-S10 |
| ATR-S4 | fixed | Sentinels count calls by door in `checks`, no backend module may be loaded at a park, and the §12.2 divergence is named. The log record it adds is unregistered (A-S2) |
| ATR-S5 | fixed | `checks` carries thread names, there is an agent-home digest across `step`/`resume` in tests, and OD-A12 and OD-A18 gate the real-Maxim red gate. The tests are part 2's |
| ATR-S6 | fixed | There is a host lower bound, a protocol violation below it, `purge(source_actor, source_session)` with `ack.purged`, and a named scope including the log's redaction records. NIT: "session" here is a guest's session, not §14's `session_id`; name the type |
| ATR-S7 | open | The §5.3 rows were rewritten. §5.2's registry bullet still says Maxim's in-process objects "reach the engine only through" `Modulator` methods, "so they are covered without an input primitive", which is the rule ATR-S7 asked to rewrite. The channel decoder also has no named module (A-B3). Fold §5.2's bullet, or put it to the owner as outside the brief's sections |
| ATR-S8 | fixed | The atomic write-then-rename snapshot, restart from it (never the live home), unapplied intents and lane requests cancelled as `agent_down`, and the body halted |
| ATR-S9 | fixed | `step` carries the actor's own `BoundFrame`, never the published world, and no agent pins a `Frame` |
| ATR-S10 | open | Byte budgets and rlimits are stated, but the breach outcome contradicts itself (`npcs_and_sem.md` §4.7's `thought_failed(budget)` against §6.6's `agent_failed(protocol)`), and the protocol reading makes death guest-triggerable (A-S1) |
| ATR-N1 | fixed | The host closes the child end at once and reaps with `wait()` |
| ATR-N2 | fixed | `hello` exists, and `resume` with a null reply starts a thought |
| ATR-N3 | fixed | §6.6: decode, then NFC, then the cap. The joiner policy is the §5.3 row's (O61–O71) |
| ATR-N4 | fixed | §5.2's `speak` now routes through §6.6's gate. The README says "left to part 3", but the tree has it |
| ATR-N5 | fixed | The host refuses `MAXIM_OFFLINE`, and a test asserts `maxim` is absent from the host's `sys.modules`. `to_maxim_entity`'s home is ATR-S7's, which is open |
| ATR-N6 | fixed | The ceiling is per message kind |
| ATR-N7 | fixed | The HMAC-key forgery is named in the container caveat |
