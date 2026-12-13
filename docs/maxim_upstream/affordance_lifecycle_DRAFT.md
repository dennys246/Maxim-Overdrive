# The affordance lifecycle: how an agent finds, feels, holds, uses and learns the acts of things (DRAFT)

**Overdrive ids:** OD-C19 (the questions, §4) and OD-I14 (evidence for Maxim's open bug D86, §6), `docs/roadmap.md`
Phase 3. Overdrive's side is the owner's direction O170.
**Venue:** one Maxim issue for Maxim's owner, with questions to the plans that own each part, as #1807 and #1810 were
filed, and §6 as a bug issue naming D86 (`docs/bugs/README.md`), since D86 has no issue to comment on. Nothing here
asks for `src/` before Maxim's decomposition fence lifts, and D86's own wiring window stands. Game runs never go on
Maxim's ledger.
**Done when:** each of L1 to L7 is answered in its owning plan or recorded there as open with a trigger, and D86's row
records §6's three findings or declines them with a reason.
**Why now:** Overdrive's step 5b designs bodies and held things on paper now, and the owner directed (2026-12-12) that
Maxim should have this lifecycle inherently.
**Maxim tree read:** `origin/main` `2247994bd` (2026-12-12); §6's findings 1 and 3 were also run. **Filed** (owner,
2026-12-12): Maxim #1970 (the questions) and #1969 (§6, labelled `bug` and `silent-wrong`), re-checked at `ccc57918a`
first. Review: `docs/design/reviews/affordance_lifecycle/`.

## 1. The need

**Overdrive's ruled model.** An act with a held thing is a body act, named the same for every actor: `strike`
"becomes a body act with a held thing", and `kindle` comes through the actor's body modulator, "never `crate.kindle`"
(Overdrive `fire_model.md` §5.4, `tile_and_client.md` §3.2). The held thing sets whether an act is available and its
limits. The world applies every act as a logged intent, and replays never run Maxim.

**The owner's design for step 5b (2026-12-12; an idea, not yet ruled).** An agent, player or NPC, discovers things in
range, touches one, grabs it, and the held thing then makes two or three body acts available: on fixed keys for a
player, as offered tools for an NPC. Both learn acts, which are worth doing and ones they didn't know. Carrying,
dropping and placing are Phase 4 in Overdrive today, as are NPC bodies; none of this is built.

**The agent's half is not Overdrive's alone.** Maxim's own sims discover through `sense_presence` and learn by tool
name today, and its Minecraft body declares acquirable items (`minecraft_bread.yaml`), though D86 finds Mechanism B
unreachable from every production builder.

## 2. What Maxim has and plans (searched)

Searched at `2247994bd`: `docs/plans/` (active, `deferred/`, `archive/`), `docs/bugs/README.md`, `DECISIONS.md` and
`docs/simulation.md` for affordance, acquire, acquirable, pick_up, equip, `on_acquire`, proximity, reach, touch,
latent, transfer, imitation, observational, motor program, chunk; `src/maxim/tools/discovery.py`,
`embodiment/tool_bridge.py`, `embodiment/entity_map.py`, `embodiment/cerebellum.py`, `runtime/executor.py`,
`runtime/bootstrap.py`, `decisions/nac.py`; issues on acquisition, `acquirable`, `sense_presence`, `pick_up`.

- **Discovery shows everything, in detail.** `tools/discovery.py::SensePresenceTool` "Returns all live entities in
  the scene" with each one's affordances and live sensor values, auto-fired every tick, and its `context` query can
  make imagination instantiate entities. `UniversalSenseTool` (`sense(name)`) reads any entity's sensors at any range.
  `EntityMap`'s **scene** entities are "observed" by registration, not by sensing. Owners: `deferred/
  sense_tool_registry.md` (1.0 shipped, with grayscale visibility), `deferred/passive_sense_discovery.md` (zero code),
  `archive/sem_entity_ownership.md`, `archive/sem_tool_discovery.md`. The one proximity path is narrator-written
  sensors (`docs/simulation.md`); `deferred/sem_environmental_proximity_sensing.md` has zero code.
- **Acquisition (Mechanism B)** is decided by the tool bridge from the affordance name and the `acquirable` flag, on a
  successful return, with no reach or grasp check. **D86 (OPEN):** it is "production-UNREACHABLE", since no
  production `build_executor` caller passes `entity_map=`; the wiring is held for "the Slice-1 merge window".
  `on_acquire: equip` in two item specs has no reader.
- **Touch.** "Touch affordances provide transient contact without acquisition via `self_effect`"; a touch-burn's
  maximum pain is "**0.2**, classed as a DRIVE ... below every PainBus subscriber's learning threshold", and
  affordance credit is blind to `arms.thermal`, which Exp 42's harm discrimination depends on (#1161,
  `docs/simulation.md`). Owners of a felt consequence: `autonomic_layer.md` GL2b (nociceptors, not started) and
  `thalamic_relay.md` GL3 (receptors and provenance).
- **Learning about an act.** NAc keeps two value stores: `_reward_bias`, keyed by node and read by
  `recommend_action`, and `_cluster_reward_bias`, keyed "(agent_id, cluster_id, tool_signature)" and exact-match ("a
  new name inherits nothing", `deferred/sem_motor_binding.md`). Tools are named `{entity}_{affordance}`.
  Cluster-keyed fear carries across bodies; biases do not (`DECISIONS.md`, variant bodies). **Transfer between things
  is the grounding line's:** `grounding.md` (ACTIVE) holds that concepts "become similar by what they do to the
  body", gated against matched-class floors with a sensed-similarity baseline reported, not gated (G13, G21); G19
  puts the GL5 claim in the cradle, with Minecraft a consequence-prediction arm; the archived
  `affordance_concept_transfer.md`
  hands consequence-based transfer to it.
- **Known versus possible (Mechanism A, shipped).** `archive/proprioceptive_discovery.md`: latent affordances
  declared per body modulator, surfaced by percept context through `use(object="self", ...)`. Body-only and declared;
  value persists, availability does not.
- **Learning from others.** `sem_entity_ownership.md`: "You don't gain fire breath by observing a" dragon.
  `grounding.md` frames observational against experienced learning (Olsson & Phelps 2007). `social_referencing.md`
  and `foreign_advice_layer.md` (a bias table that credit never writes) are plan-only.
- **Sequences.** `Cerebellum.observe_action_sequence` and the item-indexed `find_programs_for_entity` are dormant
  (#909). `engram_formation.md` moves E7's owner pointer to the grounding line's GL4 (`latent_forward_model.md` S0a),
  a forward model, not chunking.

## 3. The split, and what reaches Overdrive

The world owns its physical facts: where things are, what touched what, who holds what, what an act did. In a game
the host computes them; on a robot they are physics. What the agent perceives of them is a perception output: in
Overdrive, from channels the world renders (O159's pixels); on the Reachy, from its own camera. Maxim owns what the
agent makes of its percepts: what it may act toward, which acts it knows, how it values them, how it gains new ones.
This is consistent with Maxim's game-native pressure rule (`DECISIONS.md` D1) and Overdrive's tier A premise, an
agent a host drives (O6).

What reaches an Overdrive NPC: L1, L3, L5 and L6. Under its ruled model "held" is a body sensor the world writes and
`requires` names (`fire_model.md` §5.4), so Mechanism B never runs for it and L2 is a Maxim-general ask; it reaches
Overdrive only if step 5b adopts items as body subtrees. Of §6's three conditions, NAc rules out only the missing
bridge; interactive mode and speculative calls remain, though no acquirable tool runs under either today. A player
is not a Maxim agent: the acts a player knows are host state, saved and replayed, and step 5b's question.

## 4. The questions, each to its owner

Each names its divergence as Maxim's EARN, ANALOG or OPEN intent (`bio_faithful_roadmap.md`).

**L1. What an agent may act toward, and what it learns about a thing, is what its senses delivered.** To
`sense_tool_registry.md` and `passive_sense_discovery.md`, with Overdrive's OD-C11 (targets by percept id).
- Asked: `sense_presence`'s list **and its contents** (affordances, sensor values), `sense(name)` and name targeting
  are limited to what the agent perceived or remembers (the shipped grayscale list is remembered tools), by any
  modality, each listed fact itself a percept; in a host-owned world a `context` query never creates an entity.
- Argues against: `SensePresenceTool`'s design, "a summary of their capabilities" for every scene entity.
- Both owners are deferred, and neither revive trigger (the registry's sensory-event split; the cost of spending an
  action on `sense_tools`) is this. *Owner question:* is this a trigger for either, and default or opt-in? Opt-in
  keeps EARNED apparatus as it is; a default makes every body honest.
- *Divergence:* EARN. A host-supplied perceived set stands in until a receptor delivers it, its target sight
  (OD-C18, Maxim #1967).

**L2. One writer of "held".** To D86's owner and `thalamic_relay.md` (its `mechano_proprio` track), with Overdrive's
OD-B7 (attach and regenerate in one call).
- Asked: a host that owns acquisition says "held by this part" or "released"; Maxim regenerates or removes exactly the
  tools acquisition registered; and the bridge's own producer is off for that host, as world-owned sensors filter a
  modeled `self_effect`.
- Why: the bridge books acquisition on a successful return. For any host whose `execute` only proposes (Overdrive's
  propose, receipt and settle contract, `boundaries.md` §7.2, if 5b adopts item subtrees), Maxim would hold a thing
  the world then refuses.
- Argues against: Mechanism B deciding acquisition from an affordance name and a flag, with no sensed grasp.
- *Divergence:* EARN. A host's "held" is a symbolic fact until the grasp is felt through touch and proprioception
  (`mechano_proprio`).

**L3. A touch is felt through a receptor, with a provenance credit honours.** To `autonomic_layer.md` GL2b and
`thalamic_relay.md` GL3, with Overdrive's OD-C10 (per-part writes).
- Asked: a host-written contact reading at the touching part (world-owned in Overdrive, `boundaries.md` §4.3) enters
  as a receptor percept with a provenance credit takes at full weight, not `narrated` (credited at G6's declared
  discount) and not `apparatus` (never credited).
- Why: a touch-burn peaks at 0.2, below every learner, and credit is blind to it (#1161), so "learn it's hot by
  touching it" cannot happen today. `autonomic_layer.md` §8 already answers the Exp 42 side for GL2b(ii): #1161
  first, a variant body only, the base body after a post-#1161 Exp 42 re-run. *Owner question:* which of GL3.B1's open
  provenance kinds (`declared`, `reported`) does a host's contact reading take?
- *Divergence:* EARN, through GL3.B3's planned thermal route on GL2b's nociceptor; the open part is the provenance.

**L4. Does what an agent learns with one thing carry to another that does the same to the body?** To `grounding.md`
GL4 and GL5. Not an ask for a mechanism: Overdrive's ruled model names acts per body (`strike` with whatever is held),
so its NPCs never learn a `crowbar_7_pry`.
- Offered: held-thing acts as evidence for GL5's acquired equivalence, things whose consequences agree or differ.
- *Owner question:* G19 puts the GL5 claim in the cradle, so is a game body at most a consequence-prediction arm like
  Minecraft (Overdrive's joint plan, link JP1, not yet filed, asks that game evidence count)? A held tool would serve
  G13 only where its sensed readings and its consequences disagree.
- *Divergence:* naming by instance is ANALOG; similarity by consequence is the EARN path.

**L5. An agent knows some of what it can do with a thing, and finds the rest by doing.** To
`intrinsic_motivation_1_3.md` (competence), with Mechanism A.
- Asked: Mechanism A extended from the body to what it holds. Acts a held thing allows are offered when known or
  surfaced by context, and become known once a use had a consequence the agent sensed (not a mechanical success; cf.
  `deferred/credit_on_progress_not_execution.md`), saved once #1159 is fixed (Overdrive OD-B5).
- Why: infants learn what objects afford by exploring them (E. J. Gibson 1988, *Annual Review of Psychology*
  39:1–41; to verify before filing). The world decides what an act does whether or not the agent knew it.
- *Owner question:* new scope, or the gap that revives the competence plan? *Divergence:* a declared list hidden until
  tried is ANALOG for Gibson's relational affordance.

**L6. Learning an act by watching.** To `grounding.md`'s observational-learning framing and the
`sem_entity_ownership.md` rule.
- Asked: when an agent sees another use a thing it can also hold, the act becomes surfaced (L5), not known, and
  nothing is gained from a body it doesn't share.
- The hard part, named: correspondence, mapping another body's act to one of the observer's own. It needs sight
  (OD-C18, Maxim #1967) and action recognition from it; a host label naming the act would be an oracle (Overdrive
  rule B-13).
- *Owner question:* which plan owns action recognition? *Divergence:* OPEN.

**L7. Sequences bound to a held thing.** E7's owner pointer moved to GL4, a forward model, and
`find_programs_for_entity` is dormant. *Owner question:* who owns chunking now, and may an item-bound sequence be its
evidence? Overdrive's action-bar research inferred, without running, that an authored composite tool inherits none of
its parts' learning.

**Not asked.** Key bindings, slots, how many things a body holds and inventories are the host's. No field is added to
`AffordanceSchema`.

## 5. What Overdrive brings

- **Lesson 46:** a scripted vendor narrated attempts its body never made. An agent that knows which acts its held thing
  allows, and why one isn't available, is the Maxim half of that fix.
- **§6's runs** and the reads in §2.
- **A testbed, if step 5b adopts the owner's design:** held things, a pick-up intent in a later vocabulary, and sighted
  NPCs once O159's sight lands. Measured runs would go to the owning plans as candidate evidence, never the ledger.

## 6. Comment on D86

D86 records that no production caller wires acquisition. Three further findings for the same fix:

1. **The handler runs only on the credit path.** `Executor` calls `_handle_entity_acquisition` inside `if
   self._tool_pain_bridge is not None and not suppress_nac:`. Run in Overdrive's review (an `Executor` built by hand at
   `2247994bd`, `pick_up` on `cradle_sharp_rock`): with no bridge, in interactive mode, or in a speculative call, the
   call succeeds and emits `entity_acquired`, and the rock is not held and gets no tools; the control acquires it with
   four tools.
2. **A credit failure drops acquisition.** The handler shares the bridge's `try`, so an exception in booking skips it,
   logged as a warning (read in the code, not run).
3. **Release leaves tools behind.** It removes names starting `{entity.name}_` and `sense_{entity.name}`; run:
   `read_sharp_rock_sharpness` survives a drop. The prefix also matches another entity named, say, `crow_2` when
   `crow` is dropped.

**Done when:** D86's fix moves the handler off the credit path and out of its `try`, removes exactly the tools
acquisition registered, and keeps the bridge's producer switchable off for a host that owns acquisition (§4 L2), so
wiring `entity_map=` doesn't make such a body hold a thing on a tool's return; with a test per finding, each red with
the defect restored.
