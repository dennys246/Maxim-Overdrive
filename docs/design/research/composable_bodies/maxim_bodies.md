# Maxim's side of composable bodies (read at origin/main 109f07901)

All citations are `path:line` at 109f07901. The run used my own clone at that commit (HEAD verified `109f07901d55d9ba5197125a42940ae8b84d5fd2`) and its own venv. I did not touch Maxim's working tree.

## Findings

1. **The grammar is an arbitrary entity tree, but Maxim ships no body that uses it.** `_parse_entity` recurses through `children` with no depth, shape or vocabulary limit (`src/maxim/embodiment/spec.py:581-583`). `Entity` is documented as composing into trees (`src/maxim/embodiment/sem.py:819-825`), and the reference lists `children` as optional (`docs/embodiment_yaml_reference.md:45`). Only the three legacy `scenarios/embodiment/*.yaml` files use `children` (`scenarios/embodiment/robot_arm_3dof.yaml:10`). None of the 104 bundled components does. The registry cannot instantiate those legacy files (`src/maxim/embodiment/component_registry.py:93-106`, a known gap).

2. **Shipped bodies are root-only: a "part" is a modulator on the root entity.** `base_humanoid` declares `head`, `orient`, `torso`, `arms`, `legs` and `communication` as modulators on one entity (`src/maxim/_data/components/bodies/base_humanoid.yaml:63-190`). There is one `arms` and one `legs`, not left and right. Modulators are a flat dict per entity and cannot nest (`spec.py:463`). A part's state is its sub-sensors, with an `integrity` aggregate (`weighted_mean`, `min` or `max`) and `damage_affinities` (`spec.py:528-547`, `spec.py:1000-1093`). A part with no sensors must say `abstract: true` (C4, `spec.py:534-547`), and it cannot take damage (`DamageRefused`, `spec.py:1041-1050`; #1719).

3. **Affordances belong to a part and are gated by `requires`, which sees only that part and its own entity.** `check_affordance_requires` resolves `integrity`, the modulator's own sub-sensors and the owning entity's sensors (`spec.py:1095-1150`). Any other key warns at load and never gates (`spec.py:485-506`). There are two gates:
   - When called, a failed `requires` returns a failed `ToolOutput` with `affordance_blocked` (`src/maxim/embodiment/tool_bridge.py:517-535`).
   - Before the prompt, Wire 3 removes an affordance whose modulator integrity is below 0.3. It annotates the band 0.3–0.6 with a "feels strained" style phrase (`src/maxim/embodiment/body.py:901-950`; `src/maxim/runtime/loop_request.py:454-475`).

   A **missing** part has no handling at all: the affordance simply doesn't exist. Nothing says "no legs, so no `walk_to`". The capability set is just the union of the declared parts' affordances.

4. **Tools are named per entity, not per capability.** The pattern is `{entity}_{affordance}` (`docs/embodiment_yaml_reference.md:305-317`). A tree with four legs yields four `*_walk_to` tools, each gated on its own leg (run, below). Nothing combines "any or enough legs". Wire 3 matches by base name and fails open when a name collision renames a tool (`body.py:858-864`).

5. **Sensor and drive names are flat across the tree: last writer wins.** The modality reader walks the tree but keys by bare sensor name (`src/maxim/runtime/substrate_proposal.py:210-242`, docstring at `:214-216`). Repeated parts, such as four `leg_mobility` sensors or segment `tone`, would collide on those channels. Only `audio` and `world` can be declared as modalities (`src/maxim/embodiment/sensory_streams.py:68`). A modality on a modulator sub-sensor is refused (`spec.py:552-561`).

6. **`world_set_axis` writes root sensors only.** It reads `embodiment.root.sensors` and writes `root.vital_metrics` (`src/maxim/embodiment/audio_localization.py:729-765`). This confirms Overdrive's OD-C10 premise for the shipped code. Overdrive's own row still marks it "(unverified)" (Overdrive `docs/roadmap.md:377`).

7. **Derived health ignores child entities.** `derive_health` uses `component_integrities()` over the entity's own modulators (`sem.py:925-964`). If a tree body puts its parts in children, the root has no derived health (run, below).

8. **There is composition, but it is inheritance and merging, not sockets.**
   - A component can `extends:` another, resolved by `deep_merge` (`component_registry.py:490-518`). Example: `infant_humanoid` extends `bodies/base_humanoid`.
   - An entity can be given as `ref:` with `overrides:` (`spec.py:180-205`).
   - `deep_merge` replaces lists whole (`component_registry.py:70-83`). Since `children` is a list, a child spec cannot add one part to an inherited tree; it must restate the whole list.
   - A child can remove an inherited drive with `drive: null` (`spec.py:454-460`).
   - There are no sockets, attach points, part instancing or per-part parameters. I searched `src/` for `socket`, `attach`, `include`, `template` and `compose` in the spec path: the only template is archetypes (finding 9).

9. **Archetypes are a loose vocabulary.** There are seven: humanoid, quadruped, serpentine, avian, machine, vehicle, environmental (`src/maxim/_data/components/archetypes/`). Each lists required and optional parts, with sensor and affordance names (`archetypes/quadruped.yaml:6-31`; `archetypes/serpentine.yaml`). Optional parts include `tail`, `wings` and `stinger`. Validation only produces warnings (`src/maxim/embodiment/archetype.py:159-187`), and the bundled bodies don't conform (run, below). Archetypes are used for three things:
   - scaffolding LLM-designed entities (`archetype.py:195-254`);
   - picking reflex sets (`src/maxim/embodiment/reflex.py:496-550`);
   - which, on partless bodies, fail on every percept (`docs/plans/deferred/reflex_layering.md:131-143`).

10. **Existing non-human bodies are flat and coarse.**
    - `creatures/dragon` has `head`, `wing` (one), `torso` and `combat` modulators.
    - `giant_spider` models eight legs as one `movement` modulator, with flat `hp`.
    - `wolf` is partless (`reflex_layering.md:135`).
    - `reachy_mini` is a robot head declared `archetype: humanoid`, with modulators `orient`, `motion`, `expression`, `capture` and `lifecycle` (`bodies/reachy_mini.yaml:6, 115-217`).
    - `minecraft_player` has one `avatar` modulator (`bodies/minecraft_player.yaml:193-194`).
    - `cybernetic_arm` is `entity_type: body_part` (`bodies/cybernetic_arm.yaml:10`), but I found no code that grafts it onto a body.

11. **Bodies carry no physical size, mass or scale.** I searched `src/maxim/embodiment`, `bodies/` and `archetypes/` for `mass`, `kg`, `height_m`, `size`, `scale` and `length_m`: none are body fields. Unknown keys on an entity are silently kept as `metadata` (`spec.py:431-435`). Unknown keys on a modulator are dropped. A body is purely sensory and affordance state.

12. **Detail level is a view setting, not morphology.** Level 2 shows one integrity per modulator; level 3 shows sub-sensors (`src/maxim/embodiment/resolution.py:1-17`).

## What the run showed

Setup:

```
git clone --no-checkout <Maxim> <scratch>/maxim-src && checkout 109f07901
python3.12 -m venv venv && pip install -e ./maxim-src
```

I ran under `env -i`, with `OPENAI_BASE_URL`, `ANTHROPIC_BASE_URL`, `OLLAMA_HOST`, `HTTP(S)_PROXY` set to `http://127.0.0.1:9` and the Maxim hosts set to 127.0.0.1. The scripts are `probe_bodies.py.txt` and `probe2.py.txt`, and their output is in `probe_output.txt` and `probe2_output.txt`, all under `evidence/maxim_bodies/` (copied from the run).

**(a) `bodies/base_humanoid`** (registry → `resolve_entity_spec` → `_parse_entity`)
- It is a single root entity with no children.
- Root sensors: `azimuth`, `carrying_weight`, `hunger`, `stamina`, `visibility`.
- Modulators: `head` (awareness, skull_integrity; look, listen), `orient` (abstract; turn_left, turn_right), `torso` (rest), `arms` (pick_up, drop, use), `legs` (move), `communication` (speak).
- Archetype warnings on shipped bodies:
  - the dragon's `wing` and `combat`;
  - the spider's `combat` and `movement`;
  - the `cybernetic_arm`'s `physical` and `maintenance`;
  - five warnings for `reachy_mini`, whose modulators are all outside the humanoid vocabulary.

**(b) Non-human YAMLs through `load_spec`**

Refused:
- A tail sensor declaring `modality: proprioception`: `ValueError: unknown sensor modality 'proprioception'; declarable tags: ['audio', 'world']`.
- A sensorless modulator without `abstract: true`: `ConfigurationError ... Capability-only modulators must declare abstract: true ... (C4)`.

Accepted:
- **Quadruped as a tree**: root → torso → four legs and a tail. Tools: `leg_fl_walk_to`, `leg_fr_walk_to`, `leg_hl_walk_to`, `leg_hr_walk_to`, `tail_tail_sweep`, `torso_rest`, `sense_hound`, `sense_tail`, read tools.
- **Flat quadruped** with `mass_kg` and `size` keys. The entity-level keys landed in metadata and do nothing. The modulator `mass_kg` was dropped silently.
- A `requires: {tail.integrity: 0.2}` loaded with the WARNING "will NEVER gate".
- **Worm**: four segments, three levels deep.
- **Two sibling entities both named `seg`**: accepted. Tools were renamed `seg_crawl` and `worm_seg_crawl`, with no error.

**(c) Gating**
- I damaged `leg_fl` by 0.9:
  - Its integrity fell to 0.10, and its `check_affordance_requires` returned `(False, 'Limb too damaged for walk to (integrity: 0.10, requires: 0.30)')`.
  - `leg_fr` still passed.
  - `get_disabled_affordances()` returned `['leg_fl_walk_to']`.
- A destroyed tail (integrity 0.0) did not block `lunge`'s cross-part requirement: it returned `(True, '')`.
- An entity sensor did gate: with `stamina` at 0.1, it returned `(False, 'Front Legs stamina too low for lunge (0.10, requires: 0.50)')`.
- With three tree parts damaged, `evaluate_failures()` returned `[]`. The root's `vital_metrics` had no `health` despite `health: derived`.
- Damaging an abstract part raised `DamageRefused`.

## What Maxim lacks for composable or non-human bodies

- **Bodies built from shared parts**: no part library, sockets, instancing or "attach part X at Y". `extends` and `overrides` can't add one child to a list.
- **Capabilities that combine across parts**: no aggregation over repeated parts, no requirement on another part, no rule that "no part, no capability" (absence just means the tool isn't there).
- **Unique names**: sibling names aren't enforced unique, and sensor and drive names are flat, so repeated parts collide on channels.
- **Root-only paths**: `world_set_axis`, derived health and the declared modality channels only serve the root properly in a tree.
- **Modality vocabulary**: only `audio` and `world` exist; there is no proprioception or touch modality to declare.
- **Physical size, mass and scale**: none.
- **Archetypes**: unenforced, and already out of step with bundled bodies; reflex sets assume parts many bodies lack.
- **Affordance round-trip**: affordance specs and latent affordances don't round-trip through `Entity.to_dict` (#1159, cited at `docs/agents/embodiment.md:94`). A saved composed body loses its capabilities.
- **No shipped or tested tree body**: the tree path is exercised only by legacy scenario files the registry can't instantiate.

## Open Maxim plans and issues that bear on it

- `docs/plans/deferred/reflex_layering.md:128-143`. Open questions: whether health is a mean weighted by part size or criticality, what a missing named part means (failing is "interim", either answer open), and partless bodies (#873).
- `docs/plans/deferred/microduck_intent_layer.md:654-660`. A legged robot's 48 joints are the "dilution failure at 48×"; it asks for a reduced proprioceptive summary (per-limb load bands). Revive trigger: a second physical robot body (`:4`; `docs/plans/outstanding.md:127`, M76).
- `docs/plans/deferred/second_body_staging.md:1-12`: deferred, same physical trigger.
- `DECISIONS.md:762-777`: component integrity is derived on read; the entity format is 1.1 (#1124).
- Issues cited: #873, #1124, #1159, #1719. Overdrive's OD-C10 (Overdrive `docs/roadmap.md:377`).
- Searched `docs/plans` (archive excluded) and `DECISIONS.md` for `morpholog`, `quadruped`, `non-human`, `body schema`, `per-part`, `sub-sensor`, `body grammar`, `body plan`, `body growth`, `limb`, `new limb`, `amputat` and "learn its body". **No plan for body grammar, composable morphology, non-human body support or bodies that grow.** The closest is `latent_forward_model.md:572`: the Cerebellum learns the body's reafference, with nothing about morphology.

## Claims I could not verify

- Whether the full agent loop (an LLM proposer, a substrate tick) behaves correctly on a tree body. I ran the loader, tool generation, `Embodiment` gating and `evaluate_failures` only, never a live agent.
- Whether `Entity.to_dict` drops affordances today (#1159). I took this from `docs/agents/embodiment.md:94` and did not run it.
- That no consumer reads `metadata["mass_kg"]` anywhere outside `embodiment/`. I searched only the embodiment code and the data.
- What `designer.py` does with archetypes beyond the prompt text and scaffold. I did not read it.
