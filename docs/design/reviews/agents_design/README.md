# Agent line part 0: the agent half's acceptance and its formats

The design review of part 0 (`docs/plans/next_steps/agents_0_design.md`): the folds of `reviews/npcs_v3_1/` into the
frozen agent half (`npcs_and_sem.md` §2–§7, `boundaries.md` §7, §5.3's agent rows and §8.3), every format's field set
at its one owner, and the rulings the brief lists. Paper only. Lenses: Executor, Architecture, Wire integrity,
Bio-faithful integration, Concurrency and lanes, Determinism and replay, and Trust boundary. Each reader works
independently and reports verbatim in `round1_<lens>.md`. Reviewers, not the author, set every status (O25): the
ledger below is the author's claim until a reviewer marks it.

## The stop rule (`docs/plans/next_steps/rules.md`, written before round 1)

- A BLOCKER or SHOULD-FIX is folded, or goes to the owner for a ruling.
- If a fold changes text, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the delta
  round finds goes to the owner, not to another round. Mechanism findings move to the build part that tests them,
  each deferred by a reviewer with that part as the trigger; contract blockers fold or the owner overrules them.
- A NIT is the author's call, folded or left, recorded with its reviewer's trigger.

## Evidence run for this part

- **OD-A20's gates** (`od_a20_probe.md`): pymaxim 1.3.5 with Maxim's `time.time` frozen; gates (a) and (c) red,
  green under the plant. The old spec read the wall clock in the test and raced the spawn window.
- **Citations** moved to pymaxim 1.3.5 (the lock) and Maxim `origin/main` c4d5e637f for the pid; the inner-loop
  claim re-derived at `runtime/loop_execute.py:272-281`.
- **import-linter 2.17** (lock-135 A3), read in the installed source: a forbidden pair is skipped only when both are
  the same module, nested modules in one layer are refused, and `protected` checks direct imports only.
- **Another agent's origin**: Maxim binds an `npc_turn` as `UNKNOWN` (`voice_turn_gate_1519_approach.md:219`), so no
  Phase 3 item.

## The formats settled (each at its one owner)

| Format | Owner | Settled here |
|---|---|---|
| Channel codec | `npcs_and_sem.md` §6.6, marker `codec.kinds` | `load hello step step_output resume pending thought_output settle consolidate save purge shutdown ack error`, each with fields; `codec_version` 1, `kind`, `actor_id` on every frame |
| The pid | §6.6 "the pid check" | Maxim's `PhysicalEventId` join form; `agent_id` = npc_key, `session_id` the host's, `seq` rising; null legal until G17 |
| `Receipt` | `sem_stimuli.md` §6.2, marker `receipt.kinds` | `(seq, caused_by, kind)`, keyed `(actor_id, seq)` never the pid; kinds add `superseded` and `agent_down` |
| `BoundFrame` | `sem_stimuli.md` §4.2 | an agent holds only its last one; none pins a `Frame`; carries `registry_digest` and `bindings_digest` |
| Arrival record | `npcs_and_sem.md` §5.2 | on `publish_arrival` (needs pymaxim ≥ 1.3.6): player and another NPC `UNKNOWN`, authored narration `SIM`, no player `OPERATOR` |
| Intent log's agent fields | `sim_core.md` §14 | `root_id`, `segment`, `session_id` derivation, per-NPC lanes on `join`; boundaries §6 and npcs §6.6 link there |

## The rulings the brief asked for

- **OD-A20's gates** redesigned with a frozen clock; both measured red on 1.3.5 (`checklists.md`, the agent line).
- **lock-135 A3**: `sem_stimuli.md` §7.3 states the 2.17 rule; part 1 reruns the toy at 2.17.
- **Unicode**: no pin; the log keeps the text and the header records `unicodedata.unidata_version`.
- **A refused build**: the `join` line is logged and refused at stage 2 (id consumed), then `agent_failed(build)`; no
  new line kind (`sem_stimuli.md` §3.2).
- **D-BF5**: no run inside the douse gap's window may seed lived NPC memory (the douse Known gap).
- **Windows NPCs**: a Known gap (`known_gaps/real-npcs-run-on-macos-and-linux-only.md`), not a Phase 3 item.
- **Slice 2's four gaps** as Phase 4 bars in `roadmap.md` (OD-C21 to OD-C24).

## Fold ledger: `reviews/npcs_v3_1/` (author's claims; a reviewer sets each status)

Architecture and trust (`architecture_trust.md`):

| Finding | Where folded, or why not |
|---|---|
| ATR-B1 `-I` drops the hash seed | §6.6 "The process": `-s -P`, seed per log lineage |
| ATR-B2 no HOME → real home | §6.6 environment: HOME, XDG, TMPDIR, HF_HOME under the agent home |
| ATR-S1 inherited stdio | `agent_channel.md` §2: stdin and stdout DEVNULL, stderr to a 64 KiB host ring |
| ATR-S2 model gateway replies ungated | `agent_channel.md` §10: a model door returns its refusal value, counted in `checks`; part 3's gate row |
| ATR-S3 guest-triggerable death | §6.6: protocol refusals vs value refusals |
| ATR-S4 second doors unassertable | §6.6 `checks`: model-door counts |
| ATR-S5 writer promise unenforceable | §6.6 `checks` and the host's value bites; mechanism deferred to part 2 as a test |
| ATR-S6 self-reported provenance, purge | §6.6: provenance lower bound; codec `purge(source_actor, source_session)` |
| ATR-S7 tool gate in the worker | `boundaries.md` §5.3 rows: the host's channel decoder; `execute` is defence in depth |
| ATR-S8 dead-worker semantics | §6.6 hung or dead: pending cancelled as `agent_down`, restart from the snapshot |
| ATR-S9 step frame unspecified | codec `step` carries the agent's own `BoundFrame` |
| ATR-S10 worker-held budgets | §4.7 caps (body and home bytes); rlimits in `agent_channel.md` §3; a breach is a value refusal (§10) |
| ATR-N1 to N7 | N1, N2 (`hello`), N3 (decode, NFC, cap), N6 (ceiling per kind), N7 (HMAC key) folded in §6.6; N4 and N5 left to part 3's validator tests |

Executor and Wire (`executor_wire.md`):

| Finding | Where folded, or why not |
|---|---|
| B1 hash seed | as ATR-B1 |
| B2 resume guard can't go red | §6.6: the double folds its step count and staleness verdict into the agent-state digest |
| S1 §6.2 builds the old port | §6.2 first bullets now cite §6.6's signature and codec |
| S2 header save location | §6.6: header in the save's host header (O230) |
| S3 record kinds not in the log | `sim_core.md` §14's agent fields; `boundaries.md` §6.3 links there |
| S4 O13 contradicted silently | §6.3 "fresh interpreter, never forked"; reviewer to check the owner row |
| S5 channel module unnamed | left to part 2 (open item below) |
| S6, S7 correction_1 and OD-A19 | moot: OD-A19 withdrawn (`roadmap.md`) |
| S8 no HOME | as ATR-B2 |
| S9 DET-S1 reversed | §6.6 and `boundaries.md` §6.3: the rerun feeds `floor_event` and `reply_landed`, tier 2 |
| N1 to N8 | N3, N4 (`think(thought_id, …)`) folded; N1, N2, N5, N6 outside part 0's files or moot; N7 and N8 left for reviewers to rule |

Determinism and bio (`determinism_bio.md`):

| Finding | Where folded, or why not |
|---|---|
| DB-B1, DB-B2 OD-A19 and correction_1 | moot: OD-A19 withdrawn |
| DB-B3 resume plant can't go red | as Exec B2 |
| DB-S1 resume tick unpinned | §6.6: resume at the landing tick; reply held whole until OD-A25 |
| DB-S2 records unregistered | `sim_core.md` §14 |
| DB-S3 offset-and-scale test | §6.6: offset-only end-to-end test |
| DB-S4 resume equivalence | as Exec B2 and ATR-B1 |
| DB-S5 modelled part of a gap | §6.6 option (a): lateness heard as words (owner question) |
| DB-S6 no ceiling | §4.7 caps on floor-holding acts and total hold |
| DB-S7 unsaid remainder lost | §4.3: dropped on purpose, delivered prefix in `cancelled`; §12.2 entry |
| DB-S8 §12.1 item 6 | §12.1 item 6 now only points at O16 and §4.5, claiming no cure (author's claim, after delta 1) |
| DB-S9 Yagishita pushback | exists as OD-A21 |
| DB-S10 earlier sections contradict §6.6 | §2.2, §2.3, §3.x, §4.x re-pointed |
| DB-N1 to N7 | N3 (P0 stop latency in the prefix) and N7 folded; the rest left with the part that tests them |

## O82

The round's Executor reader sets the reviewer statuses of `reviews/npc_inspector/fold_delta.md`.

## Round 1 (2026-12-19)

Seven readers (`round1_<lens>.md`) read commit `463191d0`: 23 BLOCKERs, 48 SHOULD-FIXes, 38 NITs, sharing six root
causes. Their statuses for the ledger above are in their reports; where they differ from the ledger, theirs stand.
The author's fold is `fold.md`. Under the stop rule one delta round reads the fold's diff, and no round follows it.

## Delta 1 (2026-12-19)

Seven readers (`delta1_<lens>.md`) read `463191d0..c727f2c1` and `agent_channel.md` whole. Every round-1 BLOCKER is
fixed; 6 new BLOCKERs, 31 SHOULD-FIXes and 35 NITs, all six BLOCKERs in text round 1's fold added. The author's fold of
the contract findings is `delta1_fold.md` (unchecked by any reader); mechanism findings went to the parts their readers
named. The rounds stop here.

## Open owner questions

1. `boundaries.md` §6.2 (accepted world half) now admits a non-null `invocation` that passes the pid check, where it
   refused every non-null (record v2). Recommendation: accept, because the double mints pids.
2. ~~`sim_core.md` +93 words~~: withdrawn; cut to its budget (A-S7).
3. ~~Speaker trust~~: ruled (O241, 2026-12-19): `UNKNOWN` for all; the Phase 3 item is OD-C25, a question to #1729's
   plan, unfiled until the owner's go.
4. DB-S5 option (a), lateness heard as words, now a Known gap file. Recommendation: accept.
5. Windows NPCs as a Known gap, corrected for macOS's missing memory cap (TR-S1). Recommendation: accept.
6. ~~Where the channel contract lives~~: ruled (O241): `agent_channel.md`, reviewed whole in the delta round. Its
   `codec.kinds` marker satisfies the brief's exit test there (coordinator, 2026-12-19).
7. The acceptance itself, as its own decision record: the delta's contract fold is the author's, unread by a
   reviewer, and its mechanism deferrals need the owner's acceptance (the stop rule). Recommendation: accept, with
   the items under "Open items" left to their owners.
8. `npc_inspector.md` §3 says a worker restart opens a segment, now false (O243); the ruling covered §7 and §8 only.
   Asked through the coordinator to extend it to that sentence. Recommendation: fix it.

## Open items, not this part's

- The agents_1 and agents_3 briefs name `welcome` where the codec has `load`.
- `inference_gateway.md` §2 spawns a gateway "like a worker … `spawn`, `-I`"; the worker is now `Popen` with `-s -P`
  (`agent_channel.md` §2); its §3 must also carry `actor_id` (§4). Carried by `phase1/ig-worker-errata`, after part 0
  merges (Exec S1, AD-S7).
- Decisions taken: O241 (owner's rulings), O242 (corrects O13), O243 (amends O43, O44, O45); roadmap OD-C25.
- Exec S5's channel module name goes to part 2.
- `publish_arrival` with `origin` and `addressed` needs pymaxim ≥ 1.3.6.
