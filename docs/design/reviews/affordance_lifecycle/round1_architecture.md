# Round 1, Architecture lens: affordance lifecycle draft (OD-C19, OD-I14, lesson 71)

Reader: Architecture. Tree: worktree `phase3/affordance-lifecycle`, staged diff against `origin/main` `6573987`
(six files, docs only). Maxim read only at `2247994bd`. Nothing was edited in either repository.

**Counts: 3 BLOCKER, 7 SHOULD-FIX, 8 NIT.**

## BLOCKER

### A-B1. `affordance_lifecycle_DRAFT.md::§4 L2`: two writers of "held", one of which decides before the world does
- **Defect.** L2 says "The tool-bridge side effect becomes one producer of that call, not the only one." That leaves
  Maxim's own producer live for a host-driven body. The tool-bridge sets `entity_acquired` whenever the `pick_up` (or
  `use` with grab or take) call returns, as long as the target's metadata says `acquirable`. Its return is
  `ToolOutput(success=True, ...)`. Nothing checks reach, whether another body holds the item, or whether the world
  applied anything (`src/maxim/embodiment/tool_bridge.py` around `:972-1000` at `2247994bd`, read).
- **Why it breaks the split.** In Overdrive's worker, `execute` appends an intent and returns a fixed `pending`
  (`docs/design/sem_stimuli.md` §4.4). The grab is only *proposed* at that point, and stage 2 decides it later
  (`boundaries.md` §6.1, §7.2). So Maxim would reparent the item and register its tools at proposal time. Whether a
  body holds an item is a world fact (`tile_and_client.md` §2.2, `held_item`), and this hands it to Maxim. The draft's
  own §3 forbids that.
- **Failure scenario.** An NPC calls `pick_up crowbar` 2 m away. The world refuses it (`out_of_reach`), and the actor
  table keeps `held_item = 0`. Maxim's tree and tool list now say the NPC holds the crowbar, and it offers `pry`.
  A real agent has NAc, so the handler runs today. If both producers are live, the host's "released" call becomes a
  compensating write, and it has to know about every refusal. That is a band-aid at each call site.
- **OD-I14's proposed fix widens the reach.** "The handler runs on every successful execution" makes the
  proposal-time producer fire in more configurations, with no world confirmation. The issue frames the problem as
  "credit path versus not". The deeper defect is that acquisition is booked when the tool returns, never when a world
  confirms it.
- **Fix (unverified).** L2 should state that a host that owns acquisition turns the tool-bridge producer off for its
  bodies, so its call is the only writer. Maxim already uses this pattern for sensors: a host declares
  world-owned sensors, and `live_world_set_sensors` turns off the modelled write. §6 should add one line saying the
  side effect is booked when the tool returns, not when a world confirms the grab, and that its fix should not make a
  host-driven body acquire at proposal time.

### A-B2. `affordance_lifecycle_DRAFT.md::§1, §4 L2/L4, §5`: the draft's picture of Overdrive contradicts Overdrive's own owner sections
- **Defect.** The draft describes Overdrive's need with items as entity subtrees whose tools are
  `{entity}_{affordance}`: the NPC "picks it up, and now has `pry` and `strike`", and the example names are
  `crowbar_7_pry` and `crowbar_8_pry`. §5 says 5b's held items will "exercise L1, L2, L4 and L5". Overdrive's owner
  sections say the opposite:
  - `fire_model.md` §5.4: "`strike` becomes a body act with a held thing", and `requires` names body sensors such as
    holding.
  - `tile_and_client.md` §3.2 (DC-S7): an act that uses a held item is "a body affordance, not a region one … through
    its per-actor body modulator, never `crate.kindle`".
  - `boundaries.md` §7.2 and lesson 10: per-actor binding, with `name` and `full_path` identical across actors.
- The item-subtree model comes only from `action_bar_dive.md`'s recommendation, which that note and the 5b brief both
  call **not ruled**.
- **Consequence.** Under the ruled model, a held crowbar changes what the body's `strike` does. Overdrive never gets
  an instance-named tool, so L4's crowbar_7/crowbar_8 problem doesn't arise here. L4's own *Why* half-admits this
  ("its NPCs' tools would carry kind names anyway"). The draft would present Maxim with game evidence for L2 and L4
  from a design Overdrive's contract excludes. That makes the docs dishonest about what Overdrive does, which is
  BLOCKER grounds for this lens.
- **Failure scenario.** Maxim's reviewers accept L4 on Overdrive's word and ask for the 5b runs. 5b then rules body
  acts, as its owners already say, and the promised evidence never exists.
- **Fix (unverified).** Say in §1 and §5 that Overdrive's 5b design has not chosen between body acts (the ruled
  model) and item subtrees (the dive's unruled idea). Name which asks depend on which: L2's seam and L4 matter to
  Overdrive only under item subtrees. Under body acts, L4 is a Maxim-general ask whose evidence comes from Maxim's own
  item specs, not from this game.

### A-B3. `affordance_lifecycle_DRAFT.md::§4 L1`: it limits which entities are listed, but not what the agent is told about them
- **Defect.** L1 filters which entities `SensePresenceTool` lists and which ones can be targeted. For each listed
  entity, the tool also outputs its `entity_type`, **every** affordance of every modulator and **every** sensor reading
  (`state: temperature=…`). It tells the agent `sense(entity_name)` "reads any entity's full sensor state", and a
  non-empty `context` sends the agent's query to imagination, which may "instantiate matching entities"
  (`tools/discovery.py::SensePresenceTool.execute` at `2247994bd`, read).
- **Why it matters.** B-13 (`boundaries.md` §4.4) and lesson 24 forbid knowledge that no receptor delivers. L1 is
  offered as the B-13 remedy, yet a perceived crowbar would still come with its temperature and its full action list.
  That contradicts L3 ("learning that a thing is hot … comes from feeling it") and L5 ("finds the rest by trying") in
  the same draft. The imagination trigger also lets the agent's words create world entities. That is a world write
  from the agent, which §3 and Overdrive's imagine pipeline (CLAUDE.md: imagined objects only as `imagine` records)
  both forbid.
- **Failure scenario.** Maxim implements L1 exactly as written. An Overdrive NPC sees a crowbar and is told at once
  `pry, strike` and `temperature=4.0`. L3 and L5 then have nothing left to measure, and B-13 is still broken.
- **Fix (unverified).** Extend L1 to cover what a listed entity carries:
  - No sensor state unless it is sensed through a channel.
  - No affordance list beyond what L5's "known" set allows.
  - No `sense_{entity}` read outside the perceived set.
  - The `context` imagination trigger off for a host-driven world.
  Or split these out as L1b, so the owner question covers them.

## SHOULD-FIX

### A-S1. `affordance_lifecycle_DRAFT.md::header (Venue)`, `README.md` row: the venue is a hybrid that the README's own taxonomy doesn't have
- The README lists three venues: an issue, a plan, an experiment. The draft is "a plan … written as questions to the
  plans that own each part". CLAUDE.md says "An ask that duplicates a plan Maxim already has becomes a question to
  that plan, not a new item." A new Maxim plan that goes through three-lens review is a new item overlapping six
  owners: the proximity plan, `social_referencing`/`foreign_advice_layer`, `intrinsic_motivation_1_3`, E7,
  `sem_motor_binding`, OD-B7's API.
- The precedents for "questions to owners" were filed as issues: `person_valence` (#1807) and `person_reid` (#1810).
- Only L4 (kind-keyed credit) and L5 (learned item affordances) lack an owner. Those two are the only candidates for a
  plan's own scope.
- **Scenario.** Maxim's plan review rejects a plan that owns nothing, or the plan starts to own scope its six owners
  already hold.
- **Fix (unverified).** One issue of questions (L1, L2, L3, L6, L7), the defect issue, and a plan only if L4/L5 still
  have no owner after the questions are answered.

### A-S2. `affordance_lifecycle_DRAFT.md::§5`, `lessons/70::Consequence`: the testbed and the timeline are overclaimed
- §5 says "step 5b's held items, the `grab` intent and a sighted NPC (O159) exercise L1, L2, L4 and L5". None of these
  is in 5b as things stand:
  - Action vocabulary v1 (`tile_and_client.md` §3.2, contract `intent.kinds`) has no `grab`.
  - `fire_model.md` §5.4: "`carry`, `drop` and `place` come with item entities and NPC bodies (Phase 4)".
  - NPCs themselves are Phase 4.
  - Sight waits on OD-C18's trigger, the renderer's placement.
- Lesson 71 says in the present tense, "in Overdrive the world applies a grab as a logged intent and tells the agent
  as a fact". That describes an unruled design as fact.
- **Fix.** Name the phase in which each can run (Phase 4 at the earliest, unless 5b rules otherwise), and write the
  lesson's consequence as a direction, not as current behaviour.

### A-S3. `affordance_lifecycle_DRAFT.md::§4 L3`: it restates an existing mechanism and OD-C10, and gets the mechanism wrong
- L3 asks that `self_effect` be "filtered on those keys as `live_world_set_sensors` already filters `azimuth`". The
  filter is general, not specific to azimuth: `_self_effect = {k: v … if k not in _live_owned}`
  (`tool_bridge.py` around `:642` at `2247994bd`, read). Overdrive already relies on it (`sem_stimuli.md` §4.4: the
  bound set equals `live_world_set_sensors`).
- What touch at a part actually lacks:
  - per-part writes (`world_set_axis` is root-only), which is OD-C10;
  - modulator-drive reads, which the root-only comment there ties to #1161.
- Overdrive's half is already ruled: `boundaries.md` §4.3, and `fire_model.md` §5.4 (fire acts carry no
  `self_effect`).
- So L3 is a new row restating OD-C10 plus a rule another document owns (CLAUDE.md, one owner per contract).
- **Fix.** Fold L3 into OD-C10 as touch evidence, citing #1161, or reduce it to "does OD-C10 cover touch at a part".

### A-S4. `affordance_lifecycle_DRAFT.md::§4 L4`: a content label becomes the agent's key for generalising
- With per-kind keying, the author's declared `kind` decides what the agent treats as "the same thing". That is
  knowledge no receptor delivers, which is lesson 24's test for a leak.
- The draft raises similarity grading as a question, but it presents per-kind keying as the proposal and never names
  the leak.
- Under A-B2, Overdrive brings no evidence for L4.
- **Fix.** Say in L4 that a declared kind is a content fact (lesson 24), and offer it as one option beside grading by
  perceived similarity, not as the ask.

### A-S5. `affordance_lifecycle_DRAFT.md::§4 L6`: the draft doesn't say how a watched action reaches the observer
- "An action seen performed by a perceived agent, with its visible outcome" needs that action to arrive as a value
  `foreign_advice_layer`'s `(source, situation, tool)` table can hold. There are two ways it could arrive:
  - The host supplies a label ("agent 3 did `pry`"). That is a symbolic oracle, which B-13 forbids.
  - Sight (OD-C18) plus action recognition, which is a capability no plan names.
- Leaving this open invites the oracle, since it is the easy build.
- **Fix.** State that only the second way is acceptable, and that action recognition is a dependency.

### A-S6. `affordance_lifecycle_DRAFT.md::§3, §6` and the OD-I14 row: the draft never says which asks reach Overdrive's agent
- Under O6, the host steps the agent and the host declares its tools (`boundaries.md` §7.1). Which Maxim parts run
  inside that stepped agent is undecided: whether `SensePresenceTool` keeps firing automatically, and whether the
  executor's Mechanism B runs at all.
- OD-I14's three conditions (no NAc, interactive mode, speculative) don't arise for a real Overdrive NPC, which has
  NAc. The defect is Maxim's alone, and the bug that does hit Overdrive is A-B1's.
- Neither the row nor §6 says so. They read as an Overdrive need.
- **Fix.** Add one line to §3 and to the OD-I14 row saying which asks the stepped agent reaches, and that OD-I14 is
  filed as a defect found in passing, not as a game need.

### A-S7. Records: the owner's direction has no decision record, and 5b's brief doesn't carry the idea
- **No decision record.** "Maxim should have this inherently" (owner, 2026-12-12) is the authority the outward draft
  argues from, and OD-C19's status cites it. It has no O-id. Comparable directions carry one: OD-C18 cites O159,
  OD-B14 cites O166. `grep` of `docs/design/decisions/` finds nothing.
- **The brief doesn't carry the idea.** `docs/plans/next_steps/5b_bodies_design.md`'s input 2, which the 5b session
  follows, still lists only the 2026-12-03 action bar. The narrower 2026-12-12 idea lives only in the roadmap's 5b
  row. OD-C19's trigger is "step 5b's design places held items", so it may never fire.
- **Fix.** Record the direction as a decision, and give the brief's input 2 one line linking the roadmap row. A link,
  not a restatement.

## NIT

- **A-N1. `§2 Discovery`.** "No reach or proximity code exists in `src/`" is too broad. `attention/attention_network.py`
  (`query(min_reachability=…)`) and `embodied_runtime/movement.py::_is_pixel_reachable` exist; they are gaze and
  head reach. Say "nothing scopes the entity map by distance, sight or reach".
- **A-N2. `§6`.** The handler also sits inside the same `try … except Exception as bridge_err`, so an exception in
  `record_tool_complete` skips acquisition too. That is a fourth condition and needs its own test. Maxim's
  `CLAUDE.md` "Filing is not fixing" treats a known-cause fix of ≤50 lines as `small-fix`; say the fix is that size.
- **A-N3. `§3`.** It cites `DECISIONS.md` D1 (game-native pressure only) as "Maxim's own rule for environment
  claims", to back host-owned facts. D1 governs reward and pressure claims, not where facts live. Soften the
  citation, or cite O6 alone.
- **A-N4. `§3`.** "Each ask below keeps today's behaviour for a host that supplies nothing" is false for L2's
  registry-based release and for OD-I14's fix. Both change today's behaviour, correctly. Reword.
- **A-N5. Header.** It cites `docs/design/reviews/affordance_lifecycle/`, which doesn't exist yet. Create it with
  these reports on fold.
- **A-N6. `§1`.** "Both learn actions", but a player's known-action set would be host state, saved and replayed, and
  §3's split leaves it out. Name it as a 5b question.
- **A-N7. `L5` and the OD-C19 row.** They cite #1159 but not OD-B5, its Overdrive row. Add it.
- **A-N8. Lesson 71.** Its perception half restates lessons 24 and 66. Cite them, so the lesson's new claim (holding
  is tied to credit) stands out.

## Checked and found sound

- **§3's principle:** world facts in the host, interpretation in Maxim. It matches O6, boundaries §6.1 (replay never
  runs Maxim, memory writes aren't world-log kinds) and §4.3. L5's "the host decides what an act does whether or not
  the agent knew it" keeps the authority with the world. "Not asked: … No field is added to `AffordanceSchema`" keeps
  the frozen types alone. No ask proposes a client message, so tile §3.3's "no client message names a region or
  actor" isn't touched.
- **Maxim claims checked at `2247994bd`:**
  - the executor's guard `if self._tool_pain_bridge is not None and not suppress_nac:` encloses the handler
    (`executor.py` around `:600`, `:654`);
  - `suppress_nac` is interactive mode or `_SPECULATIVE` (`:490`);
  - the bridge is built only `if nac is not None` (`bootstrap.py` around `:516`);
  - `on_acquire` occurs only in the two YAML specs;
  - drop deregisters by the `{entity.name}_` prefix, so `crow_2_*` matches `crow_`;
  - `SensePresenceTool`'s docstring and `auto_fire = True`;
  - the decomposition fence (`foreign_advice_layer.md`, `plans/README.md`);
  - `live_world_set_sensors` is filled from `world_owned_sensors` (`bootstrap.py` around `:574`).
- **Ids:**
  - OD-C19 and OD-I14 appear on no other local or remote branch's roadmap.
  - Lesson 71 correctly skips 68 and 69, which `phase3/vision-upstream` holds (unmerged).
  - The generated index and section placement are consistent (lesson 67's section).
  - `foundations_plan.md`'s "not in it yet" list and the README row are updated.
- **The 5b roadmap note** says "an idea, not a ruling" and keeps the earlier inputs. It is honest about status.
- **Draft length:** 2,158 words, within the 2,500 plan budget.
- **Scope against the rows:** L1 against OD-C8 and OD-C11, L2 against OD-B7, and L6 against OD-C18 are each posed as
  questions, not new asks. L3 is the exception (A-S3).
