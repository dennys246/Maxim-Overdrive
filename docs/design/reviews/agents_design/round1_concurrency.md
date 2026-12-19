# Agent line part 0, round 1: Concurrency and lanes

Lens: Concurrency and lanes. Date: 2026-12-19. Read: the working tree of
`phase1/agents-design` against `origin/main` (`git diff origin/main -- docs/design docs/plans docs/roadmap.md
docs/known_gaps`), focused on `npcs_and_sem.md` §4.3, §4.4, §4.7, §6.3, §6.6, §9; `boundaries.md` §6.1–§6.3, §7.1;
`sem_stimuli.md` §4.1, §4.3, §4.5, §5, §6.2; `sim_core.md` §14; and, for the cancel path, `inference_placement.md`
§2.5–§2.6 and `inference_gateway.md` §3. The author's ledger (`README.md`) was read as a claim, not as evidence.
Paper only: nothing was run. Every proposed fix below is **unverified**.

Counts: 3 BLOCKER, 8 SHOULD-FIX, 3 NIT.

## BLOCKER

### C-B1. A single worker restart changes every NPC's `session_id`, so every healthy worker's next pid fails the check

`npcs_and_sem.md::§6.6 "A hung or dead worker"` (line 762): "Restarting from the last snapshot … is a host control
record that opens a new log segment (O45)". `sim_core.md::§14 "The agent fields"` (line 311): `segment` is "0 from
construction and one more per restore", and an NPC's `session_id` is a digest over `{root_id, segment, npc_key}`.
`npcs_and_sem.md::§6.6 codec` gives each worker its `session_id` once, in `load`, and no kind ever updates it. The
pid check (§6.6, "The pid") refuses a non-null pid "whose `session_id` isn't the host's" as a protocol violation.

Failure scenario, with the double (which mints pids today):
1. Ten NPCs run in segment 0, each worker loaded with `session_id = H(root, 0, npc_i)`.
2. NPC 3's worker crashes at tick T; the host logs `agent_failed(crashed)`, restarts it, and opens segment 1.
3. The host's `session_id` for every NPC is now `H(root, 1, npc_i)`. NPC 7's worker, healthy and never reloaded,
   sends a `step_output` at T+1 whose pids carry `H(root, 0, npc_7)`.
4. The check refuses it: `agent_failed(npc_7, protocol)`. The same happens to all nine healthy NPCs. One crash
   kills the whole cast, and every restart reopens the segment again.

If instead the host keeps the old `session_id` for healthy workers, `sim_core.md` §14's derivation is false for them
and replay can't reproduce their ids from the header. Either reading breaks a contract. The two owners also disagree
on what opens a segment: `sim_core.md` says "per restore" (a save load, O45's wording), §6.6 says a worker restart.
O45 itself says "each restore", and the brief's §6.6 rewrite moved it onto restarts without saying so.

Whatever the fix, it must keep the property O45 traded O44's floor for: a restarted worker comes back from a
snapshot whose sequencer high-water is older than the pids the log already holds, so the new life's pids must be in
a namespace the old life never used. Fix direction (unverified, the owner's or the author's to design): make the
segment (or a restart counter) per NPC in the derivation, or state that a restart reloads every worker. This is a
format question (`sim_core.md` §14's agent fields, which this part freezes), so it is contract, not mechanism.

### C-B2. An NPC intent's `seq` has no owner, and a restart from snapshot rewinds it, so the receipt key collides

The receipt key is now ruled: `(actor_id, seq)` (`sem_stimuli.md::§6.2`, `boundaries.md::§6.1`, O204). For a
player, `seq` is the client message's and must rise within a session (`tile_and_client.md` §3.3, line 240). For an
NPC nothing defines it. `npcs_and_sem.md::§6.6 codec` row `step_output`: `intents` are "each `boundaries.md` §6.2's
record less the ticks the host stamps", so the **worker** supplies `seq`. No text says what it counts, that it must
rise, who checks it, or whether it survives a restart. The pid check covers the pid's `seq`, not the record's, and
real Maxim sends a null pid, so for real NPCs nothing checks anything.

Failure scenario: an NPC's worker numbers intents from a counter saved in its home. Save at tick 100 (counter 40).
The NPC issues intents 41–55, applied and receipted, all logged. The worker crashes at tick 180; it restarts from the
tick-100 snapshot and issues a new intent with `seq` 41 (`actor_id` is unchanged: a restart isn't a rejoin). The log
now holds two intents keyed `(actor_id, 41)`. Any host-side map from receipt key to intent (the `intent_result`
wire receipt, the pilots table keyed `(actor_id, seq)`, `tile_and_client.md` line 146, the tier-2 rerun's pairing)
is ambiguous, and the receipt for the new 41 can be routed to the old one's caller. A buggy or hostile worker gets
the same collision without any restart by repeating a `seq`.

The ruling O204 asked for is only half made: the key is chosen, but one of its two fields has no rule for half the
actors that use it. Fix direction (unverified): state at one owner (`boundaries.md` §6.2) that the **host** stamps an
NPC intent's `seq` from a per-actor counter that, like `actor_id`'s, never reuses a value in the log's lineage and is
seeded at restore from the log, or that the worker's is checked to rise across lives. Contract.

### C-B3. The order of `step`, `resume`, `settle`, `save`, `purge` and `consolidate` for one agent within a tick is unpinned

`npcs_and_sem.md::§6.3 "The barrier"` (line 642): released work (a reply at its time, a receipt) "runs to its next
park before the tick advances, in canonical order (§9)". §9 holds no such order: it states the apply rule and the
ordering key of **world records**, nothing about the messages an agent receives. `sem_stimuli.md::§4.1` lists the
tick's eight steps; `step` is step 5, but `settle`, `resume`, `save`, `purge` and `consolidate` appear in none of
them. `settle` appears nowhere in `sem_stimuli.md`'s tick, `boundaries.md` §7 or `sim_core.md`.

Failure scenario: an intent applies at step 1 of tick T; its receipt is in tick T's `BoundFrame` (step 5) and must
also go to `settle`. Build A sends `settle` before `step` at T; build B sends it after. NAc's traces decay ×0.9 **per
loop tick** (§6.6 "Credit's real dependency", `decisions/nac.py:3707`), so the credited share differs by a factor of
0.9 between the builds, with the same log. Both conform to the text. The same holds for a reply landing at T (is
`resume` before or after `step` at T, and does the thought's `ThoughtOutput` see tick T's frame?), and for a `save` or
`purge` at T (does the snapshot include tick T's step?). The `resume equivalence` test (§6.6) and every tier-2 bar
depend on one answer, and part 2 (the channel) and the barrier build to it.

Also unstated: whether the worker may take credit from `BoundFrame.receipts` (step) as well as from `settle`. §6.4
says "credited exactly once, through `settle`", but the same receipts arrive on both paths, so the worker contract
must say the frame's copy is a percept only. Fix direction (unverified): one table, at one owner (§6.3 or
`sem_stimuli.md` §4.1), giving each host-to-worker kind its place in the tick and their order per agent. Contract.

## SHOULD-FIX

### C-S1. A restart from snapshot resurrects what a purge removed, and host-held thought text escapes the purge

`npcs_and_sem.md::§6.6 "Memory provenance"` (line 858): `purge(source_actor, source_session)` removes records from
the agent's stores and continuation bodies; the host purges "the response cache, saves and the log". §6.6 "A hung
or dead worker": a restart loads "the last snapshot".

Interleavings:
1. Save at T0 (the snapshot holds a guest's relayed line). Purge at T1 succeeds (`ack.purged` lists the ids). The
   worker crashes at T2 < next save. Restart loads the T0 snapshot: the purged records are back, and nothing tells
   the host to re-purge. The "leaves no trace" exit test fails. Same if the worker dies **during** the purge (the
   per-kind ceiling makes a large purge `hung`): the snapshot is pre-purge.
2. "Saves are purged by the host": the snapshot is the agent home, which the host can't decode, and the
   continuation bodies the host holds from `ack.body` are opaque bytes it "never decodes". The host can't purge
   either.
3. A thought whose request (built from the guest's words) is in flight in the thinking lane at the purge tick, or
   whose `held_reply` sits in the host header, lands after the purge and `resume`s the agent with text derived from
   purged words. Neither the in-flight request nor the held reply is in the purge's list.

Fix direction (unverified): a purge either snapshots on success or is replayed after every restart from a log of
purges; a thought whose provenance holds the purged source is cancelled. Behaviour is Phase 4, but the codec's
`purge` and `ack` field sets are frozen here, so whether `ack` must carry a fresh `snapshot` is this part's call.
Trust lens too.

### C-S2. `save` has no place in the tick, no cross-worker consistency rule, and no rule for a death during it

`npcs_and_sem.md::§6.6 codec` row `save`: "the worker snapshots its home atomically (write, then rename)". A save is
a host command at `kind_rank` 40 (`boundaries.md::§6.2`), so it applies in step 1 of its tick, before agents step at
step 5. Unstated: whether workers save before or after their step at that tick (see C-B3: a load either repeats or
skips one step), whether a receipt produced at step 1 and not yet delivered is in the save (`sem_stimuli.md` §5's
save holds "pending events", not undelivered receipts), and what a save is when one of N workers dies or hangs
mid-save. Scenario: 20 workers save at T; worker 12 hits its `save` ceiling. The atomic rename means its last good
snapshot is from an earlier save, so the save set now pairs the world at T with NPC 12 at T−5000, and the host
header holds NPC 12's thoughts from T. Nothing says the save fails, records NPC 12 as failed in it, or retries.
Mechanism for part 11, but the save's host header fields (O230) are part of this freeze, so name the rule now.

### C-S3. "In flight at its death" is not defined against the merge, so whether a dying worker's intents apply is wall-timed

`sem_stimuli.md::§6.2` defines `agent_down` as "sent while its agent was failed, or in flight at its death";
`npcs_and_sem.md::§6.6` cancels "its intents not yet applied". `sem_stimuli.md::§4.3`: "A `step_output` merges only
when whole". Scenario: a worker sends a whole `step_output` at tick T's step 5 and exits. The pump sees the frame,
then the EOF. If the host notices the EOF before step 7, the intents get `agent_down`; if after, they are merged,
logged and applied at T+1, where stage 2 may then find the actor failed. Which happens depends on thread scheduling.
Tier 3 covers the world outcome, but not the receipt invariant: if the intent was merged and logged, it has a stage-2
outcome, and the text also allows an `agent_down` for it ("in flight at its death"), so one pid gets two terminal
receipts, against §6.4's OD-EA16 "exactly one". Fix direction (unverified): cut "in flight" at the merge: a whole
frame received before the death is detected merges; everything logged gets its stage-2 receipt only; `agent_down` is
for what was never logged (and for logged intents whose stage 2 finds the actor failed, as their one receipt).

### C-S4. Nothing bounds how many frames a worker may send, so the pump's queue is unbounded

`sem_stimuli.md::§4.1 "Threads"` (line 151): the pump "receives and stamps arrivals, handing off only through a queue
step 7 drains". `npcs_and_sem.md::§6.6` sizes each frame and refuses unknown kinds, but no rule makes a known kind
sent unasked (a second `step_output`, an `ack` with no request) a protocol violation. Scenario: a worker in a loop
(a Maxim background thread writing to the socket, or a hostile model-written plugin) sends valid, size-capped
`step_output` frames as fast as it can between ticks. The pump queues every one; step 7 drains them only at the next
merge. Host memory grows without bound, and with dilate holding the world for a slow reply, "the next merge" can be
a minute away. Fix direction (unverified): state that the channel is strictly request/reply, one outstanding host
message per worker, and any frame not answering it is `agent_failed(protocol)`, which bounds the queue at one frame
per worker.

### C-S5. A failure and a restart in one tick replay in the wrong order

`boundaries.md::§6.2` ranks `agent_ready` 1 before `agent_failed` 2, and lifecycle lines are "one per kind, actor and
tick at most" (line 402), which permits both in one tick. Scenario: a worker dies during tick T's step 5; the host
logs `agent_failed` at T+1, restarts at once, and the fresh worker is ready before T+1 is sealed, so `agent_ready` is
also logged at T+1. In key order the log reads `agent_ready`, then `agent_failed`: replay leaves the NPC failed for
the rest of the segment, while live it ran. Also unstated: whether the barrier waits for a restarting worker's
`load` and `hello` (several wall seconds of Maxim import), stalling every player, or leaves the NPC inert until a
wall-timed `agent_ready` tick. Either is defensible; one must be written. Fix direction (unverified): require
`agent_ready` at a tick strictly after the actor's last `agent_failed`, or rank `agent_failed` first.

### C-S6. A cancelled thought's `resume` tick is unpinned, and its prefix includes speech after the cancel tick

`npcs_and_sem.md::§6.6` (line 805): `resume` "comes only at the segment's landing tick". Line 809: `cancelled(prefix)`
carries "the validated syllables stamped before the cancel tick plus the P0 stop latency". So the prefix holds
syllables that are emitted in the world **after** the cancel tick, for up to the stop latency (~150–600 ms, 2–6
ticks). If `resume(cancelled)` is sent at the cancel tick, the agent's memory records speech that the world hasn't
produced yet, and a second cancel source or the agent's own death inside the stop window makes memory and world
disagree. If it is sent at cancel tick + stop latency, that must be written, together with whether `speak` keeps
emitting for those ticks and whether `step` runs in between with the thought still pending. Fix direction
(unverified): pin the cancelled resume at the tick the last prefix syllable lands.

### C-S7. Per-NPC lanes have no rule for a refused join, or for leave and restart

`sim_core.md::§14 "The agent fields"`: "a `join` line carries their `lanes` … and tick lines' `lanes` and
`lane_chains` cover them from the join's tick". `sem_stimuli.md::§3.2` (as amended here): an invalid binding table
means "the `join` line is logged, stage 2 refuses it". The line is logged before stage 2, so a refused join's line
already carries `lanes`, but no body exists, so no frames, no bound values and no chains. A reader that holds "tick
lines cover them from the join's tick" refuses or reports a valid log. Nor is the end stated: after `leave` (frames
freed, `sem_stimuli.md` §4.5) do tick lines still carry the lane, null, or nothing? And across a restart's new
segment (C-B1), does the lane chain continue or restart? Fix direction (unverified): lanes start at an **applied**
join and end at the `leave` tick, both said at §14.

### C-S8. `consolidate` holds the barrier for its whole run

§6.3: the host steps T+1 only when every agent is parked; §6.1 and the codec put consolidation in a host-called
message bounded by deterministic units, with a per-kind ceiling. Nothing says whether a consolidating worker counts
as unparked. If it does, every NPC's sleep stalls the world for that NPC's consolidation (wall seconds on real
Maxim), for every player, every night of every NPC. If it doesn't, consolidation overlaps later ticks, and the text
must say what `step` that worker gets meanwhile (none, presumably, since it is asleep) and when its `ack` merges.
§4.1's overlap rule (step 6 beside step 5) is the pattern this needs. Mechanism for the consolidation part, but the
barrier's definition of "parked" is contract here.

## NIT

### C-N1. §4.3's "logged as cancelled" reads as a record at arrival

`npcs_and_sem.md::§4.3` (line 352): "A cancelled thought's late result is dropped and logged as cancelled." If built
literally, a record is written when the late reply arrives, at a wall-timed tick, which no rerun reproduces.
`inference_placement.md` §2.6 already says the logged record is "the one logged when `cancel` was sent", and the
gateway holds the slot until the attempt's `reply` (IG §3), so the behaviour is owned there. Suggest linking to it
and dropping "and logged". Trigger: part 3 (thinking lane).

### C-N2. A save load doesn't say what happens to attempts still in flight from the abandoned timeline

Thought ids are `(tick, actor, n)` (`boundaries.md` §6.1). After loading a save at tick Ts, the new timeline mints
`(T, actor, 0)` for some T > Ts that the abandoned timeline also used; an attempt from the old timeline may still be
in flight. The gateway keys attempts by `attempt_id`, so this is probably safe, but nothing says the host drops the
old timeline's attempts on load rather than mapping a returning `reply` to the reused thought id. Trigger: part 11.

### C-N3. The pid check's "`seq` rises" has no scope

§6.6 "The pid": rises relative to what: the channel, the `(agent_id, session_id)` pair, or the log? With C-B1 fixed
by a per-NPC namespace, "per channel" is enough; with any other fix the scope decides whether a restarted worker is
refused on its first pid. Trigger: whichever fix C-B1 takes.

## What I checked and found sound

- **Barrier against the thinking lane:** no deadlock found. Agents with requests out are parked holding a
  `Pending`; the wait set counts only slots held by calls in flight (§4.4, IP §2.5); workers never call the host;
  `stop` ends the dilate wait. A cancelled call holds its slot until its `reply` or a kill, bounded by slots.
- **Overlap of physics with agent steps** (`sem_stimuli.md` §4.1): sound, given `L_us ≥ 1` and the merge at step 7.
- **Partial sends to a worker:** bounded by the per-kind ceiling.
- **Late replies:** held whole and resumed only at the landing tick, so arrival order never reaches cognition.

## Ledger statuses (reviewer, this lens only)

- ATR-S8 (dead-worker semantics): **open**. Folded in text, but C-B1, C-S1, C-S3 and C-S5 show the fold's edges
  don't hold.
- DB-S1 (resume tick): **open** for the cancelled case (C-S6); **fixed** for the landing case.
- Exec S2 (header save location): **fixed** as a location; C-S2's consistency rule is new.
