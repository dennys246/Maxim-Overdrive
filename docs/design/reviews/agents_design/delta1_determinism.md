# Agent line part 0, delta 1: Determinism and replay lens (2026-12-19)

**Read:** `docs/code_review.md` (the lens, "Design reviews"), my `round1_determinism.md`, `fold.md`, the README's
"Round 1" and "Open owner questions", `git diff 463191d0 c727f2c1 -- docs/` (stat, then `boundaries.md`, `sim_core.md`,
`npcs_and_sem.md`, `sem_stimuli.md`, `inference_placement.md`, `npc_inspector.md`, `known_gaps/`, `checklists.md`,
`roadmap.md`, `decisions/`), `agent_channel.md` whole, O241–O243, the unchanged text around each changed contract
(`boundaries.md` §6.1, §6.2's ordering key and `record.kinds`, §6.3 whole; `npcs_and_sem.md` §3.4, §6.6, §10, §12.2;
`sem_stimuli.md` §4.5, §5; `inference_placement.md` §4.2), `src/simcore/host/intent_log.py::ENVIRONMENT`, and Maxim
`origin/main:src/maxim/utils/seeding.py::make_agent_rng` (read with `git show`).

**Ran:** `.venv/bin/python scripts/lint_standards.py --base origin/main`: PASS, 0 findings. `wc -w agent_channel.md`:
1,823 (budget 6,000). Accelerate probe for the environment allowlist (§3 sets OMP, OpenBLAS and MKL thread counts but
not `VECLIB_MAXIMUM_THREADS`, and this venv's numpy links Accelerate): a 1500² `@` and a 1500-vector product, 5 repeats,
under `env -i` with and without `VECLIB_MAXIMUM_THREADS=1`, in two processes on an 8-core machine. One digest every
time, so I raise no finding there.

**Counts.** Round 1: 4 BLOCKERs, 8 SHOULD-FIXes and 5 NITs. Statuses: 16 fixed, 1 deferred (DR-N2), 0 open; DR-S5's
save-contents ask is deferred within a fixed row. New: **0 BLOCKER, 3 SHOULD-FIX, 7 NIT**. Two of the SHOULD-FIXes are
about a contract (DD-S1, DD-S2), and one is about a test bar's contract text (DD-S3).

## Round-1 statuses (set from the tree)

| Id | Status | Evidence |
|---|---|---|
| DR-B1 | fixed | `boundaries.md` §6.3, "The agent fields": `life` enters `session_id`, so a restart renames that NPC alone and opens no segment. §6.2: an NPC's `seq` comes from a host per-actor counter that is never reused in the lineage and is saved with the host header. `agent_channel.md` §6 (`load.next_seq`, `step.next_seq`, `resume.next_seq`), §9 (seq "rising within the life"), §11 (a restart is "a new life"). `sem_stimuli.md` §4.5's restart row has no segment. O243 records it. No pid can repeat even if two lives shared a `session_id`, because the seq counter alone is unique. `npc_inspector.md` §3 still says a restart opens a segment. That is owner question 8; it is a stale copy and doesn't affect determinism. |
| DR-B2 | fixed | §6.3: the run seed and `PYTHONHASHSEED` are derived from the logged `root_id`, and "Seeds are inputs, never environment entries". The worker's hash seed is gone from the environment list. `agent_channel.md` §6 adds `load.run_seed`. A restore keeps `root_id`, so it keeps both seeds. See DD-S1 for what fusing the seed with `root_id` costs. |
| DR-B3 | fixed (for the double) | `npcs_and_sem.md` §6.6, "Resume equivalence": the comparison is made after each `session_id` is renamed by the load's segment. `next_seq`, thought ids and request ids don't depend on the segment, so the rename is enough for the double. The real-Maxim leg's wording is DD-S3. |
| DR-B4 | fixed | §6.3, "The SEM stimulus slots": a restored segment's header names each standing per-NPC lane's `{name, key}`. `sim_core.md` §14 counts the header's lanes as standing. |
| DR-S1 | fixed | `sim_core.md` §14: the standing set (header lanes, plus each per-NPC lane from its applied `join` to its `leave`), a chain from 32 zero bytes at the lane's entry, `lane_chains` due on the first line after the standing set changes, and the combined hash in name order. `boundaries.md` §6.2: the lanes are named `npc_key:events` and `npc_key:bound`, and §3.4 refuses a `:` in an `npc_key`. Two residuals are in folded text: the entry and leave tick (DD-S2) and the events lane's key (DD-N5). |
| DR-S2 | fixed | `agent_channel.md` §9: "rising within the life". |
| DR-S3 | fixed | §6.6, "Wall reads left on the step path": the "one residual" sentence and the offset rationale are cut, and the prompt builder's `datetime.now()` calls are named and filed as §12.2's host-clock divergences (§12.2 carries the counts). |
| DR-S4 | fixed | `boundaries.md` §6.2's `kind_rank` now gives speech 30 and the thought, floor and landing records 35. `model_door_refused` is a `checks` count, not a record (§6.6). No restart record exists. §6.3 feeds `agent_ready` on a rerun. One residual tie: DD-N1. |
| DR-S5 | fixed; save contents deferred | §6.6 adds the control (two continuous real runs must agree first) and names the `uuid4` sites and OD-A2's `IdSource`. `checklists.md` adds the two-seed worker test. §12.2 adds NAc's dropped traces and anchors. The save-contents list is in `checklists.md` (save v1's agent items), deferred to part 11 with Exec S1 (trigger: part 11). DD-S3 covers the claim that is still wrong. |
| DR-S6 | fixed | `agent_channel.md` §4: thought id `[tick, actor_id, n]`, request id `[thought_id, cycle]`, ordering the cache's occurrences. A thought has one request outstanding, so ids don't tie within a tick. DD-N6 covers the naming. |
| DR-S7 | fixed | §6.3: the rerun manifest (refuse on mismatch) now holds `unicodedata.unidata_version`. `npcs_and_sem.md` §6.6 re-checks the table-free subset on read. |
| DR-S8 | fixed | §6.3: a player's source session is the same digest over `{root_id, segment, actor_id}`, derived from the log. |
| DR-N1 | fixed | §6.3: "the first 32 hex digits after the prefix". The golden fixture is the build's. |
| DR-N2 | deferred | Sibling restores still share `(root_id, segment)`, and now share the seq counter too. The save is part 11's (`fold.md`, NITs left); trigger: part 11. |
| DR-N3 | fixed | `agent_channel.md` §6, `hello.hash_probe`: "a reference child's spawned once per lineage under its seed". DD-N4 covers its scope. |
| DR-N4 | fixed | §6.3: minted from the OS's random source, logged, pinned by tests. |
| DR-N5 | fixed | `agent_channel.md` §6, `ack.purged`: now `{store: count}`, with no ids. |

## New findings

### DD-S1 (SHOULD-FIX, contract): the run seed has two sources, and fusing it with `root_id` removes the seed as the experiment's unit

**Where:** `boundaries.md` §6.3, first bullet ("…the navigation constants; **the run seed**; the host's initial
`latency_policy`…", unchanged), against the new agent-fields bullet ("The run seed is the integer of the first 32
over `{root_id}`"). Also `sim_core.md` §1 ("randomness (seeded from the run seed, `boundaries.md` §6.3)"),
`npcs_and_sem.md` §3.4 (the World's generator takes `spawn_key=(NS_WORLD,)` from the same run seed), and §10,
"Paired replays" ("the seed stays the unit").

**The defects.**
1. The header lists the run seed as an item of its own, and a new bullet derives it from `root_id`. Nothing says
   whether the logged seed is checked against the derivation or replaces it. A writer that logs a chosen seed and a
   reader that derives it from `root_id` disagree silently.
2. `root_id` is minted from the OS's random source at construction. So the World's generator is now seeded from a
   value that no scene, data file or intent holds. CLAUDE.md's determinism rule ("the same scene, grid spacing and
   intents give bit-identical state") gains a hidden input. No owner says that `Simulation` construction takes
   `root_id`, or the run seed, as a required input. `sim_core.md` §1 only points to §6.3.
3. A paired experiment needs two arms under **one** seed and two lineages. Under the derivation, sharing the seed
   means sharing `root_id`. Then the arms' `session_id`s, pids, player source sessions and every `(root_id,
   segment)`-keyed artifact are identical across arms: DR-N2's collision, made on purpose.

**Failure scenario.** An OD-X1 harness pins `root_id` so that both arms share the run seed. Both arms' response
caches and rerun manifests carry the same `(root_id, segment)`. A rerun tool that selects a cache by lineage id
replays arm A's answers into arm B, and both cache hits are byte-valid. If the harness gives each arm its own
`root_id` instead, the arms get different seeds, and the pairing (d_z) measures nothing.

**Fix (unverified):** make the run seed its own header input, minted or chosen at construction and independent of
`root_id`, and derive `PYTHONHASHSEED` from it. That is a field-set change, which is why it belongs in this round.

### DD-S2 (SHOULD-FIX, contract): a per-NPC lane's chain at its entry and leave ticks is undefined

**Where:** `sim_core.md` §14: "from 32 zero bytes at the segment's start or the lane's entry, advanced on published
ticks only", where the standing set is "the header's, plus each per-NPC lane from its applied `join` to its `leave`".

**The defects.**
- At a `join` applied in tick T, the text doesn't say whether T's `TickReport` digest for the new lane advances its
  chain, giving SHA-256(0³² ‖ d_T) on T's line, or whether the lane first stands at T+1. `sem_stimuli.md` §4.5 builds
  and digests frames at the join, so both readings can be implemented.
- At a `leave` in tick T, the text doesn't say whether the lane is in T's combined `lanes` hash.
- A per-NPC lane named in a restored segment's header is "the header's". Read literally, it stands for the rest of
  the segment and never leaves. After the NPC's `leave` there is no digest left to advance it.

**Failure scenario.** The writer includes the join tick and the replay starts at T+1. T's `lanes` hash differs, and
so does every published line after it. Replay names the first join tick as divergent on a correct log, and every
bound lane counts as divergent (O191). A restored segment whose NPC leaves either stalls its lane or drops it, and
the two implementations again disagree.

**Fix (unverified):** state that the entry tick's digest is included and the leave tick's is the last one, and that a
header-named per-NPC lane leaves at its `leave` like a joined one.

### DD-S3 (SHOULD-FIX, contract text of a red gate): "the one difference a load makes" is false for real Maxim

**Where:** `npcs_and_sem.md` §6.6, "Resume equivalence" ("…once each `session_id` is renamed by the load's segment,
the one difference a load makes … so the gate names OD-A2's `IdSource`"), against §12.2's new entry: "A save drops
NAc's eligibility traces and temporal anchors … so a load inside a delayed-credit window credits nothing."

**The defect.** For real Maxim, a load differs from a continuous run in two ways that are already named: the
session rename and NAc's dropped state. The gate's reason names only `IdSource`. The control (two continuous runs)
isolates the `uuid4` cause, but not NAc's, which only a load triggers. CLAUDE.md's "a future bar is tracked" rule
needs the reason to name every item whose fix flips the gate.

**Failure scenario.** OD-A2 lands `IdSource`, and the control goes green. The resume gate stays red because of NAc's
dropped traces. Its reason still says it waits on `IdSource`. Someone reads "IdSource landed, still red" as a resume
bug in the host and starts adding exclusions to the digest, which is DR-B3's original failure scenario.

**Fix (unverified):** say "the one difference a load makes for the double", and have the real gate's reason name both
OD-A2 and the NAc save divergence (§12.2), or exclude delayed-credit windows from the scenario by construction.

### NITs

- **DD-N1 (contract), rank-35 ties.** `boundaries.md` §6.2 gives "the host's thought, floor and landing records" rank
  35 without naming the kinds (`thought_cancelled`, `thought_failed`, `floor_event`, `reply_landed`, read from
  `record.kinds`). These records carry no `apply_us` or `seq`, and the "one per kind, actor and tick" rule covers
  lifecycle lines only. Two `reply_landed` for one NPC in one tick, or a `reply_landed` and a `thought_cancelled`,
  share the whole key. Today the agent's state depends on `agent_channel.md` §5's thought-id order and not on record
  order, so this is a log-format ambiguity, not divergence. Name the kinds and break the tie by thought id.
- **DD-N2 (contract), the hash-seed formula.** "1 plus the first 8's integer modulo 4294967295" can be read as
  `1 + (x mod M)` or `(1 + x) mod M`, and the second reading can produce 0, which disables randomization. It also
  doesn't say which digest's first 8 hex digits it means; presumably the `{root_id}` digest, so the hash seed would
  equal the run seed's top 32 bits. Say both.
- **DD-N3 (mechanism; trigger: part 4), the header's `hash_seed`.** `intent_log.py::ENVIRONMENT` still has
  `hash_seed` (the host's own, captured at start), while §6.3's environment list no longer names any hash seed.
  Whether part 4 drops the field (a version bump) or keeps the host's is unstated.
- **DD-N4 (mechanism; trigger: part 2), the reference child's scope.** `hello.hash_probe` compares against "a
  reference child's spawned once per lineage". The probe value isn't saved or logged, so a restore in a new host
  process has to spawn it again. "Once per host process" is what can be built.
- **DD-N5 (contract), the events lane's key.** `join.lanes` carries "each key's digest" (`sem_stimuli.md` §5).
  §5 gives the bound lane's key tuple, but none for the events lane, and doesn't say which object the digest is
  taken over.
- **DD-N6 (contract, B36), two owners and two names for the thought id.** `boundaries.md` §6.1 defines "a thought
  request id is `(tick, actor, n)` from the host's thought gate", and `inference_placement.md` §4.2 orders occurrences
  "by thought request id (§6.1)". `agent_channel.md` §4 calls the same triple the *thought id*, and uses *request id*
  for `[thought_id, cycle]`, which "orders the cache's occurrences". Within a tick the two orders agree, but one id
  now has two owners and one name means two things.
- **DD-N7 (wire), stale pointers that touch replay ids.** `roadmap.md`'s OD-A18 row still says "`session_id`, log
  segments and the sequencer's high-water seq are `npcs_and_sem.md` §6.6's" (now `boundaries.md` §6.3), and that the
  host's side of the pid is §6.6's (now `agent_channel.md` §9). It also says "no receipt arrives without a minted
  pid", while §6.6 now says receipts carry `(actor_id, seq)`. Separately, `life` assumes the first spawn logs
  `agent_ready`. Read through §4.5's "not ready" row it does, but the join row lists only `join`. If the first spawn
  isn't logged, the first restart keeps life 0, so "renames that NPC alone" would be false; with host seqs, no pid
  repeats either way. Say it in §6.3.

## Summary for the round

All four of my round-1 BLOCKERs are fixed in the tree. None is open. No new finding is a BLOCKER. The new contract
SHOULD-FIXes are DD-S1 (the run seed has two sources and is fused with `root_id`) and DD-S2 (the chain at a lane's
entry and leave ticks); DD-S3 is the real gate's wording. Under the stop rule, DD-N3 and DD-N4 are mechanisms and move
to parts 4 and 2. The rest are contract text for the author to fold or the owner to overrule.

## Status check (2026-12-20)

Read at HEAD `0b78789c` (`git diff c727f2c1 0b78789c -- docs/`), against `delta1_fold.md`'s claims. Statuses only.

| Finding | Status | Evidence |
|---|---|---|
| DD-S1 | fixed | `boundaries.md` §6.3, agent fields: the run seed is "its own input", below 2⁵³, chosen by a caller ("paired arms share it") or drawn by the host, and logged in the header; `root_id` is a required keyword of `Simulation`; `PYTHONHASHSEED` derives from the run seed. All three defects are gone. |
| DD-S2 | open | `sim_core.md` §14 now stands a per-NPC lane "from its `join`'s tick through its `leave`'s", which settles the entry and leave ticks. The third defect is unfolded: a per-NPC lane named in a restored segment's header is still "the header's" and has no stated leave. |
| DD-S3 | fixed | `npcs_and_sem.md` §6.6, "Resume equivalence": the "one difference a load makes" claim is cut, and the gate names OD-A2's `IdSource` and §12.2's NAc save drop. |
| DD-N1 | fixed | `boundaries.md` §6.2 ordering key: rank 35 "(ties break by thought id)". The kinds are named by class, not listed; `record.kinds` lists them. |
| DD-N2 | fixed | `boundaries.md` §6.3: `(run_seed mod 4294967295) + 1`, parenthesised and taken from the run seed, so it can't be 0. |
| DD-N3 | deferred | Mechanism; trigger: part 4 (whether `intent_log.py::ENVIRONMENT` keeps or drops `hash_seed`). Unchanged at HEAD. |
| DD-N4 | deferred | Mechanism; trigger: part 2 (the reference child's scope for `hello.hash_probe`). |
| DD-N5 | open | Not folded (`delta1_fold.md`: "Left, the author's call", no reason). `sem_stimuli.md` §5 still gives no key tuple for the events lane, nor the object `join.lanes`' digest covers. |
| DD-N6 | open | Not folded. `boundaries.md` §6.1 still owns "a thought request id is `(tick, actor, n)`"; `agent_channel.md` §4 calls the same triple the thought id and uses request id for `[thought_id, cycle]`. |
| DD-N7 | fixed | `roadmap.md` OD-A18 now points to `boundaries.md` §6.2–§6.3 and `agent_channel.md` §9, and the "no receipt without a minted pid" line is gone; `boundaries.md` §6.3 and `sem_stimuli.md` §4.5's join row log `agent_ready` on every spawn whose `hello` passes. |

**Counts:** 10 findings: 5 fixed, 2 deferred (DD-N3 part 4, DD-N4 part 2), 3 open (DD-S2, DD-N5, DD-N6), 0 rejected.

## Status check 2 (2026-12-21)

Read at HEAD `b36db7c4` (`git diff 0b78789c b36db7c4 -- docs/`). Statuses only.

| Finding | Status | Evidence |
|---|---|---|
| DD-S2 | fixed | `sim_core.md` §14: standing lanes are "the header's (a per-NPC one until its `leave`)", so a header-named lane leaves. |
| DD-N1 | fixed | Not broken: `boundaries.md` §6.2 gives rank-35 records `apply_us` 0 and the actor's next seq, from the never-reused per-actor counter, so the key can't tie. |
| DD-N3 | deferred | Mechanism; trigger: part 4. `checklists.md`, "Deferred to the parts". |
| DD-N4 | deferred | Mechanism; trigger: part 2. Same list. |
| DD-N5 | deferred | Accepted: the events lane's rows are first written by the log part (`delta1_fold.md`); trigger: part 4's design pass, before its code. |
| DD-N6 | open | Half folded: `boundaries.md` §6.1 now links `agent_channel.md` §4, one owner. But `inference_placement.md` §4.2 still orders occurrences "by thought request id (`boundaries.md` §6.1)", while `agent_channel.md` §4 says the request id `[thought_id, cycle]` orders them. |
| DR-N2 | deferred | Unchanged; trigger: part 11. |

**Counts:** 7 rows: 2 fixed, 4 deferred (DD-N3 part 4, DD-N4 part 2, DD-N5 part 4, DR-N2 part 11), 1 open (DD-N6), 0 rejected.
