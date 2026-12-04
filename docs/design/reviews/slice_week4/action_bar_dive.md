# The action bar idea: what Maxim, Overdrive and other games already say (2026-12-03)

The owner's idea, raised after session 4 (`session4.md`): an inventory and an action bar (keys 1 to 0) holding items
and core actions (pick up, sense). Items and actions would be joined SEM bundles with a joined series of modulators,
and sensing would open a second bar of the components nearby. The aim is to fix the player's trouble acting on the
world, and to give NPCs the same way of acting. This note is research, not a design: three read-only readers, run in
parallel (Maxim at `22195a68`, this tree at `b9dcd03` and main, and published game practice). Their load-bearing
claims were rechecked against the source before being written here.

## What already exists

- **Maxim already turns items into SEM bundles that join the body.** An `Entity` is a tree, and picking up an entity
  marked `acquirable` emits `entity_acquired`. The executor then reparents it under the agent's body and registers
  its tools; `drop` undoes this (Maxim `src/maxim/embodiment/tool_bridge.py:972-990`,
  `src/maxim/runtime/executor.py:818-850`). `AffordanceSchema.requires` gates an act on the body's sensors. So an
  item's modulators become the holder's actions, which is the "joined bundle" in the idea.
- **Maxim has no chained affordance** (a macro, or a series of modulators run as one act). The only mention is one
  future-directions line (Maxim `docs/plans/deferred/tool_refinement_plan.md:278`). `AffordanceSchema` is
  SHAPE-FROZEN, but its fields all have defaults, so a field appended with a default stays non-breaking and needs only
  review; a required one is a major version (Maxim `src/maxim/embodiment/sem.py:107-116`). The author infers that a
  composite tool would get its own NAc credit key and inherit none of its parts' learning, since NAc keys credit by
  exact tool name (Maxim `docs/plans/deferred/sem_motor_binding.md:12` shows a renamed tool losing its learning).
- **In Maxim, an agent acts on nearby things only through its own tools**, aimed at a target. `sense_tools` searches
  only the agent's own entities, and a scene entity "you cannot control" (Maxim `src/maxim/tools/discovery.py:328-345`).
- **Maxim does not tie speech to the action record.** "Searched, nothing found" (terms: speech, hallucination,
  provenance, `speech_param`). The nearest plan is the deferred "grayscale visibility in `tools_block`", meant to stop
  a model taking an unavailable tool as invokable (Maxim `docs/plans/deferred/sense_tool_registry.md:142`).
- **Overdrive plans one held item per body**: the actor table's `held_item` (`docs/design/tile_and_client.md:142`).
  `kindle` takes its power from the held item (`docs/design/fire_model.md:230-231`), item entities and `carry`, `drop`
  and `place` come in Phase 4 (`fire_model.md:237-238`), and `requires` names only the body's sensors (`fire_model.md:244`). No
  multi-item inventory or action bar appears anywhere.
- **`douse` is in action vocabulary v1** but has no wire message until a client caller exists
  (`tile_and_client.md:194-195,233-234`). A player douse would be that caller. The shipped core still has
  `extinguish`.
- **Slice 2 adds a player `use` verb** on things within reach (`docs/plans/slice2.md:70`).

## Constraints the idea meets here

- **The world decides acquisition.** The server is authoritative, and a replay never runs Maxim, so Maxim's
  executor reparenting can't be what moves an item. Pick up and drop are logged intents applied by the applier.
  Both the player's bar and the NPC's tool list are views of that world state.
- **No client message names a region or actor** (`tile_and_client.md:232`). A bar pick that sends a component's name
  breaks this unless the owner changes the rule. `kindle` sends a point, and the server resolves the target.
- **NPC percepts come only through physical channels** (`docs/design/boundaries.md` §4.4, B-13, lesson 24). A sense
  bar offered to an NPC would be an oracle. For the player it is a UI, and it should still be a sensor with a range,
  line of sight and a cost.
- **Several items change formats.** More than one held item changes the actor table, the wire and the save, so
  each needs a version bump.

## Practice in other games (sources as the reader cited them; some from search snippets only)

- **Smart objects** (The Sims): objects advertise interactions. The player's menu lists the same advertisements the
  autonomous Sim scores, which is the closest shipped case of one vocabulary for player and NPC.
- **GOAP** (Orkin, GDC 2006, F.E.A.R.): actions have preconditions, effects and a cost. Each character type has an
  action set. Speech was hooked on after the plan, separately.
- **Composition stays readable** when modifiers fold into one result, bounded by budgets (Noita's wands; Unreal's
  Gameplay Ability System, whose effects are immutable data gated by tags). Players read the result, not the chain.
- **Scan modes become a crutch when free and always on** (detective mode; CD Projekt on Witcher senses, "overcooked").
  Cyberpunk 2077's scanner doubles as the hacking-target menu, the closest analogue to a sense bar.
- **Session 4's lying vendor is a published bug** (Rao et al. 2024, https://arxiv.org/html/2407.03460v1): an NPC
  claimed to have given an item when the give failed. The fixes were to feed the action's result into the next prompt
  and to offer only the functions the persona has.

## Recommendation (author's, for the owner)

1. **Items are SEM entity subtrees.** Holding one adds its modulators to the body, as Maxim already does, but the
   world applies it. The bar is a view of the body's current affordances, and the player and NPCs share one intent
   vocabulary and one applier. Only who chooses differs.
2. **Composition is structural and folds into one result**, bounded by physical budgets (energy, mass, charges).
   A player macro on the bar is a UI convenience. An NPC's chunked skill should be learned, not authored, which is a
   Maxim proposal (Phase 3).
3. **Sense is an in-world scanner** (a rig implant fits the setting), with a range, line of sight and a cost.
4. **Two smaller fixes address session 4's struggles without an inventory:** a player `douse` as the first client
   caller, and a vendor voice that sees its actual affordances and its last action's result.
5. **Where it lands:** the world half in step 5b's design (bodies, held items), design-reviewed before code with the
   Bio-faithful lens, after 5a PR 4b's intent log. The bar in the client, step 8, possibly spiked beside slice 2's
   `use`. Upstream questions for Phase 3: where the world decides acquisition, learned chunking, and speech checked
   against the action record.
