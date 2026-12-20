# Delta 1's fold: the author's claims (2026-12-19)

Delta 1 (`delta1_*.md`, seven lenses) read the fold `463191d0..c727f2c1` and `agent_channel.md` whole. Every round-1
BLOCKER was fixed; the delta found **6 new BLOCKERs, 31 SHOULD-FIXes and 35 NITs**, every BLOCKER in text round 1's
fold added. This is the stop rule's second paper round, so the rounds end here: contract findings are folded below,
and mechanism findings move to the build steps their reviewers named. Every row is the **author's claim**; no reader
has checked it (O25). "Outside" means a file or section part 0 may not edit.

**Correction first.** Round 1's fold introduced all six BLOCKERs. The worst: it pinned `TZ=UTC0` in the shipped worker
against `npcs_and_sem.md` §12.2's own "no pinned `TZ` in production", which would have hidden OD-A20 (c) from shipped
play; and it made the run seed a 128-bit integer the channel's strict JSON can't carry, so no worker would have
started. A first fold of BIO-S6 in this pass also had `malformed` book nothing; it books its outcome (lesson 7).

## BLOCKERs

| Finding | Claim |
|---|---|
| Exec B1 (`TZ` pin) | `agent_channel.md` §3: no `TZ`; the worker keeps the machine's zone (also BIO-D6) |
| N-B1 (seed over 2⁵³) | `boundaries.md` §6.3: the run seed is its own input below 2⁵³ (also DD-S1, AD-N2) |
| N-B2 (`life` resets) | every spawn whose `hello` passes logs `agent_ready` (`boundaries.md` §6.3, `agent_channel.md` §11, `sem_stimuli.md` §4.5's join row; also Conc D-S1, DD-N7) |
| BIO-D1 (no binding site) | `npcs_and_sem.md` §5.2: `publish_arrival(origin=UNKNOWN)`, never `bind_observation_input` (read at 1.3.6: it binds `OPERATOR` outside a sim); a planted-call test |
| BIO-D2 (`unsaid`) | reverted to `inference_placement.md` §2.6's `cancelled(prefix)`; BF2-11's loss is a §12.2 entry naming what restoring it needs |
| AD-B1 (provenance) | `agent_channel.md` §7: an arrival's `speaker` is the speech record's `[actor_id, session_id, seq]`, and provenance lists speakers |

## SHOULD-FIX

| Finding | Claim |
|---|---|
| Exec S1, AD-S7 (gateway) | outside: `inference_gateway.md` §2's `spawn`, `-I` and §3's codec rules are its owner's; its §3 link now cites `agent_channel.md` §4 alone; the coordinator queues both for the owner |
| Exec S2, N-S5, W-N1 (types) | §4 digests and dataclasses; §7 `trigger`, `checks`, store names; §6.3 key types |
| Exec S3 | `checklists.md` crash-recovery and replay-id items; roadmap line 417 |
| Exec S4 (remainder) | outside: `npc_inspector.md` §2's OD-A15 (lines 69, 73, 81) and §3's restart sentence wait on the owner |
| TR-S3, TR D-S1 | `agent_channel.md` §10: a `pending` past its cap, off its kind's functions or over its envelope ends its thought; frame ceilings sit above the sum of value budgets |
| TR D-S2, AD-S4 | §6 `ack`: an over-cap body ends its thought and is left out; a guest never blocks a save |
| TR D-S3, Conc D-S5 | §7 purge: O26's reach includes every stored save |
| Conc C-S1, D-S3 | §6 `load.bodies` come from the `ack` that took `snapshot` |
| Conc D-S2, AD-S3 | §7 purge: held writes naming the source drop before the next `settle` |
| Conc D-S4 | §5: workers run concurrently; replies merge in actor order |
| DD-S1 | as N-B1 |
| DD-S2 | `sim_core.md` §14: a per-NPC lane stands from its `join`'s tick through its `leave`'s |
| DD-S3 | `npcs_and_sem.md` §6.6: the resume gate also names §12.2's NAc save drop |
| N-S1, AD-N1 (`caused_by`) | `sem_stimuli.md` §6.2: a receipt is `(seq, pid, kind)`; `caused_by` stays an event's `(actor_id, seq)` |
| N-S2 | §11: a failed agent's open thoughts are logged `thought_cancelled` |
| N-S3, AD-S9, DD-N1 | `boundaries.md` ordering key: rank 35 ties break by thought id |
| N-S4 | `boundaries.md` §6.2: an NPC's `speak` takes the next seq; its receipt stays host-side |
| N-S6, AD-S6 | `boundaries.md` §7.1: `StepOutput` drops `speak` |
| W-S1 | §8: a refused `hello` ends the agent as `build` |
| W-S5 | `sim_core.md` §14: v3 names the agent fields, record v2 and `unidata_version` |
| W-S7 | §7: `addressed` is a boolean, false until a speech record names a listener (OD-C24); 1.3.6's `publish_arrival` requires a bool |
| AD-S1 | §1: `agent_worker` is a gate decoding through `agent_channel`'s codec, and the module that joins `allowed_importers` (`boundaries.md` §8.1) |
| AD-S2 | `boundaries.md` §6.3: the host mints `root_id` and hands it to `Simulation` as a required keyword |
| AD-S5 | §5: EOF, a broken pipe or a reset before shutdown is `crashed` |
| AD-S8 | the listed §6.6 pointers re-pointed (boundaries, sem_stimuli, world_model, roadmap OD-A18, `npc_inspector.md` §6 and §8 links); `npc_inspector.md` §3's waits on the owner |
| BIO-S1 | as BIO-D1 |
| BIO-S2 | roadmap OD-A2 names the voice rate cap's wall-clock window |
| BIO-S6 | `sem_stimuli.md` §6.2: `limit` books none (#1315); `malformed` books its outcome (lesson 7) |
| BIO-D3 | §7: the speaker's class stays host-side; `speaker` is provenance only, never rendered |
| BIO-D4 | `npcs_and_sem.md` §12.2: a restart forgets back to its snapshot |

## NITs

Folded: Exec N1 ("in a lineage"), N3 (allocation against the largest ceiling), N4 (one EOF reason; the
`PYTHONHASHSEED` formula parenthesised); TR-N6 and D-N1 (README rows); A-N6 (D-BF5's trigger in `checklists.md`);
Conc D-N1 to D-N4 (C-N2 and DR-N2 carried in the save v1 item); DD-N2; BIO-D5 (citations checked at 1.3.6); N-N2
(the NaN sentence); AD-N3 (O243's cell); AD-N5; DB-S8 (§12.1 item 6 now claims no cure).

Deferred by their reviewers as mechanism (Exec N3's ceiling mechanics, N5, N6; TR D-N2 to D-N4; DD-N3, DD-N4) go to
parts 2, 3, 4 and 11 as named in their reports. Left, the author's call: A-N1 (`engine.*` names in `boundaries.md` §3,
§7.1, §8.1: a rename pass, not this part's); Exec N2 and TR D-N5 (`frame_order` reported as `protocol`, and restarts
unbounded); W-N5; DD-N5 (the events lane's key); DD-N6 (the thought id's two names); the Wire NIT on two counters named
`seq`. AD-N4 (O21's `owner_section` cites `boundaries.md` §11.3, which round 1 deleted) is a merged record: sent to the
coordinator.
