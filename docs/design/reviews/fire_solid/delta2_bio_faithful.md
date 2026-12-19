## Bio-faithful: delta round 2 on the fold at 865ebe0a (diff e5e884b..865ebe0a)

**Correction to my delta-1 report first.** I wrote that the fire note has "15 items" in
`reviews/fire_model/delta1_bio_faithful.md`. It has 14: S2, S7 and N3; NB1 and NB2; NS1–NS5; NN1–NN4. That matches
`fire_solid.md` §7's ownership line. The author's item-by-item table covers each of the 14 exactly once.

Read: the whole fold diff (`git diff e5e884b 865ebe0a`, 12 files); `amendment.md`'s "Fold of delta round 1" (every
status there is the author's claim); `fire_solid.md` §1.3, §2, §5.4–§5.6 and §7; `subcell_solids.md` §2.3, §9 and
§11.3; O215 and O217 as records; the 6.0b and 6.1 briefs; `checklists.md`'s S3 block (lines 1043-1053) and its agent-line
section; `agent_line.md` (the `phase1/agents` audit brief); `sem_stimuli.md` §6.1, §6.2, §7.4 and the
`agents-reads-body-frames` contract row (line 428); `boundaries.md` §4.2 and §4.4; `5b_code.md` (lines 93 and 133); and
the code the fold names: `core/frames.py::Observation` (lines 102-119) and `adapters/sem/bridge.py::region_parts`,
`::to_maxim_entity` (lines 222-245). Ran `tests/test_frames.py -k observation_protocol` in the worktree's `.venv`. It
passes, and its pin (`test_frames.py:104-105`) fixes `Observation`'s surface at six members, so adding `object_only`
turns it red until 6.0b edits it. Greps: "object.only", "O215", "region_parts" and "entity" over `agent_line.md`, the
agent-line checklist section, `roadmap.md`, `sem_stimuli.md` and `npcs_and_sem.md`; "MP-" over `docs/plans`,
`roadmap.md` and `docs/maxim_upstream/`; "perceivable" over `src/` and `tests/` (no hits).

### Status table

| Id | Status | Evidence |
|---|---|---|
| D1 | fixed | `fire_solid.md:125-126` names the interface: `Frame.object_only` on `Observation`, derived from `objects.region_id` at publication, undigested, "not a perceivable". A gone region has no rows and stays `region_gone`, so my first failure route (a gone wall mislabelled) is closed. The second route (`FuelStore` state threaded onto the frame ad hoc) is closed too, because the member is named and is one region-level boolean fact, not fuel state. §5.6's leak rule (`:411`) still keeps the fuel view off `Observation`. 6.0b item 2 (`6_0b_fuel_objects.md:31-33`) builds it ("learned from `Frame.object_only`"). **No NPC path can read it as a sensed value.** It is not a registered field, so no stimulus model can name it in `reads` (`sem_stimuli.md` §7.4), and stimulus models read through the `FieldReader`, not `Observation`. The agent side is barred from frames altogether by `agents-reads-body-frames` (`sem_stimuli.md:428`: agents import only `stimuli.wire`, `checks` and `readonly`; `phase1/agents` builds it). Today the only reader of `Observation` in `src/` is `adapters.sem`, which uses the fact to choose what to build, never as a reading value. The residue of that use is D4. "Not a perceivable" is held by architecture, not by a check on the member; see N1. |
| D2 | fixed | `fire_solid.md:123` makes the predicate one definition: "no cells and an object row in any state". §1.1's burnt-out rows stay, so a burnt plank's region is `object_only_region` for life, never `integrity 0.0`/NaN, and `region_parts` gives it nothing. The `solid` half of my finding is closed by `:91`: a fuel region's row is `solid` "on both routes", so `_check_region`'s "is air" branch and `region_parts`' air branch can't take it. O215's record still says "holds only fuel objects", which agrees with the new wording in 6.0–6.1, because a fuel object's region can never gain cells before S1 (§1.3). §2's table row now reads "an object-only region" (line 135), so the three texts agree. 6.0b item 2 tests "a burnt-out object's region and a gone region among them" (`6_0b_fuel_objects.md:32-33`). |
| D3 | fixed | `6_0b_fuel_objects.md:33`: "and one that `region_parts` gives an object-only region nothing". My scenario (the `region_parts` branch dropped, no test failing) now turns that test red. A directly built `RegionInstrument` still raises at `read()`, not at construction. That is loud, it is lab-only, and I accept it. |
| D4 | open | The deferral to `phase1/agents` fails the test I was given: that step's plan doesn't carry the rule. `sem_stimuli.md` §6.1 (line 307) says "the environment entity is `phase1/agents`' design (T8, T13)", but neither `agent_line.md` (its scope items 1-4 list the triggers it inherits) nor the checklist's agent-line section (lines 562 onward) mentions object-only regions, O215, an empty entity or `region_parts`. Grep: no hits. So nothing the `phase1/agents` session reads tells it to decide this. **Defect, now sharper because of D1's interface:** `to_maxim_entity` (`bridge.py:234-245`) builds a `"structure"` entity whether or not `region_parts` returns anything. After 6.0b, an object-only region is the only kind of solid region whose entity has no sensors and no tools. **Failure scenario:** `phase1/agents` reuses `to_maxim_entity` as its environment entity builder, and an LLM sees every imagined plank as a named structure with an empty tool list beside walls that have tools. That is a fuel/non-fuel oracle from the entity's shape (the same fact D5 keeps out of agent text), and a perceivable reached by no physical channel (`boundaries.md` §4.4). NIT severity: no NPC builder exists before `phase1/agents`. It becomes `deferred` once a line in `agent_line.md` scope item 2, or in the agent-line checklist section, names "the entity rule for an object-only region (O215; Bio fire_solid D4)". Unverified. |
| D5 | fixed | `checklists.md:1044-1046`, the first line of S3's block: "S3's never-perceivable check covers `object_only_region` as agent text, which tells fuel from non-fuel (Bio D5)". That is the line I asked for, in the block S3's builder works from. Before S3, `sem_stimuli.md` §6.2 independently keeps the code out of receipts: v1 kinds are target-independent, and layer 6 maps refusal codes to kinds, so `object_only_region` reaches an agent as `accepted` at most. |
| BF-S3 | fixed | The trigger is now in a plan: `checklists.md:1044-1045`, "**before S3 starts** (and before any MP-* draft enters `docs/maxim_upstream/`): the NPC fire note ruled (`fire_solid.md` §7; BF-S3)". That is the first line of the block S3's builder reads. It agrees with `fire_solid.md:456-458` and `subcell_solids.md` §9 (line 357). The item-by-item check is now recorded (`amendment.md:117-125`), and I checked it against the 14 items: row 1 (S2, NB1, NB2, NS1, NS4, NN1, NN3) is Maxim asks, and row 2 (S7, N3, NS2, NS5, NN2, NN4) is ids, tags and wording. I agree neither shapes a v1 act. NS3's act half is 5b's: `5b_code.md:93` ("`ignite` and `extinguish` go") with its exit check at `:133`. NS3's other half (which builder `to_maxim_entity` becomes) is a builder question, not an act, and overlaps D4. The MP-* half has a weakness recorded as N2. It doesn't hold this row open. |
| NF3 | fixed | As BF-S3. |

### New findings

**N1. NIT. `fire_solid.md::§2` (line 125, "not a perceivable") and `6_0b_fuel_objects.md::Scope item 2`.**

"Perceivable" is a flag on registered fields (`sem_stimuli.md` §7.4). `Frame.object_only` is not a registered field, so
no check can ever see that flag on it. The phrase is true by construction, and it is held only by the layering in D1:
no `reads` can name it, and agents can't import frames. Meanwhile the member widens the protocol that
`frames.py:103` documents as "what a percept or an instrument may read". The one tripwire is
`test_frames.py:104-105`'s surface pin, which 6.0b must edit to add the member. Nothing in 6.0b's item 2 says that
the edit should also record the member's only permitted consumers (`Frame.reading`'s refusal and `region_parts`'
choice).

**Failure scenario:** a later step adds a body percept or a lab-to-NPC builder typed against `Observation`, keyed off
`object_only`. The pin passes, because the member is already in the set, and no Bio-faithful review is triggered.
That gives the D4 oracle by a second route.

Low reach: `phase1/agents`' import contract blocks the agent half. Proposed (unverified): a comment at the pin naming
the member's two consumers and "not a perceivable (O215)", so whoever edits the pin sees it.

**N2. NIT. `checklists.md:1044` (the MP-* clause the fold added).**

The second trigger, "before any MP-* draft enters `docs/maxim_upstream/`", now sits only in S3's checklist block and in
`fire_solid.md` §7. A session drafting MP-1 or MP-2 reads neither. No Phase 3 row names MP-1 or MP-2 (grep "MP-" over
`roadmap.md`: nothing), nor does `docs/maxim_upstream/README.md` or `3_upstream_sync.md`. The only other pointer is
`long_term_features.md:27`, which lists "the separate NPC fire note (the Maxim asks MP-1, MP-2)" as open, and that
does at least route a reader to the note.

**Failure scenario:** an upstream-lane run drafts MP-1 from `fire_model.md` §11 without the note ruled. The fire note's
NB1 (MP-1(i) is not config-only) is then filed as written.

This is mostly pre-existing: the MP asks were never Phase 3 rows. The fold's clause narrows the gap but puts it where
its actor doesn't look. Low reach, because nothing schedules MP drafts at all.

**No new defect from the skin counted in the cells (O217 amended, `fire_solid.md` §3.2).** From this lens it is an
improvement in honesty:
- **What NPC-facing readings now show.** Under the first ruling (skin on top), the floor cells under a burning slab
  read 0.000–0.008 of ΔT against an exact 0.11–0.60 (`amendment.md`'s NF-D1 table). `temperature_*` would have
  reported a cold floor under a fire, to the lab instruments today and to any stimulus row reading cell temperature
  later. Under (a), the cells' mean is the profile's integral, within 0.003 of the erfc mean to 1,500 s.
- **The same channel as before.** The values flow through the same `reductions` and the same `QUANTITIES` names, whose
  "cell-only meaning" stays true, because the skin is inside the cells. The values a fuel-free run shows are unchanged
  (§6's digest row).
- **The finer profile stays internal.** The skin's surface node, hotter than any cell mean, is not a field, and no
  quantity exposes it. A future body-contact row that should feel the face, not the cell mean, is already owned by
  `subcell_solids.md` §2.3's body-contact row ("cell faces exchange nothing in v1"). That is not this fold's to
  settle.
- **The pin stays in 6.0b.** "`QUANTITIES` and affordances exactly today's" is still in 6.0b item 7 (diff line 196).

**`object_only` into a percept:** none found. See D1 for the three structural bars, and N1 for the one tripwire that
lacks a note.

**No BLOCKER** in the fold's text from this lens. Open: D4 (NIT); new: N1 and N2 (NIT).
