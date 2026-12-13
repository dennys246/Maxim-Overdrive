# Affordance lifecycle draft: delta round, Executor lens

**Reader:** Executor (round 1's reader). **What was read:** the staged tree in `.worktrees/affordance-lifecycle`
(`git diff --cached origin/main`), `fold_core.diff` (round-1 draft and lesson 70 → now), the README fold table and
the roadmap, decision and 5b-row diffs. Maxim was read only at `2247994bd` through `git show` / `git grep`. Nothing
was written to either tree. No probe was rerun: the fold changed no claim the probes measured, and §6's three
findings restate the round-1 runs (cases A–E, `probe_drop.py`) accurately.

**Counts:** round-1 Executor findings: 11 fixed, 0 deferred, 0 rejected, 0 open. New findings in fold-added text:
0 BLOCKER, 2 SHOULD-FIX, 4 NIT.

## Status of round-1 findings (set by this reviewer, read from the tree)

| Finding | Status | Evidence in the tree |
|---|---|---|
| X1 (D86 missed) | fixed | §2 states D86 OPEN, quotes "production-UNREACHABLE" and the Slice-1 window (matches `docs/bugs/README.md` row D86); §6 is a comment on D86; the venue says "D86's own wiring window stands"; the search list names `docs/bugs/README.md`; OD-I14 and lesson 70 rewritten. The through-the-builder test is left to D86's own fix (threading `entity_map` through `AgentFactory`), which is where it belongs once §6 is a comment rather than a new issue. See D1 below: §1 reintroduces the "works today" reading in new text. |
| X2 (bridge exception drops acquisition) | fixed | §6 finding 2; "Done when" says off the credit path "and out of its `try`", a test per finding. |
| X3 (drop leaves `read_*`) | fixed | §6 finding 3 with the run; "Done when" asks to remove "exactly the tools acquisition registered", which covers the ancestor-prefixed names too. |
| X4 (two NAc stores) | fixed | §2 names `_reward_bias` (node-keyed, read by `recommend_action`; `nac.py::reward_bias` docstring) and `_cluster_reward_bias`; the no-transfer claim is gone from L4, lesson 70 and OD-C19, and L4 is now a question. |
| X5 (L3 to a shipped, deferred plan; 0.2 / #1161 missing) | fixed | L3 goes to `autonomic_layer.md` GL2b ("GL2b and GL2c not started") and `thalamic_relay.md` GL3; `sem_motor_binding.md` dropped; the 0.2 DRIVE fact and #1161 quoted correctly from `docs/simulation.md:333`. See D5 for one refinement. |
| X6 (E7 pointer moved) | fixed | L7 and §2 cite E7's move to GL4 / `latent_forward_model.md` S0a (`engram_formation.md:199`); OD-C19 says "owner unknown since E7 moved to GL4". |
| N1 (proximity too broad) | fixed | "The one proximity path is narrator-written sensors": `orchestrator.py:1357` calls it "the narrator-driven Layer-2 proximity path" and `arcs.py:348` tells the narrator to use `set_entity_sensor`. |
| N2 (sensor values; B-13 vs lesson 24) | fixed | L1 asks for "its contents (affordances, sensor values)" and `sense(name)`; lesson 70 cites lesson 24 on its own; B-13 is used only in L6 as Overdrive's rule. |
| N3 (prefix is an ancestor's name) | fixed (moot) | L4 no longer claims prefixed crowbar names. |
| N4 (D1 overclaim) | fixed | §3: "consistent with Maxim's game-native pressure rule". |
| N5 (Mechanism A value; foreign-advice) | fixed | §2: "value persists, availability does not", true through the compound signature `tool:use:<action>` (`tool_dispatch.py::build_tool_signature`); L5 defines "known" as a sensed consequence; the foreign-advice layer is dropped from L6; the review directory exists. |

## Fold-added claims checked and true

| Claim (location) | Source at `2247994bd` (or this repo) |
|---|---|
| `SensePresenceTool` "Returns all live entities in the scene" with affordances and live sensor values; `context` can make imagination instantiate entities (§2) | `tools/discovery.py` lines 137, 154–162, sensor summary loop |
| `UniversalSenseTool` / `sense(name)` reads any entity, no range (§2, L1, lesson 70) | `discovery.py::UniversalSenseTool.execute`: `resolve(name)` then `read_all_sensors()` |
| `sense_tool_registry.md` 1.0 shipped with grayscale visibility; `passive_sense_discovery.md` zero code; `sem_entity_ownership.md`, `sem_tool_discovery.md` in `archive/` (§2) | plan headers |
| "Touch affordances provide transient contact without acquisition via `self_effect`" (§2) | `docs/simulation.md:335` |
| GL2b nociceptors not started; GL3 receptors and provenance, provenance kinds include `narrated` and `apparatus` (§2, L3) | `autonomic_layer.md` status line and `NociceptorSpec`; `thalamic_relay.md` lines 47, 53, 104 |
| "cluster-keyed fear carries across bodies, biases do not" (§2) | `DECISIONS.md` 2026-09-19, variant bodies |
| `grounding.md` ACTIVE, "become similar by what they do to the body"; Olsson & Phelps 2007; GL5 is acquired equivalence (§2, L4, L6) | `grounding.md` lines 1–3, 83, 224, 453 |
| `affordance_concept_transfer.md` hands consequence-based transfer to grounding (§2) | its CORRECTED banner |
| "You don't gain fire breath by observing a" dragon (§2) | `archive/sem_entity_ownership.md:22` |
| `observe_action_sequence` dormant (#909); `find_programs_for_entity` item-indexed with no caller (§2, L7) | `cerebellum.py` 587–611; no `src/` caller of `find_programs_for_entity` |
| EARN / ANALOG / OPEN (§4 preamble) | `bio_faithful_roadmap.md` lines 12–15 |
| World-owned sensors filter a modeled `self_effect` (L2) | `bootstrap.py` 560–575 |
| `deferred/credit_on_progress_not_execution.md` exists (L5) | tree listing |
| Overdrive: `strike` "becomes a body act with a held thing" (`fire_model.md:241`, §5.4), "never `crate.kindle`" (`tile_and_client.md:211`, §3.2); propose, receipt, settle (`boundaries.md` §7.2); world-owned body sensors (§4.3); B-13 (§4.4); left click is `move_to` (`client_rendering.md` §3); OD-B5, OD-B7, OD-C10, OD-C11, OD-C18; O6, O77, O159; lessons 24, 46, 66 | the files and rows named |
| Budgets: draft 1,947 words (plan cap 2,500); lesson 70 298 (cap 500) | `wc -w` |

## New findings (fold-added text only)

### SHOULD-FIX

**D1. §1 says Maxim's sims and Minecraft body "pick things up through Mechanism B ... today", which is X1's error
back in new text.**
- *Location:* `affordance_lifecycle_DRAFT.md` §1, "The agent's half is not Overdrive's alone" (line 27).
- *Source:* D86 (OPEN) lists `simulation/minecraft_harness.py` and every sim builder among the callers that pass no
  `entity_map=`, so "acquisition works only where tests wire it". The draft's own §2 quotes this.
- *Failure scenario:* Maxim's owner reads §1 first and sees the issue contradict itself two sections later, or a
  reader of §1 alone concludes Mechanism B is live in the Minecraft body. The Minecraft body *declares* an acquirable
  item; it does not acquire one in production.
- *Fix (unverified as text):* "declare acquirable items (`minecraft_bread.yaml`) for Mechanism B, which D86 finds
  unreachable in production".

**D2. L1 goes to two deferred plans without saying they are deferred or that their revive triggers don't name this.**
- *Location:* L1's "To `sense_tool_registry.md` and `passive_sense_discovery.md`"; OD-C19's matching clause.
- *Source:* `deferred/sense_tool_registry.md`: DEFERRED, revive when "a roadmap rung or a filed issue names the
  sensory-event split". `deferred/passive_sense_discovery.md`: DEFERRED, zero code, revive when "an experiment is
  blocked by the cost of spending an action on `sense_tools`, or `sense_tool_registry.md`'s 1.1+ half is
  re-prioritized". Neither trigger is about restricting discovery to what was perceived.
- *Failure scenario:* the same class as round-1 X5. The owner bounces L1 ("both deferred; neither revives on this"),
  and the "Done when" (answered in its owning plan or recorded open there with a trigger) has no live owner. L5 does
  this right: it asks whether the gap revives the competence plan.
- *Fix (unverified):* state both plans' deferral and triggers, and ask whether L1 revives one of them or belongs
  elsewhere (the owner's call).

### NIT

- **D3. §3 (line 79) and OD-I14: "It has NAc, so §6's first finding would not stop it."** NAc removes only the
  no-bridge condition. The other two still exist on its path in principle: `speculative_calls()` wraps the file
  prefetch (`runtime/prefetch.py:1012`) and degraded fallback replies (`tool_dispatch.py::_fallback_context`, #1691),
  and interactive mode is set by `api.py` / `cli.py`. Today none of those runs an acquirable tool (prefetch reads
  files; the worker's fallback is `respond`), so the conclusion holds in practice. Say that, so a later fallback that
  proposes an act doesn't silently invalidate it. Same line: it runs to 195 characters where the rest of the file
  wraps at 120.
- **D4. §2: the grounding thesis is "tested against a sensed-similarity baseline (G13, G21)".** G21 amended G13: that
  baseline is "reported, not gated"; the AE gate must beat `tabular_q`, `random` and the matched-class floors
  (`grounding.md:83`, `:176`). Citing G21 for the opposite of what it decided invites an easy correction.
  Suggested: "against matched-class floors, with a sensed-similarity baseline reported (G13, G21)".
- **D5. L3's owner question, "how is Exp 42's dependence on that blindness kept?",** is already given a proposed
  answer in the plan it goes to: `autonomic_layer.md` §8, GL2b(ii): "Threshold ≥ 0.4 (every PainBus learner) ...
  variant body only, the shipped base body waits for a post-#1161 Exp 42 re-run" (a proposal, decided at the stage's
  start). Cite it and ask whether a host-driven game body counts as such a variant, per B22's "cite what was found".
- **D6. Lesson 70: "it happens only when credit booking runs (no bridge, interactive mode or a speculative call all
  skip it)".** True, and it covers finding 2 too, but the lesson then names only the drop finding as the second
  addition; finding 2 (a booking exception skips acquisition) is missing from the lesson's evidence. One clause.

## Not checked

The other lenses' findings and their statuses (BF-*, A-*, W-*), except where their folds touched text this lens
checks above. Gibson 1988 stays marked "to verify before filing" and was not checked.
