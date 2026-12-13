# Round 1, Bio-faithful integration: affordance lifecycle draft (OD-C19, OD-I14, lesson 70)

Reader: Bio-faithful integration lens. Tree: worktree `affordance-lifecycle`, uncommitted. Maxim read only at
`2247994bd` via `git show` / `git grep`; nothing run. Proposed fixes are all **unverified** (paper only).

**Counts:** BLOCKER 3, SHOULD-FIX 7, NIT 5.

## BLOCKERs

### BF-1. L4 contradicts Maxim's active grounding line, which the search missed
`docs/maxim_upstream/affordance_lifecycle_DRAFT.md::§4 L4`, `::§2 "Learning new actions"`.

*Defect.* L4 asks for credit keyed by a declared kind (`crowbar.pry`) so learning "carries to every thing of the same
kind", and routes it as an open "which rung" question, with the archived `affordance_concept_transfer.md` as the only
prior art. The owner of cross-item transfer is the ACTIVE 1.4 grounding line, and its thesis is the opposite
mechanism: transfer by consequence, not by name or declared category. The draft never cites it.

*Evidence (2247994bd).*
- `docs/plans/archive/affordance_concept_transfer.md` header, the correction the draft did not quote: "Consequence-based
  transfer is the grounding line's job ([../grounding.md](../grounding.md))."
- `docs/plans/grounding.md` header: "**ACTIVE, 2026-10-07.**"; thesis: "Concepts should become similar by what they do
  to the body. The word embedding stays, as the innate prior; experience of consequences is the learned tier that can
  override it."
- `grounding.md` G13: "authored items whose sensed readings and consequences **disagree**, experience of each item
  required, the model gated against a **no-learning sensed-similarity baseline**." G21: the AE gate must also beat
  "matched-class floors (the same learner keyed on identity-similarity and on sensed-reading nodes)."
- `grounding.md` §"Two precisions" (2): `NAc.recommend_action` Component 3 adds drive value "when a drive name is a
  substring of the tool name ... and tool names are `<entity>_<affordance>`. GL5 controls that path."
- The draft's own search terms included "touch" and "affordance"; `grounding.md` contains both many times.

*Failure scenario.* Filed as written, Maxim's plan review sees an ask that duplicates an active line's scope and
argues its opposite (a declared kind is a hard-coded identity-similarity key, exactly the floor GL5 must beat) without
naming the decision. Worse, if kind keying lands, renaming tools from `<entity>_<affordance>` to a kind changes the
Component 3 substring path GL5 controls, and §3's promise that "no EARNED row changes apparatus" fails for any Maxim
spec that gains a kind.

*Proposed fix (unverified).* Route L4 as a question to `grounding.md` (GL4/GL5): is per-kind keying an acceptable
innate-prior tier under the thesis, or should item transfer come only from consequence nodes (G21)? If the game wants
kind keying anyway, write it as a pushback naming the grounding thesis and G13/G21, with the game's evidence (lesson
65's engine kind names). Tag it ANALOG or OPEN (BF-S1).

### BF-2. L3 is routed to a deferred plan whose slice already shipped, and it misses the owners and the Exp 42 dependence
`affordance_lifecycle_DRAFT.md::§4 L3`, `::§2 "Contact"`.

*Defect.* L3 asks `sem_motor_binding.md`'s "measured-credit slice" to take touch. That plan is deferred until "a second
robot body physically exists", and its measured-credit Phase 2 is already "IMPLEMENTED 2026-08-04", for `azimuth` only.
The owners of "touching a hot thing reaches learning" are the grounding line's `autonomic_layer.md` (GL2b's
`NociceptorSpec`) and `thalamic_relay.md` (GL3.B3, "the thermal dual-track fan-out"). The draft also misses two facts
that decide whether L3 does what it says:
1. Today a touch burn does not reach learning, and an EARNED experiment depends on that.
   `docs/simulation.md` §"Three-layer sensation model": "The infant's touch-burn does not: ... its maximum drive pain is
   **0.2**, classed as a DRIVE ... below every PainBus subscriber's learning threshold ... Affordance credit is also
   blind to modulator drives such as `arms.thermal`, and Exp 42's harm discrimination depends on that blindness
   (#1161)." `grounding.md`: "The infant burn peaks at 0.2 and is classed DRIVE, below every PainBus learner".
2. A host write's provenance decides whether it is ever credited. `grounding.md` G6: narrated writes are "stamped
   `narrated`, never `experienced`" and credited "at a **declared discount**"; G16 (`DECISIONS.md` line ~694):
   `apparatus` for harness writes, "never a forward-model training target, never credit". L3's "host-written readings
   at the contacting part" has no provenance kind in the draft.

*Failure scenario.* L3 lands as asked (the modeled `self_effect` filtered, the host writes `arms.thermal`), and the
claim "learning that a thing is hot or sharp then comes from feeling it" is still false: the reading is below every
learner's threshold and credit is blind to it. Or a host write is classed like a harness write (`apparatus`) and is
never credited at all. Either way the mechanism exists only as a sensor value; it does not do its real job.

*Proposed fix (unverified).* Reroute L3 to `autonomic_layer.md` / `thalamic_relay.md` (GL2b, GL3.B1, GL3.B3), asking:
(a) which provenance kind a host-measured world write takes (`experienced`, or a new `reported`, which G6 leaves open
"at the start of GL3.B1"); (b) whether a measured contact reading reaches credit, and how that coexists with Exp 42's
dependence on the blindness (#1161). Keep the `sem_motor_binding` decision 3 citation as precedent for filtering a
modeled value, not as the owner.

### BF-3. L1 filters which entities are listed but leaves what is revealed about them an oracle, which defeats L3 and L5
`affordance_lifecycle_DRAFT.md::§4 L1`, `::§2 "Discovery"`; lesson 70.

*Defect.* L1 scopes the entity set only. For every listed entity Maxim also hands over its full affordance list and
its live sensor values, and a second tool reads any entity's sensors by name at any range. The draft quotes the
"capabilities summary" but does not flag it, and does not mention `sense`.

*Evidence (2247994bd).* `src/maxim/tools/discovery.py::SensePresenceTool.execute`: for scene entities, the label
"Observed capabilities (not callable — use your own tools to interact)" followed by every modulator's affordance names,
then `readings = entity.read_all_sensors()` printed as `state: thermal=0.8, ...`. `discovery.py::UniversalSenseTool`
(`name = "sense"`): resolves any entity by name and returns all sensor values and units; on a missing or unknown name
its error lists every known entity ("Known entities: ..."). `SenseToolsTool` adds a hint naming nearby scene entities.

*Failure scenario.* With L1 built as written, an NPC that perceives a crowbar sees `pry, strike` before touching it
and reads its `thermal` from across the room with `sense("crowbar_7")`. L3's "learn it is hot by feeling it" and L5's
"knows some of what a thing affords, finds the rest by trying" never happen; both are bypassed by the same tick's
auto-fired summary. The `sense` error message also leaks names outside the perceived set, so L1's "not ... targetable
by name" does not hold for name discovery.

*Proposed fix (unverified).* Extend L1 so the perceived set also governs what is revealed: sensor values only through
a modality that would deliver them (contact for `thermal` on a solid, sight for what sight gives), affordances only
those the agent knows (L5), `sense` and its error scoped to the set. Name the shipped design it changes (BF-S6).

## SHOULD-FIX

### BF-S1. No divergence is tagged EARN, ANALOG or OPEN
`affordance_lifecycle_DRAFT.md::§4` (all asks). Maxim's vocabulary (`docs/plans/bio_faithful_roadmap.md`: "every
declared 'NOT implemented' gets exactly one") is never used, and that roadmap has no row for SEM affordances,
acquisition or discovery. Divergences the draft introduces or keeps, untagged: host-side object recognition (L1 hands
over entity ids and `entity_type`; identity is given, not recognised); declared per-item action lists (L5); declared
kind as transfer key (L4); host-side action recognition (L6); sequence chunking placed in the cerebellum (L7). Failure:
Maxim's review asks for the tags and the plan bounces, or worse, an ANALOG ships with no record that it is one and later
work treats it as the biology. Fix (unverified): one tag per divergence, and ask for a new `bio_faithful_roadmap.md`
row ("SEM affordances and acquisition").

### BF-S2. L1 and L6 hand symbolic labels across, and the host/agent split does not fit the Reachy
`::§1` (Reachy bullet), `::§3`, `::§4 L1, L6`. §3 says "the host owns ... what is in range and in sight". On the
Reachy there is no host: perception is Maxim's own (`src/maxim/models/vision/`, `embodied_runtime/vision_stream.py`,
cited by OD-C18), so the "set the host supplies" has no producer there, and the §1 claim that L1 serves the Reachy is
unsupported. In Overdrive the set is entity ids the server resolved (recognition done for the agent); L6's "action seen
performed" is unspecified, and the easy build is a host-sent label ("A did `pry` on door"), which is an oracle under the
draft's own B-13 premise. Failure: L6 is built on labels, the NPC "learns by watching" what it was told, and the result
is cited as observational learning. Fix (unverified): state that the perceived set is a perception output (host-side
in a game, Maxim-side on a robot, `cross_modal_perception_fabric.md` §B emergent identity long term), tag the id
hand-over ANALOG with OD-C18 as its EARN trigger, and require L6's observed action to come through a modality.

### BF-S3. L6 asks the foreign-advice layer for a job it does not do, and misses the shipped bio rule it must reconcile
`::§4 L6`. `docs/plans/foreign_advice_layer.md`: "A table of advice entries `(source, situation key, tool) → bias`
... **Credit never writes it.**" It biases selection among tools the agent has; L6 also wants it "able to make a
latent affordance known", which changes the repertoire, a different job. Two misses: (a) the correspondence problem
(mapping another body's seen action to one's own tool) is not named, though the layer's key is the observer's own
`tool`; (b) `archive/sem_entity_ownership.md` (shipped) states Maxim's rule: "watching a dragon breathe fire teaches the
agent what dragons can do. But the agent's motor system only controls its own body. You don't gain fire breath by
observing a dragon". `grounding.md` already frames "instructed or observational learning against experienced learning
(Phelps et al. 2001; Olsson & Phelps 2007)" as GL5's comparator. Failure: Maxim's owner reads L6 as asking advice to
write the repertoire, which the layer's "held apart" rule forbids, and rejects it, or it is built without a
correspondence step and advice lands on the wrong tool. Fix (unverified): split L6 into (i) an observed agent as a bias
source for tools the observer already has (the layer's job), and (ii) "make known" as an L5 question, with the
correspondence step and the sem_entity_ownership rule addressed, citing grounding's observational-learning framing.

### BF-S4. L1's search missed the plans that own `sense_presence` and ambient discovery
`::§2 "Discovery"`, `::§4 L1` (owner question). `docs/plans/deferred/passive_sense_discovery.md` (ambient discovery
channel, "thalamic relay" framing, revive "when an experiment is blocked by the cost of spending an action on
`sense_tools`") and `deferred/sense_tool_registry.md` (shipped `auto_fire`, `kind`, the auto-sense dispatch) own the
tool L1 changes; `archive/sem_tool_discovery.md` and `archive/sem_entity_ownership.md` designed it. L1 routes only to
the proximity plan, OD-C8 and OD-C11. Failure: L1 is filed against OD-C11 while the plan that owns the auto-fired
channel is untouched, and the two diverge. Fix (unverified): cite them and ask whether L1 is passive_sense_discovery's
revive.

### BF-S5. Mechanism A is misdescribed, and L5's "done and felt" is undefined
`::§2 "Known versus possible"`, `::§4 L5`. The draft says "surfacing one teaches nothing durable". The plan it cites
(`archive/proprioceptive_discovery.md`, Mechanism A step 6) says "NAc records dodge → outcome ... On future encounters,
NAc's `reward_bias` annotates 'dodge' as effective"; what is not durable is availability, not value. L5's "one a body
has done and felt becomes known" does not say what "felt" is. Maxim records that mechanical success is not progress
(`deferred/credit_on_progress_not_execution.md`: credit for "executing successfully, not for producing goal/drive
progress") and books an unaccomplished run NEUTRAL (D53, `executor.py`). Failure: "felt" is read as `success=True`, so
any attempt that runs teaches the action; a no-effect `pry` on a wall becomes "known". Fix (unverified): correct the
Mechanism A sentence; define "felt" as a measured, non-NEUTRAL consequence through a modality, and cite the
credit-on-progress plan.

### BF-S6. Pushbacks are written as defects or questions without naming the design they argue against
`::§4 L1, L2`. L1 changes a deliberate design (`sem_entity_ownership.md` Stage 2: "Generate a percept context
description of what the entity can do"; `SensePresenceTool`'s description "Shows what exists around you and what each
entity can do"). L2 changes Mechanism B's design, in which acquisition is decided in `embodiment/tool_bridge.py` from
the affordance name and `metadata.get("acquirable")`, with no measured grasp (`is_pickup ... side_effects
["entity_acquired"] = target_name`). Both are pushbacks on recorded designs and should say so (CLAUDE.md, "Push back
on Maxim": "Name the decision you're arguing against"). Failure: Maxim reads them as feature requests and keeps the
default, the oracle, for its own sims. Note also that the opt-in default ("with no host set, everything stays listed")
sits uneasily with §0's "Maxim should have this inherently, so every Maxim body gets it": the cradle and Minecraft keep
the oracle unless a host acts. Fix (unverified): name both designs; state whether the default should flip, and on
what trigger.

### BF-S7. L7's owner pointer is stale, and the owner does not do chunking
`::§2 "Learning new actions"`, `::§4 L7`. `engram_formation.md` E7: "*(2026-10-07: that audit is now
latent_forward_model.md S0a, the grounding line's GL4 ([grounding.md](grounding.md)); E7's owner pointer moves
there.)*" (the `cerebellum.py` docstring the draft quotes still names E7, which is why it was missed). GL4's target is
"the per-sensor change of the invoked affordance's declared body sensors" (G22): a forward model, not sequence
chunking. Maxim already has item-bound motor programs (`Cerebellum.find_programs_for_entity`,
`find_programs_for_affordance`, `ProgramRegistry.observe_sequence`), uncited. Failure: the question goes to a plan
whose owner moved and whose mechanism cannot answer it. Fix (unverified): ask `latent_forward_model.md` / GL4, cite the
ProgramRegistry, and tag "chunking in the cerebellum" (chunking is usually attributed to the basal ganglia; Graybiel
1998, from memory, unverified) as ANALOG or OPEN.

## NITs

- **BF-N1.** `::§4 L4` "Why" and lesson 70 ("learning on one crowbar doesn't reach another") overstate it. The draft
  itself quotes the variant-body entry: "cluster-keyed fear carries across bodies, biases do not"; and
  `discovery.py::SensePresenceTool._annotate_aff` decomposes affordance names through the ATL, so a `pry` chunk can
  annotate another entity's tool (on the word path, which `grounding.md` says runs only with `MAXIM_SUBSTRATE_PATH=1`).
  Say "reward bias does not carry; fear does".
- **BF-N2.** `::§4 L4` "A spec names its kind": `Entity.entity_type` exists (`embodiment/sem.py`; `sharp_rock` is
  `item`, `minecraft_bread` `consumable`). Say why it is too coarse rather than imply no kind field exists.
- **BF-N3.** `::§4 L5` Gibson 1988. To my knowledge the citation is right (E. J. Gibson, "Exploratory behavior in the
  development of perceiving, acting, and the acquiring of knowledge", *Annu. Rev. Psychol.* 39:1–41); not fetched, so
  the draft's "verify before filing" stands. The one-line use is accurate. But the paper treats affordances as
  relations between the body and the object, many picked up from information before action, with exploration as
  information gathering. L5's per-item declared list, hidden until tried, is a game device, not Gibson. Tag it ANALOG
  (BF-S1) rather than lean on the citation.
- **BF-N4.** `::§6` OD-I14 is accurate (verified below) but misses a fourth path: the handler sits inside the same
  `try` as `record_tool_complete` / `record_tool_embodiment_failure`, so an exception there (logged as "tool_pain_bridge
  post-execute attribution failed") also skips acquisition. Add it to the conditions and the "Done when" tests. (Mainly
  Executor's lens; noted because "a body fact" depending on a learning call's success is the lesson's point.)
- **BF-N5.** `::§3` "no EARNED row changes apparatus unless its own plan chooses to" should carry L4's exception
  explicitly (BF-1), and L3's (Exp 42's dependence, BF-2).

## Checked and sound

- **OD-I14 core claim, verified in code.** `runtime/executor.py` ~line 601: `if self._tool_pain_bridge is not None and
  not suppress_nac:` wraps `self._handle_entity_acquisition(result.side_effects)` (~654); `_suppress_nac =
  get_interactive_mode() == InteractiveMode.ON or _SPECULATIVE.get()` (~490); `runtime/bootstrap.py` builds
  `ToolPainBridge` only `if nac is not None:` (~516). Release deregisters every `tool_name.startswith(f"{entity.name}_")`,
  so the `crow` / `crow_2` collision in L2 is real. "Whether an agent holds a thing is a body fact, not a learning one"
  is the right bio framing.
- `on_acquire` has no reader in `src/`: `git grep on_acquire -- src` hits only `cradle_blanket.yaml` and
  `cradle_sharp_rock.yaml`. Bread is `acquirable: true`.
- `SensePresenceTool` quotes and `auto_fire = True` are accurate; `EntityMap` self/scene split described correctly.
- `sem_motor_binding.md` decisions 1 and 3 quoted accurately; `DECISIONS.md` variant-body entry (2026-09-19) quoted
  accurately; `cerebellum.py` "Dormant since 2026-10-04: no production caller (#909)" accurate.
- `sem_environmental_proximity_sensing.md` ("zero code", revive trigger) accurate; `social_referencing.md` "Nothing here
  is built" and `foreign_advice_layer.md` "PROPOSED ... plan stub only" with two sources accurate;
  `intrinsic_motivation_1_3.md` revive trigger accurate.
- `docs/simulation.md` three-layer model and "touching fire writes `arms.thermal: +0.6`" quoted accurately.
- "No field is added to `AffordanceSchema`" respects the frozen-types rule; keeping world facts (range, contact, who
  holds what, what an act did) in the host is consistent with Maxim's D1 "game-native pressure only" and with B-13.
- L2's direction (acquisition as a host-confirmed fact, apart from credit) is bio-faithful: holding is a sensed body
  state, not a reward outcome. L3's direction (measure at the part, filter the modeled value) follows Maxim's own
  phantom-credit precedent; its problems are routing and reach (BF-2), not direction.
- Honesty markers are present: "cited from memory, to verify before filing"; "an idea for step 5b, not yet a ruling";
  L4's cost stated against the variant-body entry; "Not filed".
