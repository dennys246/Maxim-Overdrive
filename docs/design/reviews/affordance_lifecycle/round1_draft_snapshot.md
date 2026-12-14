# Round 1's draft, as the round-1 readers read it (kept because round 1 was never committed)

## The affordance lifecycle: an agent perceives, touches, acquires, uses and learns the actions of things (DRAFT)

**Overdrive ids:** OD-C19 (this plan) and OD-I14 (its one defect, §6), `docs/roadmap.md` Phase 3.
**Venue:** one Maxim plan through its three-lens plan review, written as questions to the plans that own each part
(§4), plus one issue for the defect (§6), which is actionable now. Nothing here asks for `src/` before Maxim's
decomposition fence lifts, except the issue. Game runs never go on Maxim's ledger.
**Done when:** each of L1 to L7 is answered in its owning plan, or recorded there as open with a trigger, and the issue
is fixed or declined with a reason.
**Why now:** Overdrive's step 5b designs bodies, held items and the intent vocabulary now, on paper, and its NPCs and
player share one action interface (§1). The owner's direction (2026-12-12): Maxim should have this inherently, so every
Maxim body gets it, not only this game.
**Maxim tree read:** `origin/main` `2247994bd` (2026-12-12). Not filed. Review: `docs/design/reviews/affordance_lifecycle/`.

### 1. The need, in three bodies

The owner's design for Overdrive (2026-12-12; an idea for step 5b, not yet a ruling here): an agent, player or NPC,
**discovers** things within range, **touches** one to learn about it, **grabs** it, and then each held thing offers two
or three actions. A player reaches them on fixed keys; an NPC's Maxim agent chooses among them. Both learn actions: which
are worth doing, and ones they didn't know.

- **In the game,** an NPC sees a crowbar on a crate, touches it (cold, heavy), picks it up, and now has `pry` and
  `strike`. Another NPC, which watched the first pry a door open, tries `pry` itself. A third NPC that once learned
  `pry` with one crowbar uses it with any crowbar.
- **On the Minecraft body,** bread is already acquirable (`_data/components/items/minecraft_bread.yaml`), and the
  same loop applies.
- **On the Reachy Mini,** there are no hands, so acquisition doesn't apply, but discovery does: what the agent may
  act toward should be what its camera and microphones delivered, not a scene list.

The world's half (range, line of sight, contact, who holds what, whether an act did anything) stays in the host. The
Reachy's world is physics, and Overdrive's replays never run Maxim. This plan asks for the agent's half.

### 2. What Maxim has and plans (searched)

Searched at `2247994bd`: `docs/plans/` (active, `deferred/`, `archive/`), `DECISIONS.md` and `docs/simulation.md` for
affordance, acquire, acquirable, pick_up, equip, `on_acquire`, inventory, proximity, reach, touch, latent, imitation,
observational, social, motor program, chunk; `src/maxim/tools/discovery.py`, `embodiment/tool_bridge.py`,
`embodiment/entity_map.py`, `runtime/executor.py`, `runtime/bootstrap.py`, `decisions/nac.py`,
`embodiment/cerebellum.py`; issues mentioning acquisition, `acquirable`, `sense_presence` or `pick_up` (found #1159 and
##1028, neither on this).

**Discovery.**
- `tools/discovery.py::SensePresenceTool` "Returns all live entities in the scene — their name, type, and a summary of
  their capabilities (modulators + affordances)", and is auto-fired every tick on new percepts (`auto_fire = True`).
  Nothing filters by distance, line of sight or sensing; no reach or proximity code exists in `src/`.
- `embodiment/entity_map.py::EntityMap` splits entities into **self** (tools callable) and **scene** ("observed
  entities — no callable tools"). "Observed" means registered, not perceived.
- Ambient proximity sensing is `deferred/sem_environmental_proximity_sensing.md`: "zero code", revive when a drive must
  be relieved by sensed environment rather than by executing an affordance.

**Contact.** `docs/simulation.md` §"Three-layer sensation model": contact through acquisition, proximity through
`set_entity_sensor`, narrative through keyword reflexes; "Touch affordances provide transient contact without
acquisition via `self_effect`" (touching fire writes `arms.thermal: +0.6`). That write is modeled, not measured, which
`deferred/sem_motor_binding.md` decision 3 calls a fabrication for `azimuth` ("the measured shift arrives at the next
DoA reading").

**Acquisition (Mechanism B, shipped).** `embodiment/tool_bridge.py` emits `side_effects["entity_acquired"]` when
`pick_up` (or `use` with grab or take) targets an entity whose metadata says `acquirable`.
`runtime/executor.py::Executor._handle_entity_acquisition` then reparents it under the body root, moves it to self,
and registers its tools through `generate_entity_tools`; `drop` deregisters `{entity.name}_*`. The item specs also
carry `on_acquire: equip` (`cradle_sharp_rock.yaml`, `cradle_blanket.yaml`), and no code in `src/` reads it. The
handler runs only on the credit path (§6).

**Actions and their names.** `tool_bridge.py::generate_tools_for_entity` names each tool `{entity}_{affordance}` and
prefixes a colliding name automatically. NAc's learned value for an action is
`decisions/nac.py::NAc._cluster_reward_bias`, keyed "(agent_id, cluster_id, tool_signature)", and
`deferred/sem_motor_binding.md` decision 1 records it as exact-match: "a new name inherits nothing". `DECISIONS.md`'s
variant-body entry: "A variant renames every tool signature ... cluster-keyed fear carries across bodies, biases do
not".

**Choosing among actions.** `discovery.py::select_goal_relevant_tools` keeps `always_active` tools plus the top
`max_tools=5` by keyword overlap with the goal; `SenseToolsTool` re-exposes the agent's own affordances by query. Small
per-item action sets suit both.

**Known versus possible (Mechanism A, shipped).** `archive/proprioceptive_discovery.md`: a body declares
`latent_affordances` per modulator (dodge, roll, block, parry, the last "with a held weapon"), surfaced when percept
context matches. They are declared in advance, on bodies only, and surfacing one teaches nothing durable.

**Learning new actions.**
- Value learning re-scores existing names only (above).
- Motor programs: `embodiment/cerebellum.py::Cerebellum.observe_action_sequence` is "Dormant since 2026-10-04: no
  production caller (#909)", and its revival rides `roadmap_1_4.md` Phase 5's graded-predictor audit
  (`engram_formation.md` E7).
- Learning from others: `social_referencing.md` ("Nothing here is built") and `foreign_advice_layer.md` (PROPOSED, a
  stub with two sources, an Oasis mirror and the LLM; no `src/` before the fence).
- Curiosity and competence: `deferred/intrinsic_motivation_1_3.md`, revive when a 1.4 rung names the gap; NAc's
  exploration bonus ships at weight 0.0.
- Saving: #1159 (open) drops `params`, `requires`, `self_effect` and latent affordances on save and load.

### 3. The split this plan holds to

The host owns the world's facts: what is in range and in sight, what touched what, who holds what, and what an act
did. Maxim owns what the agent makes of them: what it may act toward, which actions it knows, how it values them, and
how it gains new ones. This is Maxim's own rule for environment claims (`DECISIONS.md`, game-native pressure only)
and Overdrive's tier A premise, an agent a host drives (roadmap Phase 3, O6). Each ask below keeps today's behaviour
for a host that supplies nothing, so no EARNED row changes apparatus unless its own plan chooses to.

### 4. The asks, each to its owner

**L1. What an agent may act toward is what its senses delivered.**
`SensePresenceTool`'s list, and the scene set `EntityMap` exposes to targeting, are filtered by a set the host
supplies (the entities perceived this tick, by any modality), and an entity outside it is not listed or targetable
by name. With no host set, everything stays listed as today.
- *Why:* a whole-scene list is knowledge no body has. Overdrive's rule B-13 (percepts only through physical channels;
  its lesson 24) forbids it for NPCs, and on the Reachy it lets the agent name things the camera never saw.
- *Owner question:* is this the proximity plan revived on a new trigger, or part of OD-C8 (instruments perceived
  through a `modality:`) and OD-C11 (targets by percept id)? Overdrive proposes it go with OD-C11, which already asks
  for targets by percept id.

**L2. Acquisition is a host fact, applied through one seam, apart from credit.**
A host call says "this entity is now held by this body part" or "released", and Maxim reparents it, regenerates or
removes its tools through `generate_entity_tools`, and books nothing. The tool-bridge side effect becomes one producer
of that call, not the only one. Release removes the tools that acquisition registered, not every tool whose name
starts with `{entity.name}_`, a prefix that also matches another entity named, say, `crow_2` when `crow` is dropped.
- *Why:* in Overdrive the world applies a grab as a logged intent and the agent must learn of it as a fact; today the
  handler sits inside credit booking (§6), and `on_acquire: equip` has no reader.
- *Owner question:* OD-B7 already asks for an install-augment API (attach a modulator and regenerate its tools in one
  call). Is L2 that seam extended to an entity subtree and its release, or its own item?

**L3. Touch delivers sensation, measured at the part that touched.**
For a host-driven body, a touch affordance's outcome arrives as host-written readings at the contacting part (the
`world_set_axis` path, OD-C10), and its modeled `self_effect` is filtered on those keys as `live_world_set_sensors`
already filters `azimuth`. Learning that a thing is hot or sharp then comes from feeling it, not from a declared
effect.
- *Owner question:* does `sem_motor_binding.md`'s measured-credit slice take this, since its guard is the same
  mechanism?

**L4. What an agent learns about an action carries to every thing of the same kind.**
For an acquired item, credit is keyed by the item's kind and the affordance (`crowbar.pry`), and the instance name is
used only to target. A spec names its kind; an item without one keeps today's key.
- *Why:* with today's key, an NPC that learned `crowbar_7_pry` knows nothing about `crowbar_8_pry`, and two crowbars in
  one scene get prefixed names. Overdrive's lesson 65 already binds NPCs to engine kind names, for another reason (a
  creator's name must not steer an NPC), so its NPCs' tools would carry kind names anyway.
- *Cost, stated:* this changes the credit path, which `DECISIONS.md`'s variant-body entry lists as a trigger the
  variant does not shield. *Owner question:* which rung, if any, may take it, and is per-kind keying the bio-faithful
  reading (a learned skill generalises across objects that share a shape and use) or should transfer be graded by
  similarity, as the archived `affordance_concept_transfer.md` attempted by name?

**L5. An agent knows some of what a thing affords, and finds the rest by trying.**
Mechanism A extended from bodies to acquirable items: an item declares its possible actions; a held item offers the
ones this agent knows, plus latent ones surfaced by context; one a body has done and felt becomes known, durably and
saved (with #1159). The host decides what an act does whether or not the agent "knew" it; knowing changes only what is
offered.
- *Why:* infants learn what objects afford by exploring them (E. J. Gibson 1988, *Annual Review of Psychology*
  39:1–41; cited from memory, to verify before filing), and a game whose NPCs learn actions needs a meaning for
  "learn" beyond re-scoring.
- *Owner question:* `proprioceptive_discovery.md` is archived as shipped. Does this need a new plan, or is it the gap
  that revives `intrinsic_motivation_1_3.md` (competence as reward), with a game rung as its evidence under the
  game-evidence ruling (Overdrive JP1)?

**L6. An agent can learn an action by watching another do it.**
An action seen performed by a perceived agent, with its visible outcome, is a third source for `foreign_advice_layer.md`
beside the Oasis mirror and the LLM, held apart from the agent's own values as that plan requires, and able to make a
latent affordance known (L5).
- *Depends on:* sight (OD-C18, Maxim #1967) and L1.
- *Owner question:* is an observed agent a source that layer should own, and under which trust rule?

**L7. Repeated sequences become one skill.**
A question to `engram_formation.md` E7, not an ask to build: when Phase 5's graded-predictor audit revives motor
programs, may an item-bound sequence (holding a crowbar: approach, `pry`, pull) be its evidence? Overdrive's action
bar research found that an authored composite tool inherits none of its parts' learning, so a chunk must be learned.

**Not asked.** Key bindings, slots, how many things a body holds, and inventories are the host's: Maxim's affordance
dicts stay open, and a host maps them to its interface. No field is added to `AffordanceSchema`.

### 5. What Overdrive brings

- **Lesson 46** (`docs/lessons/46-...`): a scripted vendor narrated attempts its body never made when it could not
  act. An agent that knows which actions its held thing offers, and why one is unavailable, is the fix's Maxim half.
- **The oracle** in L1, read in code at `2247994bd`.
- **The defect** in §6, read in code.
- **A testbed:** step 5b's held items, the `grab` intent and a sighted NPC (O159) exercise L1, L2, L4 and L5 on a host
  that owns every world fact. Overdrive will post measured runs to the owning plans as candidate evidence; none goes on
  the ledger.

### 6. The issue (OD-I14), actionable now

**Title:** Picking up an item adds its tools only when credit booking runs.

`runtime/executor.py` calls `self._handle_entity_acquisition(result.side_effects)` inside
`if self._tool_pain_bridge is not None and not suppress_nac:`, in the success branch of the post-execute path. So
acquisition and release happen only when:
- the executor has a `ToolPainBridge`, which `runtime/bootstrap.py` builds only when NAc is present; and
- the call is not human-driven or speculative (`suppress_nac` is `get_interactive_mode() == InteractiveMode.ON or
  _SPECULATIVE.get()`).

In each other case a successful `pick_up` of an acquirable entity leaves it in the scene with no tools, silently, and a
`drop` leaves the tools registered. Whether an agent holds a thing is a body fact, not a learning one.

**Done when:** the handler runs on every successful execution whatever the credit path, with a test for each of the
three conditions above (no NAc, interactive mode, a speculative call), each shown red with the handler back inside
the guard. Separately, `on_acquire` is either read or removed from the shipped specs.
