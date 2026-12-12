# Stage 1c brief design review: Bio-faithful integration

**Reviewed:** `docs/design/research/specgen_spike/stage1c_brief.md` at `ad6ad9a` (branch `phase6/specgen1c-brief`). **Maxim:** `origin/main` b96c6bc09 (2026-12-11), read only with `git show` and `git grep`.

## Summary

O57 still holds at b96c6bc09. The spec generator is the world's writer, not the agent's imagination, and Maxim still has no geometry anywhere in imagination. So the brief's thinking, manifest, text view and judge are not meant to be Maxim mechanisms, and they don't need to match Maxim's deliberation or imagery. The trouble is that the brief never says this. It cites neither O57 nor O58, and it silently drops two fences stage 1b carried:
- the rule that feedback stays inside the generator's loop and carries no model text;
- the rule that C2's outputs never become examples or training data.

One new channel goes against a recorded owner ruling. The text view's "world survival" item feeds the generator a world outcome that depends on the grid, and D36 (3) and `subcell_solids.md` §11.3 forbid exactly that. O154 asked for that item, so two owner rulings now conflict, and the brief doesn't name the conflict.

I found no evidence that justifies a pushback to Maxim. T1 will produce evidence for the open ask OD-I12, and the brief should route it there.

Counts: 1 BLOCKER, 3 SHOULD-FIX, 1 NIT.

## Findings

### BF-1. BLOCKER: the view feeds the generator a world outcome that reveals the grid, against D36 (3)

- **Where:** `stage1c_brief.md::§5` (item 3, "World survival") and `::§1` (the voxel-loss bullet).
- **Defect.** Item 3 tells the model which primitive "fills no cell at 0.1 m". The test is cell-centre voxelization, and the message is "thinner than a cell". Two rulings forbid this:
  - D36 (3), owner, 2026-11-22: "Refusal codes never reveal the representation ... world outcomes are never fed back to a generator".
  - `subcell_solids.md` §11.3: "The classes are what a generator may be fed: spec faults ... never world outcomes", and "A code is a function of authored geometry ... never of representation: it reads the same for a 0.39 m part and a 0.41 m part".
  
  Stage 1b kept to this. Its feedback carries "no world outcome (`subcell_solids.md` §11.3's classes: `too_small`, `outside_extent`)" (stage1b_brief §4). O154 item 3 lists "what survives voxelization" for the view, so the owner's 2026-12-11 direction and D36 (3) conflict, and the brief names neither ruling. Three more problems:
  - The test is cell-centre membership, which CLAUDE.md forbids for deposits and which `subcell_solids.md` §11.3 says disappears with S1 ("`too_small` is produced by nothing").
  - The signal depends on the grid. At 0.2 m, one of the verification grids, a different set of primitives "fails to survive", which goes against the one-truth rule (world_model D20).
  - The brief itself says S1 makes thin parts hold (§1, §11).
- **Failure scenario.** T3 adopts the loop with item 3 in it. R learns to thicken every part to at least 10 cm: clock hands, rails, drawer pulls. C1 rises in part because labels are taken on specs, as §1 says. When S1 lands, those same parts would have held at their true sizes. The adopted pipeline now writes chunky objects to dodge a known gap, and the evidence is that "the look loop helps". In Phase 6, carrying the loop into the game would need the world's grid at imagine time. D36 (3) rules that out, and it ties the generator's behaviour to a grid spacing.
- **Fix (unverified).** Either drop item 3 from the view and report survival only as a diagnostic that is never fed back (1b did this with E3), or record an owner overrule of D36 (3) for the spike, with the reason, and state that item 3 never leaves the spike.

### BF-2. SHOULD-FIX: stage 1b's fence on generator feedback isn't carried, and 1c's new channels break it silently

- **Where:** `::§3` ("What stays"), `::§4` ("The manifest check ... naming the part"), `::§5` (items 1 and 5, and "the five lines").
- **Defect.** Stage 1b §4 fixed three rules:
  - feedback is a fixed sentence per code with "no name, no model text, no world outcome";
  - "the findings live only in the generator's loop: never a `RefusalCode`, `agent_text` or anything an NPC reads";
  - "adopt" means adopt into that loop.
  
  Stage 1b's round 1, Bio-faithful SF-1, added those rules. 1c's §3 restates the checks and the engine but not this fence, and 1c adds three channels that break it:
  - the manifest check's feedback names the part, a snake_case name the model wrote;
  - the view lists manifest parts by name and draws them by letter;
  - "five lines saying what earlier rounds changed and why" has no named author. If the model writes them, model text is fed back.
  
  Nothing says O57 governs any of this, and "look", "sees" and "revise" read like perception. Step 2 strips `parts` before `place` (stage1b_brief §4), so manifest names never reach the world today, but the brief doesn't say that either.
- **Failure scenario.** T2 is adopted. Phase 6 builds the manifest check as a stage of `imagine`, and the obvious build adds a `missing_part` code to `RefusalCode` with the part name in `field`, so the existing feedback path keeps working. An NPC that imagines an object then reads `missing_part (vex_made_this)`. That is lesson 60's creator-name channel. It is also model text outside O14's gates, and `RefusalCode` is append-only, so the code can never be removed.
- **Fix (unverified).** One paragraph in §3: cite O57. State that 1b §4's fence holds. List the exceptions 1c makes (model-authored part names, allowed inside the generator's loop only) and why. Say who writes the five lines. Say that manifest names never reach `place` or anything an NPC reads.

### BF-3. SHOULD-FIX: the hosted-model fences from O58 are dropped, and §10 reopens O58 without citing it

- **Where:** `::§3` ("The reference"), `::§10` (the first bullet), `::§8` (J0).
- **Defect.** Stage 1b ruled that C2 "is never a candidate under rule 1 (O58), and its outputs never become examples, prompts or training data" (stage1b_brief, the line at :134). 1c's §3 keeps only "it decides nothing".
  
  §10 asks "may the shipped game use a hosted caller?" as if nothing had been ruled. O58 already rules that every imagination feature is "designed for and accepted on local models", with a hosted model only as the player's opt-in. So the open question is whether O58 changes, for instance a hosted model as default or as required. O154 left it open without citing O58, and lesson 63 on the results branch doesn't cite it either.
  
  J0, a hosted judge, is a measuring instrument that no NPC reads, so O58 doesn't constrain it. That part holds.
- **Failure scenario.** T2's manifest prompt needs examples, and C2's manifests from the reference runs are the best available. The author uses them. T2's local gain is then partly C2's work, and §10's local-versus-hosted decision rests on a contaminated local number. Or the owner answers §10 "yes", and O58's text, which `inference_gateway.md` IG §6 owns, stays unamended, so two records disagree.
- **Fix (unverified).** Carry 1b's sentence into §3. In §10, name O58 as the ruling a "yes" would amend.

### BF-4. SHOULD-FIX: the T1 to T3 adoption rule reads C1 alone, though thinking costs minutes per object and the target is imagining mid-scene

- **Where:** `::§2` (T1, and "a test that adopts its mechanism makes it part of the next test's baseline"), `::§6`, `::§10`.
- **Defect.** Lesson 36, which the brief doesn't cite, measured R (Qwen3.5 27B) on the mini with thinking on:
  - both probes spent all 4,096 tokens on reasoning, about 11,000 characters each;
  - each call took about 520 s, at about 8 tokens/s, and answered nothing.
  
  At that rate, §6's 12,288-token cap allows up to about 25 minutes per call (my arithmetic from lesson 36's rate, unverified on the current build). Stage 1b's B3 already took 69 to 166 s per sample (results branch: `stage1b_results.md`, "H2's attempt counts"). T2 adds a call, and T3 adds up to 3 rounds on top of whatever T1 adopts.
  
  Phase 6's exit is "a player imagines an object mid-scene". `npcs_and_sem.md` §4.5 and lesson 30 bound a pending thought by a measured L of seconds. C2 took about 20 s per object (lesson 63). §6 says only that each call "reports" its wall time. No test weighs it, and §10's list of owner decisions has no latency ceiling.
- **Failure scenario.** T1 adopts thinking at +0.10 C1, and T2 and T3 stack on it. The best local pipeline then takes something like tens of minutes per object. §10's choice ("if no, make a local model good enough") is then made by comparing C1 against C2 at 20 s. That makes the local pipeline look closer to viable for play than it is.
- **Fix (unverified).** Report each pipeline's latency distribution beside its C1 in each verdict, and add "a latency ceiling per object" to §10's list of things to set before T1's plan.
- **Upstream routing.** T1's distribution of thinking lengths for a local reasoning model under a cap is direct evidence for OD-I12, the open question to Maxim's deferred `vllm_self_hosted_servers.md`, which notes that "nothing bounds the tokens it spends". At b96c6bc09 Maxim's `openai_backend.py` still has no `thinking` or `enable_thinking` handling: grep found nothing, and only `anthropic_backend.py` has a thinking config. The brief should say that T1's measurement goes to OD-I12's row. That is evidence for an existing ask, not a new pushback.

### BF-5. NIT: T2 tests O57's deferred question, but the brief doesn't route it, and "manifest" is already a Maxim term

- **Where:** `::§4` and `::§11`.
- Stage 1b's §11 routed a positive H1 to O57's Phase 6 question (should `ImaginationDesigner` emit part structure?). The results branch says H1 wasn't adopted, so no evidence was routed. T2 is the sharper test of that same question, and 1c has no routing sentence.
- Maxim's own imagination already splits the work as "list, then design", one level up: `simulation/narrator.py::generate_scene_manifest` lists a scene's entities, and `imagination/designer.py::ImaginationDesigner.imagine` designs each one. The designer also scaffolds archetype body parts (`_apply_archetype_scaffold`, at `designer.py:105` and `:415`).
- So T2 is Maxim's pattern applied within one object. A positive T2 is evidence for that Phase 6 question, and it should cite these sites.
- "Manifest" collides with Maxim's "scene entity manifest". When Phase 6 joins the two paths, one of them should be renamed. 1b's `function` list (`instrument.yaml:33`) is furniture-only, while Maxim's archetype vocabulary is functional (`structure`, `mechanism`, `container`, `lock`). A manifest built on the 1b list would need translating to meet Maxim's.

## Pushback to Maxim

None justified now. Stage 1b and 1c measure geometry writing, which Maxim doesn't do, so the evidence doesn't contradict any Maxim plan or default on SEM entity design. T1's thinking data goes to OD-I12 (BF-4).

## What I checked

- **The Maxim search.** On `origin/main` b96c6bc09, I searched `docs/plans/` (active and deferred), `DECISIONS.md` and `src/` for imagin, imagery, "mental sim", deliberat, "forward model", thinking, enable_thinking, chat_template_kwargs, geometr, primitive, voxel, dimension, mesh and "object spec". What I found:
  - `imagination/` holds `designer.py`, `trigger.py` and `cache.py`, and `simulation/entity_designer.py`. None of them has geometry: grep for geometry, primitive, voxel and dimension found nothing.
  - `bio_faithful_roadmap.md:108` and `:122`: imagination is "currently percept-triggered only". `idle_dmn_coordinator.md` proposes spontaneous imagination. Neither involves geometry or a revise loop.
  - `deferred/imagination_substrate_signals.md`: the manifest hookup, Hookup 1, shipped.
  - `latent_forward_model.md`: an action-conditioned predictor, not object imagery.
  - Thinking is supported only in `anthropic_backend.py`.
  - Nothing in Maxim matches look-and-revise or an LLM judge for imagined objects: searched, nothing found.
- **O57 and lesson 35** still hold: no geometry in Maxim's imagination, and no plan adds it.
- **Stage 1b's fences:** stage1b_brief §4's feedback rule (lines 85–93) and its C2 rule (:134). Neither appears in 1c (BF-2, BF-3).
- **D36 (3) and `subcell_solids.md` §11.3:** the text read directly. I also read O154's item 3, which conflicts with them (BF-1).
- **O58, O47 and O154:** the decision files read. §10's question is O154's, but O58 isn't cited (BF-3).
- **Lessons 30, 36, 60 and 63, OD-I11 and OD-I12:** read. Lesson 36's latency numbers drive BF-4.
- **Step 2 strips `parts`:** stage1b_brief §4. `imagination.SPEC_KEYS` is `{"name", "primitives"}`, so manifest names don't reach `place` today. That holds, but it isn't stated in 1c.
- **J0's hosted judge:** a measuring instrument with no NPC-facing path. It holds.
- **Items 1, 2 and 4 of the view:** manifest coverage, the contact graph and the bounding sizes read only the authored spec. They hold under D36 (3).
- **§11** puts NPC use out of scope. Nothing in the brief hands an NPC anything it couldn't sense, because no NPC is in the loop. The risks are what Phase 6 adopts (BF-2) and what the generator is trained on (BF-1).
