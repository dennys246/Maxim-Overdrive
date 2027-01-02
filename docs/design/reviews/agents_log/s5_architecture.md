# S5 paper round: Architecture

Scope: `REVIEW_DIFF.patch` over the export (origin/main 9f6fc107 plus the edited `docs/design/sem_stimuli.md`). Read:
the patch, `sem_stimuli.md` whole, `boundaries.md` §6.1–§6.3, `sim_core.md` §9 and §14, `agents_4_log.md`, the
decision records for O191, O195 and O201, O224 R9, and the code in `core/stimuli/{lanes,wire,schema,receipts}.py`,
`core/lines.py`, `core/simulation.py`, `core/converters.py::WireName`, `core/checks.py::identity_key`,
`core/refusals.py`, `host/{intent_log,lane_chains,replay}.py`. Nothing in the export was edited.

## BLOCKER

**A-B1. The bound lane digests receipts the log can't reproduce.** `sem_stimuli.md::§5 "Lanes, never dense ids"`
(the bound lane digests "the tick's receipts for its intents as `(seq, pid, kind)`").
The receipt vocabulary (§6.2) includes kinds that never reach the `Simulation` or the log: `malformed`, `limit` and
`superseded` are stage-1 outcomes, and the pipeline is decode → stage 1 → log (`boundaries.md` §6.1 rule 1; §6.2's
"refused intents" are refusals *at apply*); `agent_down` is in one of its two forms "never logged, its agent failed or
dead before the merge" (§6.2). The bound lane is digested at step 4 inside `Simulation.step`
(`simulation.py::_run`, `_lane_digests`), and replay rebuilds it from logged records alone.
Failure scenario: an NPC sends one malformed intent. The live host, reading "the tick's receipts for its intents"
as the receipts that NPC will be delivered, folds a `malformed` receipt into `<npc_key>:bound`; replay never sees that
intent, so its chain differs under an equal key and §5's own rule refuses the log (`content_mismatch`) because the lane
is bound. Every live session with a stage-1 refusal or a pre-merge agent death becomes unreplayable. If instead the
build reads it as "logged records only", the text gives no basis for that choice, and the stimulus-laws step may read
it the other way.
Fix (unverified): say the bound lane digests the receipts of the tick's *logged* records for that actor, as layer 6
maps their stage-2 outcomes (`receipts.receipt_kind`, `hand_empty` from the actor's state at stage 2), and that
host-only kinds (stage 1, unlogged `agent_down`) are outside the lane, so T9, not the lane, holds them.

**A-B2. The cut dropped two replay rules O191 and O195 rule, at their owner.** `sem_stimuli.md::§5 "Replay compares
lanes by name"`. Old text: replay names "the first tick their combined chain differs when they are all the log's,
else the first `lane_chains` line showing it", and unchecked ticks are "inexact (O195)". New text keeps "ticks no
kept chain reached are unchecked" but no longer says that makes the replay inexact (for an unbound log), and no
longer says which tick is named. O191 item 3 ("inexact, naming the lane and tick") and O195 item 1 ("the replay is
inexact, naming the tick they start at"; a difference at a `lane_chains` line is reported "by" that tick) both name
`sem_stimuli.md` §5 as where they are stated, and `host/replay.py`'s docstring cites §5 as the owner of
`lane_difference` and `lanes_unchecked_from`. Grep of `boundaries.md`, `sim_core.md` and `sem_stimuli.md` for
"inexact" and "first tick": only the bound-chain clause remains.
Failure scenario: part 4 rewrites `replay.py`'s lane half to the new text (its brief lists `replay.py` and says §5 is
the one owner). An unbound log with a changed lane key then has unchecked ticks that make nothing inexact, and
`Replay.exact` (`replay.py`, `lanes = ... self.lanes_unchecked_from is None`) can be "simplified" to match the design;
no test written from the design catches it, since the design no longer asks for it.
Fix (verified against `replay.py::Replay` fields): restore "unchecked ticks make the replay inexact" and "naming the
first tick a compared chain differs (by that tick, at a `lane_chains` line) and the first unchecked tick".

## SHOULD-FIX

**A-S1. The per-NPC key's document is not stated, though three writers must agree on its digest.**
`sem_stimuli.md::§5` ("keyed `(npc_key, BoundFrame version, receipt version, bindings_digest, reduce version, bound
rows' keys)`"; "A `join` carries each key's `sha256/c14n-1` digest"). The row lane has a code-fixed document
(`lanes.py::LaneKey.document`); the per-NPC keys have only a tuple of prose names. Not stated: the document's field
names, whether "bound rows' keys" are the `LaneKey.document()`s or their digests, in binding order or by row name,
deduplicated or not (two bindings of one row are allowed). The digest is written by part 4 on `join`, by part 11 in a
restored segment's header (`boundaries.md` §6.3, "each standing per-NPC lane's `{name, key}`"), by the agent home
(D13, §5's version rules) and must survive the stimulus-laws step's swap of the producer.
Failure scenario: part 4 digests `{"bound_frame_version": 1, ...}` with row keys in binding order; part 11 or the
laws step writes `bound_frame` and sorted rows; every restored segment then reports every bound lane's key changed
and refuses its own log. Fix (unverified): state the key's document (field names, row-key order and form) in §5.

**A-S2. The bound lane's byte encoding is not stated.** `sem_stimuli.md::§5`. The row lane cites `sim_core.md` §9's
member conventions and `lanes.py` fixes them; the bound lane says only "each binding's reduced value in binding
order, then … `(seq, pid, kind)` by `seq`" and "Values are int64 quanta, ties to even". Missing: whose quantum (the old
text said "the row's quantum"; for a binding it is presumably its row's, applied after pooling); how a null `pid` is
encoded (§9 has no null); `kind` as its string or a number; whether the receipts carry a count prefix. The events
lane: what the empty v1 digest is. Failure scenario: part 4 encodes `kind` as its enum string with a stub producer; the
laws step (another module, another session) uses the §9 record form with a kind number; replay goldens recorded in
between are refused under an unchanged key. Fix (unverified): one sentence citing §9's record-member encoding, the
binding's row quantum after pooling, null `pid` as a zero-length marker or a flag, `kind` as its wire string.

**A-S3. The producer seam declares no reads, and step 4 has no reading gate for what it reads.**
`sem_stimuli.md::§5 "The producer seam"` ("within its reading … writing nothing"). Row lanes read through
`grid.reading(reads=row.reads)` (`simulation.py::_lane_digests`); a bound value reads `body_points` fields (v1's two
rows read `skin` and warmth's core store, `schema.py`), which live in the store draft `t.points`, not the grid.
"Its reading" names no declared read set and no gate. Failure scenario: part 4 gives the producer the whole
`Simulation` or the store draft with no read declaration (the stub needs nothing); the laws step's `reduce.py` then
inherits an interface that bypasses `writers.py`'s read gate and `test_a_law_reads_and_writes_only_what_it_declares`,
and the bound-lane key's "bound rows' keys" no longer reflect what was actually read. Fix (unverified): the producer
is handed, per binding, the bound row's values at its sites (the row reading through its own declared `reads`), so
it pools and never reads the world; that also makes the seam the same shape `reduce.py` fills.

**A-S4. A producer's identity is in no header or `identity`, so replay against another producer isn't refused by
name.** `sem_stimuli.md::§5 "The producer seam"`. The seam's versions enter only the per-NPC keys; `boundaries.md`
§6.3's world part lists laws and derivation versions, not the reducer. And "Without one, stage 2 refuses a table,
`bindings_invalid`" makes the join's *outcome* depend on how the `Simulation` was built. Failure scenario: a log
recorded with a producer is replayed by a `Simulation` built without one; the join is now refused, digest member 5
differs, and replay stops at `first_difference` with no name, instead of refusing before tick 1 as a world-part
mismatch does (`replay.py`, `content_mismatch`). Likewise a stub at "reduce version 1" and the real `reduce.py` at
version 1 have equal keys (the key holds a version but no producer name, unlike a row lane's `(law, version)`), so a
real change reads as "differing chains under an equal key". Fix (unverified): the producer's name and versions join
the header's world part (refused on mismatch), and the key carries the name.

**A-S5. Is the seam permanent or a scheduled band-aid?** `sem_stimuli.md::§5 "The producer seam"` ("Until `reduce.py`
and `events.py` land"). If `reduce.py` replaces the seam, the seam is a band-aid that needs a `TEMPORARY(<phase>)`
marker and a roadmap listing (AGENTS.md, "The one exemption"); if `reduce.py` *is* the producer the `Simulation` is
built with, "until" is wrong and the refusal "without one" becomes permanent behaviour for worlds built without it.
Failure scenario: part 4 ships an unmarked optional constructor argument; the laws step wires `reduce.py` directly
into step 4 and leaves the dead seam, or removes it and changes the join refusal rule without a decision. Fix
(unverified): say which, and if temporary, name the step that removes it.

**A-S6. O271 is cited but recorded nowhere.** `sem_stimuli.md::§5` (twice). `grep` over `docs/`, `src/`, `tests/`,
`scripts/`: the only hits are these two lines; `docs/design/decisions/` has O270, O274–O279, no O271. The part-4 brief
says ids are minted only after asking the coordinator (O200). Failure scenario: `scripts/lint_ids.py` refuses an
undefined citation, or worse, another branch mints O271 for something else and this citation silently points at it.
Fix: mint it through the coordinator and add its record in this branch (the 2026-12-30 relayed ruling), or cite the
record that exists.

**A-S7. The join's lane contract is now stated twice.** `sem_stimuli.md::§5` and `boundaries.md::§6.2` (the `join`
bullet). `boundaries.md` §6.2 already says a `join` carries `lanes` as `{name, key}`, names them
`npc_key:events` and `npc_key:bound`, and that the key is each key's digest, pointing to §5 for the key. The new §5
restates the names and "A `join` carries each key's `sha256/c14n-1` digest". One owner per contract (AGENTS.md; B36).
Failure scenario: part 11 or step 7 changes what a `join` carries in §6.2 (its owner) and §5's copy goes stale. Fix
(unverified): §5 owns the names and keys; §6.2 says only "its per-NPC lanes as `{name, key}` (`sem_stimuli.md` §5)".

**A-S8. The lane-name grammar contradicts the log's reader and the wire's ASCII rule, and isn't stated.**
`sem_stimuli.md::§5` ("`<npc_key>:bound` … (names hold no other `:`)"); `host/intent_log.py::_CHAIN` reads every
`lane_chains` name as `WireName`, which refuses `:` (`converters.py::WireName.bad` lists `"a:b"`) and any non-ASCII
character; `npc_key` is `body_key`, an `identity_key` (printable Unicode, no `:`, not ASCII-only). So per-NPC lane
names are refused by today's reader, and a non-ASCII `body_key` makes a lane name that breaks WireName's rule for
names on the wire (O63). Failure scenario: part 4 adds a second converter that accepts any string with one `:`, and
a `body_key` such as `café` produces a lane name another-language reader can't order the same way. Fix (unverified):
state the grammar (`<WireName>:bound|events`, so `body_key` of an NPC with bindings must be a WireName, refused
`bad_identity_key` at the join otherwise) and that names sort by their bytes.

**A-S9. The cut dropped what sites a body row lane covers.** `sem_stimuli.md::§5`. Old: a row lane is "over its
sites: the NPCs' site sets (`phase1/agents`), or a test-only row's probe points in metres (O191)". New: "per row the
world is built with (O191)". Grep of `docs/design/` and `checklists.md` for "site key", "site sets (" and "probe
points": no other statement. The lane digests `(site key, site index, value)`, but for `tissue_temperature` nothing
now says the lane spans every joined NPC's skin points, nor what a site key is across bodies (an NPC prefix is needed
for uniqueness, which `check_rows` enforces). Failure scenario: the laws step builds the shipped `tissue_temperature`
row lane over one archetype's point ids, repeated per body; `check_rows` refuses the repeated keys, or a variant that
indexes by actor makes the lane depend on join order. Fix (unverified): restore the clause, and say a body row's site
key is `<npc_key>/<point id>` or whatever is meant.

**A-S10. The events lane was narrowed in the cut.** `sem_stimuli.md::§5`. Old: "An **events lane** per NPC". New: an
NPC "joined with a binding table" has both lanes. `BodyFrame.events` are world-side and exist whether or not the NPC
binds a sensor; `boundaries.md` §6.2 lists both lanes on every NPC `join`. Also unclear whether `<npc_key>:events`
counts as "bound" for the refusal rule ("refused … if a logged NPC bound it"). Failure scenario: an NPC with a null
table logs `lanes: []`, its coalesced events go undigested, and §4.3's coalescing loss (the one loss §4.2 says "the
events lane digests") is unchecked by replay; or an events-lane mismatch is only reported for a bound NPC. Fix
(unverified): say whether the narrowing is intended (a decision), and that both per-NPC lanes of an NPC with a table
are bound.

**A-S11. Two cuts fall outside the section the brief allows.** `agents_4_log.md::"Files you may touch"` lists
`sem_stimuli.md` §5 only ("in place"); the patch also edits §7.1's table and deletes §11.1's 5b row. The substance is
fine (see the table: the 5b items are held by `checklists.md` "Step 5b"), but `roadmap.md` still shows 5b code open
(PR (4)), so §11.1 now says nothing about 5b while 5b is unfinished. Fix: note the out-of-section cuts in the
hand-off, or cut inside §5.

## NIT

- **A-N1.** `sem_stimuli.md::§5`: "T9 holds delivery to it" was the only text tying T9 (§10's table) to the bound
  lane; T9's row compares `BoundFrame` content across divisors without naming the lane. Restore a pointer if A-B1's
  fix moves host-only receipts onto T9.
- **A-N2.** `sem_stimuli.md::§5`: a `body_key` is free again after its body leaves (O224 R9), so a rejoin reuses
  `<npc_key>:bound` under a new `actor_id`. `sim_core.md` §14 restarts the chain at the lane's entry, which works, but
  "a lane in one header or `join` only" compares by name across two joins of one name; say a per-NPC lane is
  identified by its `join` (actor id) as well.
- **A-N3.** `simulation.py` is 492 lines against the 500-line tripwire; the seam and the per-NPC digests can't land in
  it. Not a design matter, but the build should plan the split (e.g. step 4's lanes into `core/stimuli/lanes.py`,
  which the brief allows).
- **A-N4.** "receipt version" replaces "receipt-vocabulary version"; §6.2 defines `receipt_version` as the
  vocabulary's, so it holds, but `wire.py` has both `BOUND_FRAME_VERSION` ("a receipt's format rides it") and
  `RECEIPT_VERSION`; one word ("receipt-vocabulary version, `receipt_version`") removes the guess.

## Layer and write-window check (nothing further found)

The seam sits on `Simulation` (core), which is right: step 4 runs inside the tick's window (`simulation.py::_run`),
replay must rebuild the lanes without the host, and a host-side producer would put per-tick world reads on the
network lane. "Writing nothing" matches §7.1's models row. Stub producers in tests only import downward. The
`bindings_invalid` code exists (`refusals.py`, stage 2, join-only per `receipts.py::_JOIN_ONLY`) and `content_mismatch`
exists; neither is a new refusal code. The `:` separator keeps per-NPC names disjoint from row names (a row name is a
WireName, which can't hold `:`), which is a sound choice once A-S8's grammar is written.

## Word-budget cuts: every removed item

| # | Removed text (old) | Replacement / where it is now | Verdict |
|---|---|---|---|
| 1 | row lane "over its sites: the NPCs' site sets (`phase1/agents`), or a test-only row's probe points in metres (O191)" | "per row the world is built with (O191)"; probe row only in `lanes.py` docstring and O191's record | **Dropped** (A-S9) |
| 2 | "Each tick, step 4 digests each lane's … rows" | "step 4 digests its … rows"; per tick via `sim_core.md` §14 and §4.1 | Still stated |
| 3 | "encoded as §9's members with values as int64 counts of the row's quantum, ties to even" | "as `sim_core.md` §9's members"; "Values are int64 quanta, ties to even" | Partly dropped: "of the row's quantum" gone, unclear for bound values (A-S2) |
| 4 | "the `TickReport` carries them, and the log chains them (§14 there)" | "the log chains each lane's `TickReport` digest (§14 there)" | Still stated |
| 5 | "An **events lane** per NPC covers `BodyFrame.events`, as coalesced" | events lane only for an NPC "joined with a binding table" | Narrowed, not dropped (A-S10) |
| 6 | bound lane "chains, independent of delivery, the reduced values in binding order plus the receipts produced that tick" | "digests, independent of delivery, each binding's reduced value … then the tick's receipts for its intents" | Still stated (content now ambiguous, A-B1) |
| 7 | key's "receipt-vocabulary version" | "receipt version" | Still stated (§6.2 defines it; A-N4) |
| 8 | "T9 holds delivery to it" | none; T9 row in §10 remains | Dropped as a link (A-N1) |
| 9 | "Per-NPC lanes' log form is `sim_core.md` §14's" | "the log chains each lane's `TickReport` digest (§14 there)" | Still stated |
| 10 | "Replay chains the log's unchanged-key lanes" | "Kept lanes are chained" | Still stated |
| 11 | "naming the first tick their combined chain differs when they are all the log's, else the first `lane_chains` line showing it" | "compared every tick … else at `lane_chains` lines, naming each differing lane" | **Dropped** (tick naming; A-B2). Held only by O191/O195 records and `replay.py` |
| 12 | "ticks no kept chain reached are unchecked (all, if none kept): inexact (O195)" | "… unchecked, all if none kept (O195)" | **Dropped** ("inexact"; A-B2) |
| 13 | "It names every lane whose `lane_chains` differ" | "naming each differing lane" | Still stated |
| 14 | "an unnamed difference or unchecked tick counts as bound if any log lane is (O191)" | kept verbatim in substance | Still stated |
| 15 | "A lane in one header only or with a changed key is reported" | "in one header or `join` only, or with a changed key" | Still stated (widened to joins) |
| 16 | §5 "Each format has a version": "body instance (5b)" | "body instance" | Still stated (format built in 5b PR (1); `lines.py` reads it through `BodyInstance.read`) |
| 17 | §7.1 "`core/body/store.py` (5b)", "`core/body/needs/` (5b)" | tags removed | Still stated (both exist in the tree); out of §5 (A-S11) |
| 18 | §11.1 row "5b (bodies): `join`, `leave`, lifecycle records, `body_points` (O177); the body modules of §7.1 and their contracts (§7.3); warmth (O201); the body-instance format; posture, gaze and `regulate`" | none in §11.1 | Still stated at `checklists.md` "Step 5b" (its one owner per `5b_code.md`: line 152 the 5b half of §7.1/§7.3, line 209 posture, gaze, `regulate`, line 370 `irradiance.py`); `join`/`leave`/lifecycle/warmth built. But 5b is open on `roadmap.md` and §7.1's `irradiance.py`, `contact.py`, `geometry.py`, `sites.py` don't exist yet (A-S11) |

Counts: BLOCKER 2 / SHOULD-FIX 11 / NIT 4
