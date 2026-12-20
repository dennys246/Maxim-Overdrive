# Round 1's fold: the author's claims (2026-12-19)

Round 1 (`round1_*.md`, seven lenses) found 23 BLOCKERs, 48 SHOULD-FIXes and 38 NITs on commit `463191d0`, the tree
it read. Every row below is the **author's claim**; the delta round's readers set each status from the tree (O25).
"Outside" means outside the brief's file list: sent to the coordinator, not folded. The channel contract moved to a
new `agent_channel.md` on the owner's ruling (O241); its text is the folded §6.6 block, split into sections.

## The six root causes the BLOCKERs share

1. **Identity across a restart or restore** (C-B1, C-B2, W-B3, W-B4, DR-B1, DR-B2, DR-B3, DR-B4, A-B1). A worker
   restart no longer opens a segment: each NPC's `life` (earlier `agent_ready` lines for its actor in the segment)
   enters its `session_id`, so a restart renames that NPC alone and its new pids can't meet logged ones. The host mints
   an NPC's `seq` from a per-actor counter never reused in the lineage and tells the worker `next_seq`. `root_id` is
   minted from the OS's random source and logged; the run seed and `PYTHONHASHSEED` derive from it, as inputs. The
   agent fields moved to `boundaries.md` §6.3, the header's owner; `sim_core.md` §14 keeps the chain rule, now over
   standing lanes (header lanes plus each per-NPC lane from its applied `join` to its `leave`).
2. **The codec's values and carriers** (Exec B1, B2; W-B1, W-B2, W-B5; A-B2). Framing (4-byte big-endian length),
   floats as IEEE-754 hex, bytes as base64, digests as strings, thought ids `[tick, actor_id, n]`, request ids
   `[thought_id, cycle]`; `load.bodies` returns continuation bodies; `step.heard` carries arrivals; every nested value
   shaped, a write's payload opaque base64 until OD-A18; `codec.errors`, a registered vocabulary, each code mapped to
   an `agent_failed` reason.
3. **The order of one agent's messages in a tick** (C-B3): a column of the codec table, linked from
   `sem_stimuli.md` §4.1; one message outstanding per worker.
4. **What a guest can steer is never fatal** (TR-B1, A-S1): the worker sends no speech (the host-delivered text is
   it); a write over budget is refused and counted; stderr goes to a 64 KiB host ring, never the home; a model door
   returns its refusal value. Protocol violations are listed as what only a broken worker sends.
5. **The channel's modules** (Exec B4, A-B3): `simcore.host.agent_channel` and `simcore.host.agent_worker`, layer 8,
   outside the sealed set (`boundaries.md` §3); §5.2's registry rule rewritten.
6. **Speaker trust** (TR-B2, BIO-B1): every speaker class, narration included, enters as `UNKNOWN`, the class stamped
   by the host. BIO-B1's consequence (at 1.3.6 a heard line's acts are refused) is stated in §5.2; the Phase 3
   question waits on the owner's go.

## BLOCKERs

| Finding | Claim |
|---|---|
| Exec B1, W-B2, A-B2 (2) | fixed: `load.bodies`, `ack.bodies` |
| Exec B2, W-B4, W-B5 | fixed: nested values, framing, host-minted `seq` (`boundaries.md` §6.2) |
| Exec B3 | fixed in part: `model_door_refused` is a `checks` count, not logged; `thought_failed(validation)` gone; no restart record. `bindings_invalid` named in `sem_stimuli.md` §3.2; `bodies.md` §6.2's list is outside |
| Exec B4, A-B3 | fixed: `boundaries.md` §3, §5.2, §5.3 |
| Exec B5, BIO-S3 | fixed: gate 1 is the timezone at one frozen instant, gate 1b the date step; gate 2's Δ deferred to the gate-writing part (trigger: that part) |
| A-B1 | fixed: `join`'s `lanes` in `boundaries.md` §6.2, the header slot in §6.3, the chain rule in `sim_core.md` §14 |
| A-B2 (1), (3) | fixed: `step.heard`; `codec.errors` |
| W-B1 | fixed: encodings |
| W-B3, C-B1, DR-B1 | fixed: `life` |
| C-B2 | fixed: host-minted `seq` |
| C-B3 | fixed: the table's order column |
| DR-B2 | fixed: run seed and hash seed from `root_id`; `load.run_seed` |
| DR-B3 | fixed: compared after renaming each `session_id` by the load's segment |
| DR-B4 | fixed: a restored segment's header names its standing per-NPC lanes |
| TR-B1 | fixed: root cause 4 |
| TR-B2 | fixed: root cause 6 |
| BIO-B1 | stated in §5.2; Phase 3 item OD-C25 (O241) |

## SHOULD-FIX

| Finding | Claim |
|---|---|
| Exec S1 | deferred: save v1's agent items listed in the checklist (Phase 4, part 11); trigger: part 11 |
| Exec S2 (O13's record), A-S6 (O43, O45 `owner_section`) | outside: `decisions/` |
| Exec S3 | fixed: `boundaries.md` §6.3 |
| Exec S4 | roadmap lines fixed; `npc_inspector.md` §7, §8 fixed (O241); §3's restart sentence waits on the owner |
| A-S1 | fixed: §4.7 and §6.6 agree |
| A-S2, W-S9, DR-S4, BIO-S7 | fixed: no new record kind; ranks for the thought, floor and landing records and speech (`boundaries.md` §6.2); `agent_ready` fed on a rerun |
| A-S3 | fixed: as W-B4 |
| A-S4, W-S3 | fixed: `settle`'s copy is the one credit path; the frame's a percept (`sem_stimuli.md` §4.2, §6.2) |
| A-S5 | fixed: §6.4 scoped |
| A-S7 | fixed: `sim_core.md` at 3,755 words |
| W-S1 | fixed: codes and their reasons |
| W-S2 | fixed: one outstanding message, reply kinds in the table, `n` the request's index |
| W-S4 | fixed: `speak` and `retrievals` dropped; a recall is a write |
| W-S5 | fixed in part: `root_id`/`segment` noted as v1's by moving them; migrated `join`s get `lanes` `[]`; record v2 for `invocation`; the environment's new entry rides the agent fields' version, not stated separately |
| W-S6, DR-S1, C-S7 | fixed: standing lanes; names `npc_key:events` and `npc_key:bound` |
| W-S7 | fixed: `addressed` stamped by the host |
| W-S8 | fixed: events' `caused_by` is `(actor_id, seq)` |
| C-S1 | fixed: purge snapshots; `load.purges`; a thought holding the source is cancelled |
| C-S2 | fixed: `save` after `step`; refused whole if any worker fails |
| C-S3 | fixed: whole frames before the death merge; `agent_down` for the unlogged, or as the one receipt of a logged intent whose actor failed |
| C-S4 | fixed: an unsolicited frame is a protocol violation |
| C-S5 | fixed: `agent_ready` at a later tick; the NPC inert, never holding the barrier |
| C-S6 | fixed: resume at the prefix's last syllable |
| C-S8 | fixed: `consolidate` in place of `step`, that tick's units |
| DR-S2, C-N3 | fixed: rises within the life |
| DR-S3 | fixed: the wall reads named, the offset sentence cut |
| DR-S5 | fixed: a control of two continuous real runs; `IdSource`; the two-seed test in the checklist; NAc's save divergence in §12.2 |
| DR-S6 | fixed: request ids |
| DR-S7 | fixed: the manifest refuses another `unidata_version` |
| DR-S8, W-N3 | fixed: a player's source session |
| TR-S1 | fixed: the Known gap; hard limits |
| TR-S2 | fixed: grammar, OD-A7 before G17's pids, one consequence |
| TR-S3 | fixed: §5.2 rule, the channel row, codes |
| TR-S4 | fixed: the bound counts sources since consolidation; purges replay on load; stderr off the home; `ack.purged` self-reported |
| TR-S5 | fixed: the table-free subset re-checked on read |
| BIO-S1 | stated: Maxim binds origin in `bind_observation_input`; OD-C25 with BIO-B1 |
| BIO-S2 | fixed: §12.2 entry |
| BIO-S4 | fixed: `unsaid` returned in v1 |
| BIO-S5 | fixed: §12.2 entry; save items |
| BIO-S6 | fixed: credit per kind (`sem_stimuli.md` §6.2) |

## NITs

Folded: Exec N1–N7; A-N1 (in the folded rows; other designs' `engine.text` left, outside), A-N2, A-N3, A-N4, A-N6 (title,
checklist links); W-N1 (the prefix; the mapping's types left), W-N2, W-N4; C-N1; DR-N1, DR-N3, DR-N4, DR-N5; TR-N1–N6;
BIO N1–N3. Left: A-N5 (line citations in `audit.md`; pre-existing, outside), A-N6's D-BF5 rule (a check when NPC memory
is first seeded, Phase 4), W-N5's "v1's kinds" sentence (cut for budget), C-N2 and DR-N2 (part 11, the save).

## Ledger corrections

The README's ledger overstated: Exec S3 and DB-S2 weren't in `sim_core.md` §14 (now folded above); ATR-S2's fold is
the authoritative-speech rule, not the sentinels (TR-N6); ATR-N4 and N5 were already folded; ATR-S7's §5.2 bullet
wasn't rewritten (now is). The round-1 commit was reviewed uncommitted and committed unchanged (coordinator, noted).
