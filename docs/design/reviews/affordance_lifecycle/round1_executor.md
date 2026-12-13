# Affordance lifecycle draft: round 1, Executor lens

**Reader:** Executor. **What was read:** the uncommitted worktree `.worktrees/affordance-lifecycle` against `origin/main`:
`docs/maxim_upstream/affordance_lifecycle_DRAFT.md`, `docs/lessons/70-…md`, rows OD-C19, OD-I14 and 5b in
`docs/roadmap.md`, the README row and the `foundations_plan.md` list. Maxim was read only at `2247994bd`
(`2247994bd9d4595143048c66680410ebdc240b55`) through `git show` and `git grep`, and issues through `gh`.

**What was run:** Maxim `src/` exported with `git archive 2247994bd` to `<scratchpad>/al-review/maxim-export`. It was
imported by path into the worktree's existing `.venv` interpreter, with nothing installed, `PYTHONDONTWRITEBYTECODE=1`,
HOME moved into the scratchpad and `OPENAI_BASE_URL` set to a closed port. There are two probes,
`<scratchpad>/al-review/probe/probe_acq.py` and `probe_drop.py`. Each builds `bodies/base_humanoid` plus
`items/cradle_sharp_rock`, an `EntityMap` and a hand-built `Executor` (a stub bridge, or none), then calls
`base_humanoid_pick_up` / `_drop` through `Executor.execute`. Neither repository was written to.

**Counts:** 1 BLOCKER, 5 SHOULD-FIX, 5 NIT.

## Probe results (the §6 conditions, measured)

| Case | `pick_up` success | `entity_acquired` emitted | held after | rock tools registered |
|---|---|---|---|---|
| A: stub bridge, no suppression (control) | True | yes | True | 4 |
| B: no bridge (no NAc) | True | yes | False | 0 |
| C: stub bridge, `InteractiveMode.ON` | True | yes | False | 0 |
| D: stub bridge, inside `speculative_calls()` | True | yes | False | 0 |
| E: stub bridge, Executor built without `entity_map=` | True | yes | False | 0 |

Drop after case A: `entity_released` is emitted and the entity goes back to the scene. Before the drop the rock had
`read_sharp_rock_sharpness`, `sense_sharp_rock`, `sharp_rock_examine` and `sharp_rock_touch`. **After it,
`read_sharp_rock_sharpness` is still registered.**

So the three conditions in §6 are real (B, C and D). Case E is the finding below.

## BLOCKER

### X1. §6 and OD-I14 miss Maxim's own open bug D86: on every production path, acquisition is unreachable whatever the credit path does

- **Location:** `affordance_lifecycle_DRAFT.md::§6` (the issue and its "Done when"), `::§2` ("Acquisition (Mechanism
  B, shipped)"), `::§2`'s search list. The same gap is in `roadmap.md::OD-I14` and in `lessons/70`'s evidence.
- **The claim:** acquisition fails "only when" there is no bridge, interactive mode is on, or the call is
  speculative. Moving the handler out of the credit guard is the fix, "actionable now".
- **What the source says:** `docs/bugs/README.md` row D86 at `2247994bd`, status **OPEN**: "Mechanism-B entity
  acquisition is production-UNREACHABLE: zero non-test `build_executor` callers pass `entity_map=` … the side effect
  dies at `_handle_entity_acquisition`'s `is not None` gate". The code agrees. `runtime/executor.py::_handle_entity_acquisition`
  starts with `if entity_acquired and self._entity_map is not None and self.embodiment is not None:`, and
  `git grep "entity_map=" 2247994bd` over `runtime/agent_factory.py`, `embodied_runtime/agentic_runtime.py`,
  `simulation/minecraft_harness.py`, `api.py` and `simulation/foundry.py` finds no `build_executor` caller that passes
  one. (The only hit, `simulation/tools.py:928`, passes it to an ephemeral `ModulatorAffordanceTool`, not to an
  executor.) Probe case E reproduces it. D86 also records a sequencing decision: the wiring was "Deliberately NOT done
  … enabling acquisition changes sim-apparatus behavior … wire it in the Slice-1 merge window".
- **A related reachability point:** `bootstrap.py::_check_build_executor_args` raises when `entity_ref` is set and
  `nac is None`, and `foundry.py` builds with `nac=`. So no shipped path ever has an embodiment without NAc, and
  condition 1 ("no NAc") is unreachable through the canonical builder. Probe case B needed a hand-built `Executor`.
- **Failure scenario:** the issue is filed as new. Maxim's maintainer either closes it as a duplicate-adjacent of D86,
  or applies its "Done when" (handler out of the guard, three red-first tests on hand-built executors), marks it fixed,
  and acquisition still does nothing on any production agent. Overdrive's 5b design then plans on "Mechanism B,
  shipped" as working machinery. It is shipped code, but production-unreachable.
- **What has to change (unverified as text, the facts verified by probe E and the grep):**
  - §2 states D86 next to "shipped".
  - §6 becomes a comment on D86, or an issue that cites it, with both gates named (`entity_map` threading, then the
    credit guard).
  - "Done when" needs a test through `build_executor` or `AgentFactory`, not only hand-built executors.
  - The issue must face D86's recorded Slice-1-window sequencing instead of saying "actionable now".
  - The §2 search list should name `docs/bugs/README.md`, which the B22 search rule's "relevant" sources should have
    covered.

## SHOULD-FIX

### X2. §6's list of conditions is incomplete: an exception in the bridge also drops acquisition

- **Location:** `DRAFT::§6`, "So acquisition and release happen only when".
- **The source:** in `Executor._run_started`, `self._handle_entity_acquisition(result.side_effects)` sits inside the
  same `try:` as `record_tool_embodiment_failure` / `record_tool_complete`. Its handler is `except Exception as
  bridge_err: … warning("tool_pain_bridge post-execute attribution failed …")`. A raise in credit booking skips
  acquisition, and only a "degrades learning" warning is logged.
- **Failure scenario:** the fix moves the handler out of the `if`, but a reviewer leaves it inside the `try`. The
  "three conditions" tests pass, and a bridge fault still silently drops a pick-up. The claim "only when" (three
  conditions) is false as written.
- **What to change:** name the fourth path. "Done when" then needs a test where the bridge raises (unverified as a
  test; the code path was read, not run).

### X3. L2 and §2 describe release as removing `{entity.name}_*`, but release also leaves `read_*` tools behind and misses prefix-resolved names

- **Location:** `DRAFT::§2` ("`drop` deregisters `{entity.name}_*`"), `::L2`.
- **The source:** the release loop is `if tool_name.startswith(f"{entity.name}_") or tool_name == f"sense_{entity.name}"`.
  But `tool_bridge.py::generate_tools_for_entity` also registers `read_{ent.name}_{sensor.name}`, and
  `_resolve_tool_name` resolves collisions by prepending *ancestor* names (`f"{ancestor.name}_{candidate}"`). After
  reparenting, that is the body root, so a colliding acquired tool is named `base_humanoid_sharp_rock_touch`, which
  the prefix check misses. Probe: after drop, `read_sharp_rock_sharpness` remains.
- **Failure scenario:** Maxim fixes only the over-match the draft names (`crow` / `crow_2`) and keeps a prefix-family
  rule, so the under-match survives. A dropped item's sensor-read tool stays callable, which reads a thing the agent
  no longer holds. That is the oracle L1 argues against.
- **What to change (verified by probe_drop.py):** state the under-match in L2, with the probe as evidence. L2's ask,
  "removes the tools that acquisition registered", already covers it; the stated why should too.

### X4. L4 and lesson 71 say credit doesn't carry from one crowbar to another, but they name only one of NAc's two value stores

- **Location:** `DRAFT::§2` ("NAc's learned value for an action is `_cluster_reward_bias`"), `::L4`, `lessons/70`
  ("credit is exact-match on `{entity}_{affordance}`, so learning on one crowbar doesn't reach another"), and
  `roadmap.md::OD-C19`.
- **The source:** `decisions/nac.py` also keeps `_reward_bias` keyed `(agent_id, node_id)` on substrate nodes.
  `credit_node` writes it, and the docstring says "the LIVE write path (`TemporalCreditDistributor.distribute` calls
  it)". `NAc.reward_bias` says "every reader — `recommend_action`, the prompt annotations — goes through here".
  `tools/discovery.py::SensePresenceTool._annotate_aff` decomposes the *affordance* name (`AFFORDANCE_STRATEGY.extract`,
  e.g. `pry`, with no entity prefix) into substrate concepts and labels it `[effective]` when `reward_bias > 0.01`.
  That channel is keyed by affordance word, not by tool signature, so it can reach `crowbar_8`'s `pry` (and any
  `pry`).
- **Failure scenario:** Maxim's owner answers L4 with "node-keyed `reward_bias` already transfers by affordance name",
  and the ask looks uninformed. Or Overdrive builds 5b expecting zero transfer and misreads a run where it appears.
- **What to change:** name both stores, and say what each carries. Whether the `pry` node actually gets credit when
  `crowbar_7_pry` succeeds depends on eligibility traces, and **I did not run that (unverified).** The draft should
  measure it or say "not measured".

### X5. L3 asks whether `sem_motor_binding.md`'s measured-credit slice "takes this", but that slice shipped and the plan is deferred on a robot-body trigger

- **Location:** `DRAFT::L3` owner question; `::§2` (Contact).
- **The source:** `docs/plans/deferred/sem_motor_binding.md` header: "**Status:** Phases 1–2 SHIPPED (#460/#461)", and
  "## Phase 2 — measured relief credit — IMPLEMENTED 2026-08-04". The plan is "DEFERRED 2026-09-19 … **Revive when:** a
  second robot body physically exists". Decision 3's "measured credit is a separate, later slice" is the
  pre-implementation text the draft quotes.
- **A second omission:** `docs/simulation.md` (same section the draft cites) records that the touch-burn's "maximum
  drive pain is **0.2** … below every PainBus subscriber's learning threshold", and that "Affordance credit is also
  blind to modulator drives such as `arms.thermal`, and Exp 42's harm discrimination depends on that blindness
  (#1161)". L3's "learning that a thing is hot … then comes from feeling it" skips both facts. Measured readings
  alone would not teach under today's thresholds.
- **Failure scenario:** the question goes to a deferred plan as if its slice were pending. Its owner answers "shipped
  and deferred until a second robot", and L3 has no home. Separately, the bio reviewers find that L3's promised
  learning can't happen at today's thresholds.
- **What to change:** cite Phase 2's shipped status and the revive trigger, and ask whether a host-driven game body
  meets that trigger. State the 0.2-below-threshold fact and #1161 in §2 and L3.

### X6. L7 goes to `engram_formation.md` E7, but E7 says its owner pointer moved to `latent_forward_model.md` S0a

- **Location:** `DRAFT::§2` (motor programs), `::L7`, `roadmap.md::OD-C19` ("`engram_formation.md` E7").
- **The source:** `docs/plans/engram_formation.md` §E7: "*(2026-10-07: that audit is now
  [latent_forward_model.md](latent_forward_model.md) S0a, the grounding line's GL4 ([grounding.md](grounding.md)); E7's
  owner pointer moves there.)*". `latent_forward_model.md` (PROPOSED) says "GL4 S0a (audit) has not started". The
  `cerebellum.py` docstring the draft quotes still names E7, so it is stale in Maxim itself.
- **Failure scenario:** the question goes to a section that has handed its ownership away. It sits unanswered, or the
  owner bounces it, and the plan's "Done when" (every L answered in its owning plan) can't close.
- **What to change:** address L7 to `latent_forward_model.md` S0a (GL4), and note the docstring's stale pointer as a
  one-line finding for Maxim (verified by reading both files at `2247994bd`).

## NIT

- **N1. `DRAFT::§2` (Discovery):** "no reach or proximity code exists in `src/`" is too broad. `src/` has a
  narrator-driven proximity path (`simulation/orchestrator.py` "Layer-2 proximity path"; `cradle_fire_pit.yaml`:
  "Proximity effects are handled by orchestrator sensor writes"), which the draft's own Contact paragraph cites.
  Suggested wording: "no spatial range, reach or line-of-sight gate on discovery or targeting". A Maxim reader who
  greps "proximity" would otherwise doubt the paragraph.
- **N2. `DRAFT::§2` and L1:** `SensePresenceTool` also prints every listed entity's live sensor values
  (`entity.read_all_sensors()` → `state: heat_output=0.9`), including scene entities'. That is lesson 24's oracle
  exactly (true read-outs no receptor delivered), and it is a stronger L1 case than the name list. Separately,
  `B-13 (…; its lesson 24)` reads as though B-13 cites lesson 24. It doesn't (`boundaries.md` §4.4 cites BF-7), and
  lesson 24 doesn't name B-13. Write "and lesson 24".
- **N3. `DRAFT::L4`:** "two crowbars in one scene get prefixed names" holds only if they share a name.
  `crowbar_7` and `crowbar_8` don't collide. The prefix is an *ancestor's* name, not an instance index
  (`_resolve_tool_name`). It holds for lesson-65 kind names (two `crowbar`s), so it should say that.
- **N4. `DRAFT::§3`:** "This is Maxim's own rule for environment claims (`DECISIONS.md`, game-native pressure only)".
  D1 (2026-09-12 entry) restricts environment-driven *claims* to game-exposed state and game-native reward. It does
  not assign world facts to the host. "Consistent with" is accurate; "is Maxim's own rule" overclaims.
- **N5. `DRAFT::L5` and §2:** "surfacing one teaches nothing durable" goes against
  `archive/proprioceptive_discovery.md` step 6 ("NAc records dodge → outcome … `reward_bias` annotates 'dodge' as
  effective"). A latent action runs as `use(object="self", action="dodge")`, so credit likely lands on the body's
  `use` tool signature, not on "dodge". That is unverified, and it is probably the real point. Say which is meant
  (not *offered* without context, versus not *valued*). Also, `foreign_advice_layer.md` puts its `src/` behind the
  fence *and* "no `src/` before the 1.4.0 cut", and its entries are `(source, situation key, tool) → bias` with
  "Credit never writes it". L6's "able to make a latent affordance known" needs a mechanism that layer doesn't have,
  so the owner question should say so. Line 12's review path `docs/design/reviews/affordance_lifecycle/` doesn't
  exist yet; create it with this round.

## Checked and true

| Claim (location) | Source at `2247994bd` |
|---|---|
| Handler inside `if self._tool_pain_bridge is not None and not suppress_nac:`, in the success branch (§6) | `runtime/executor.py::_run_started` (lines 601–654) |
| `suppress_nac = get_interactive_mode() == InteractiveMode.ON or _SPECULATIVE.get()` (§6) | `Executor.execute` (line 490); probe C, D |
| Bridge built only when NAc is present (§6) | `bootstrap.py::build_executor`, `if nac is not None:` |
| In the suppressed cases the item stays in the scene with no tools, silently (§6) | probe B, C, D; no log at the guard |
| `entity_acquired` on `pick_up`, or `use` with pick_up/pickup/grab/take, if `metadata["acquirable"]` (§2) | `tool_bridge.py` lines 972–993; `spec.py::_parse_entity` puts `acquirable` in metadata |
| Handler reparents under body root, moves to self, registers via `generate_entity_tools` (§2) | `_handle_entity_acquisition`; probe A |
| `on_acquire: equip` in `cradle_sharp_rock.yaml`, `cradle_blanket.yaml`; no reader in `src/` (§2, OD-I14) | `git grep on_acquire -- src/` hits only the two YAMLs |
| `minecraft_bread.yaml` is `acquirable: true` (§1) | the file |
| `crow` drop over-matches `crow_2_*` (L2) | `startswith(f"{entity.name}_")` |
| `SensePresenceTool` quote, `auto_fire = True`, no filter (§2) | `tools/discovery.py`; `EntityMap.list_entities` returns all |
| `EntityMap` scene = "observed entities — no callable tools" (§2) | `embodiment/entity_map.py` module docstring |
| Proximity plan: "zero code", revive trigger as quoted (§2) | `deferred/sem_environmental_proximity_sensing.md` header |
| Three-layer model and the touch `self_effect` quote, `arms.thermal: +0.6` (§2) | `docs/simulation.md` lines 328–335 |
| `sem_motor_binding.md` decision 1 "a new name inherits nothing"; decision 3 "fabrication … next DoA reading" (§2) | decision record, items 1 and 3 |
| `_cluster_reward_bias` keyed `(agent_id, cluster_id, tool_signature)` (§2) | `decisions/nac.py` line 2876 |
| Variant-body quote, and "credit-path change" not shielded (§2, L4) | `DECISIONS.md` 2026-09-19 entry |
| `select_goal_relevant_tools` keeps `always_active` plus the top `max_tools=5` by keyword overlap (§2) | `tools/discovery.py` |
| `{entity}_{affordance}` naming, collisions auto-prefixed (§2) | `generate_tools_for_entity`, `_resolve_tool_name` |
| Mechanism A: `latent_affordances` per modulator, parry "with a held weapon", archived as shipped (§2) | `archive/proprioceptive_discovery.md` |
| `observe_action_sequence` "Dormant since 2026-10-04: no production caller (#909)" (§2) | `embodiment/cerebellum.py` |
| `social_referencing.md` "Nothing here is built"; `foreign_advice_layer.md` PROPOSED stub, Oasis mirror and LLM (§2) | both plan headers |
| `intrinsic_motivation_1_3.md` deferred, revive when a 1.4 rung names the gap; explore bonus default 0.0 (§2) | plan header; `NACConfig.substrate_explore_bonus_weight = 0.0` |
| #1159 open, drops params/requires/self_effect/latent affordances; #1028 not on this (§2) | `gh issue view` |
| `affordance_concept_transfer.md` archived, transfer "by name" (L4) | archive header (CORRECTED 2026-10-07) |
| `live_world_set_sensors` filters world-owned keys like `azimuth` (L3) | `bootstrap.py`; `sem_motor_binding.md` decision 3 |
| Nothing in the issues search covers this defect | `gh search issues` for entity_acquired, acquirable, on_acquire, Mechanism B, acquisition, sense_presence: only #1159, #1028 |
| OD-C8, OD-C10, OD-C11, OD-B7, OD-C18 (Maxim #1967, open) match their L1 to L6 uses | `roadmap.md` rows; `gh issue view 1967` |
| O6, O77, O159, JP1, B-13, lessons 46 and 65, the action-bar composite finding | decision records; `boundaries.md` §4.4; lessons 46, 65; `reviews/slice_week4/action_bar_dive.md` line 21 |
| Ids: lesson 71 (68 and 69 are on `origin/phase3/vision-upstream`); OD-C19 and OD-I14 unused on every remote branch | `git ls-tree`, `git grep` over remotes |
| Budgets: draft 2,158 words, at most 2,500 for a plan; lesson 71 about 234, at most 500 | `wc -w` |
