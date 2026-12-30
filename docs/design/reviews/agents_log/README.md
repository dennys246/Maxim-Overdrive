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
