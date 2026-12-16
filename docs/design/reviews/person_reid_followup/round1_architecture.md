# Round 1: Architecture

**Lens:** Architecture (venue, one owner per contract, the Q6 place ask against the SEM contract, where Overdrive's
own commitments are tracked).
**Change reviewed:** the staged, uncommitted diff on `phase3/person-reid-followup` (base `2be641d`):
`docs/maxim_upstream/person_reid_followup_DRAFT.md` (new), the OD-C16 row in `docs/roadmap.md`, and one row in
`docs/maxim_upstream/README.md`.
**Maxim commit read:** `24c8c6847` (read only, `git show` / `git grep`; working tree not touched). Issues #1810, #1971
read with `gh issue view --comments`.

**Checked and holding:** the header's tree claims. `git diff --stat 0dd412e4 24c8c6847` shows the fabric plan
unchanged, `memory/atl.py` changed, `similarity/ec.py` one line; `git grep -i "place identity|landmark|scene"` on the
fabric plan finds nothing. The probe numbers (0.95, 0.027, 0, 0.31 at P = 20, about 0.98, 0.06) match `results.md`
§"What this is, and isn't, for #1810" and the 2026-11-28 comment.

## Findings

### AR1 (BLOCKER): the comment commits Overdrive to withholding a name that Maxim's own tool layer publishes from `Entity.name`, and names the wrong carrier

**Location:** `person_reid_followup_DRAFT.md`, "Q6, with Overdrive's own evidence".

The comment says the leak is `SensorReading.entity_name` plus the `structure` modulator's target, and that "Overdrive
will withhold it from such NPCs as its own item". But the region name enters Maxim as `Entity.name`:
`bridge.py::to_maxim_entity` builds `Entity(region, ...)`. At `24c8c6847`,
`embodiment/tool_bridge.py::generate_tools_for_entity` names every generated tool from it (`sense_{ent.name}`,
`read_{ent.name}_{sensor.name}`, `{ent.name}_{aff_name}`), and the tool descriptions repeat it ("Read the
{sensor.name} sensor on {entity.name}", "Execute {affordance_name} on {entity.name}"). Overdrive's own tests drive
that path (`tests/test_act_validation.py` calls `generate_tools_for_entity(to_maxim_entity(...))`). On the
orchestrator path, `simulation/tools.py::OrchestratorActorTool.execute` resolves an entity by name through
`EntityMap.resolve` and, on a miss, prints up to ten known names in its error.

**Failure scenario:** posted as is, Maxim answers about `SensorReading.entity_name`. Overdrive blanks that field for a
place-learning NPC and the NPC still reads "crate", "vendor_stall" or "east_corridor" in every tool name and
description it is offered, so the place label still comes from the world. The public commitment can't be met from
Overdrive's side alone without changing how regions become Entities (an unnamed or kind-named `Entity.name`, which
also collides with `checks.entity_key`'s uniqueness rule and `StructureModulator._is_namesake`). Q6's question then
lands on the wrong field. The comment also omits that #1810 Q6 already named `Entity.name`; the place extension
should name it as the carrier.

**Fix (unverified):** name `Entity.name` (and the tool names and descriptions Maxim derives from it) as the carrier
in the Q6 paragraph, and reword "Overdrive will withhold it" to what Overdrive can do alone, or say it depends on Q6's
answer.

### AR2 (SHOULD-FIX): the withholding commitment has no tracked item, trigger or known gap in Overdrive

**Location:** draft "Q6" paragraph ("as its own item (#1971 §4)"); `docs/roadmap.md` OD-C16 and OD-C17 rows.

The only record is a clause in OD-C17 ("Game side: draft §4, including withholding region names from place-map
NPCs") pointing at a draft section, and the follow-up cites a Maxim issue's section as where Overdrive tracks it.
`grep -rn "entity_name|region name|withh"` over `docs/roadmap.md`, `docs/known_gaps/`, `docs/standards_backlog/` and
`docs/design/decisions/` finds no item with an owner step and trigger, and no known gap. The comment itself states
that Overdrive's bridge "breaks the same rule" today, which is a trust-boundary gap by Overdrive's own standard
(CLAUDE.md: record known gaps in `docs/known_gaps/`, with numbers).

**Failure scenario:** the slice or place-map work that first gives an NPC place learning ships on today's bridge; no
check or roadmap row fires, and the public promise on #1810 and #1971 is broken silently. A Maxim reader asking "where
does Overdrive track this?" gets a draft paragraph.

**Fix (unverified):** a game-side roadmap item (or a known gap) for region-name withholding, with a trigger (the first
NPC that learns places, or OD-C17's third-world entry), cited from the draft instead of "#1971 §4". AR1 changes its
scope.

### AR3 (SHOULD-FIX): the place questions split one decision across two issues

**Location:** draft "Q1, extended to places".

Q4's place form asks which wins, value widening or "the place-map plan's clone nodes", which is a question about the
place-map plan's mechanism. That plan is uncommitted in Maxim and relayed only in #1971, and #1971 is where its
owner's questions live. #1971 asks nothing about place privacy (Q5) or forgetting (Q7) (`grep -i
"clone|forget|privat|export"` on the issue and `mental_map_DRAFT.md`: only clone nodes as a plan feature), so these
are new asks, posted to the issue §B's reviver reads rather than the one the place-map plan's owner reads.

**Failure scenario:** the §B owner answers "places are the place-map plan's" and the place-map plan never sees Q5 and
Q7 for places; neither issue records them as open. That is the split OD-C17 and #1967 were built to avoid.

**Fix (unverified):** either post the place forms on #1971 with a link from #1810, or keep them here and add a one-line
cross-link comment on #1971, and add them to the header's "Done when", which today lists only the person questions.

### AR4 (SHOULD-FIX): "accepts a target only by that name" is wrong, and the correction bears on Q6's own question

**Location:** draft "Q6" paragraph.

`bridge.py::StructureModulator._is_this_region` accepts a Maxim `Entity` by identity
(`target.modulators.get("structure") is self`) as well as a string by `entity_key`. So the bridge already has a
name-free way to address a region: the Entity object.

**Failure scenario:** Maxim reads the comment as saying Overdrive's actions need the name, and answers "how does a world
address an environment entity without naming the individual?" by inventing an addressing scheme, when the open part is
how the LLM-facing tool layer picks a target without a name (AR1), not how the modulator recognises one.

**Fix (unverified):** state both accepted forms, and aim the question at the tool layer's names.

### AR5 (NIT): "Where each question now lives" and "What changed" restate the 2026-12-12 #1967 comment already on #1810

**Location:** draft, first two bold paragraphs; OD-C16 row's new sentence ("Q2 and Q3's routing half moved to #1967").

The #1967 comment on #1810 already states Q2's and Q3's routing half's move and O159's pixels ruling; OD-C18's roadmap
row states the hand-over too. Restating them is a second copy of a hand-over another comment owns.

**Failure scenario:** if #1967's scope changes (the owner re-keys the trigger, or Q3's routing moves again), two
comments on #1810 and two roadmap rows need editing, and one goes stale. Low cost; the new content is O162 and the
place and Q6 parts.

**Fix (unverified):** link the earlier comment in one line, keep only what's new (O162's "no appearance until the
receptor"). In the roadmap row, cite OD-C18 for the move.

### AR6 (NIT): the probe paragraph restates the results comment's numbers instead of linking it

**Location:** draft, "What the probe still supports".

The five numbers are already in the 2026-11-28 comment on the same issue and in `results.md` at `6c2969c`. They match
today. The comment adds one new thing: the ask for a merge-rate bar at a stated population, measured on the receptor's
embedding (#1810 Q3 already asked for a pre-registered threshold).

**Failure scenario:** a later correction to `results.md` leaves a third copy. Minor, because the earlier comment pins a
commit.

**Fix (unverified):** cite the earlier comment's point 1 and state the new ask alone.

## Not found

- The venue (a comment, not a new issue) is right: every question still belongs to §B, and the comment adds none that
  needs a new owner, apart from AR3's place forms.
- The README row and the OD-C16 row point at the right files and say "not posted"; no contract is moved or redefined.
