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

## Status-check fold (2026-12-21)

The seven readers' status check on 0b78789c (each report's "Status check (2026-12-20)") left 24 rows open plus two
from round 1. The owner's instruction, relayed by the coordinator, was to fold the one-line contract fixes in one
commit. Every claim below is the author's; the readers set the statuses in their next status check, on this commit
alone.

**Folded (author's claim):**
- AD-S4, D-S2: an over-cap `ack` body or a `pending` past its kind's cycle cap or its function's envelope ends its
  thought as `npcs_and_sem.md` §4.7's budget failure (`agent_channel.md` §6, §10), no longer `abandoned`, which stays
  the agent's own outcome.
- TR-S3: §10's function-per-kind clause is cut; the envelope is the function's (`inference_placement.md` §2.1).
- D-S1: §10's protocol list reads "a reply contradicting the host header (beyond the caps above, which are refusals)",
  and `npcs_and_sem.md` §6.6 says the same.
- Exec N2, D-N5: `frame_order` names the host's own defect and stops the host loudly, never blaming the agent; a code
  is the worker's word alone (`agent_channel.md` §8); restarts per NPC are capped by `data/agents/thought_budget.yaml`,
  past which the NPC stays inert (§11).
- AD-S8: `boundaries.md` §8.1 points at `agent_channel.md` §1. AD-N6: §3 and the B-3 row no longer exempt a
  host-only module; the wall ceilings are §11's, in the host.
- AD-S9, N-S3: host records at rank 35 carry `apply_us` 0 and their actor's next seq, so the integer key orders them;
  "ties break by thought id" is gone. DD-N6, N-N3: one name, the thought id `(tick, actor, n)`, owned by
  `agent_channel.md` §4; `boundaries.md` §6.1 links it.
- N-S2: `thought_cancelled`'s authority row adds its agent's failure (`agent_channel.md` §11).
- N-S6: `boundaries.md` §7.1's `StepOutput` is `agent_channel.md` §6's `step_output`, linked, not restated.
- N-N1: the host-records row cites `agent_channel.md` §11 for `agent_ready` and `agent_failed`, and
  `npcs_and_sem.md` §6.6 for `floor_event` and `reply_landed`.
- DD-S2: `sim_core.md` §14's standing lanes include a per-NPC lane a restored header names, until its `leave`.
- BIO-D1: the 1.3.6 citation is `runtime/loop_perception.py:340-366`, in `npcs_and_sem.md` §5.2 and lesson 85
  (`:334-361` was main's range).
- BIO-D4: `load.purges` credits O26 as well. BIO-S6: §12.2 records that a malformed call books NEGATIVE on the tool
  until OD-A16, and `sem_stimuli.md` §6.2 says so. DB-S8: §12.2 records the hardware-dependent cognition of a late
  reply, tier 3. The restart-loss entry is unbounded until part 11 sets a save cadence and asserts the bound.
- N-N4: O243 says the high-water floor holds for the record seq, and names the pid's own `seq` as Maxim's
  `EventSequencer`, unique by `life`.
- Mechanism deferrals the readers set (Exec N5, N6; TR D-N2 to D-N4; DD-N3, DD-N4) are now lines in `checklists.md`
  ("Deferred to the parts by part 0's status check").

**Left, with a reason and a trigger (author's claim; the readers set the status):**
- A-N1 (`engine.*` names in `boundaries.md` §3, §7.1, §8.1): the names are the boundaries design's layer names, used
  across accepted sections; renaming them to `simcore.*` is a pass over the whole document, not an agent contract.
  Trigger: agents part 2, which creates the first of these modules and must name its package.
- W-N5 (where an undelivered `agent_down` receipt is recorded): it depends on `settle`'s record and the save's
  shape, which neither exists yet; `sem_stimuli.md` §6.2 already says it is never logged. Trigger: the part that
  builds `settle` (part 9), before its code.
- DD-N5 (the events lane's key tuple, and what `join.lanes`' digest covers): the events lane's rows are first written
  by the log part; a key fixed now would be fixed without its rows. Trigger: agents part 4, in its design pass.

- Exec S1, AD-S7 (`inference_gateway.md` §2's `-I`, §3's `actor_id`): carried by the inference gateway errata step
  (`phase1/ig-worker-errata`, its kickoff written); this part leaves `inference_gateway.md` untouched. Trigger:
  `phase1/ig-worker-errata`, after part 0 merges.

## Fold 2 (2026-12-21)

Status check 2 on b36db7c4 left six rows open; Architecture none. All are the author's; the readers set statuses on
the fold-2 commit alone (Trust and Concurrency on §8). Author's claims:
- D-N5: `agent_channel.md` §8 no longer lets a worker's code stop the host. The host checks every `BoundFrame` before
  sending and stops only on its own frame; it never sends one out of order, so a worker's `frame_order` ends that agent
  as `protocol`. The test is in `checklists.md` (part 3).
- DD-N6, N-N3: `inference_placement.md` §4.2 orders occurrences by request id (`agent_channel.md` §4). My status-check
  claim of "one name" was false until this line.
- DB-S8: `npcs_and_sem.md` §12.2 cites §4.4, where late replies are tier 3; §4.5 was wrong.
- N-S2: `npcs_and_sem.md` §4.3 adds its agent's failure (`agent_channel.md` §11) to the cancellation sources.
- N-N4: `agent_channel.md` §9 names the pid's seq apart from the record seq, and joins by `(actor_id, record seq)`.

- The rank-35 seq (Architecture reported it, unfiled, during status check 2; folded on the coordinator's ruling, which the owner
  agreed to, relayed: "agreed on the seq fix"; every host record logged at its event's tick, the key unique): a
  host record minted for an actor while a message to it was outstanding took the same seq as that reply's intents.
  `boundaries.md` §6.2 now gives a rank-35 record `seq` as its index among its actor's rank-35 records that tick, as
  logged, not from the intent counter; no intent ranks 35, so the key stays unique, and every record is logged at its
  event's tick whatever is outstanding. This replaces the status-check fold's "their actor's next seq" (AD-S9).
  `(actor_id, seq)` is a join id scoped to intent and `speak` records; the ordering key is §6.2's five-tuple, unique
  because rank 35 is host-only, now stated in the rank list ("host-only, no intent kind"; coordinator's condition).
  Determinism, Concurrency and Architecture check it; Determinism tests both: no two lines share the five-tuple, red if
  an intent kind takes rank 35, and receipts and `caused_by` never resolve to a host record at an intent's
  `(actor_id, seq)`.
- N-N3 (status check 3, Wire): `npcs_and_sem.md` §11.1's supersession row now points thought ids and request ids at
  `agent_channel.md` §4; I had seen the line during fold 2 and wrongly took it for a historical row. `agent_channel.md`
  §9 names `boundaries.md` §6.2's record seq (it said "§6"). Folded in the report commit on the coordinator's ruling;
  Wire checks those two lines alone.

