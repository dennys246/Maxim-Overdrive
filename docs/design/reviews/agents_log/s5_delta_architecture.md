# S5 delta round: Architecture

Scope: the fold in `FOLD_DIFF.patch` plus the new `docs/design/npc_lanes.md`, the Known gap
`stage-1-receipts-are-outside-replay` and `reviews/agents_log/README.md`, read against `sem_stimuli.md` (§3.2,
§4.1–§4.5, §5, §6.2, §6.3), `sim_core.md` §5, §5.1, §9 and §14, `boundaries.md` §6.2–§6.3, `bodies.md` §6.2, and the
code in `core/stimuli/{lanes,wire,receipts,schema}.py`, `core/converters.py::WireName`, `core/refusals.py`,
`core/lines.py`, `core/grid.py::reading`, `host/intent_log.py`, `host/log_header.py` and
`tests/fixtures/replay/v2/`. Nothing in the export was edited. This is the last paper round (stop rule): new
contract findings below fold or go to the owner; mechanism findings are deferred here, each to a named step with
its trigger.

## First-round statuses (set from the tree)

| Finding | Status | Evidence / reason |
|---|---|---|
| A-B1 | fixed | `npc_lanes.md` §3 digests only receipts of logged records via layer 6; §7 and the Known gap name the rest with counts. The counts check out against `receipts.py::_refused` and `refusals.CLASSES`: `malformed` only SHAPE, `superseded` only VALUE (`coalesced`), `limit` VALUE or stage 2 (`over_item_max`), `agent_down` unlogged or stage 2; the other five stage 2 or applied. The fold opens a new contract defect in §6, though (D-B1). |
| A-B2 | fixed | `sem_stimuli.md` §5 restored: "naming the first tick … else the first `lane_chains` line", "unchecked … inexact (O195)". |
| A-S1 | fixed | `npc_lanes.md` §2 gives both key documents with their field names, how rows are formed (row-lane key documents, distinct, by name) and nulls; `core.digest` encodes `None` as `null`. Complete enough to build against. |
| A-S2 | fixed | `npc_lanes.md` §3: counts, int64 quanta of the row's `schema.quantum` after pooling, ties to even, `seq` u64, pid as a string with a zero length for null (unambiguous, since `wire.py::_pid_shape` requires 1–128 bytes), kind as its wire string. Events past v1 defer to `events.py` at `events_version`, which is in the key, so that's acceptable. |
| A-S3 | fixed (contract); mechanism deferred | §4 names the read set (the bound rows' `reads`) and says the producer writes nothing and pools. Deferred: `grid.reading` gates grid fields, but v1's rows read `body_points` fields (`schema.py`: `SKIN`, warmth's core store), and whether the same gate covers a store read is something only running can check. Step: part 4's producer seam. Trigger: the seam's first test. It must plant a stub producer that reads an undeclared `body_points` field and watch it go red. Citation NIT: D-N1. |
| A-S4 | fixed in substance; new one-owner defect | The producer's identity is in the header's world part and its name is in the keys. But the header's owner doesn't list it (D-S2). |
| A-S5 | fixed | §4: "the seam is permanent, not a band-aid". |
| A-S6 | open | O271 still has no record (`grep` over `docs/`, `src/`, `tests/`, `scripts/` finds only citations, now four: `npc_lanes.md`, `sem_stimuli.md` §5, `checklists.md`, the Known gap). The author's status "written with the code commit" is the author's. It stays open until `docs/design/decisions/` holds O271. |
| A-S7 | fixed | `boundaries.md` §6.2 now points to `npc_lanes.md` §2. §6.3's restored-header clause is a pointer, not a restatement. |
| A-S8 | fixed (contract); mechanism deferred | §2: `body_key` is a `WireName`, names `<WireName>:bound|events`, sorted by bytes. Deferred: a lane name is not itself a `WireName` (it holds `:` and can reach 70 bytes), so `intent_log.py::_CHAIN` and `log_header.py::LANE` need a lane-name converter. Step: part 4. Trigger: the first `lane_chains` line carrying a per-NPC lane. A test must read one back. |
| A-S9 | fixed | The row-lane sites clause is restored verbatim. |
| A-S10 | fixed | §2: every joined body has both lanes; §5: both are bound. |
| A-S11 | fixed | `sem_stimuli.md` differs from main only in §5's two hunks. §7.1's tags and §11.1's 5b row are back. |
| A-N1 | fixed | `npc_lanes.md` §6 ties T9 to the bound lane. Its content is wrong, though (D-B1). |
| A-N2 | fixed | §5: a lane is its name plus its join's `actor_id`. A same-tick rejoin can't happen, since `join` ranks before `leave` and a live key is `duplicate_id` (`bodies.md` §6.2). |
| A-N3 | deferred (I accept the author's deferral) | Mechanism. Step: part 4's code commit. Trigger: the seam or the per-NPC digests landing in `simulation.py` (492 lines). |
| A-N4 | fixed | §2: "`receipt_version` is the receipt vocabulary's". |

## New findings

### BLOCKER

**D-B1. §6's delivery invariant contradicts §6.2's receipt delivery in both directions.**
`npc_lanes.md::§6 "Delivery"`: "the `BoundFrame` delivered for ticks T..U carries exactly … the receipts it digested
at T..U".
- **Delivered but never digested:** stage-1 receipts (`malformed`, `superseded`, stage-1 `limit`) and an unlogged
  `agent_down` are delivered, because `sem_stimuli.md` §6.2 puts a receipt "in the first delivery after the merge
  that refused or applied its intent". The bound lane never digests them (§3 and §7, by the owner's ruling).
- **Digested but never delivered:** the logged `agent_down` ("logged, its actor failed at stage 2; undelivered",
  §6.2) is a stage-2 kind of a logged record, so §3 digests it. §6.2 says it is never delivered, and §4.5 adds that a
  restart's "first delivery carries nothing of the previous life".

**Failure scenario:** part 9 writes T9's bound-lane check from §6 as "delivered receipts == digested receipts over
T..U". The first NPC that sends a malformed intent fails it. The builder then either drops stage-1 receipts from
delivery to make it pass, so the NPC never perceives `malformed` (breaking §6.2, and `settle`'s credit, which books
`malformed` as a tool failure), or loosens the check. Either is a defect the design ordered. A-B1's fix proposed that
"T9, not the lane, holds them". The fold wrote the opposite.

**Fix (verified against `sem_stimuli.md` §4.5 and §6.2 and `receipts.py`; wording unverified):** "carries the values
the lane digested at U, and the receipts it digested at T..U less any logged `agent_down`, which is never delivered
(`sem_stimuli.md` §6.2), plus those ticks' receipts that no lane digests (§7)". That is one sentence, with no word
growth that matters.

### SHOULD-FIX

**D-S1. "A difference under half a quantum is not a lane difference" is false.** `npc_lanes.md::§1`, repeated by §7's
"Sub-quantum differences (§1)". The lane rounds each value to the nearest count, ties to even
(`lanes.py::_quanta`). Two values 10⁻¹² apart that straddle a half-quantum boundary count differently. Two values
almost a whole quantum apart can count alike. What equal counts certify is that each value lies within half a
quantum of its count, so two values that count alike differ by less than one quantum. `lanes.py`'s own docstring
says it: "only a value within a rounding of a half-quantum boundary can count differently".

**Failure scenario:** part 4 writes "a sub-half-quantum perturbation leaves the bound lane unchanged" as a property
test. Hypothesis finds a boundary-straddling value, and the test is either weakened or fixed with a seed. Separately,
someone judging an environment-mismatch replay reads §1 as a guarantee that library noise can't refuse a bound lane,
when it can.

**Fix (verified by the arithmetic above and `_quanta`):** "each digested count holds its value to half a quantum; a
difference of any size can move a count when it crosses a half-quantum boundary, and one under a quantum need not."
This keeps the owner's ruling, "certifies stimuli to half a quantum", as a per-value statement.

**D-S2. The header's world part gains a member outside its owner.** `npc_lanes.md::§4 "Identity"` ("They join the
header's world part as `producer`") against `boundaries.md::§6.3`. §6.3 owns the world part's members: "Every
version: … in the world part, refused on mismatch". `log_header.py` (`WORLD_KEYS`) is built from it, and its comment
says the SEM slots are "never in the world part". §6.3 doesn't list `producer` and doesn't point to `npc_lanes.md`.
`sim_core.md` §14's header-version list doesn't name it either, and a new world-part member is a header format change
(every format is versioned) that needs its version and migration (an older header's `producer` read as null).

**Failure scenario:** part 4 extends `WORLD_KEYS` from §6.3 and leaves `producer` out. A replay against another
producer then passes the header and isn't refused before tick 1, as §4 promises. It is refused only at the first
`join` with a table, by key, and a log whose bodies have no table never refuses it. Or `producer` is added without a
version bump, and older headers are refused instead of migrated.

**Fix (unverified; the word budget needs about 10 words cut elsewhere in §6.3):** add "the stimulus producer's name and
versions (`npc_lanes.md` §4)" to §6.3's world-part bullet, and name `producer` (null when migrated) in §14's version
line for the header version that brings it.

**D-S3. Pre-v3 joins, which migrate to `lanes: []`, conflict with "every joined body has both lanes".** `npc_lanes.md::§2`
and §5 ("a lane on one side only refuses the replay at that tick") against `sim_core.md::§14 "Versions"` ("v3 …
migrates v2 alike (`join`s get `lanes` `[]`)"). `tests/fixtures/replay/v2/alley.log` holds `join` lines and is the
live golden today (`tests/test_replay.py`, `GOLDEN`). Nothing says whether a migrated v2 `join` opens per-NPC lanes on
replay.

**Failure scenario:** with shipped worlds building no producer (§4), a migrated v2 header's world part can still match
(its `producer` read as null), so the v2 golden replays. Replay builds two lanes per body at each `join`, the
migrated line lists none, and §5 refuses the golden at its first join. The builder then regenerates the golden, which
`boundaries.md` §6.3 allows only for a recorded change, or invents a rule.

**Fix (unverified):** add to §2: "a `join` read from a log before per-NPC lanes (`sim_core.md` §14's migration,
`lanes: []`) opens none, and replay builds none for its body."

### NIT

- **D-N1.** `npc_lanes.md::§4 "Shape"` cites "the writer gate's, `sim_core.md` §5.1" for a *reading*. §5.1 states
  the writers' flow. The read narrowing is `writers.py`'s gate through `grid.reading`, which cites `sim_core.md` §5.
  Cite §5 or `simcore.core.writers`.
- **D-N2.** `npc_lanes.md::§6` says "Its test … (checklist, part 9)", but no checklist row holds that test
  (`grep "second computation"`, "part 9" in `checklists.md`: nothing). A test's design belongs in its build step's
  checklist, so move the sentence to a part 9 row. Deferred: step part 9; trigger the part 9 brief.
- **D-N3.** `checklists.md` "The per-NPC lanes' real producer" says "`reduce.py` and `events.py` become the producer";
  `npc_lanes.md` §4 says that step's modules, `frame.py` included, do. Make the two agree.
- **D-N4.** `sem_stimuli.md` §5's version rules say "an agent home records its bound lane keys"; `npc_lanes.md` §2
  says "its bound lane's key". Whether a home records the events lane's key is unsaid, and an `events_version` bump
  changes that key.
- **D-N5.** §2's `body_key` tightening to `WireName` ("refused `bad_identity_key` at stage 1") is a rule on the `join`
  line, whose owner is `boundaries.md` §6.2. That section points here for `lanes`, but not for `body_key`'s grammar,
  so a reader of §6.2 building `lines.py::Join` misses it. A pointer in §6.2's join bullet closes it. It also applies
  to every joined body, scripted actors included, though the document is titled per-NPC.
- **D-N6.** What a lane digests on its `leave` tick is unsaid. The standing set runs "through its `leave`'s" tick
  (`sim_core.md` §14), but the leave applies at step 1, before step 4, so the body has no values then. Any
  deterministic choice replays. Deferred: part 4. Trigger: the first leave test, which pins the choice in a
  docstring.
- **D-N7.** `boundaries.md` §6.3's restored-header clause says per-NPC lanes are "judged by `sem_stimuli.md` §5". It
  holds through §5's pointer, but `npc_lanes.md` §5 is now the direct owner.

## Consistency checks that passed

- Citations checked and correct: `boundaries.md` §6.2 (replay never reproduces agents; `speak`'s receipt
  host-side), `sim_core.md` §14 (standing set, chain restart at entry), §9 (u64 length plus UTF-8 strings, lists
  count-first), and `sem_stimuli.md` §3.2, §4.1 step 4, §4.2 (float64), §4.3, §4.5, §6.2 (`receipt_version`) and
  §6.3 (T9).
- Refusal codes exist with the stages claimed: `bindings_invalid` at stage 2 and join-only (`receipts.py::_JOIN_ONLY`),
  `bad_identity_key` at SHAPE, `content_mismatch` at load.
- Name disjointness holds: a row name is a `WireName` (`lanes.py::check_rows`), which refuses `:`.
- Layering is unchanged from round one: the seam sits on `Simulation` (core), and stub producers live in tests only.
- No contradiction found with `sem_stimuli.md` §5's general replay rules: `npc_lanes.md` §5 only narrows "refused if
  bound" to "both per-NPC lanes are bound".

Counts: BLOCKER 1 / SHOULD-FIX 3 / NIT 7. First round: 15 fixed (three of them with mechanism or one-owner residue,
filed as D-S2 and two deferrals), 1 open (A-S6), 1 deferred (A-N3).
