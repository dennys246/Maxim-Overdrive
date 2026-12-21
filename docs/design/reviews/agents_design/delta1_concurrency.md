# Agent line part 0, delta 1: Concurrency and lanes lens (2026-12-19)

Read: `docs/code_review.md`; my round-1 report (`round1_concurrency.md`); the author's claims (`fold.md`, the README's
"Round 1" and "Open owner questions"); `git diff 463191d0 c727f2c1 -- docs/` (stat, then `boundaries.md`, `sim_core.md`,
`sem_stimuli.md`, `npcs_and_sem.md` in full); `agent_channel.md` whole; O241–O243; and, for the wire, `sem_stimuli.md`
§4.1, §4.5, §6.2, `npcs_and_sem.md` §6.3, §6.4, §6.6, `boundaries.md` §6.2, §6.3 and `docs/plans/checklists.md`'s save
v1 items. Ran: `scripts/lint_standards.py --base origin/main` (PASS, 0 findings); `wc -w docs/design/agent_channel.md`
(1,823 words, under 6,000). Statuses below are read from the tree at `c727f2c1`, not from `fold.md`. Every proposed
fix is **unverified** (paper only).

**Counts.** Round 1's 14 findings: 12 fixed, 1 open, 1 deferred. New: 0 BLOCKER, 5 SHOULD-FIX (all contract),
4 NIT.

## Round-1 statuses (reviewer)

| Id | Status | Evidence |
|---|---|---|
| C-B1 | fixed | `boundaries.md` §6.3 "The agent fields": `session_id` over `{root_id, segment, npc_key, life}`, a restart opens no segment and renames that NPC alone (O243); `agent_channel.md` §11 "as a new life". Edge: D-S1. |
| C-B2 | fixed | `boundaries.md` §6.2 "The record's `seq`": an NPC's is the host's per-actor counter, never reused in the lineage, saved with the host header; `agent_channel.md` §7 (intent: seq = `next_seq` + index), `load`/`step`/`resume` carry `next_seq`; checklist save v1 lists "each NPC's next intent seq". Edge: D-N1. |
| C-B3 | fixed | `agent_channel.md` §5 and §6's order column (purge 1st, settle 2nd, resume 3rd, step or consolidate 4th, save 5th), linked from `sem_stimuli.md` §4.1 "Step 5's messages"; the frame's receipts a percept only (`sem_stimuli.md` §4.2 `receipts` comment, §6.2 "Credit comes from `settle`'s copy alone"). Edges: D-S2, D-S4. |
| C-S1 | open | Interleavings 1 and 3 are closed for the agent's stores: `npcs_and_sem.md` §6.6 "Memory provenance" (purge snapshots at once; `load.purges` replays later purges; a thought holding the source is cancelled). Interleaving 2 (continuation bodies) is not: `agent_channel.md` §6 `load.bodies` come "from the last save", not from the snapshot the load names, so a restart after a purge returns pre-purge bodies (D-S3). |
| C-S2 | fixed | `agent_channel.md` §6 `save` row: 5th, after `step`; "a save any worker fails is refused whole". |
| C-S3 | fixed | `sem_stimuli.md` §4.1 "frames received whole before a death is found merge"; §6.2 `agent_down`: never logged (before the merge), or logged and its actor failed at stage 2, as its one receipt. Edge: D-N2. |
| C-S4 | fixed | `agent_channel.md` §5: one message outstanding per worker; a frame answering nothing is a protocol violation; §2 stderr to a 64 KiB ring. The pump's queue is bounded at one frame per worker. |
| C-S5 | fixed | `boundaries.md` §6.2: "an `agent_ready` comes at a tick after its actor's last `agent_failed`"; `sem_stimuli.md` §4.5 restart row: inert, never holding the barrier, until `hello` passes at a later tick. |
| C-S6 | fixed | `npcs_and_sem.md` §6.6: "`resume` comes at the tick the prefix's last syllable lands". |
| C-S7 | fixed | `sim_core.md` §14 "Standing lanes": header lanes plus each per-NPC lane from its applied `join` to its `leave`; chains from zero at the lane's entry; `lane_chains` on the first line after the standing set changes. |
| C-S8 | fixed | `agent_channel.md` §6 `consolidate`: 4th, in place of `step`, carrying only this tick's `units` (`npcs_and_sem.md` §6.1). |
| C-N1 | fixed | `npcs_and_sem.md` §4.3: "its record is the one logged at the cancel (`inference_placement.md` §2.6)". |
| C-N2 | deferred | Reason: what a save load does with the abandoned timeline's in-flight attempts is the save's behaviour. Trigger: part 11 (the save). Recorded only in `fold.md` (D-N4). |
| C-N3 | fixed | `agent_channel.md` §9: "rising within the life". |

Ledger (this lens): ATR-S8 (dead-worker semantics) is fixed but for D-S3's bodies path; DB-S1 fixed for the
cancelled case (C-S6).

## New findings

### D-S1 (SHOULD-FIX, contract). `life` counts `agent_ready` lines, but the owner text no longer says a first spawn or a restore's respawn logs one

`boundaries.md::§6.3 "The agent fields"`: "An NPC's `life` counts earlier `agent_ready` lines for its actor in the
segment." `agent_channel.md::§11` says `agent_ready` is logged for a restart ("A restart spawns a fresh worker … logged
`agent_ready` once `hello` passes"). At `463191d0` the same paragraph also said it is logged "when the worker is ready
and at each restart"; the fold dropped the first clause. `sem_stimuli.md::§4.5`'s "not ready" row implies an
`agent_ready` at join, but nothing says what a restore does: whether the workers a load respawns in the new segment log
`agent_ready` there.

Failure scenario (restore, then a restart): load a save; segment 1 begins; NPC 4's worker is respawned from the
save's snapshot and, as the text allows, logs no `agent_ready` (it was ready when saved). Its life is 0; its pids use
`H(root, 1, npc_4, 0)` and run to seq 300. At tick T it crashes; the restart's `load` counts the segment's earlier
`agent_ready` lines for NPC 4: zero. The new life is again 0, the same `session_id`, and its pids start from the
snapshot's sequencer high-water (say 120), so seqs 120–300 repeat pids already logged in segment 1. That is exactly
the collision C-B1 asked to rule out (O45's namespace property); O44's host test "no new pid equals a logged one"
(`npcs_and_sem.md` §6.6) goes red, and attribution joins by pid are ambiguous. A build from `agent_channel.md` §11
alone (restart-only `agent_ready`) has the same collision at the first restart after a join.

Fix direction (unverified): state at `boundaries.md` §6.3 that every spawn (join, restore, restart) logs one
`agent_ready` once `hello` passes, and that `life` is fixed at the spawn's `load` as the count of that actor's
`agent_ready` lines in the segment before it.

### D-S2 (SHOULD-FIX, contract). The order column puts `purge` before `settle`, so writes held for settle re-add the purged source after the purge's snapshot

`agent_channel.md::§6`: `purge` is 1st at T, `settle` 2nd, carrying "the receipts merged since its last" and `writes`
(gated, canonical order). Writes merged at T−1's step 7 wait in the host and reach the agent only in T's `settle`.
`npcs_and_sem.md::§6.6 "Memory provenance"` purges "the agent's stores and bodies" and cancels thoughts holding the
source, but says nothing of gated writes the host holds and hasn't settled.

Failure scenario: at T−1 NPC 2's `thought_output` carries a write whose provenance holds guest G (a recall of G's
line). It is merged and gated at T−1's step 7. At T the owner's purge of G is commanded: `purge` (1st) removes G's
records and the worker snapshots; `settle` (2nd) then applies the held write, putting G's line back after the
snapshot. `ack.purged` reports success; the next save holds G's words; "leaves no trace" fails. The same holds for a
write from a `thought_output` produced by `resume` at T itself if the thought's provenance wasn't yet known to hold G.

Fix direction (unverified): the host drops (and counts) every held write whose provenance holds the purged source
before `settle`, or the column places `purge` after `settle` and `resume` in its tick. Contract: it is the order
column and the purge rule, both frozen by this part.

### D-S3 (SHOULD-FIX, contract). `load.bodies` come from the last save while `load.snapshot` names the last snapshot, which a purge can make newer

`agent_channel.md::§6` `load` row: `snapshot` is "the home snapshot's digest"; `bodies` are "from the last save";
`purges` are those "logged after the snapshot". `ack` returns `snapshot` and `bodies` for **both** `save` and `purge`,
so after a purge the last snapshot is the purge's, newer than the last save. §11: a restart "spawns a fresh worker on
the last snapshot".

Failure scenarios:
1. Save at T0 (bodies B0 hold a held thought's transcript with G's words). Purge of G at T1: the worker purges its
   stores and bodies, snapshots, `ack` returns snapshot S1 and bodies B1. Crash at T2. Restart: `load.snapshot` = S1,
   `load.bodies` = B0 (the last save's), `load.purges` = purges after S1 = none. G's words are back in the bodies.
   This is C-S1's interleaving 2, still open.
2. The same pairing hands a T1 home the T0 bodies of thoughts it no longer knows, or whose state it has moved past;
   the worker may refuse `body_unknown`, an `agent_failed(build)` (`agent_channel.md` §8), and every later restart
   pairs the same two, so the NPC stays down for the rest of the segment.

Fix direction (unverified): `load.bodies` are the bodies acked with the snapshot `load.snapshot` names; or, since a
restart cancels the old life's thinking-lane requests (§11), a restart loads no bodies. Contract: `load`'s field set
is frozen here.

### D-S4 (SHOULD-FIX, contract). "Agents in actor order" reads as serialising every worker, against the cost §13 budgets

`agent_channel.md::§5`: "each agent's messages go in §6's order column, agents in actor order." Read literally, the
host sends to agent 2 only after agent 1's reply, so step 5's wall time is the sum of every agent's step, not the
maximum. §13 budgets only round-trip overhead (0.2–0.8 wall seconds per second at 20 NPCs), which is already a sum;
add a real Maxim step of a few milliseconds per NPC per due tick and a serial step 5 can't keep 1× at 20 NPCs, with
every player stalled behind the barrier. Nothing in determinism needs cross-agent order at send time: workers share no
state, and every merge input is keyed. If cross-agent order is meant only for the merge (step 7) and the log, the text
must say so, or part 2 builds the serial reading. Fix direction (unverified): "within an agent, §6's order; across
agents, messages run concurrently and merge in actor order." Contract (the barrier's shape); the B5 numbers are
mechanism for part 2.

### D-S5 (SHOULD-FIX, contract). "An old save can't restore them" depends on purges outliving the timeline a load abandons, which no owner states

`npcs_and_sem.md::§6.6 "Memory provenance"`: "a load replays the logged purges later than its snapshot
(`load.purges`), so a restart or an old save can't restore them." `boundaries.md::§6.2` treats records past a
checkpoint as outside the resumed lineage ("a join stamped for a tick past the checkpoint isn't in the resumed
lineage").

Failure scenario: save at T0 holds G's line; purge of G logged at T1; the player loads the T0 save. The resumed
lineage holds no record after T0, so "purges logged after the snapshot" in that lineage is empty, and the T0 homes and
bodies return with G's words, while the sentence above promises the opposite. Either purges are a record kept across
every timeline of the install (and then stated, with where they live), or the promise is false for old saves. The
contract is the promise; where the purge list is stored is mechanism for part 11. Fix direction (unverified): state at
the purge's owner that purges are install-wide, read by every load, not lineage records.

### D-N1 (NIT, contract). How the host's counter advances across a reply isn't stated

`agent_channel.md::§7`: an intent's seq is "`next_seq` plus the intent's index across the reply". Unstated: that the
counter advances by the number of intents sent, stage-1 refusals included, before the next `next_seq` (so seqs have
gaps but never repeat), and that `resume` and `step` in one tick each get the advanced value. Implied by "never
reused"; one clause at `boundaries.md` §6.2 would pin it.

### D-N2 (NIT, mechanism). "Before a death is found" should say the death is found at EOF, after draining

`sem_stimuli.md::§4.1` merges "frames received whole before a death is found"; `agent_channel.md` §11 kills on "exits".
If a build detects death from the process's exit status rather than the socket's EOF, a whole frame still in the
socket buffer merges or not by thread timing. Stating that a death is found at EOF, after every buffered frame is read,
makes the cut wall-free. Trigger: part 2 (the channel).

### D-N3 (NIT). `agent_channel.md::§5` calls EOF before shutdown "a protocol violation (`crashed` for EOF)"

The reason is `crashed`, not `protocol` (§11's closed list), so "protocol violation" there misnames it; §10's list of
protocol violations doesn't include EOF. Say "ends the agent as `crashed`".

### D-N4 (NIT). C-N2's deferral lives only in `fold.md`

A deferred finding needs its trigger where the build step reads it. Add C-N2 (and DR-N2) to the checklist's save v1
items (`checklists.md`, "No agent state … Save v1's agent items"), beside the host header and next-seq items.

## What I checked and found sound

- The order column against the barrier: `settle` before `resume` and `step` removes C-B3's ×0.9 ambiguity; `save` after
  `step` gives one answer for what a snapshot holds; `consolidate` replaces `step`, so a sleeping worker parks every
  tick.
- `life` with one worker per actor: no `agent_ready` can be logged between a restart's `load` and its own, so the
  load-time count and a rerun's count agree (given D-S1's sentence).
- Host-minted seq across a restart and a restore: the host's counter doesn't roll back with a home; a restore seeds it
  from the header, as `actor_id`'s counter is seeded.
- One message outstanding per worker bounds the pump and makes every reply's pairing unambiguous.

## Status check (2026-12-20)

Read at HEAD `0b78789c` (`git diff c727f2c1 0b78789c -- docs/`), not from `delta1_fold.md`. Statuses only.

| Finding | Status | Evidence |
|---|---|---|
| C-S1 | fixed | Interleaving 2 closed by D-S3's fold: `agent_channel.md` §6 `load.bodies` come "from the `ack` that took `snapshot`", so a restart after a purge gets the purge's bodies. |
| C-N2 | deferred | Reason: the save's behaviour. Trigger: part 11 (save v1). Now carried where the build reads it: `checklists.md` save v1 item ("deferred here by the part 0 review … (C-N2)"). |
| D-S1 | fixed | `boundaries.md` §6.3 "The agent fields": "Every spawn whose `hello` passes logs `agent_ready`"; `agent_channel.md` §11: "Every spawn, a join's, a restore's or a restart's"; `sem_stimuli.md` §4.5 join row. `life` counts them, so a restore then a restart gets life 1. |
| D-S2 | fixed | `agent_channel.md` §7 "A purge also drops every held write whose provenance names its source before the next `settle`"; with `purge` 1st and `settle` 2nd (§6), T's settle no longer re-adds the source. Provenance lists speakers `[actor_id, session_id, seq]`, matching `purge`'s `source_actor`, `source_session`. |
| D-S3 | fixed | `agent_channel.md` §6 `load` row: `bodies` "from the `ack` that took `snapshot`"; `ack` returns both for `save` and `purge`. |
| D-S4 | fixed | `agent_channel.md` §5: "workers run concurrently and only their replies merge in actor order". |
| D-S5 | fixed | `agent_channel.md` §7: "O26's reach includes every stored save, so neither an older save nor a restart brings the words back" (O26 lists saves in the reach). |
| D-N1 | fixed | `agent_channel.md` §7: seq is `next_seq` plus the index across the reply, "a reply of n intents advances the counter by n" (refusals included, being indexed); `boundaries.md` §6.2: speak takes the next value, never reused. |
| D-N2 | fixed | `agent_channel.md` §5: EOF "found after every whole frame already received is read". |
| D-N3 | fixed | `agent_channel.md` §5: EOF, a broken pipe or a reset "ends the agent as `crashed`"; no "protocol violation" wording. |
| D-N4 | fixed | `checklists.md` "No agent state. Save v1's agent items" now carries C-N2 and DR-N2 with part 11. |

Counts: round 1, 13 fixed, 1 deferred, 0 open; delta 1, 9 fixed (5 SHOULD-FIX, 4 NIT), 0 deferred, 0 rejected, 0 open.

## Status check 2 (2026-12-21)

Read at HEAD `b36db7c4` (`git show b36db7c4 -- docs/`), not from `delta1_fold.md`. Statuses only. No row of mine was
open; the commit's edits to the sections my fixed rows cite (`agent_channel.md` §6, §8, §10, §11; `boundaries.md`
§6.1–§6.3; `sim_core.md` §14; `sem_stimuli.md` §4.5) break none of them.

| Finding | Status | Evidence |
|---|---|---|
| C-N2 | deferred | Reason: the save's behaviour. Trigger: part 11 (save v1). `checklists.md` save v1 item still carries it ("… in-flight attempts (C-N2)"), unchanged by this commit. |
| D-S1 | fixed | Not broken: `sem_stimuli.md` §4.5's "not ready, worker build refused" row now logs `agent_failed(build)` alone, so no `agent_ready` without a passed `hello`, matching `agent_channel.md` §11's "every spawn … once `hello` passes". |
| C-B2, D-N1 | fixed | Not broken: `boundaries.md` §6.2's rank-35 host records take "their actor's next seq" from the same per-actor counter that "is never reused", so no seq repeats. |

Counts: round 1, 13 fixed, 1 deferred, 0 open; delta 1, 9 fixed, 0 deferred, 0 rejected, 0 open.

## Status check 3 (2026-12-21)

Read at HEAD `71f1aede` (`git show 71f1aede -- docs/`), not from `delta1_fold.md`. Statuses only. No row of mine was
open; item 4 checked, and the rows whose cited text this commit changed.

| Finding | Status | Evidence |
|---|---|---|
| C-B2, D-N1 | fixed | Not broken: `boundaries.md` §6.2 rank 35 is "host-only, no intent kind", its `seq` "its index among its actor's rank-35 records that tick, as logged", no longer from the intent counter; intents and `speak` still take the counter, never reused; `(actor_id, seq)` names "one intent or `speak`", and `agent_channel.md` §9 joins by `(actor_id, record seq)`. The five-tuple stays unique (rank separates host records from intents). |
| Item 4: frame rule | sound | `agent_channel.md` §8: the host checks its own `BoundFrame` before sending and stops only on that; a worker's `frame_order` ends that agent as `protocol`, so no host record or tick waits on a worker's verdict. |
| Item 4: rank-35 seq | sound | `boundaries.md` §6.2: a rank-35 seq is minted from that tick's host records alone, so no host record waits on an outstanding worker message, and no seq is shared on the ordering key; `checklists.md` part 4 tests both. |
| C-N2 | deferred | Unchanged: part 11 (save v1), `checklists.md` save v1 item. |

Counts: round 1, 13 fixed, 1 deferred, 0 open; delta 1, 9 fixed, 0 deferred, 0 rejected, 0 open.
