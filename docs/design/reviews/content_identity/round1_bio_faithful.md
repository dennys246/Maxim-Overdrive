# Content identity, round 1: Bio-faithful integration

Scope: commit c6ceb28 on `phase1/content-identity-review` (base origin/main 27a36da), `git diff 27a36da..c6ceb28`.
Read: `docs/code_review.md` (Bio-faithful lens, "Design reviews"), CLAUDE.md's SEM, Maxim-search and pushback rules,
the brief `docs/plans/next_steps/content_identity_review.md`, `ip_and_licensing.md` §6 as drafted, the README's
decision table, `checklists.md` "Content identity", `boundaries.md` §4.2–§4.4, §6.2–§6.3, §8.1, `sem_stimuli.md`
§0, §1, §5, §6.2, §6.4, §7.4, §9, `npcs_and_sem.md` §6.5, §7.1 and "Parse failures and guest text" / "Memory
provenance", `subcell_solids.md` §9, `kinematics.md` (never perceivable), `fire_solid.md` §5.6, `sim_core.md` §6,
the roadmap's rows 5a, 5b and 7, `src/simcore/adapters/sem/bridge.py`, `src/simcore/core/imagination.py`, lesson 10.
Maxim: read at fetched `origin/main` 2fa8a2f61 (2026-12-07), not run: `src/maxim/embodiment/sem.py::Entity`,
`embodiment/component_registry.py::register_ephemeral`, `imagination/trigger.py` (steps 8–10),
`decisions/nac.py::tag_imagined_links`, `decay_imagined_links`, `simulation/sim_teardown.py:746-748`.

## Verdict

The direction of item 7 is right, and for a stronger reason than the draft gives: a `SpecId` handed to an NPC would
be a privileged predictor of everything about an object (its fuel, its strength, what happened last time), and
`sem_stimuli.md` §6.4 already records that a privileged predictor blocks the physical cue (Kamin). The `SpecId`
exclusion of names, and provenance as a host-side record, are also right. No finding changes 6c's frozen header,
so there is no BLOCKER. But item 7 as written is not sufficient: it guards the two new values and misses the one
authored channel NPCs already perceive (the name), its guard lands before the thing it guards exists, its anchor
points at a section that holds something else, it ignores the one NPC-side consumer the creator field already has
(memory purge), and it says nothing about Maxim's own "imagined" provenance, which keys on names.

## Findings

### BF1 SHOULD-FIX: item 7's creator claim is false while the creator's name is the percept

**Anchor:** `ip_and_licensing.md::§6 item 7` ("an NPC learns who made something only by perceiving the act"), with
`§6 item 1` (names left out of the id).

**Defect.** An imagined object's region name is the string its creator chose: `imagination._named` keeps the LLM's
or player's `name` after the region and identity-key rules, and `bridge.to_maxim_entity` passes the region name
verbatim as the Maxim `Entity.name` (`Entity(region, entity_type, …)`). Maxim's `Entity.name` is both the identity
and the label the agent's LLM reads (tool names, `full_path`, `sense`). So every NPC bound to that entity perceives
a creator-authored string without perceiving anything physical. Item 1 rightly drops names from the hashed
content, which makes the asymmetry sharp: the one part of a spec an NPC perceives is the part content identity
treats as not content. Item 7 states a rule about `SpecId` and provenance and then a general claim about creators
that the name channel contradicts. The name as a non-physical label is also an unnamed divergence: nothing in
`boundaries.md` §4.4 or `npcs_and_sem.md` §7.1 tags it ANALOG (searched "ANALOG", "label", "entity name",
"region name" in those files and `sem_stimuli.md`: no entry for it).

**Failure scenario.** A player imagines a crate named `vex_made_this` (passes the region rule, under 64
characters). Every NPC that later perceives the crate reads "vex_made_this" as its entity name and can attribute
the object to Vex without having seen it placed. A step-7 or 5a-half author reading item 7 believes creator
attribution is closed and writes a test that only scans for `SpecId` and provenance fields, which passes.

**Fix (unverified):** scope item 7's last sentence to the two values it governs, and name the name channel as the
place creator information can still ride, with its owner (`npcs_and_sem.md`'s guest-text gate covers
"imagined-object labels"; the ANALOG tag belongs in `boundaries.md` §4.4 or `npcs_and_sem.md` §7.1).

### BF2 SHOULD-FIX: the leak guard is assigned to a step that runs before the guarded values exist

**Anchor:** `checklists.md::Content identity` ("The SEM 5a half: no SEM row, entity field or bound frame carries a
spec id or a provenance field, by a scan"), `reviews/content_identity/README.md::table row 7` (built by "the SEM 5a
half"), `roadmap.md` line 40.

**Defect.** Per the roadmap, the SEM 5a half runs after 6c and before `phase1/agents` and 5b's code (row 5a); step 7,
which builds the store, `SpecId` and provenance, runs after 6c and 5b (row 7). So the scan is written when no
`SpecId` type, store table or provenance record exists. It can only scan for names that a later step has not yet
chosen, and cannot be proven by planting the guarded value, which CLAUDE.md's "Prove a guard by deleting what it
guards" makes a BLOCKER for a test that cannot fail.

**Failure scenario.** The 5a half writes a scan for attributes named `spec_id` and `provenance`. Step 7 adds the
region map for `welcome` as `Frame.region_specs` (the published frame is where `welcome` and the encoder read
from) and a `Placement` record. The 5a-half scan, keyed on the old spellings, stays green while the membrane can
read `region_specs` through the frame it is handed.

**Fix (unverified):** the leak test is written in the step that creates the values (step 7), with a plant: put a
spec id on the membrane's path and watch it go red. The 5a half can reserve the rule.

### BF3 SHOULD-FIX: wrong anchor, and the rule omits the parts of the established leak rule that matter

**Anchor:** `checklists.md::Content identity` ("`sem_stimuli.md` §9's never-perceivable list names them"),
`README.md::table row 7` ("`sem_stimuli.md` §9 to link"), `ip_and_licensing.md::§6 item 7`.

**Defect.** `sem_stimuli.md` §9 is "What Maxim must change" (the M1–M20 table). It has no never-perceivable list.
The project's never-perceivable lists are `subcell_solids.md` §9 ("Never perceivable, in the class of material ids
(`sem_stimuli.md` §7.4)"), which `kinematics.md` also cites, and perceivability's one owner is `sem_stimuli.md`
§7.4 (with the registry's `perceivable` column, `sim_core.md` §6, default false). Item 3 makes the store and
provenance "digested per tick as registry tables", so the mechanism that would hold item 7 already exists, and item
7 doesn't use it. Item 7 also states only one part of the house leak rule. `fire_solid.md` §5.6's rule for the fuel
view, the closest precedent (a step-7 table published for the client), has three: not on `Observation`, not a
perceivable field, unread by `adapters.sem`. Item 7 says "no SEM row, entity field or sensor", which is about what
the membrane emits, not about what it can read: `Observation` (which the bridge gets via `FrameSource`) already
exposes `region_names`, and step 7's `welcome` region map is the obvious place to add per-region spec ids.

**Failure scenario.** The step-7 author follows the checklist, finds no list in `sem_stimuli.md` §9, and adds one
there: a second never-perceivable list, which violates one owner per contract. Or they register the store tables
with `perceivable` left at its default and no planted test, and put `spec_id` on `Observation` for `welcome`'s
convenience. The membrane can then read it, and nothing in item 7's wording is broken until someone emits it.

**Fix (unverified):** point at `sem_stimuli.md` §7.4 and `subcell_solids.md` §9's list, and state the three-part
rule (not on `Observation`, the store and provenance tables never perceivable, unread by `adapters.sem`) in item 7.

### BF4 SHOULD-FIX: the creator field already has an NPC-side consumer, memory purge, that item 7 doesn't account for

**Anchor:** `ip_and_licensing.md::§6 items 4 and 7`, against `npcs_and_sem.md`, "Parse failures and guest text" and
"Memory provenance (O14 gate 5)".

**Defect.** `npcs_and_sem.md` puts "imagined-object labels" behind `player_text` because they reach a prompt, and
O14 gate 5 requires every memory write to carry "the set of actors whose words it derives from, each with its
session id and the host's index", so a purge can remove one guest. An NPC memory that derives from perceiving a
guest-named object derives from that guest's words. So the agent adapter must learn, per region name, which actor
(and session) supplied it: that is item 4's creator actor, consumed host-side when a percept becomes a memory. Item
7 calls the record "host metadata" with no consumer, and says no "entity field" carries it, which is the natural
place an adapter would attach a purge tag. Item 4's record also holds only an actor, while gate 5 keys on actor,
session id and host index. The draft doesn't say whether the session can be derived from the log (via `join`
records), or whether it has to be added.

**Failure scenario.** A guest imagines an object whose name carries their words; an NPC remembers it and a second
NPC relays it. The guest is purged. Either the adapter has no route from region name to creator, so the memories
survive the purge, failing gate 5's exit test, or step 7 reads item 7 as forbidding the adapter to consult
provenance and builds a second, parallel creator map for purge.

**Fix (unverified):** name the purge tag as the record's one sanctioned host-side use: it travels with the memory
write and is never a value the agent perceives. State whether the session comes from the log or is a field.

### BF5 SHOULD-FIX: Maxim's own "imagined" provenance keys on names and assumes imagination stays internal

**Anchor:** `ip_and_licensing.md::§6 item 4` (origin `imagined`) and item 7. Maxim at 2fa8a2f61.

**Defect.** Maxim already has a provenance mechanism for imagined things, and its learning path consumes it.
`ImaginationTrigger` registers each designed entity with `register_ephemeral(ref, spec, provenance="imagined")`
and adds it to the scene `EntityMap` (`imagination/trigger.py`, steps 8–10). At teardown,
`sim_teardown.py:746-748` calls `NAc.tag_imagined_links(imagined_refs)`, which marks every causal link whose
`event_signature` **contains the ref's basename as a substring** as `imagined`. `decay_imagined_links(factor=0.5)`
then halves them. Maxim's premise is reality monitoring: an imagined thing is internal, so what was learned about
it counts for less. In Overdrive, `imagine` makes the object real cells, and it burns, breaks and is perceived like
anything else. If the embedded agent runs Maxim's imagination trigger or teardown tagging, an NPC's learning about
a real object it imagined, or about any object whose name contains that substring ("crate" matches "crater" and
"crate_2"), is discounted as imagined. The design names `imagined` as a world-side origin and says nothing about
Maxim's internal counterpart. Searched this repo for `ImaginationTrigger`, `register_ephemeral`,
`tag_imagined`, `imagined_links` and `maxim.imagination` in `docs/`: only research and spec-gen references, nothing
on NAc tagging and no roadmap item. Whether the embedded build (`npcs_and_sem.md` §6.6, OD-A10/OD-A17's cuts) runs
the trigger or the teardown hook is not established; I read the code and did not run it.

**Failure scenario.** An NPC imagines a crate, which the world places. The NPC strikes it, sees it catch fire, and
NAc forms a link with signature `crate_strike_fire`. At session end the link is tagged imagined and halved, so a
lesson learned from a real fire weighs half as much as the same lesson about an authored crate. The two
objects' `SpecId`s may even be equal.

**Fix (unverified):** a Phase 3 question to Maxim, through its process, after the "Search Maxim" step against
`docs/plans/` and `DECISIONS.md` for imagination provenance and NAc tagging (I searched only `src/`). The question:
how does an imagined entity become real once it is perceived through physical channels, and should matching be by
identity rather than substring? Plus an embedded-build check that the trigger and teardown tag are off or scoped.
This is a candidate for lesson 60: content identity is host metadata, and the leaks are the perceived name and
Maxim's own name-keyed provenance.

### BF6 NIT: "provenance" now means three things

**Anchor:** `ip_and_licensing.md::§6 item 4`.

**Defect.** Placement provenance (this section), memory provenance (`npcs_and_sem.md`, O14 gate 5) and Maxim's
`provenance="imagined"` tag (`component_registry.py`) share one word, and BF4 and BF5 show they interact.
**Failure scenario:** a step-7 or `phase1/agents` author maps "the provenance record" to the wrong one, for
example feeding placement provenance into Maxim's ephemeral tag. **Fix (unverified):** qualify the term in item 4
("placement provenance").

## Answers to the brief's questions

- **Does content identity leak non-physical information into an NPC?** Not as drafted for `SpecId` and the record,
  provided BF2 and BF3 make the guard real. The name already does (BF1), and Maxim's name-keyed tagging is a second
  route by which "imagined" reaches learning (BF5).
- **Is item 7 correct and sufficient; is its owner and step right?** Correct in direction; not sufficient (BF1,
  BF3, BF4). `ip_and_licensing.md` §6 may own the rule for its own values, but perceivability's owner is
  `sem_stimuli.md` §7.4, and the step is wrong (BF2).
- **Region name versus SpecId's exclusion of names?** Excluding names from the id is right for identity. It leaves
  the name as the perceived, authored, creator-chosen part of an object, and the design should say so (BF1, BF4).
- **For Maxim?** BF5's question; and a lesson (BF5).

## Summary

| Id | Severity | Label |
|---|---|---|
| BF1 | SHOULD-FIX | item 7's creator claim is false: the creator-chosen name is the Entity name NPCs perceive |
| BF2 | SHOULD-FIX | the leak scan sits in the SEM 5a half, before step 7 creates what it guards; it can't fail |
| BF3 | SHOULD-FIX | wrong anchor (`sem_stimuli.md` §9 has no such list); the rule lacks "not on `Observation`" and the `perceivable` flag |
| BF4 | SHOULD-FIX | memory purge (O14 gate 5) consumes the creator field; item 7 and item 4 don't account for it |
| BF5 | SHOULD-FIX | Maxim's NAc tags and halves "imagined" links by name substring; a world-real imagined object is discounted |
| BF6 | NIT | "provenance" in three senses |
