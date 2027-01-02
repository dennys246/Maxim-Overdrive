# S5 delta round: Bio-faithful integration

Read in the export: `AGENTS.md`; `docs/code_review.md` ("Design reviews", the Bio-faithful lens, the stop rule);
`FOLD_DIFF.patch`; `docs/design/npc_lanes.md` whole; `sem_stimuli.md` §3.2, §4.1–§4.5, §5, §6.2, §6.3, §11.1;
`boundaries.md` §6.2's `join` bullet; `bodies.md` §6.2; the new Known gap; `reviews/agents_log/README.md`;
`reviews/agents_audit/audit.md` §3's rows 4, 8 and 9; `checklists.md` (the new row; searched for "part 9",
"producer", "second computation", "delivery"); `src/simcore/core/stimuli/receipts.py`, `schema.py` (the rows'
quanta); `src/simcore/core/refusals.py` (`STAGES`, `CLASSES` for `coalesced`, `over_item_max`, `agent_down`,
`no_spawn`, `bindings_invalid`, `bad_identity_key`); `src/simcore/core/converters.py::WireName`. Maxim was not read.
No finding depends on Maxim's behaviour.

## 1. Statuses of the first-round findings (read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| BIO-1 | **fixed** | `npc_lanes.md` §3 digests only logged records' receipts; §7 and the Known gap carry the rest. Gap numbers checked against code: 9 kinds in `sem_stimuli.md` §6.2's contract line. `malformed` is only `Stage.SHAPE` and `superseded` only `VALUE`+`coalesced` (`receipts.py::_refused`), both `logged=False` in `STAGES`, so 2 are never checked. `limit` is `VALUE` (unlogged) or stage-2 `over_item_max` (logged), and `agent_down` is unlogged (host's call) or stage 2 (logged), so 2 are partly checked. `accepted`, `hands_full`, `empty_handed`, `act_not_offered` and `item_spent` come only from `STAGE_2`, which is `logged=True`, so 5 are always checked. 2/2/5 is right. |
| BIO-2 | **fixed** | §3: stage 2 at `apply_tick`'s step 1, digested at that tick's step 4. This matches §6.2's "first delivery after the merge that … applied" and §4.1's order (step 4 comes before step 5's delivery). |
| BIO-3 | **fixed** | §4: reads are gated to the bound rows' `reads`; pooling is the receptor class's; shipped worlds build with no producer, held by a test; any other producer is a test's; the seam becomes `reduce.py`/`events.py` (checklist row). D-3 below is a new defect in the shape's wording, not a reopening. |
| BIO-4 | **open, carried by D-1** | §6 now states a delivery identity and a plant. The identity as written is wrong in both directions (D-1), so the gap BIO-4 named is not yet closed correctly. |
| BIO-5 | **fixed** | §5: both per-NPC lanes are bound from their `join`. |
| BIO-6 | **fixed** (owner's ruling) | §1 and §7 say half a quantum, with producer identity covering the algorithm. §1's derived sentence misstates what that means (D-2). |
| BIO-7 | **fixed** | §2: every joined body has both lanes; a body without a table digests its receipts alone. |
| N1 | **open** (author's status accepted) | No O271 record in `docs/design/decisions/`. Trigger: the code commit, as the README says. |
| N2 | **deferred** | Reason: the conflict predates this edit, and §3 follows `boundaries.md` §6.2 (host-side). Trigger: the step that builds `speak`'s receipt or speech delivery (audit row 9, `player_text`), which must settle `npcs_and_sem.md` §6.6 against `boundaries.md` §6.2. |
| N3 | **fixed** | The header's world part now records `producer`, and a replay against another producer, or none, is refused before tick 1, naming it. The divergence N3 described can no longer reach the world digest unnamed. |
| N4 | **fixed** | The events key carries the `producers` closure. |
| N5 | **fixed** | `sem_stimuli.md` is restored from main; §11.1's 5b row is present. |
| N6 | **fixed** | §7, heard speech. |

## 2. New findings

### BLOCKER

#### D-1. §6's delivery identity contradicts §3, §7 and `sem_stimuli.md` §4.5/§6.2: the frame and the lane hold different receipts
`npc_lanes.md::§6 "Delivery"`: "the `BoundFrame` delivered for ticks T..U carries exactly … the receipts it
digested at T..U".

The two receipt sets differ in both directions:
- **The frame holds receipts the lane never digests.** These are stage-1 `malformed`, `limit` and `superseded`, and
  an unlogged `agent_down`. §3 excludes them and §7 lists them as unchecked, but they are percepts delivered in
  `BoundFrame.receipts` ("since the last delivery", `sem_stimuli.md` §4.2; §6.2). They are produced at step 7 of
  tick T and ride a later frame, which §3's timing doesn't cover.
- **The lane digests receipts no frame carries.** A logged stage-2 `agent_down` is "undelivered" (§6.2). A failed
  body's lanes keep digesting while nothing is sent (§3's last line; §4.5's table). After a restart, "the first
  delivery carries nothing of the previous life" (§4.5), so every receipt digested while the body was down is never
  delivered.

**Failure scenario.** Part 9 implements §6 literally, building `BoundFrame.receipts` from the lane's digested list
so that §6's plant test stays green. The NPC then never perceives `malformed`, `limit` or `superseded`, which are
three of its nine percepts. Its learning loses the signal that tells it its own act was badly formed or over a
ceiling. This is also an orphaned-credit hazard: `settle`'s copy still books `malformed` as a tool failure (§6.2,
"Credit") for an outcome the body never felt. The other path: part 9 delivers stage-1 receipts as §6.2 says, and the
§6 test that "carries exactly" is red on any NPC that sends one malformed intent. Either way the contract has to be
broken to ship. This is contract text, since part 9 and the inspector's per-tick comparison (`npc_inspector.md` §2)
both depend on it.

**Proposed fix (unverified; checked only against the sections cited).** "…carries the values whose quanta the lane
digested at U, and, of the receipts the lane digested at T..U, those §6.2 delivers (not a stage-2 `agent_down`, and
nothing from a life before a restart, `sem_stimuli.md` §4.5), plus the stage-1 and unlogged `agent_down` receipts
§7 leaves unchecked, in `seq` order." The plant test compares only the delivered subset of the lane. The values
clause also fixes a smaller slip: the lane digests int64 quanta, not "the values".

#### D-2. The pointer edit dropped the rule that makes a row lane bound
`sem_stimuli.md::§5 "Replay compares lanes by name"`, the edited sentence: "either is refused if the lane is bound
(`npc_lanes.md` §5)".

The old text said "refused if a logged NPC bound the lane". That covered row lanes: a row an NPC's table binds is
bound. `npc_lanes.md` §5 says only that per-NPC lanes are bound, and its preamble gives row lanes back to
`sem_stimuli.md` §5. No document now says when a row lane is bound. The same paragraph's O191 clause ("counts as bound
if any log lane is") still depends on that definition. This is the word-budget-cut-drops-a-rule pattern. Verified by
reading the diff's `-`/`+` lines and `npc_lanes.md` whole. "Row lane" appears there only in §2's naming bullet and the
preamble.

**Failure scenario.** An NPC binds `tissue_temperature` over its hand's sites. A world change moves one hand site's
value by 0.15 K in replay. The site's row lane differs. The bound lane's `thermo_skin` mean moves by less than half of
its 0.2 K quantum (`schema.py`), so the bound lane's count doesn't change. Under the old text the row lane was bound,
so replay was refused. Under the new text the row lane isn't bound and the bound lane is equal, so replay reports
"inexact" and accepts a log whose NPC was fed different per-site skin values. Those values feed `noci_heat`'s
maximum in another binding of the same row. With max pooling a single site decides the value, so the per-site row
lane is the only check that names the site. This is a contract rule (the refusal condition), so BLOCKER, though the
fold is one clause.

**Proposed fix (verified as text only).** "either is refused if the lane is bound: a row lane a logged NPC's table
binds, or any per-NPC lane (`npc_lanes.md` §5)". This adds no words to the budget compared with the old sentence.

### SHOULD-FIX

#### D-3. The producer's shape lets the bound values come from a different computation from the per-site values the row lanes and the T-gates certify
`npc_lanes.md::§4 "Shape"`: the producer is handed "a reading opened for exactly the bound rows' `reads` … and
returns one value per binding, … each its receptor class's pooling over the binding's sites".

`sem_stimuli.md` §3.2 says "the contract delivers per site and bindings reduce in the core". The per-site
`BodyFrame` values are the ones the row lanes digest. §6.3's gates (T3–T6, T9's byte-identical `BodyFrame`s, T11)
test those values. §4 returns only pooled values and events. It never says that the values pooled are the same
per-site values the tick's row lanes digested. The section doesn't say who supplies those row-lane values for the
NPCs' site sets either.

**Failure scenario.** A producer (a test's now, `reduce.py` later) samples the skin field at the binding's sites
itself, for example at the cell value instead of through the row's derivation (its one-tick-late read, its skin-node
depth). The NPC is fed numbers that differ from the pooling of the `BodyFrame` that T3–T11 certify as
leak-free and scene-independent. The perception gates then pass on a stream the NPC never receives, and the leak tests
stop guarding the NPC. Replay doesn't catch it, because the same producer runs on both sides.

**Proposed fix (unverified).** "…returns that tick's per-site row values for the body (its `BodyFrame` values, which
its row lanes digest) and each binding's pooling of those values over its sites". Alternatively, state that the
producer pools the `BodyFrame` step 4 builds, and add the checklist row's test: "a bound value equals the pooling of
the same tick's digested site values".

#### D-4. §1 misstates what half a quantum certifies
`npc_lanes.md::§1`: "A difference under half a quantum is not a lane difference."

That is false under round-half-to-even. A one-ulp difference that straddles a rounding edge changes the count, which
is a lane difference. A difference of up to (almost) one whole quantum can leave the count unchanged. What the
ruling's "certifies stimuli to half a quantum" actually gives: equal lanes put each run's value within half a quantum
of the same count, so two runs can differ by up to one quantum. For `thermo_skin` that is 0.2 K (`schema.py`,
`TISSUE_TEMPERATURE.quantum`), against `core_temperature`'s 0.01 K. A drive band edge 0.2 K wide can be crossed in one
run and not the other with both lanes equal. The text should say so, so that nobody reads the lane as certifying
better than it does.

**Failure scenario.** A reviewer of a tier-2 divergence reads §1, concludes that any skin difference has to be under
0.1 K, and rules out the world as the cause. The real difference was 0.19 K.

**Proposed fix (verified arithmetic).** "Equal lanes mean each value lies within half a quantum of the same count, so
two runs' values may differ by up to one quantum; a smaller difference can still change a count across a rounding
edge." This doesn't touch the ruling.

#### D-5. A join refused at stage 2 has no stated lanes, yet its `join` line carries `lanes`
`npc_lanes.md::§2 "Every joined body"`, `§5 "Keys are compared at the join"`.

A refused join (`no_spawn`, a failed clearance, `bindings_invalid`, including the no-producer case §4 introduces)
"creates no body" (`bodies.md` §6.2). The `join` line is logged before stage 2 runs, and `boundaries.md` §6.2 says it
carries `lanes`. §5 refuses "a lane on one side only". The text doesn't say whether a refused join's line lists
lanes, or whether replay opens them.

**Failure scenario.** A world with no producer logs a join that carries a table. The recorder writes the two
`{name, key}` entries at log time. Stage 2 refuses the join `bindings_invalid`, and no body or lane exists. Replay
applies the join, refuses it the same way, opens no lane, compares it with the line's two entries and refuses a
faithful log for "a lane on one side only". This is the failed-body path my brief names. The NPC that never existed
blocks the replay of every NPC that did.

**Proposed fix (unverified).** "A join refused at stage 2 opens no lanes; its line's `lanes` is empty," or "is
listed but opens no chain, and §5 compares keys only for an applied join." Either works, but one of them has to be
contract.

#### D-6. The two tests the fold names have no checklist row
`npc_lanes.md::§6` ("Its test … (checklist, part 9)") and `§4` ("Shipped worlds build with no producer … a test
holds it").

`checklists.md` has no part-9 item for the delivery-identity plant. Searched: "part 9", "second computation",
"delivery". Audit row 9 doesn't list it either. Nothing places the part-4 test that holds "no producer in shipped
worlds" (audit row 4 doesn't list it). The new checklist row tests the opposite state, after the stimulus-laws step.
Per AGENTS.md ("a design document holds the contract … a mechanism … goes to its build step's checklist"), a test
named only in a design is a pointer to nothing. The word-budget lesson is this exact loss.

**Failure scenario.** Part 9's brief is written from the checklist and audit row 9. It omits the plant, so the
identity D-1 repairs ships with no test.

**Status I set:** this is mechanism, so if not folded now it is **deferred** to part 4's code commit (the no-producer
test) and part 9's brief (the plant), with those as the triggers. Folding two checklist lines now is cheaper.

### NIT

- **N7, `npc_lanes.md::§3`, the bound lane:** "in binding order" fixes order, but a binding over a row whose cadence
  isn't `TICK` has no value on most ticks. v1's rows are all `TICK` (`schema.py`), so this can't arise yet. Trigger:
  the first non-tick row (state its lane value as held or absent).
- **N8, Known gap `kind: trust boundary`:** the hole is a replay-coverage one (what a replay certifies of a
  percept), not a boundary an attacker crosses. If the gap vocabulary has a replay or verification kind, use it. If
  not, leave it.
- **N9, `npc_lanes.md::§3`:** `seq` is per actor, and a rejoin gets a new `actor_id`. §5's pairing by `actor_id`
  covers this, but §3 could say "`seq` within this lane's actor" so a reader doesn't sort across lives.

## 3. Checked, no finding

- **Receipts as percepts, never credit.** Nothing in the fold routes a receipt to credit. Credit stays with
  `settle` (§6.2). D-1's credit hazard comes from a delivery implementation, not from the lane.
- **Pooling by receptor class.** §3 quantizes after pooling, which is the bio-faithful order: a receptor pools
  analog afferents, and quantization is the recorder's. Max pooling on `noci_heat` and area mean on `thermo_skin`
  are stated by reference to §3.2, not restated.
- **The NPC keeps float64** (owner's ruling). §1 and §7 say so, and nothing in the fold quantizes the push.
- **Inert, failed and restarted bodies.** Their lanes keep digesting, which is delivery-independent. The only problem
  is what §6 claims is delivered (D-1).
- **Null tables.** A body without a table has both lanes and needs no producer. Its key's null slots are named.
- **Rejoin.** Name plus `actor_id`. A chain that restarts at the entry follows `sim_core.md` §14.
- **Names.** `WireName` refuses `:`, and `a:b` is in its `bad` list (`converters.py`), so lane names can't collide.
  `body_key` is limited to 64 characters. The lane name, at up to 70, is not itself a `WireName`, which is fine
  because nothing requires it to be.
- **Events lane.** v1 digests a count of 0, consistent with §4.2's gate holding `events` empty. `caused_by` joins
  receipts by `(actor_id, seq)` as before.
- **Maxim's types.** Nothing in the fold touches `SensorReading`, `ModulatorResult`, `AffordanceSchema` or `Entity`,
  or the `_compat.py` mirror. No Maxim change is needed, and no Phase 3 item is missing.
- **The Known gap's `closes_at`.** Its reason (stage-1 bytes are untrusted, so they stay out of the log) is sound and
  agrees with `refusals.STAGES`.

**Counts: BLOCKER 2 (D-1, D-2), SHOULD-FIX 4 (D-3 to D-6), NIT 3.** Under the stop rule, both BLOCKERs are contract
text. Each folds in one clause. If they are not folded, they go to the owner. Of the SHOULD-FIXes, D-6 is the only
mechanism finding, and I have deferred it as stated above in case it isn't folded.
