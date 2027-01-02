# Agent line part 4 (`phase1/agents-log`): review record

Part 4's plan is `docs/plans/next_steps/agents_4_log.md`. Its rounds follow `docs/plans/next_steps/rules.md`
("Review") and `docs/code_review.md`. Reviewers set each finding's status (O25). Their reports are kept verbatim here,
one file per lens and round.

## The stop rule (written before round S5)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left. Either way it is recorded here with its reviewer's trigger, and
  it becomes a backlog row only if it is a rule waiting for a check (O80).

## The rounds

1. **S5, a paper round on `sem_stimuli.md` §5's edit** (the per-NPC lanes, their keys and the producer seam), before
   any code builds on it. Lenses: Architecture and Bio-faithful integration (owner, 2026-12-30, relayed by the
   coordinating session: "agreed with your recommendations on all four"). Reports: `s5_architecture.md`,
   `s5_bio_faithful.md`.
2. **The code round**, on the branch's diff once built. Lenses, from the plan: Executor, Architecture, Wire integrity,
   Determinism and replay, and Bio-faithful integration. Then one delta round.

## S5: the owner's rulings and the author's folds

The owner ruled on the round's open questions on 2026-12-30 (relayed by the coordinating session: "agreed with your
recommendations on all three"): a new `docs/design/npc_lanes.md` owns the per-NPC lanes, and `sem_stimuli.md` §5 keeps
row lanes and the replay rules and links to it, with the cuts outside §5 reverted and the four dropped items restored;
a bound lane digests only logged records' receipts, the rest a Known gap with numbers; and a bound lane certifies
stimuli to half a quantum, the producer's identity covering the algorithm. The delta round on this fold is the
design's second and last paper round. `s5_architecture.md` is 3,014 words, 14 over the report budget; it is kept
verbatim, since a reviewer's report is not the author's to cut.

Each fold below is the author's claim; the delta readers set the statuses.

| Finding | Author's fold |
|---|---|
| A-B1, BIO-1 (receipts replay can't rebuild) | `npc_lanes.md` §3, logged records only; Known gap `stage-1-receipts-are-outside-replay` |
| A-B2, A-S9, A-N1, A-S11, BIO N5 (dropped rules, cuts) | `sem_stimuli.md` restored from main; two pointer edits in §5 only |
| A-S1 (key documents) | `npc_lanes.md` §2 |
| A-S2 (byte encoding) | `npc_lanes.md` §3 |
| A-S3, BIO-3 (producer's reads, gate, pooling, test-only) | `npc_lanes.md` §4 |
| A-S4 (producer identity) | `npc_lanes.md` §4, the header's world part |
| A-S5 (permanent or band-aid) | `npc_lanes.md` §4: permanent |
| A-S6, BIO N1 (O271 has no record) | O271–O273 are written with the code commit; open until then (author's status) |
| A-S7 (join lanes stated twice) | `boundaries.md` §6.2 points to `npc_lanes.md` §2 |
| A-S8 (name grammar) | `npc_lanes.md` §2, `body_key` a `WireName` |
| A-S10, BIO-5 (events lane) | `npc_lanes.md` §5, both lanes bound |
| A-N2 (rejoin) | `npc_lanes.md` §5, name plus `actor_id` |
| A-N3 (`simulation.py` near 500 lines) | build step: the seam goes in its own module (author's status: deferred, trigger the code commit) |
| A-N4 ("receipt-vocabulary version") | `npc_lanes.md` §2 names `receipt_version` |
| BIO-2 (receipt's tick) | `npc_lanes.md` §3 |
| BIO-4 (delivery identity) | `npc_lanes.md` §6 |
| BIO-6 (precision) | `npc_lanes.md` §1, half a quantum |
| BIO-7 (null-table NPCs) | `npc_lanes.md` §2 |
| BIO N2 (speak receipt conflict) | not folded: `npc_lanes.md` §3 follows `boundaries.md` §6.2 (host-side); the conflict with `npcs_and_sem.md` stays open, trigger the speak step |
| BIO N3 (`bindings_invalid` names the wrong cause) | `npc_lanes.md` §4 names the missing producer as its cause |
| BIO N4 (events key closure) | `npc_lanes.md` §2, `producers` |
| BIO N6 (heard speech) | `npc_lanes.md` §7 |

The null header slots `binding_vocabulary` and `id_maps` stay null (author's status, accepted by the coordinating
session): trigger, the stimulus-laws step.

## S5 delta: the last paper round, and the author's fold

Reports: `s5_delta_architecture.md`, `s5_delta_bio_faithful.md`. The first round's statuses are theirs: Architecture 15
fixed, A-S6 open (O271 has no record until the code commit), A-N3 deferred; Bio-faithful 9 fixed, BIO-4 open (carried
by D-1), N1 open, N2 deferred (the speak step). The rounds stop here. These folds are the author's and no further
round reads them; the code round's Architecture and Bio-faithful readers check them against the tree.

| Finding | Kind | Author's fold |
|---|---|---|
| D-1 = D-B1 (delivery receipts differ from the lane's) | contract | `npc_lanes.md` §6: the delivered receipts are the lane's, less a logged `agent_down` and a past life's, plus the unchecked ones (§7); BIO-4 with it |
| D-2 (when a row lane is bound) | contract | `sem_stimuli.md` §5: "a row lane a logged NPC's table binds, or any per-NPC lane" |
| D-3 (bound values from another computation) | contract | `npc_lanes.md` §4: the producer returns the per-site `BodyFrame` values and pools those; the checklist row's test |
| D-4 = D-S1 (half a quantum misstated) | contract | `npc_lanes.md` §1, per value: up to one quantum apart, and any difference can cross an edge |
| D-5 (a refused join's lanes) | contract | `npc_lanes.md` §2: opens none, compared with none |
| D-S2 (producer outside the header's owner) | contract | `boundaries.md` §6.3 lists it; `sim_core.md` §14's v3 names it; null before v3 (`npc_lanes.md` §4) |
| D-S3 (migrated v2 joins) | contract | `npc_lanes.md` §2: a pre-v3 `join` opens none |
| D-6, D-N2 (tests with no checklist row) | mechanism | `checklists.md`: a delivery bullet in the agent half (the plant and part 4's no-producer test) |
| D-N1 (read-gate citation) | NIT | `sim_core.md` §5 |
| D-N3 (`frame.py`) | NIT | the stimulus-laws row names it |
| D-N4 (events key in an agent home) | NIT | not folded; trigger: the agent-home step (D13) |
| D-N5 (`body_key` grammar pointer) | NIT | `boundaries.md` §6.2 points to `npc_lanes.md` §2 |
| D-N6 (the leave tick's digest) | NIT | deferred by its reader to part 4 |
| D-N7 (§6.3's pointer) | NIT | `boundaries.md` §6.3 points to `npc_lanes.md` §5 |
| N7 (non-tick rows) | NIT | not folded; trigger: the first non-tick row |
| N8 (the gap's kind) | NIT | not folded: the gap vocabulary has no replay kind |
| N9 (`seq` within an actor) | NIT | `npc_lanes.md` §3 |
| A-S3, A-S8 residues | mechanism | deferred by their reader to part 4 (a stub producer reading an undeclared `body_points` field; a lane-name converter for `_CHAIN` and `LANE`) |

The existing designs do not grow: `boundaries.md` 10,637 words (main 10,638), `sim_core.md` 3,737 (equal),
`sem_stimuli.md` below main. `npc_lanes.md` is new, at about 1,400 words.

## The code round, and the author's fold

Reports: `code_executor.md`, `code_architecture.md`, `code_wire.md`, `code_determinism.md`, `code_bio_faithful.md`.
Counts: Executor 2 BLOCKER, 8 SHOULD-FIX, 4 NIT; Architecture 0, 6, 7; Wire 2, 6, 4; Determinism 1, 4, 3;
Bio-faithful 0, 2, 5. Two owner rulings came in during the fold: O295 (O268's option A, the table's byte cap) and O297
(option A for the `body_key` rule). Each fold below is the author's claim, each with a plant that turned its test red
with the fix removed; the delta readers set the statuses.

| Finding | Author's fold |
|---|---|
| Wire B-1 = Executor B2 (unknown row crashes the writer) | `npc_lanes.bound_rows` keys only rows the world has; the join takes stage 2's `bindings_invalid` |
| Wire B-2 = Executor B1 (standing order) | `log_header._check_standing` compares with the lanes' name order |
| Determinism D-1 = Executor S2 (unpublished join) | replay binds and key-checks every committed tick's joins; the writer's reserve counts the world's standing lanes |
| A-3 = Wire S-1 = Determinism D-2 = Executor S1 (rejoin) | `Chains` pairs a per-NPC lane by name and `actor_id` (`LaneKeys.owners`) |
| A-5 = Wire S-3 = Determinism D-4 = Executor S4 (`body_key`) | O297: `Join` holds it to `WireName`; the reader refuses an older log's by name; `npc_lanes.md` §2 amended |
| A-1 (mutable `Standing` reachable) | `LaneKeys` holds it privately |
| A-2 = BF-1 = Determinism D-6 = Executor S6 (restore tables) | `tables` required; refused without a producer or when the archetype can't hold it; the rest a `TEMPORARY(phase4/agent-save)` marker, listed in the roadmap and part 11's row |
| A-4 = BF-2 (per-site values) | non-finite values refused; the rest Known gap `per-npc-site-values-are-not-digested`, closing in the stimulus-laws row |
| A-6 (three call sites feed the rule) | `Chains.saw(records)` is the one call |
| Wire S-2 (v2 held to v3's chain rule) | `Chains(joins_carry_lanes=...)` from the log's forms |
| Wire S-4 (lane count) | the writer refuses a batch past `MAX_LANES` |
| Wire S-5 (SEM version orphaning) | a later version is refused, an earlier one read and reported |
| Wire S-6 (goldens) | four v3 goldens: a restored header, a bound join with real keys, a pid record, per-NPC chains |
| Determinism D-3 (`check_bound` skipped) | bound lanes are refused whatever later tick differs |
| Determinism D-5 = Executor M15 (v2 golden) | `test_v2s_golden_replays_through_its_joins_where_its_bits_match` |
| Executor S3, S7 (phantom lane) | every per-NPC lane is bound in replay |
| Executor S5 (null run seed) | v3's header form refuses a null `run_seed` or `unidata_version` |
| Executor S8 (survivors M9, M10, M12, M16, M20; uncovered paths) | a test for each, each planted red |
| O268's red gate | O295: `MAX_TABLE_BYTES` 1,010,861, derived exactly; the gate flipped and is an ordinary test |
| Executor N1 (unreachable check) | removed |
| Executor N2 = A NIT (`NpcLanes.keys`) | removed |
| Executor N3 (pid length case) | the case's comment says what refuses it |
| Executor N4 (docstring's plant) | the test was rewritten for S-5 and patches nothing |
| Wire N-1 (constants twice) | `MAX_PID_BYTES` in `checks.py`; `RUN_SEED_MAX` from `RUN_SEED_LIMIT` |
| Wire N-2 (key rows inline) | built by `LaneKey.document()` |
| Wire N-3 (restatements) | `boundaries.md` §6.2 and `npc_lanes.md` §2 link their owners |
| Wire N-4 (restored row lanes) | part 11's row names it |
| Determinism D-8 (unpublished receipts) | `npc_lanes.md` §7 |
| BF-6 (no lesson) | lessons 97 and 98 |
| BF-7 (another producer) | `test_a_replay_against_another_producer_or_none_is_refused` |
| A NIT (v2 join with a table read) | the reader refuses it `bad_shape`, as v2 did |
| A NIT (`_imports.py` comment) | fixed |
| A NITs not folded | `Header.forms`' rule is the record-line form, not `FORMS`' header-line form; `apply_batch`'s in-place `joined`, `lifecycle` and `edits_cells` in `batch.py`, and the back-migrations' `written` argument: left, trigger the next change to `batch.py` or a v4; `unidata_version` stays out of `BIT_ENTRIES`, which would stop 3.12's job comparing any digest (its Unicode data differs), trigger a key rule that reads Unicode beyond ASCII |
| BF-3, BF-4, BF-5, Determinism D-7 | not folded; triggers as their readers gave: part 8's first shipped producer, OD-A18 or G17, the World's first draw from `run_seed`, the first `speak` or rank-35 record |

## The code delta, and the author's fold

Five readers reviewed the code fold's diff: `delta_executor.md`, `delta_architecture.md`, `delta_wire.md`,
`delta_determinism.md` and `delta_bio_faithful.md`. Each sets the round-1 statuses in its own report; every round-1
finding there is `fixed` or `deferred` with a trigger, none `open`. The rounds stop here (the stop rule above): the
delta's one BLOCKER went to the owner. The statuses below are the author's, after the fold, for a reader to check.

| Delta finding | Author's fold |
| --- | --- |
| Determinism N-1 = Executor N-B1, BLOCKER (a leave tick restarted its body's chains) | this tick's owners fall back to the stored owner before the restart is decided; `test_a_leaving_bodys_lanes_extend_their_chains_on_its_leave_tick`, red first |
| Architecture DA-1 = Wire W-D1 = Determinism N-2 (a restored segment's rejoin kept the old chain) | `Chains(owners=...)` from the world, in the writer and in replay; a test, planted red |
| DA-N1 (`joins_carry_lanes` defaulted) | required |
| DA-N2 = Determinism N-3 = Executor N-N1 (a refused duplicate join counted applied) | replay counts a join applied only if its body stands now and did not before the tick; a test, planted red |
| Wire W-N1 (unassigned code points in the cap's derivation) | assigned ones, and the longest join reads back; planted red |
| Wire W-N2 (the header form's refusal names no line) | named `intent log line 1` |
| Bio-faithful delta N-1, N-3 (lessons 97, 98), N-2 (BF-4, BF-5 in the checklist) | fixed |
| Bio-faithful delta N-4 (the gap gives no numbers) | the gap sizes it: two bindable rows, at most 256 values each per NPC per tick, zero shipped; its kind stays `trust boundary` (no replay kind exists) |
| Not folded | Wire W-N3, W-N4 (a design text each; the documents are at their budgets): trigger the next edit of `boundaries.md` §6.3 or `sim_core.md` §14; Determinism N-4 (a join and a leave of one actor in one unpublished tick are never key-checked): part 11's save step |

The owner's ruling (2026-12-30, relayed and quoted, "yes please"): the BLOCKER's fold is accepted without a third
round, on the Determinism reader's re-check of the whole delta fold in its own export, blocking only on a false
claim, a broken gate or a shipped-behaviour defect (`recheck_determinism.md`).

The shared export was changed under the readers (a plant restored over another's, about 10:25–10:29); Wire,
Determinism and Executor each reran on a private copy checked against the fold patch, and their reports say so.

The re-check (`recheck_determinism.md`) set every delta fold `fixed` and blocked nothing; its one NIT, R-1 (no test
pinned a leave tick's logged chain on the writer's path), it deferred to the v3 golden. The author added
`test_a_recorded_leave_ticks_chains_extend_the_bodys_chains` instead, planted red (the author's status, for the
golden's reader to check).

## The merge of main (ce45044b), and its review

Main brought the fuel store (`sha256/raw-4`) and moved world construction to `world_of_inputs`; the resolution and
its fallout are in the merge commit. The owner's ruling (2027-01-01, relayed and quoted, "agreed with your
recommendations, re-record and review the merge"): the v3 replay golden is re-recorded under raw-4 in the Linux image,
twice, byte-identical (sha256 `af9accd2…` to `8d84943a…`), with no raw-3 copy kept, and the resolution gets one round
of Determinism and replay plus Architecture, each in its own export (`merge_determinism.md`, `merge_architecture.md`).
The statuses are the readers'.

| Merge finding | Reader's status |
| --- | --- |
| MA-1 = MD-1, BLOCKER (main's `_edits_cells` and `_lifecycle` kept in `simulation.py`: dead, undefined names, 502 lines) | fixed (both readers) |
| MD-1's NIT (the member-5 guard's plant named the dead copy) | fixed; planted red |
| MA-2, NIT (`_check_tables` could sit beside `Standing`) | deferred: trigger `phase4/agent-save` |
| MA-3, NIT (§6.3 named the header v2) | fixed |
| Wire W-N3 (above; its trigger was MA-3's edit of §6.3) | fixed (Architecture reader) |
| MD-2, NIT (`test_replay` asserts exactness only on Linux) | fixed (Determinism reader, on the author's Docker run: 46 passed; the author's probe there found no bit entry differing and `exact` on all 74 ticks of v3's and v2's goldens) |
