# Round 1, Determinism and replay: agent line part 0

**Lens:** Determinism and replay. **Date:** 2026-12-19. **Read:** `git diff origin/main` over `docs/design`,
`docs/plans`, `docs/roadmap.md` and `docs/known_gaps`, the untracked `reviews/agents_design/README.md` and
`od_a20_probe.md`, `src/simcore/host/{intent_log,intent_log_v0,lane_chains,environment,recorder}.py`, `phase1/bodies-state`'s
v2 log at `5939c8da`, and pymaxim 1.3.5 as installed in this worktree's `.venv`.

**Runs:**
- `env -i PATH=/usr/bin PYTHONHASHSEED={0,123} .venv/bin/python {-s -P | -I | -E | -s} -c '…hash("abc")…'` on Python
  3.14.6. `-s -P` honours the seed: seed 0 gives `-4594863902769663758` with `hash_randomization` 0, and seed 123 gives
  `-6019719312852672851` with `hash_randomization` 1, the same as `-s` alone. `-I` and `-E` ignore it. So §6.6's `-s -P` choice is right (verified). `hash_flag` is 1 both
  for a random seed and for any pinned nonzero seed, so only `hash_probe` can tell them apart (N3).
- `bool(datetime(1970,1,1))` gives `True` (S3).
- Grepped the installed `maxim/` for wall reads, `uuid4` and `or time.time()` fallbacks (S3, S5).

---

## BLOCKERs

### DR-B1: an agent restart either changes every NPC's `session_id` or re-mints pids already logged

**Where:** `npcs_and_sem.md` §6.6, "A hung or dead worker" ("Restarting from the last snapshot … is a host control
record that opens a new log segment (O45)"); `sem_stimuli.md` §4.5's lifecycle table (row "restart": log record
`agent_ready`, no segment); `sim_core.md` §14, "The agent fields" (`segment` is a header field, "one more per
restore"; `session_id` = H(`root_id`, `segment`, `npc_key`)); §6.6, "the pid" ("whose `session_id` isn't the host's,
or whose `seq` doesn't rise, is refused").

**The defect.** Two owners say different things about a worker restart, and neither reading works with the new §14
derivation.
- **If a restart opens a log segment (§6.6):** `segment` is one header-wide integer, so the restart changes
  `session_id` for **every** NPC, not only the one that restarted. The other workers got their `session_id` once, in
  `load`, which is sent only "first on every spawn". Their next non-null pid carries the old `session_id`, fails the
  pid check, and is a protocol violation, so each of them gets `agent_failed(protocol)`. The format also has nowhere
  to open a segment in mid-log. A segment is a header (line 1), and its chains "start from 32 zero bytes per segment",
  but a "host control record" is a line inside the log.
- **If a restart is only `agent_ready` (§4.5's table):** the segment doesn't change, so the restarted worker keeps its
  `session_id`. Its sequencer comes from the snapshot's high-water seq, which is below the seqs it minted between the
  snapshot and the crash. It mints `npc:S:k` again for a `k` already logged. That is the collision O44's floor
  prevented, and O45 removed the floor only because segments made collisions impossible. The "seq doesn't rise"
  check then refuses the first pid, so the agent fails with `protocol`, restarts, and fails again: a restart loop.

**Failure scenario.** In a test with the double and two NPCs, NPC A's worker is killed, and the host restarts it from
its snapshot. Under §6.6, NPC B's next `step_output` carries a pid with segment 0's `session_id`, and B is refused
and killed. Under §4.5, A's first post-restart intent reuses a seq that A already logged, and A is refused, killed,
restarted and refused again.

**Why it's a contract blocker.** Every fix (a per-NPC restart epoch in the derivation, `session_id` re-sent to every
worker, or the O44 floor restored) changes a frozen field set or an owner ruling. (Unverified.)

### DR-B2: the agent half's seeds have no field to travel in

**Where:** `npcs_and_sem.md` §3.4 ("the host derives the agent namespace from the log header's run seed"; Maxim's
streams take `base_seed` "from this tree's run seed", O40); §6.6, "The environment" (`PYTHONHASHSEED` "pinned per log
lineage and recorded in the header, so a restore keeps it"); §6.6's codec, `load`; `sim_core.md` §14's agent fields;
`boundaries.md` §6.3 (lists "the run seed" and "the worker's `PYTHONHASHSEED`" in the environment);
`src/simcore/host/intent_log.py::HEADER` and `ENVIRONMENT`; `src/simcore/host/environment.py::capture`.

**The defects.**
1. **No run seed in the header.** `HEADER` has no run-seed field, and §14's agent fields (`root_id`, `segment`,
   `session_id`, lanes) don't add one, although §14 is now named the owner of "the log's agent fields".
   `boundaries.md` §6.3 lists "the run seed" and §3.4 reads it from the header, but no owner gives it a field.
2. **No seed in `load`.** A fresh agent (`snapshot` null) needs Maxim's `base_seed`, or the derived per-stream seeds,
   to build `make_agent_rng` streams. `load` carries `npc_key`, `session_id`, the envelopes, two digests and
   `snapshot`, and nothing a seed can be derived from as §3.4 defines it. `session_id` won't do, because it changes
   per segment and §3.4 keys streams by `npc_key` and stream so they survive saves.
3. **The hash seed is in the wrong block.** `ENVIRONMENT.hash_seed` is filled by `capture()` from the **host's own**
   `os.environ` at every recorder start (`environment.py:63`), and the environment is report-only ("a mismatch
   downgrades, never refuses"). The design reuses that field for "the worker's" seed, pinned per lineage. A restore
   opens a new segment whose header re-captures the host's environment, so the lineage's seed is replaced by
   whatever the restarted host happens to have. A rerun treats the entry as a description, not an input, so it spawns
   workers with a fresh seed and silently downgrades.

**Failure scenario.** A save is restored in a new process whose own `PYTHONHASHSEED` is unset. The new segment's
header records `hash_seed: null`, and nothing tells the host what seed segment 0's workers ran under. The workers get
a different seed, and Maxim's set-ordered paths (DB-S4's failure scenario) diverge from the continuous run. On the
other path, part 4 implements `load` as frozen, finds no seed, and derives one from `session_id`, so every restore
re-seeds every NPC's streams.

**Why it's a contract blocker.** Part 0 claims every format's whole field set. The fix needs header input fields (run seed, the worker
hash seed) outside `ENVIRONMENT`, and a seed, or per-stream seeds, in `load`. (Unverified.)

### DR-B3: resume equivalence can't hold as stated under O45

**Where:** `npcs_and_sem.md` §6.6, "Resume equivalence" ("the same digest as a continuous run", double [now] and a
real-Maxim red gate); §14's derivation; O45.

**The defect.** Loading a save opens segment n+1, so after the load every NPC's `session_id` differs from the
continuous run's. The double mints pids from that `session_id`, and the pids reach agent state through the
sequencer, efference copies and every receipt's `caused_by` delivered in `BoundFrame`s. So the loaded run's
agent-state digest differs from the continuous run's **by construction**. The [now] test is red on correct code.

**Failure scenario.** Part 4 writes the test. It's red, and the author excludes `caused_by` and the sequencer from
the digest. A later bug that resumes a thought with the pre-save `basis_seq` and pids then passes.

**What the contract must say** (unverified): either compare under a stated `session_id` remap, or have the
continuous control cross a segment boundary at the same tick without a save.

### DR-B4: after a restore, a segment has nowhere to name the per-NPC lanes of NPCs already present

**Where:** `sim_core.md` §14 ("a `join` line carries their `lanes`, each `{name, key}`, and tick lines' `lanes` and
`lane_chains` cover them from the join's tick"); `intent_log.py::_SEM_SLOTS.lanes` (row-lane shape: `name`,
`derivation_version`, `producers`).

**The defect.** Per-NPC lanes are declared only on `join` lines. A restored segment starts with NPCs already
present, and it has no `join` lines for them. Its header's `sem.lanes` slot holds row lanes in a shape that per-NPC
lane keys don't fit (`npc_key`, `BoundFrame` version, receipt vocabulary, `bindings_digest`, reduce version, bound
row keys; `sem_stimuli.md` §5). So segment n+1 can't chain or replay-compare any NPC lane until each NPC rejoins,
and `sem_stimuli.md` §5 says a lane a logged NPC bound must be refused if it is missing or changed. **Failure
scenario:** save with two bound NPCs, restore, and replay segment 1. Its tick lines' `lanes` cover only the row
lanes, so the replay can't see a bound-lane divergence for either NPC. Or the writer emits NPC lanes that the
reader, holding them to "the header's lanes", refuses. The fix is a field: a header slot for the per-NPC lanes
standing at `first_tick`, or synthetic join lines (unverified).

---

## SHOULD-FIX

### DR-S1: per-NPC lanes contradict §14's unchanged first bullet, and their chain rules are unstated

**Where:** `sim_core.md` §14, first bullet (unchanged: `lanes` "over every chain in header order (by name)";
`lane_chains` "naming exactly the header's lanes") against the new agent-fields bullet; `lane_chains.py::Chains`.

**The defects.**
- **Membership.** Code: `Chains` has a fixed membership, set from the header. `advance` raises `RuntimeError` on any
  other name set, and `placed` refuses `lane_chains` that don't name exactly the header's lanes. The contract never
  says how membership changes.
- **The chain at a join.** Unstated: where a joined lane's chain starts (zero at the join tick?), and whether a
  join makes `lane_chains` due on its first line.
- **Order.** Unstated: where joined lanes sit in the combined hash's order. "Header order" doesn't cover them.
- **`leave`.** Unstated: whether a left lane drops out of the line or freezes.
- **Names.** Each NPC has two lanes (events and bound), both "named by `npc_key`". Unstated: how the two are told
  apart, and whether an `npc_key` may equal a row lane's name.
- **The key.** The `key`'s form in `{name, key}` isn't given (a digest of what?).

**Failure scenario.** Writer and replay pick different chain starts or orders: every line after the first join is
refused, or two NPC lanes alias.

**Can the reader be extended?** Yes. `phase1/bodies-state` already chains migrations
(`INTENT_LOG = Format(…, 2, …, migrations={0: from_v0, 1: from_v1})`, each version's lines checked in their own
form). A v3 row with `from_v2` keeps the committed v0 and v1 fixtures readable. The header needn't change (`root_id`, `segment` are in v1). `Chains` is the
module that must change, and the contract has to say how first.

### DR-S2: the pid check's "seq rises" has no stated scope

**Where:** §6.6, "the pid". The text doesn't say what the seq must rise relative to: the channel's lifetime, the
`(agent_id, session_id)` pair, or the NPC across the lineage. After a load, the sequencer continues from the agent
home's high-water mark, while the host may hold a higher logged seq for that NPC under the previous `session_id`.
**Failure scenario:** a host that keys the check per NPC refuses every pid after a load, and the NPC dies with
`protocol`. State the scope as per `(agent_id, session_id)` and fresh per spawn (unverified). The scope interacts
with DR-B1.

### DR-S3: DET-N5's re-derived reason is wrong, and "one residual" understates the wall reads at 1.3.5

**Where:** §6.6, "The machinery clock's zero (DET-N5)"; `reviews/agents_audit/citations_135.md:88`.

**The defects.**
- **Not a zero site.** `memory/base.py:31` is `self.timestamp = timestamp or datetime.utcnow()`. A `datetime` is
  always truthy (measured: `bool(datetime(1970,1,1))` is `True`), so the fallback fires only on `None`, never on a
  zero instant. It doesn't justify "a fixed nonzero offset". It is a different hazard: a live wall read on the
  `store_raw` path (`base.py:79`), with a `uuid4` record id two lines above it (`base.py:28`). My grep found no
  remaining `or time.time()` fallback. That leaves the offset with no cited reason. It may still have one, since I
  didn't prove there is no `if not stamp:` form.
- **More than one wall read remains.** At 1.3.5, `agents/prompt_builder.py:1231` and `:2456` call `datetime.now()`
  directly and render it into every question prompt. The comment there says so: "Both prompts carry the date and
  time". That call doesn't go through the perceived-time port, so §6.6's "perceived-time port stubbed" render test
  can't stub it. So do `time/agent_time.py:86`, `retrieval/temporal_signal.py:101/233/298` and
  `agents/fear_agent.py:190…308`.

**Failure scenario.** A reader takes "one residual" to mean prompts are wall-free, builds a rerun on the cache, and
every rerun misses ("a loud error", §4.2).

**Fix** (unverified): cite the actual set, or drop the "one residual" sentence and point to §1's counts.

### DR-S4: DB-S2 is only partly folded: records with no `kind_rank`, and a new record outside the closed vocabulary

**Where:** `boundaries.md` §6.2's `ordering.key` (`kind_rank` lists `join`, `agent_ready`, `agent_failed`, `leave`,
`time`, actions and host commands); `record.kinds`; §6.6's `model_door_refused(npc, door)`.

**The defects.**
- **No `kind_rank`.** `floor_event`, `reply_landed`, `thought_cancelled`, `thought_failed` and the restart control
  record have none, so the one ordering key is undefined for them. DB-S2 asked for exactly this ("an implementer
  gives `floor_event` no `kind_rank`"). The README marks DB-S2 folded in `sim_core.md` §14, but §14's agent fields
  don't name any record kind.
- **A new record outside the vocabulary.** `model_door_refused` is new in this diff, is "logged", and isn't in
  `record.kinds`, a closed vocabulary.
- **`agent_ready` isn't fed.** Its tick depends on how long the worker took to spawn, which is wall time. Only
  `floor_event` and `reply_landed` are named as fed on a rerun.

**Failure scenario.** Same-tick records of two kinds in an order the reader's key check can't judge. Or a rerun's workers become ready at different ticks from the logged
ones, and the NPC's first percepts shift.

### DR-S5: DB-S4 isn't folded, and the real-Maxim resume gate's red can't name its cause

**Where:** §6.6, "Resume equivalence"; README fold ledger (DB-S4 "as Exec B2 and ATR-B1").

**The defects.**
- **Three of DB-S4's four asks are missing.** The seed per lineage (its fourth ask) is folded: ATR-B1 and DB-S4 are
  fixed for the interpreter flag (verified above), but not for where the seed lives (DR-B2). Missing are the
  agent-save contents list (machinery-clock value, stream states, the host header, NAc anchors and pending events,
  or an explicit "dropped at save" divergence), the two-seed worker test, and the anchors divergence. `grep` finds no
  anchor or contents list in `npcs_and_sem.md`.
- **The red gate can't isolate its cause.** At 1.3.5, `memory/hippocampus.py:917` (`memory_id = str(uuid4())`),
  `memory/base.py:28` and `runtime/agent_loop.py:473` (`thought:{uuid4().hex[:8]}`) give two continuous runs
  different agent state. So the strict red gate against real Maxim is red whether or not resume works, and it never
  shows a resume-specific break.

**Fix** (unverified): a passing control, two continuous runs equal, or a narrow `raises=` that the uuid difference
can't satisfy. Add the contents list as a format field set.

### DR-S6: the codec's `thought_id` and the cache's occurrence order are unpinned

**Where:** §6.6's codec (`resume`, `pending`, `thought_output` carry `thought_id`); `inference_placement.md` §4.2
(occurrences "in canonical order by thought request id (`boundaries.md` §6.1)", which is `(tick, actor, n)` "from
the host's thought gate"); O230 (saved `(hash, index)`).

**The defect.** `thought_id`'s form isn't given, and it isn't said to equal the thought request id. Only requests from
`StepOutput` get a request id. A re-plan or follow-up `Pending` returned from `resume` belongs to an existing
`thought_id` and has no request id, so the canonical order among same-hash occurrences created in one tick is
undefined for them. Yet DET-S2's guarantee and O230's saved `(hash, index)` both depend on that order.

**Failure scenario.** Two NPCs each re-plan in the same tick with byte-identical requests. On a rerun their worker
replies arrive in the opposite wall order. The occurrence indices swap, and the NPCs swap answers: the exact
DET-S2 failure. **Fix** (unverified): define `thought_id` as a host-minted value derived from the log, and give every
`Pending` a request id, `(thought_id, cycle)`, that orders occurrences.

### DR-S7: the Unicode ruling misses a Unicode-table judge on the rerun path

**Where:** §6.6, "the interpreter's Unicode tables judge only live input, and the header's environment records
`unicodedata.unidata_version`"; `inference_placement.md` §4.2 (the canonical request holds "NFC strings").

**The defect.** On a tier-2 rerun, the canonical request is rebuilt and NFC-normalised, then hashed, with the
rerunning interpreter's tables. A guest line carrying a code point that was unassigned in the recording Python's
Unicode version and was later assigned with a decomposition hashes differently, so the rerun misses the cache. An
environment mismatch is promised to "downgrade" the rerun, but here it errors loudly. **Fix** (unverified): make the canonical request's NFC part of the rerun manifest's refused items, or state
that a rerun needs the recording Python.

### DR-S8: provenance's session id for a player is undefined

**Where:** §6.6, "Memory provenance" ("each with its session id"); `purge(source_actor, source_session)`; §14
derives `session_id` for NPCs only.

**The defect.** Player sessions are per-launch tokens (`host/tokens.py`), which are random. If provenance uses
anything derived from them, the agent's memory records differ between a session and its rerun, and so does every
agent-state digest that covers provenance. **Fix** (unverified): define a player's `source_session` from the log, for
example `(root_id, segment, actor_id)` through the same derivation.

---

## NITs

- **DR-N1, the digest bytes.** "The first 32 hex digits of `sha256/c14n-1`": say that this means the hex after the
  `sha256/c14n-1:` prefix, and add a golden fixture.
- **DR-N2, sibling branches.** Two restores of one save give sibling segments the same `(root_id, segment)`, so their
  `session_id`s, per-segment caches and manifest entries can't be told apart by id. A rerun tool that picks a cache
  by `(root_id, segment)` can pick the sibling's.
- **DR-N3, the reference child.** `hash_probe` matching "a reference child's" proves only that both children were
  pinned alike, unless the reference child is spawned with the header's seed. Say which seed it gets.
- **DR-N4, `root_id`'s mint.** Unstated. It is `Opaque(64)`, so a `secrets` mint is fine, but tests comparing two
  recordings must pin it. Say who mints it and from what.
- **DR-N5, `ack.purged`.** Maxim `uuid4` ids in unstated order: a redaction record copying them differs on a rerun.

---

## Reviewer statuses for this lens's fold-ledger rows

| Row | Status | Reason |
|---|---|---|
| ATR-B1 / Exec B1 (`-I` drops the hash seed) | partly fixed | `-s -P` is right (measured). Where the seed lives and how it reaches a restore or rerun: open (DR-B2) |
| DB-S1 / DET-S1 resume tick | fixed | §6.6, "resume comes only at the segment's landing tick" |
| DB-S2 records unregistered | open in part | in `record.kinds`, no `kind_rank`; `model_door_refused` unregistered (DR-S4) |
| DB-S3 offset-and-scale | fixed in text | offset-only end to end; see DR-S3 on the port |
| DB-S4 resume equivalence | open | no contents list, no two-seed test, red gate can't isolate (DR-S5); contradicts O45 (DR-B3) |
| Exec B2 / DB-B3 resume plant | fixed in text | §6.6's on-arrival plant |
| Exec S3 record kinds not in the log | open in part | as DB-S2 |
| Exec S9 rerun feeds `floor_event`, `reply_landed` | fixed in text | `boundaries.md` §6.3 and §6.6. `agent_ready` not named (DR-S4) |
| §14 agent fields | open | DR-B1, DR-B4, DR-S1 |

**Counts:** 4 BLOCKER, 8 SHOULD-FIX, 5 NIT.
