# S5 paper round: Bio-faithful integration

Read in the export (`origin/main` 9f6fc107 plus the edited `docs/design/sem_stimuli.md`): `REVIEW_DIFF.patch`; `sem_stimuli.md` whole;
`boundaries.md` §6.1–§6.3; `sim_core.md` §14; `agent_channel.md` §9, §10, §11; `npcs_and_sem.md` §3.1, §6.4, §6.6's
speech lines; `npc_inspector.md` §2's table and §8; `bodies.md` §6.2; `checklists.md` "The agent line's PR" and "The
SEM stimulus laws"; `agents_4_log.md`; `reviews/agents_audit/audit.md` §3; `src/simcore/core/stimuli/{lanes,wire,receipts,schema}.py`;
`src/simcore/core/refusals.py` (`Stage`, `STAGES`). Maxim was not read. No finding here depends on Maxim's behaviour.

## BLOCKER

### BIO-1. The bound lane digests receipts that replay cannot derive from the log
`sem_stimuli.md::§5 "Lanes, never dense ids"` (the bound lane digests "the tick's receipts for its intents as
`(seq, pid, kind)`").

Several of §6.2's receipt kinds come from intents that never reach the log:
- `malformed` is `Stage.SHAPE` and stage-1 `limit` is `Stage.VALUE`. `superseded` is `Stage.VALUE` with `coalesced`
  (`receipts.py::_refused`). `refusals.py::STAGES` marks both stages `logged=False`, and `boundaries.md` §6.1 rule 1
  orders the pipeline "stage-1 validation → log".
- An unlogged `agent_down`: `agent_channel.md` §11 says the host "settles its unlogged intents as `agent_down`", and
  `sem_stimuli.md` §6.2 lists this kind as "never logged".

`boundaries.md` §6.2 says receipts are "derived, never input: … Replay recomputes and digest-checks them". Replay can
recompute only the receipts of logged records. `npc_inspector.md` §8 already lists this exact hole as a change owed to
this section ("it digests a tick's receipts, but stage-1 receipts aren't derivable from the log"). The rewrite keeps
the hole.

**Failure scenario.** An NPC sends a move past its `ActionLimits` ceiling at tick 100. Stage 1 refuses it `limit`.
The recorder's `<npc>:bound` lane digests `(seq, pid, limit)`. Replay has no record of the move, so its lane lacks
that entry. The chains differ under an equal key, and the replay is refused `content_mismatch` because the NPC bound
the lane. Any log in which any NPC ever sent a malformed, over-limit or coalesced intent can't be replayed. The other
way to build it is worse. If part 4's implementer digests only what the `Simulation` sees, the lane silently leaves
out the stage-1 percepts while the contract says it covers "the tick's receipts". A replay that passes would then
claim the NPC got the same receipts when nothing checked a third of the vocabulary. Stage-1 receipts also have no
logged record `seq` or `invocation` to copy, so `(seq, pid, kind)` isn't defined for them from the log.

**Proposed fix (unverified).** Say that the bound lane digests the receipts of logged records only (stage-2 outcomes
and `accepted`, keyed by the record's `seq` and `invocation`). Record the stage-1 and unlogged `agent_down` receipts as
host verdicts outside replay, as the inspector's `refusal` record already treats them ("recorded only"), and enter
that as a named gap. The other option is to log agent stage-1 refusals, which changes `boundaries.md` §6.1 and is
bigger.

## SHOULD-FIX

### BIO-2. The text doesn't say which tick's lane a receipt lands in
`sem_stimuli.md::§5 "Lanes, never dense ids"`.

The lane is digested at step 4 (§4.1). A receipt is made by the merge, at step 7 of tick T, which "refused or applied
its intent". It reaches the NPC "in the first delivery after the merge" (§6.2). "The tick's receipts" doesn't say
whether a receipt from tick T's merge goes into tick T's chain (digested after step 4, a second write) or into tick
T+1's (the frame it first rides).

**Failure scenario.** Part 4's stub tests put the receipts in tick T. Part 9 builds delivery that puts them in T+1.
Every log recorded under one rule fails replay under the other. Also, the inspector's per-tick check (`npc_inspector.md`
§2, "values compared with replay's bound lane") compares a delivery's receipts with the wrong tick of the lane.

**Fix (unverified):** "the receipts the merge of tick T−1 produced, in tick T's lane: the first `BoundFrame` that can
carry them."

### BIO-3. The producer seam can stand in for perception on the shipped path
`sem_stimuli.md::§5 "The producer seam (O271)"`.

The seam allows any producer the `Simulation` is built with. It doesn't say:
- that the producer is test-only;
- that its value per binding is §3.2's reduction (the receptor class's pooling over the binding's sites of the bound
  row's values);
- what "within its reading" reads. §7.4's honest-reads and perceivable-only checks bind models, not this producer.

It also doesn't say what happens when `reduce.py` lands: is the seam removed, or does `reduce.py` become the only
producer? The audit's order (`audit.md` §3) puts part 8, which edits `simulation.py` and joins NPCs to the host, after
step 7 and the viability law but not after the stimulus-laws step. So the host loop can exist before `reduce.py`. The
seam would then be the only way an NPC can bind.

**Failure scenario.** Part 8 needs a bound NPC for its overlap gate. It builds the shipped `Simulation` with a stub
producer: a constant 37 °C, or an area mean where `noci_heat` requires a maximum, or a read of a field that isn't
perceivable. The scripted double, and later the first real NPC, are handed numbers no receptor at their sites could
sense. Replay passes, because the same stub runs on both sides. This is the "test-only producer stands in for
perception" case. A missing producer is handled well: stage 2 refuses the table, so no NPC binds to nothing.

**Fix (unverified):**
- Shipped construction passes no producer until `reduce.py` exists, held by a check, as O191 item 4 holds "shipped
  worlds build no rows".
- The seam ends at the stimulus-laws step. If it is code that outlives the step it waits for, it carries a
  `TEMPORARY(...)` marker and a roadmap line.
- A producer's reads are held to its bound rows' `reads`.

### BIO-4. The cut removed the only link between the lane and what is delivered
`sem_stimuli.md::§5` (the edit deletes "T9 holds delivery to it").

Nothing in §5 or §4.2 now says that a `BoundFrame` carries exactly the values and receipts its ticks' bound lane
digested. §4.2 says the values and their digests are per tick and independent of delivery. The checklist's test
("a frame built from one perturbed input turns a digest red") perturbs an input. It doesn't compare the frame with the
lane. T9 compares deliveries across divisors, not with the lane.

**Failure scenario.** Part 9 builds the frame from a second producer call, or reads at delivery after step 6's physics
has run. The NPC is fed values one physics step newer than the ones digested. Replay passes, because it never builds
frames. The inspector's per-tick comparison is the only thing that would notice, and it is off by default.

**Fix (unverified):** state the identity in one clause, and add a checklist test with a plant that builds the frame
from a different computation. This is the "word-budget cuts drop rules" pattern: the cut text was a rule, not a
restatement.

### BIO-5. The events lane is not refused when it differs
`sem_stimuli.md::§5 "Replay compares lanes by name"`.

The refusal condition is "if a logged NPC bound it". An NPC binds rows through its table. It doesn't bind its events
lane. Read as written, a differing `<npc>:events` chain makes the replay only "inexact", although events are percepts
(sound onsets, contact events) delivered in every `BoundFrame`.

**Trigger:** the first event producer (sound, §2.2). v1 has none, so the case can't arise yet.

**Failure scenario:** after sound lands, an NPC hears a different onset in replay than in the recording, and replay
reports "inexact" and accepts the log.

**Fix (unverified):** every per-NPC lane counts as bound.

### BIO-6. Replay checks a percept to within half a quantum, while the NPC is pushed float64
`sem_stimuli.md::§5` ("Values are int64 quanta, ties to even") against §4.4's push and §2.1's `valid` rounding policy.

The doc doesn't say whether the pushed value is rounded to the row's quantum, or whether rounding happens before or
after pooling. An area mean of site values isn't a whole number of quanta, so the lane rounds a value the NPC receives
unrounded. Row lanes quantize on purpose (`lanes.py`: bits shouldn't depend on the library). The bound lane exists for
a different claim: "each NPC was fed the same stimuli".

**Failure scenario.** A change to `reduce.py` that keeps its version changes the summation order. The `thermo_skin`
mean moves by a few ulps, close to a Maxim drive's band edge. The lane's counts don't change, so replay passes. A
tier-2 rerun, which promises "the world and the agents, bit for bit" (`boundaries.md` §6.3), then diverges, and no lane
names where.

**Fix (unverified):** either say that the pushed value is the quantized one, so the digest is the percept, or say that
the bound lane certifies stimuli to half a quantum and that the reduce version and the world digest cover the rest.

### BIO-7. An agent NPC with a null binding table has no lane, so its receipts are digested nowhere
`sem_stimuli.md::§5` ("An NPC joined with a binding table has lanes").

The old text gave "an events lane per NPC". The edit gives lanes only to NPCs joined with a table. `boundaries.md`
§6.2 lets a `join` carry "the binding table or null", and nothing says a null-table join never builds an agent.

**Failure scenario:** an agent NPC joins with a null table (no sensors, but it acts). Its receipts are percepts in
every `BoundFrame`, but no lane digests them. "An unnamed difference … counts as bound if any log lane is" doesn't help
when no lane in the log is bound.

**Fix (unverified):** either say that a null-table join spawns no agent, or give every agent NPC its lanes, with an
empty table if needed.

## NIT

- **N1, `sem_stimuli.md::§5`:** O271 is cited twice, as the owner of the seam and of `join`'s key digests, but there is
  no O271 record in the export. Nobody can check the seam against the ruling until the record lands on this branch.
- **N2, `sem_stimuli.md::§5`:** "receipts for its intents" leaves `speak` out by implication. `boundaries.md` §6.2 says
  a `speak`'s receipt "stays host-side", while `npcs_and_sem.md` §6.6 says it is "`sem_stimuli.md` §6.2's". That
  conflict predates this edit, but the lane is where it decides what replay checks. Say which.
- **N3, `sem_stimuli.md::§5 "The producer seam"`:** without a producer, a valid table is logged `bindings_invalid`, so
  the log names the wrong cause. The header doesn't record whether a producer is present. Replaying such a log under a
  world built with a producer accepts the join, and the divergence shows up at the world digest with no lane named.
  This overlaps the Determinism lens.
- **N4, `sem_stimuli.md::§5`:** the events lane's key `(npc_key, BoundFrame version, events version)` leaves out the
  closure of the laws upstream of the events. Once sound lands, a change to a law upstream of the events will show as
  differing chains under an equal key, not as a changed key. That goes against §0's "a swap touches … only that row's
  lanes" naming.
- **N5, `sem_stimuli.md::§11.1`:** the 5b row is cut while 5b PR (4) is still open (`roadmap.md` "5b code";
  `checklists.md` PR (4)). PR (4) carries the held-thing rows, a percept that has to reach an NPC before any self-state
  receipt does (O174, O270). The checklist still holds the item, so only the pointer is lost. Consider keeping
  "5b PR (4): the held rows".
- **N6, `sem_stimuli.md::§5`:** heard speech reaches an NPC through `step.heard` (`npcs_and_sem.md` §6.6), not through
  a `BoundFrame`, so no per-NPC lane covers it. That belongs to Phase 4 with sound, but the bound lane's claim should
  say it covers `BoundFrame` content only.

## Checked, no finding

- **Receipts as percepts, never credit.** §5 only digests receipts. Credit stays with `settle`'s copy (§6.2;
  `npcs_and_sem.md` §6.4). Nothing in the edit routes a receipt to credit.
- **Inert and failed NPCs.** Their lanes keep digesting (§4.5: "built and digested, not sent"), which fits
  delivery-independence. Because the lane is independent of delivery, a refusal can fire on a tick the NPC never
  sampled under D14. That is a conservative, world-side check, and I accept it.
- **Lane names.** The `:` rule matches the 3b key rule (`checklists.md`: NPC keys holding `:` are refused).
- **Divergence tags.** Rows keep §2.1's tags. The seam isn't a fidelity divergence if it never ships, which BIO-3 asks
  the doc to guarantee.
- **D13.** An agent home records its bound lane keys. This is unchanged and consistent.
- **Maxim.** Nothing in the edit needs a Maxim change. No Phase 3 item is missing.

**Counts: BLOCKER 1 / SHOULD-FIX 6 / NIT 6.**
