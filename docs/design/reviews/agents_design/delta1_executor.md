# Agent line part 0, delta 1: Executor lens (2026-12-19)

Reader: Executor. Tree: `phase1/agents-design` at `c727f2c1` (clean). Read: `docs/code_review.md`, my
`round1_executor.md`, `fold.md`, the README's "Round 1" and "Open owner questions", `git diff 463191d0 c727f2c1 --
docs/` (stat, then boundaries, sem_stimuli, sim_core, inference_gateway, inference_placement, npc_inspector, roadmap,
checklists, decisions), `agent_channel.md` whole, O241–O243, and every section the changed contracts reach (`npcs_and_sem.md`
§4.7, §6.6, §12.2; `inference_gateway.md` §2–§3; `inference_placement.md` §2.6; `bodies.md` §6.2–§6.3;
`npc_inspector.md` §2, §3, §7, §8; `checklists.md` part 2, part 5, OD-A20). Ran: `lint_standards.py --base
origin/main` (PASS, 0 findings); word counts against `origin/main` and `463191d0` (every existing design at or under
its main count: npcs_and_sem 14891 ≤ 15803, boundaries 10621 ≤ 10643, sem_stimuli 5841 ≤ 5885, sim_core 3755 ≤ 3755,
npc_inspector 4282 ≤ 4326; `agent_channel.md` 1823 ≤ 6000); greps for every renamed or retired term. Maxim not read:
nothing here needed it.

**Counts. Round 1 (16 findings): 12 fixed, 1 deferred, 1 fixed with a deferred residue, 1 open in part, 1 fixed with
residue carried as a new finding. New: 1 BLOCKER, 3 SHOULD-FIX, 6 NIT.**

The verdict first: the fold is real. All five of my round-1 BLOCKERs are fixed in the tree, and I checked each one in
the tree, not in `fold.md`. The one new BLOCKER is a contract the fold added: `agent_channel.md` §3 pins `TZ=UTC0` in
the shipped worker environment. `npcs_and_sem.md` §12.2 forbids exactly that, and the pin hides OD-A20 (c) on the
shipped path.

## Round-1 statuses (set from the tree)

| Id | Status | Evidence |
|---|---|---|
| B1 continuation body | fixed | `agent_channel.md` §6: `load.bodies` `[{thought_id, body}]` from the last save; `ack.bodies` for `save` and `purge`; `body_unknown` (§8) for a body that doesn't match. Bytes are base64 (§4). The budget is `npcs_and_sem.md` §4.7 ("continuation-body … bytes, checked before the host stores them") |
| B2 whole field sets | fixed, residue as new S2 | `agent_channel.md` §7 shapes intents (`{kind, params, target, apply_us, pid}`), writes, arrivals and `checks`. Host-minted `seq` (`next_seq` plus index; `boundaries.md` §6.2). `codec.errors` registered (§8, `contracts.md`). Encodings in §4. `speak`/`retrievals` dropped. Still unshaped: `requests[].trigger`, `checks.threads`/`bites`, `ack.purged`'s stores, `arrival.speaker` (new S2) |
| B3 unregistered log vocabulary | fixed; `bindings_invalid`'s registration deferred | `model_door_refused` is now a `checks.doors` count (`agent_channel.md` §7, `npcs_and_sem.md` §6.6 "more doors"). `thought_failed(validation)` is gone; `truncated(…, validation)` is IP §2.6's registered reason. A restart logs only `agent_ready`. `bindings_invalid` is named at `sem_stimuli.md` §3.2. Its owner, `refusals.py`/`generated/refusals.md`, gets it from the `phase1/agents` PR that applies binding tables at `join` (`bodies.md` §6.2: "binding tables wait for `phase1/agents`, O184"). Trigger: that PR. Its golden refusal fixture must name it |
| B4 channel's home | fixed, residue as new N5 | `boundaries.md` §3: `simcore.host.agent_channel` (gate, §5.3) and `simcore.host.agent_worker`, layer 8, outside the sealed set; §5.2's registry rule says the channel has a row per kind both ways; `agent_channel.md` §1 |
| B5 OD-A20 gate 1 | fixed | `checklists.md` "OD-A20's divergence": gate 1 is `TZ=UTC0` against `TZ=XXX+12` at one frozen instant, as I verified in round 1. Gate 1b is the separate (b) date step, stated to stay red under a UTC fix. The test-only entry is under `tests/` (my N7) |
| S1 header save home | deferred (part 11) | `checklists.md:541-542` lists save v1's agent items: host header (O230), each NPC's next seq, the machinery clock's value with decay-on-load forced off, each home. Trigger: part 11 (save v1) |
| S2 O13 stale | fixed | O242 `corrects: O13` (`Popen -s -P`, socketpair, allowlist); index row O13 reads "live; corrected by O242" |
| S3 `root_id`, hash seed | fixed | `boundaries.md` §6.3 "The agent fields": `root_id` from the OS's random source, logged; run seed and `PYTHONHASHSEED` derived from it, as inputs, never environment entries |
| S4 stale copies | open in part | Fixed: `roadmap.md` (no "reserved and unfilled" line), OD-A18 row now `agent_down`, `npc_inspector.md` §7/§8 key. Still stale: `npc_inspector.md` §2 cites OD-A15 for the audit record at lines 69, 73, 81 (my round-1 bullet named §2, and O241 (2) covered §7/§8 only). `npc_inspector.md:150` (§3) "a worker restart opens a segment" contradicts O243 (README owner question 8). Both are outside part 0's files and need the coordinator |
| N1 BF3 heading | fixed | `npcs_and_sem.md:805` "BF3-1, BF3-2, BF3-4 to BF3-6" |
| N2 import-linter | fixed | `sem_stimuli.md` §7.3 scopes the skip to `as_packages = false`; `boundaries.md` §8.1 now says 2.17 |
| N3 Q7 | fixed | `sem_stimuli.md` §11.2: "the session opens in build, before `hello`" |
| N4 `welcome` | fixed | `sem_stimuli.md` §3.2 names `load` and `BoundFrame` only (briefs 1 and 3 still say `welcome`: README "Open items") |
| N5 fd number | fixed | `agent_channel.md` §2 argv `--fd <n>` |
| N6 `hash_flag` | fixed | dropped; `hello.hash_probe` against a reference child spawned once per lineage under its seed |
| N7 test-only entry | fixed | `checklists.md`: "a test-only entry under `tests/`, never `simcore.host.agent_worker`" |

## New findings

### BLOCKER

**B1. The shipped worker pins `TZ`, which §12.2 forbids, and the pin masks OD-A20 (c)**
(`agent_channel.md::§3`; `npcs_and_sem.md::§12.2` OD-A20 entry, `::§3.1` prompt test). **Contract.**

The fold added `TZ=UTC0` to the worker's allowlisted environment. The previous §6.6 had no `TZ` (checked at
`463191d0`). `npcs_and_sem.md` §12.2, unchanged, says of OD-A20: "No workaround (no faked time or pinned `TZ` in
production)", and it keeps (c) ("a replay in another timezone differs") as an open divergence. The project's rule is
to push back on Maxim and never work around it in this repo.
*Scenario:* part 2 builds §3 as written. Every shipped NPC's `TemporalSignature.from_timestamp` now runs in UTC, so
(c) never shows on the shipped path. OD-A20's gate 1 still goes red, but only through its test-only entry, which
overrides `TZ`. The divergence §12.2 reports as open is closed in play by a pin the same document rules out, and the
argument to Maxim loses its shipped-path evidence. §3.1's prompt test, which renders "in two processes with `TZ` set
13 h apart", now tests an environment the shipped worker can never have. A part-2 reviewer holding §3 and §12.2 side
by side can't satisfy both.
*Fix (unverified):* a ruling either way. Either drop `TZ` from the allowlist and pass the host's own value through
(the divergence stays visible, as §12.2 intends), or the owner reverses §12.2's "no pinned TZ" in a decision record
that names the trade, and §12.2, §3.1's test and OD-A20 (c) are re-stated to match. This is a contract (the
environment is in `agent_channel.md`'s "What it owns"), so it can't move to a build step.

### SHOULD-FIX

**S1. The gateway still spawns with `-I` "like a worker", and §5's pairing rule breaks its `cancel`**
(`inference_gateway.md::§2` "Spawning", `::§3`; `agent_channel.md::§2`, `::§5`). **Contract.**

The fold re-pointed both lines. Line 42 now says "spawned like a worker (`agent_channel.md` §2): `spawn`, `-I`". §2
says `Popen` and "Never `-I`", so the sentence contradicts the section it cites. The README lists this as left to that
design's owner, but this branch wrote the contradiction. Also, §3 there now says "The worker codec's rules apply
(`agent_channel.md` §4–§5)". §5 is new in the fold: "One message outstanding per worker", and "a frame answering
nothing … is a protocol violation". The gateway's own table has `dispatch` and `cancel` (by `attempt_id`), and the
thinking lane runs calls concurrently.
*Scenario:* the gateway builder follows the cited rule. Either a `cancel` sent while its `dispatch` is outstanding is
a protocol violation and kills the gateway, or every inference call through one placement is serialised, against
`inference_placement.md`'s lane. *Fix (unverified):* cite §4 alone (framing and encodings) from the gateway, and
correct line 42's mechanism, or have the coordinator queue both as one edit with the owner.

**S2. Four nested values are still names without shapes** (`agent_channel.md::§6`, `::§7`). **Contract.**

- `step_output.requests[].trigger` is "the input it answers". Its form isn't stated: an arrival's index, `(actor_id,
  seq)`, a percept id? It keys §4.7's "follow-up chain length per triggering input", and the worker supplies it.
  Whether the host checks it against what it delivered is also unstated. A worker (or the double) that names a fresh
  trigger on each follow-up escapes the per-input cap, and only the per-minute cap is left.
- `checks.threads` (presumably `hello`'s `[[name, count]]`) and `checks.bites` (a count? a per-sensor list?) aren't
  shaped. `agent_channel.md` §10 makes "a thread or bite mismatch" fatal, so a part-3 codec and its golden frames
  have to invent the very value a fatal check compares.
- `ack.purged` is `{store: count}`. The store names have no vocabulary: are they Maxim's store names, as in a write's
  `store`?
- `arrival.speaker`: `actor_id`, `npc_key` or a display name? The type differs by `speaker_class`.

*Scenario:* the round-1 B2 scenario, made narrower. Part 3 freezes golden fixtures with invented shapes, and no
contract holds a part-3 reviewer to them. *Fix (unverified):* one line per value in §7.

**S3. The fold's id rules left stale copies in files part 0 owns** (`checklists.md` "Crash recovery (O44, O45)",
"Replay ids (O43, O45)"; `roadmap.md:417`). **Contract (one owner).**

- `checklists.md:787` reads "a dead worker's in-flight pids each get a typed `agent_failed` refusal receipt", and its
  test asserts pids "settle … the in-flight ones as `agent_failed`". The receipt kind is `agent_down`
  (`sem_stimuli.md` §6.2 `receipt.kinds`). `agent_failed` is a log record, not in `receipt.kinds`.
- `checklists.md:789` derives `session_id` "from the log header (the root id, the NPC key and the segment number)".
  O243 adds `life` (`boundaries.md` §6.3). A test written from the checklist misses the restart case O243 exists for.
  Its "restore … opening segment k+1" test also has no restart counterpart: kill a worker, restart without a restore,
  and assert that no new pid equals a logged one.
- `roadmap.md:417` (Phase 4 exit): pids in flight at a worker's death settle as "(`agent_failed`, O44)".

*Scenario:* part 5 writes the settle-once test from the checklist and asserts receipts of a kind the receipt reader
refuses, or the test passes on restores and never covers a restart. *Fix (unverified):* re-point the three lines to
`agent_down`, `boundaries.md` §6.3 and a restart leg.

### NIT

- **N1** (`O243`; `boundaries.md::§6.2` "The record's `seq`"). "Never reused in the lineage … so `(actor_id, seq)`
  names one record" holds per lineage. It doesn't hold per log file: restoring an older save rolls the saved counter
  back, so the abandoned tail and the new segment can hold the same `(actor_id, seq)`, as they already can the same
  `actor_id`. O243's "O44's high-water floor holds by construction" is true of pids (through `segment` and `life` in
  `session_id`), not of this counter. Say "within a lineage" wherever the join key is stated, so a whole-file reader
  (the inspector) doesn't join across a fork. Contract wording.
- **N2** (`agent_channel.md::§8`). `frame_order` is the worker reporting a bad `BoundFrame`, which is the host's
  defect, but it ends the agent as `protocol`, and §10 defines that as "what only a broken or hostile worker sends".
  The tier-3 flag and the inspector's reason then blame the worker for a host bug. Contract (reason mapping).
- **N3** (`agent_channel.md::§4`). "Its length checked against its kind's ceiling before allocation": the kind is
  inside the body, so it is unknown when the length prefix arrives. §5's one-outstanding rule makes it buildable as
  the largest ceiling among the expected reply kinds. Say so. Mechanism, part 3.
- **N4** (`agent_channel.md::§5`; `boundaries.md::§6.3`). "EOF before shutdown is acknowledged is a protocol
  violation (`crashed` for EOF)" gives two reasons for one event; §11's list suggests `crashed`. "1 plus the first 8's
  integer modulo 4294967295" parses two ways, and one of them yields seed 0, which disables hash randomisation.
  Contract wording.
- **N5** (`boundaries.md::§3` vs `::§8.1` table; `sem_stimuli.md::§7.3` `maxim-through-adapters`). §3 gives
  `simcore.host.agent_worker` "the atomic save", and §8.1's table still gives `engine.adapters.agents` "agent-state
  save". §7.3 says "the worker module joins `allowed_importers`" without naming it. If that is `agent_worker`, the
  host layer's external allowlist gains `maxim` (`test_input_allowlist`). If it is `adapters.agents`, say so. Mechanism,
  part 2.
- **N6** (`agent_channel.md::§6` `save`). "A save any worker fails is refused whole" doesn't say what happens with an
  NPC that has no live worker, parked after `agent_failed(build)`. Read literally, one permanently failed NPC either
  blocks every save or is saved from a snapshot the rule doesn't name. Mechanism, part 11.

## For the stop rule

B1 is a contract BLOCKER and has to fold or be overruled by the owner. S1–S3 are contract SHOULD-FIXes, each a few
lines. N3, N5 and N6 are mechanism NITs; I defer them to part 3, part 2 and part 11 respectively, each as its trigger.

## Status check (2026-12-20)

Read at HEAD `0b78789c` (`git diff c727f2c1 0b78789c -- docs/`, the sections each finding names); statuses only, no
new findings.

| Finding | Status | Evidence |
|---|---|---|
| B1 `TZ` pin | fixed | `agent_channel.md` §3: "no `TZ`: the worker keeps the machine's zone", citing `npcs_and_sem.md` §12.2, whose "no … pinned `TZ` in production" (line 1100) now agrees |
| S1 gateway `-I`, §5 pairing | open | `inference_gateway.md` §3 now cites `agent_channel.md` §4 alone (pairing half fixed), but §2 line 42 still says "spawned like a worker (`agent_channel.md` §2): `spawn`, `-I`" against §2's "Never `-I`". Queued to the owner via the coordinator (README "Open items"); no part or build step is named as its trigger |
| S2 unshaped values | fixed | `agent_channel.md` §7: `trigger` is `{tick, source, index}`, one naming nothing delivered a protocol violation; `checks` is `{threads: [[name, count]], doors, bites: count}`; `purged`'s store names typed as a write's; `speaker` is `[actor_id, session_id, seq]` |
| S3 stale id copies | fixed | `checklists.md:788-794`: `agent_down`, a restart leg, `session_id` over root id, segment, NPC key and life (`boundaries.md` §6.3); `roadmap.md:417` reads `agent_down` |
| N1 "in a lineage" | fixed | `boundaries.md` §6.2 (lines 405-406): "`(actor_id, seq)` names one record in a lineage", at the join key's owner |
| N2 `frame_order` as `protocol` | open | `agent_channel.md` §8 still ends `frame_order` as `protocol`, §10 still defines that as what only a broken or hostile worker sends; `delta1_fold.md` "Left, the author's call" gives no reason, so it can't be `rejected` |
| N3 ceiling before allocation | fixed | `agent_channel.md` §4: "checked against the largest kind's ceiling before allocation and against its own kind's once decoded" |
| N4 EOF reason, seed formula | fixed | `agent_channel.md` §5: EOF, broken pipe or reset before shutdown is `crashed` alone; `boundaries.md` §6.3: `(run_seed mod 4294967295) + 1`, never 0 |
| N5 save module, importer | deferred (part 2) | `agent_channel.md` §1 names `agent_worker` as the importer, but `boundaries.md` §8.1's table (line 635) still gives `engine.adapters.agents` "agent-state save"; mechanism, trigger part 2 |
| N6 save with a parked NPC | deferred (part 11) | `agent_channel.md` §6 `save` still silent on an NPC with no live worker (the `ack` clause covers over-cap bodies only); mechanism, trigger part 11 (save v1) |
| Round-1 S4 (left open in part) | fixed | `0b78789c`, on the owner's relayed go: `npc_inspector.md` §2 cites OD-A18 (lines 69, 73, 81); §3 line 150: "A worker restart opens none: it is a new life" |

Counts: delta-1 new findings (1 BLOCKER, 3 SHOULD-FIX, 6 NIT): 6 fixed, 2 deferred (N5 part 2, N6 part 11), 2 open
(S1, N2). Round-1 S4: fixed. No fold introduced a defect into the text it fixed.

## Status check 2 (2026-12-21)

Read at HEAD `b36db7c4` (`git diff 0b78789c b36db7c4 -- docs/`, the sections each finding names); statuses only, no
new findings.

| Finding | Status | Evidence |
|---|---|---|
| S1 gateway `-I`, §5 pairing | deferred (`phase1/ig-worker-errata`) | `inference_gateway.md` untouched by this commit: §3 (line 73) cites `agent_channel.md` §4 alone; §2 line 42 still says `-I`. `delta1_fold.md` "Status-check fold" and README line 143 carry it to `phase1/ig-worker-errata`, after part 0 merges. Trigger: that branch |
| N2 `frame_order` as `protocol` | fixed | `agent_channel.md` §8: `frame_order` "names the host's own defect, so the host stops loudly", as `sem_stimuli.md` §4.3's non-finite rule, "never blaming the agent"; only `bad_frame`, `wrong_kind`, `version` end it as `protocol`; no other design maps `frame_order` |
| N5 save module, importer | deferred (part 2) | `boundaries.md` §8.1 table (line 634) still gives `engine.adapters.agents` "agent-state save"; `checklists.md` "Deferred to the parts by part 0's status check", part 2, now carries it |
| N6 save with a parked NPC | deferred (part 11) | `agent_channel.md` §6 `save` unchanged on a worker-less NPC; `checklists.md` same list, part 11, carries it |

Counts: delta-1 new findings (1 BLOCKER, 3 SHOULD-FIX, 6 NIT): 7 fixed, 3 deferred (S1 `phase1/ig-worker-errata`, N5
part 2, N6 part 11), 0 open. Round 1: no row open. This commit introduced no defect into the text it fixed.
