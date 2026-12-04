# Stage 1b brief, round 1: Bio-faithful integration

**Reviewed:** `docs/design/research/specgen_spike/stage1b_brief.md` at `e537564` (branch
`phase6/specgen-structure-brief`). **Maxim:** `origin/main` 6d7ab71b, read with `git show` and `git grep` only.

## Summary

O57 holds. Stage 1b's generator stays on the world's side: `parts`, `role` and `rests_on` are dropped before `place`
(§3), nothing in `src/` imports `structure.py` (§4), and no NPC reads the reply, its part names or the structure
findings while the spike runs. Nothing in the brief calls Maxim, and Maxim at 6d7ab71b still has no geometry in
imagination and no plan that adds it, so lesson 35 and O57 stand. The defects are in what the brief says will carry
over. First, §4 says H2's feedback "follows stage 1's rule for refusals". Stage 1 fed back `agent_text`, the text an
NPC reads, and `refusals.py` keeps that text to a code and a name the engine wrote, never input. H2 echoes
model-authored part names. If §8 rule 2's "adopt its mechanisms" is ever built on `RefusalCode`, generator-authored
text and roles reach NPCs. Second, the brief treats the world's support rule as future (D33 "once Phase 2's support
lands"). `subcell_solids.md` §8 already holds that contract, with its own `role`, `loose`, `unstable`,
`parts_disconnected` and `unsupported`. Its §8.3 and §9 rule `support`, `role` and `support_lost` never perceivable.
The spike reuses three of those names with different laws. Third, the hosted ceiling arm is defended against O47,
but the decision that governs it is O58, which §8's decision rule doesn't fence. I found no evidence that justifies a
pushback to Maxim yet. Maxim does have a functional part vocabulary (body archetypes), and Phase 6's O57 questions
should start from it. Counts: 0 BLOCKER, 3 SHOULD-FIX, 3 NIT.

## Findings

### SF-1. H2's feedback is not stage 1's refusal channel, and §8 rule 2 could carry it into `agent_text`

- **Where:** `stage1b_brief.md` §4 ("What's fed back") and §8 (rule 2, "adopt its mechanisms").
- **Defect.** §4 says the feedback "follows stage 1's rule for refusals". In stage 1 that rule was the refusal's
  `agent_text`: plan §3 calls it "the code an NPC would read", and `spikes/specgen/protocol.py` takes it from
  `simcore.core.refusals.agent_text`. That text is safe for NPCs only because of an invariant. The `Refused`
  docstring in `src/simcore/core/refusals.py` says "`field`... is a name we wrote... never input, so `agent_text`
  stays inside the closed vocabulary". H2 deliberately breaks the invariant by echoing the model's own part names,
  and the brief admits this is "an echo stage 1 didn't allow". The brief doesn't say that the new channel belongs to
  the generator and is not `agent_text`.

  The structure codes also judge things the world rules never perceivable. `upside_down` reads `role`, and
  `rest_mismatch` and `part_ref` read the generator's own plan. `subcell_solids.md` §9 lists `role` and `support`
  as never perceivable. §8.3 says `support_lost` is "never a `StimulusEvent` or text an NPC can read".
  `RefusalCode` is append-only (`refusals.py`, the module docstring), so a code added there can never be removed.
- **Failure scenario.** Stage 1b ends at rule 2: B2 beats B0. Phase 6 "adopts its mechanisms" and makes the
  structure check a stage of `imagine`. The natural build adds `loose`, `rest_mismatch` and `upside_down` to
  `RefusalCode`, with the part name in `field`, so the existing feedback path keeps working. An NPC that issues an
  `imagine` intent then gets back `upside_down (seat_cushion)`. That text has three problems. The NPC could never
  sense it: it is a role label and a support verdict. It was written by the LLM, and it skipped
  `engine.text.player_text` and the taint rules (inference_gateway §6, where an imagined-object label carries taint).
  And because the enum is append-only, the codes can't be taken back.
- **What would close it (unverified).** Two statements in §4. The structure findings and their echo are the
  generator's own loop, on the world's side, and never `agent_text`, a `RefusalCode` or a receipt. And rule 2's
  "adopt" means adopt into that loop. Whether an NPC sees anything of a retry the generator made for it (a receipt
  per attempt or one per intent) is a Phase 6 design question. §11 can name it so it isn't lost.

### SF-2. The world's support contract already exists, and the spike reuses its names with different laws

- **Where:** `stage1b_brief.md` §3 (`role`) and §4 (the opening paragraph's "provisional", "Contact", and the codes
  `loose` and `unstable`).
- **Defect.** §4 says "D33 makes support `place`'s job once Phase 2's support lands, and D32's bodies settle what
  'loose' means". The tree already holds that contract, in `docs/design/subcell_solids.md`:
  - §8.4 is D33's placement rule. A spec's parts must connect to the spec's base (`parts_disconnected`, a spec
    fault), and the placement must attach to an anchor (`unsupported`, a world outcome). Contact is §4.1's test,
    with a `contact_tolerance_um`.
  - §8.3 says: "A vertex with no contact path to an anchor becomes `loose`. This is the only meaning 'loose' has
    before D32".
  - §8.2's `unstable` means the solve was singular, non-finite or hit its iteration cap.
  - §3.1 makes `role` a world column (`fuel`, `structure`, `inert`).

  The brief cites none of this. Its `unstable` is a centre-of-mass hull test, which is a different law under the same
  name. Its `role` is a different closed list under the same name. Its contact law counts overlapping volume and has
  no tolerance, while §4.1 refuses an object that overlaps present geometry by more than the tolerance. Most of this
  is the Architecture lens's to rule on (one owner per contract). It belongs here because §9 of the same design
  makes `role` and `support` never perceivable, and its stage-2 refusals reach NPCs through `sem_stimuli.md` §6.2's
  receipts.
- **Failure scenario.** The pack is tuned for seven iterations against the spike's fixed sentences for `loose` and
  `unstable`. Phase 6 then wires the generator to the world's real refusals: `parts_disconnected` and `unsupported`,
  with §4.1's tolerance. Those codes fire on different specs. A pack that reached S1 = 0.9 on the spike's rule loses
  an unmeasured part of that gain. The results report says "`unstable`: 12" and a later reader takes it as the
  world's `unstable`. And a receipts row written from the spike's vocabulary would be refused by `subcell_solids`
  §9.
- **What would close it (unverified).** §4 cites `subcell_solids.md` §4.1, §8.3 and §8.4 as the rule it stands in
  for, and says how its contact law differs. Either the spike's codes take names that don't collide (for example
  `com_outside_base` for the hull test, and a role field named so it can't be read as the world's `role`), or they
  use §8.4's `parts_disconnected` where the law matches. Then §4's "replaced by it" sentence states which codes the
  world rule replaces. `part_ref`, `rest_mismatch` and `upside_down` judge the generator's plan, which the world
  never sees, so the world rule can't replace them.

### SF-3. The hosted ceiling arm is defended against O47, but O58 governs it, and §8 doesn't fence it

- **Where:** `stage1b_brief.md` §9 item 2 and §8 ("The rule, checked in order").
- **Defect.** The brief says "O47's gateway and the game's local-model target are unchanged by a diagnostic". O47
  only places calls in host-owned gateway processes, and the spike makes its calls outside any gateway (plan §7, only
  `generate.py` calls a model). The decision a hosted model engages is O58: "Every model-backed feature, NPCs and
  imagination alike, is designed for and accepted on local models", with a hosted model only as the player's opt-in.
  Stage 1's plan §2 cites O58 for "No Llama-family or hosted model... no prompt leaves the owner's machines". The
  2026-11-29 ruling relaxes that rule for this stage, and the brief doesn't cite O58 at all.

  §8's rule 1 makes "the best arm" the Phase 6 caller candidate, and it doesn't say the ceiling arm is excluded. The
  ceiling arm is "B2's pack run on" another model, so it is arguably B2.

  Separately, stage 2 fine-tunes S "toward the reference model's level" (plan, opening section), and plan §9 item 2
  wants provenance for its training data. The brief doesn't say whether the hosted model's specs may enter stage 2's
  data or a later pack's examples.
- **Failure scenario.** The frontier model clears P and the local models don't. A reader applies §8's rule 1
  literally, and a hosted model becomes the Phase 6 caller candidate, against O58. Or a later iteration uses the
  frontier model's best specs as the four few-shot examples, or as stage 2's targets. Then the local result is no
  longer a local result, and the weights carry outputs whose terms of use for training were never checked. That a
  provider's terms restrict training on its outputs is my belief, unverified for any specific provider.
- **What would close it (unverified).** Three changes. Cite O58 beside O47 in §9 item 2. State in §8 that the
  ceiling arm is never a candidate under rules 1 or 2. State that its outputs never enter a pack, an example or
  stage 2's data.

### N-1. A positive H1 result is evidence for O57's deferred question, and §11 doesn't route it

- **Where:** `stage1b_brief.md` §10 and §11.
- O57 defers two questions to Phase 6: whether Maxim should know an entity was generated, and whether
  `ImaginationDesigner` should emit physical specs. The roadmap's Phase 6 says to ask them when that design starts.
  If plan-first helps, the parts list is the lightest structure an upstream producer could supply. Maxim already has
  a functional part vocabulary for objects: `ImaginationDesigner._apply_archetype_scaffold` and
  `embodiment/archetype.py`. The `environmental` archetype has `structure`, `mechanism`, `container` and `lock`, and
  the `vehicle` archetype has `hull`, `propulsion` and `controls`. Those parts are affordance and sensor groupings,
  not geometry. `kinematics.md` (the never-perceivable list) already declines the archetype's `mechanism_state`
  sensor as an analog that "reads the door's state from anywhere".
- No pushback is warranted now: stage 1b has no result, and the parts are not what the generator needs. Under the
  "push back" and "search before proposing" rules, the evidence goes to Phase 6's O57 questions, citing what was
  found here, not into a new Phase 3 item. One line in §11 keeps the hook.

### N-2. §10's per-part calls land on someone's budget on the shipped path

- **Where:** `stage1b_brief.md` §10.
- "Costs several calls per object" is measured in spike time. On the shipped path, `boundaries.md` §5.3's row
  authorizes imagined objects against "the actor's budget", and O57 sends the calls through the inference gateway.
  Decomposition multiplies that by 1 + the number of parts, plus H2's retries. The thought budget limits each NPC
  (`npcs_and_sem.md` §4.7). Whether imagination's calls draw on it is not stated anywhere I found. When the brief
  for decomposition is written, it should state which budget pays, because an NPC whose imagining starves its
  deliberation is a bio-faithfulness question (energy-gated imagination is Maxim's own design: the
  `ImaginationDesigner` docstring says "Energy-gated via the global EnergyRegistry").

### N-3. The ruling on item 2 lives only in the brief

- **Where:** `stage1b_brief.md` §9 ("Ruled (owner, 2026-11-29...)").
- The ruling departs from plan §2's O58-based rule. It is recorded in the brief's text, with no decision record that
  cites O58. That is the records lens's call, and it matters here only because SF-3's fence needs a place to live.

## What I checked and found sound

- §3: every addition is dropped before `place`, so spec v0 and the `imagine` intent's logged payload
  (`boundaries.md` §6.2, "`imagine` logs its typed spec") are unchanged. No part name enters the world, the log or an
  NPC's percepts during stage 1b.
- §4: the check is judged from authored geometry, never cells, is spike-local and is imported by nothing in `src/`.
  It never feeds an NPC.
- §10: the assembler is "deterministic" and "spike-side", and needs "no world type". It doesn't move geometry
  authorship toward the agent.
- `too_small` stays unfed (D34), so the generator isn't taught to suit the grid.
- Nothing in stage 1b asks Maxim for anything, so no "search before proposing" citation is owed by the brief itself.

## Maxim search log (`origin/main` 6d7ab71b)

| Terms | Paths | Found |
|---|---|---|
| `ImaginationDesigner` | `docs/plans/` (all), `DECISIONS.md` | only archived plans: `docs/plans/archive/affordance_concept_transfer.md`, `docs/plans/archive/sem_world_enrichment.md`. `DECISIONS.md`: nothing |
| `imagination`, `archetype`, `EntityDesigner` | `docs/plans/` excluding `archive/`, `DECISIONS.md` | `docs/plans/bio_faithful_roadmap.md` (imagination is percept-triggered only; spontaneous imagination is staged in `idle_dmn_coordinator.md`); `docs/plans/deferred/agent_backed_entities.md` (a cognition-budget gate on `ImaginationTrigger`, deferred); `docs/plans/README.md` (archetypes shipped by `sem_world_enrichment.md`). None adds geometry, parts with supports, or physical specs. `DECISIONS.md`: nothing |
| `physical spec`, `voxel`, `structural_integrity` | `docs/plans/`, `DECISIONS.md` | nothing |
| `geometry`, `primitive`, `decompos`, `assembl`, `rests_on`/`resting on`/`support graph`, `spec generator`/`object spec` | `docs/plans/`, `DECISIONS.md` | hits only in unrelated senses (substrate geometry, code decomposition slices, release assembly, a primitive as a code building block); `docs/plans/archive/foundational_buildout_plan.md` for "object spec", archived. None concerns imagined-object structure |
| `frontier`, `hosted model`, `third party` | `docs/plans/` | `docs/plans/advisor_mode.md` and archived plans; nothing on the game's generator or an Overdrive host call |
| `imagin`, `geometry`, `generat` | `docs/plans/overdrive_refactor_candidates.md`, `roadmap_1_4.md`, `roadmap_1_3_x.md`, `outstanding.md` | nothing on imagined geometry; hits are about RNG generators and LLM call sites |
| source read | `<maxim>/src/maxim/imagination/designer.py` | `imagine(description, scene_context)` calls `EntityDesigner.design`, infers an archetype by keyword (`cart`, `wagon` → `vehicle`; door, gate, chest → `environmental`), merges the archetype's body parts as modulators, and validates sensors. It returns `DesignResult(ref, spec, synonyms, validation_warnings)`: no geometry, dimensions or materials. Unchanged since 688c4b02 (`git log 688c4b02..origin/main` on the path is empty) |
| source read | `<maxim>/src/maxim/embodiment/archetype.py`, `<maxim>/src/maxim/_data/components/archetypes/{environmental,vehicle}.yaml` | `BodyPartTemplate(sensors, affordances)`: parts are functional groupings. `environmental`: `structure`, `mechanism`, and optional `lock`, `trap`, `container`, `light_source`. `vehicle`: `hull`, `propulsion`, `controls`, and optional ones. No position, size, support or contact. Added in 0ea9bb5f (2026-04-26) |
| `archetype`, `body_parts` | `<maxim>/src/maxim/simulation/entity_designer.py` | only a character-class `archetype` parameter (warrior, mage); unrelated |

Conclusion: at 6d7ab71b, Maxim neither has nor plans part geometry, supports or physical specs for imagined objects.
Its one part vocabulary is the archetypes' functional parts. Lesson 35's claim ("no Maxim plan adds them") still
holds.
