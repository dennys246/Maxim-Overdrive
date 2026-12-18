## Bio-faithful: delta round 1 on the amendment at 4f9dfe0b (diff 82452e6..4f9dfe0b)

Read: my prior round (`status_bio_faithful.md`), the amendment's fold table (`amendment.md`, every status the author's
claim), the whole diff, O215 and O219 as records; `fire_solid.md` §1.3, §2, §5.3, §5.6, §6, §7; `subcell_solids.md` §9
and §12; the plans `6_0b_fuel_objects.md`, `5b_code.md` and `checklists.md` (CS-S6 rows, "Step 9", sub-cell S3);
`roadmap.md`; `fire_model` delta-1 Bio (`reviews/fire_model/delta1_bio_faithful.md`, the fire note's 15 items); and the
code the refusal will change: `adapters/sem/bridge.py` (`RegionInstrument`, `StructureModulator`, `region_parts`,
`to_maxim_entity`), `core/frames.py` (`CellFrame`, `Observation`, `Frame.reading`), `core/reductions.py`,
`core/applier.py::_check_region`, `core/grid.py::Region`, `core/refusals.py::Refused`. Ran one read-only probe in the
worktree's `.venv` (script in `_durable/fire_solid_delta1/delta_bio/`): the `tests/test_act_validation.py` world, the crate's cells
painted over (today's "gone" region), a `Frame` built from the grid. Through `Observation` it shows `is_solid` True and
`integrity 0.0`, `breached 0.0`, `temperature_max`/`_mean` NaN, with `region_names`, `is_solid` and `reading` the only
members a bridge can call. Greps: "fire note" over `docs/plans/`, `docs/roadmap.md`, the designs; "MP-" over
`checklists.md` and `roadmap.md`; "item by item" over `reviews/fire_solid/` and `decisions/`.

### Status table

| Id | Status | Evidence |
|---|---|---|
| BF-S1 | fixed | O215 (record, "Built by 6.0b") and `fire_solid.md` §2's opening paragraph and table: `_check_region` refuses `object_only_region`, `region_parts` gives "no instruments or modulators", and §5.3 lists the code. `6_0b_fuel_objects.md` scope item 2 builds it ("a test per act and per reading"), the file list now permits `frames.py` and `sem/bridge.py` ("O215's refusal only"), and the exit test imports `RefusalCode.OBJECT_ONLY_REGION`. My scenario (a `strike` accepted on a stick, crater in the floor, success reported) is closed on the act side by `_check_region`, which runs in the applier with the world, so it can see the fuel store. The `region_parts` half is scheduled, but the interface it needs is unstated: see D1. |
| BF-S2 | fixed | `fire_solid.md` §2 table: `Frame.reading` "refuses an object-only region (`object_only_region`), never 0.0"; 6.0b item 2 builds and tests it; §6's row "each act and reading on an object-only region refused". My scenario was an intact object's region read as `integrity 0.0` / NaN from 6.0b to S3. Its rule now lands in the step that creates such regions. Two residues are new defects of the added text, not of the old row: the frame can't tell an object-only region from a gone one without a new interface (D1), and a burnt-out object's region falls outside the predicate (D2). |
| BF-S3 | open | **Half fixed:** the trigger no longer names step 5, which never shipped vocabulary v1. It reads "ruled before S3 (`subcell_solids.md` §9)", and §9 now agrees with it. I repeated the item-by-item check against the 15 items in `reviews/fire_model/delta1_bio_faithful.md`, and I agree that none shapes an act in vocabulary v1. S2, NB1, NB2, NS1, NS4, NN1 and NN3 are Maxim asks; S7, N3, NS2, NS5, NN2 and NN4 are ids, tags and wording. NS3's act half (no `ignite`/`extinguish` on the bridge) is already 5b's own work (`5b_code.md:93`, exit check `:133`). **What stands:** the new trigger is still in design prose only. No plan, checklist line or roadmap row names it. Grep "fire note" over `docs/plans/` finds only `long_term_features.md:27`, which lists it as open. `checklists.md`'s S3 block (lines 1043-1050), the list an S3 builder works from, doesn't mention it. S3 "lands §7", and the trigger sits in §9. The roadmap has no S3 row (its S1 row says "S2–S6 follow"). The second trigger ("before any MP-* draft enters `docs/maxim_upstream/`") is also carried by no plan (grep "MP-" over `checklists.md` and `roadmap.md`: nothing). The item-by-item check is asserted in §7 and `amendment.md` but recorded nowhere: grep "item by item" finds only those two claims. **Failure:** S3's builder lands acts on objects, which makes object-only regions reachable by NPC acts, from its checklist block. The note was never ruled, and nothing they read says to stop. This is round 1's "never scheduled" scenario, moved one step later. Fix (unverified): one line in the S3 block, "before S3 starts: the NPC fire note ruled (`fire_solid.md` §7)", and the 15-item check as a short table in `amendment.md`. |
| NF1 | fixed | `6_0b_fuel_objects.md` item 2 carries the refusal and the files are permitted (as BF-S1). Item 7 still carries "`QUANTITIES` and affordances exactly today's", so the pin stays in 6.0b. `checklists.md` S3 now reads "the object-only refusals land in 6.0b, O215", so the plan and the design agree on the step. |
| NF2 | fixed | `subcell_solids.md` §12, S0 row (line 485): "acts and readings on an object-only region are refused, `object_only_region`, from 6.0b (O215) until S3 (§2.3); `region_parts` gives it nothing". "Keep refusing" is gone. |
| NF3 | open | As BF-S3. The wrong step is corrected, but the trigger is still carried by no plan. |

### New findings

**D1. SHOULD-FIX. `fire_solid.md::§2` (the `Frame.reading` and `region_parts` rows) and `6_0b_fuel_objects.md::Scope
item 2`.**

The design says what the frame and the bridge do on an object-only region, but not how they learn that a region is
one. That is an interface between modules (`core/frames` ↔ `adapters/sem`), so it is contract.

`Frame` and `CellFrame` carry cells and the region table only. `grid.Region` carries `id`, `footprint`, `solid` and
`cells`, and §2 keeps `Region.solid` "unchanged". The bridge reads only `Observation` (`region_names`, `is_solid`,
`reading`). A 6.0b fuel region has no cells (§1.3: fuel recipes are objects at every spacing) and, when imagined,
`solid=True`. The probe shows that today's overpainted "gone" region presents the same way through `Observation`:
`is_solid` True, no cells, `0.0` and NaN. So neither `Frame.reading` nor `region_parts` can tell the two cases apart
from what they hold. The applier can, because it has the world. §5.6 rules the fuel view "not on `Observation`, …
unread by `adapters.sem`", and it names no smaller occupancy fact that may cross.

**Failure:** a 6.0b builder takes one of two routes, both bad under this lens:
- **Refuse every solid region with no cells.** A gone wall is then mislabelled `object_only_region` to the agent and
  in the logs.
- **Thread `FuelStore` state onto `Frame` ad hoc.** `adapters.sem` then reads fuel state through a member no design
  owns, on the path §5.6 closed. That is the first widening of the NPC-facing surface, and no Bio-faithful review sees
  it.

The contract needs to name the one fact the frame publishes (for example, per region "holds fuel objects", a boolean
on the region table, cell-free and spacing-free), its site, and that it is not a perceivable. Unverified.

**D2. SHOULD-FIX. `fire_solid.md::§2` and `decisions/fire_model/O215`: the predicate.**

Three texts define the predicate three ways:
- O215: "a region that holds only fuel objects";
- §2's `_check_region` row: "a live object's region";
- §2's prose: "a region holding only fuel objects".

§1.1 keeps burnt-out rows ("`state` … live, burnt out"; "Burnt-out rows stay"), and 6.1 creates them. Under the "live"
reading, a burnt-out stick's region is not object-only. Its acts are then refused `region_gone` (no cells), which is
acceptable. But `Frame.reading` falls through to today's code (`integrity 0.0`, `breached 0.0`, NaN temperatures,
`reductions.py:17`, `frames.py:164-165`), and `region_parts` hands it a `structure` modulator, since `is_solid` is True
(`bridge.py:229-230`). That is BF-S1/S2's exact surface, from 6.1 to S3, for every burnt object.

The predicate also doesn't say what happens when a scene's `fuel:` entry names its region with `solid` False. Then
`_check_region` refuses "is air" before the object check (`applier.py:119-125`), and `region_parts` takes the air
branch: four instruments whose reads now raise.

**Failure:** 6.1's burnout test passes, and a lab run or the S3 entry check reads a burnt plank as "integrity 0.0,
temperature NaN" on `RegionInstrument`. The predicate needs one definition covering burnt-out rows and the `solid`
flag of fuel regions. Unverified.

**D3. NIT. `6_0b_fuel_objects.md::Scope item 2`, `fire_solid.md::§6` (the O215 row).**

The tests are "a test per act and per reading". "`region_parts` gives it nothing" has no named test, and the row's
mutation, "proven by adding a quantity", proves the `QUANTITIES` pin, not the empty result. The constructors bypass
`region_parts`. `RegionInstrument(frames, region, q)` checks only `region_names` (`bridge.py:70-74`), so a
directly-built instrument on an object-only region constructs fine and raises `Refused` (a `ValueError`) on every
`read()`. That is loud, not a silent 0.0, but the failure comes at read time instead of construction.

`StructureModulator` built directly is safe: `execute` → port → `_check_region` returns a failed `ModulatorResult` with
the code.

**Failure:** a builder drops the `region_parts` branch and keeps the reading refusal. No test fails, and the lab entity
carries four sensors that raise when polled.

**D4. NIT. `fire_solid.md::§2`: what `to_maxim_entity` makes of an object-only region.**

With `region_parts` returning `({}, {})`, `to_maxim_entity` (`bridge.py:234-245`) builds a Maxim `Entity` typed
`"structure"`, named by the spec's `name` (LLM-chosen when imagined; the known gap
`a-region-s-authored-name-reaches-maxim-as-its-entity-s-name`), with no sensors and no tools. Nothing numeric can be
misread. Still, "no entity", "an empty structure entity" and "a refusal" are different answers to an agent, and the
design picks none. Today this is the lab builder only (`sem_stimuli.md` §6.1, D10, owned by `phase1/agents`), so the
reach is small.

**Failure:** `phase1/agents` inherits an empty `"structure"` entity for every plank, and an LLM sees a named structure
it can neither sense nor act on.

**D5. NIT. `refusals.py` (new code `object_only_region`, `fire_solid.md::§5.3`).**

In 6.0–6.1 every object is a fuel recipe (§1.3). So the agent text `object_only_region` on a failed act tells its
reader the target is fuel, a material-class fact that `sem_stimuli.md` §7.4 keeps unperceivable. After O215 no NPC
path reaches the code: `region_parts` builds no modulator, and Phase 1 has no NPC builder. The code reaches agents only
through a directly-built modulator or a client's error reply.

**Failure (latent):** whoever widens the act surface at S3 keeps the code as agent text, and an NPC tells fuel from
non-fuel by striking things. That is worth one line in S3's never-perceivable check.

**O215's NPC side, summarised.** After 6.0b, if D1 and D2 are built as intended, an NPC-facing builder sees an imagined
plank as at most an empty, named entity (D4), never a number. A refusal reaching the bridge is a failed
`ModulatorResult` on the act path (handled), and a raised `Refused` on a directly-built instrument (D3: loud, not
0.0). The membrane doesn't crash on any path `region_parts` builds. The `QUANTITIES`/affordances pin stays in 6.0b's
item 7. The NPC fire note's trigger is still unscheduled (BF-S3).
