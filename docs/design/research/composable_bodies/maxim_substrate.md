# Maxim side: can a creature NPC run substrate-primary? (review, read-only)

Maxim read at `109f07901` (origin/main). Every citation is `path:line` at that commit.

## Findings

1. **What it is.** `aut_mode="substrate-primary"` replaces the LLM's proposal with `propose_via_substrate`, which builds the proposal from `NAc.recommend_action` (drives, learned causal links, cluster bias). It makes no LLM call (`src/maxim/runtime/substrate_proposal.py:640-660`, `src/maxim/cli_parser.py:355-366`). Only two modes exist: `llm-primary` (the default) and `substrate-primary` (`cli_parser.py:359`; for the robot, `src/maxim/embodied_runtime/agentic_runtime.py:389-406`, read from `robots.yaml config.aut_mode`). When the substrate has no opinion (no drive above threshold and no learned bias), the agent does nothing that tick. It never falls back to a random action (`substrate_proposal.py:654-656`; pinned by `tests/integration/test_substrate_primary_aut.py:221`).

2. **Experiment verdicts (ledger: `docs/experiments/README.md`):**
   - **Exp 39:** a pre-registered predecessor, never scored on its own (`README.md:201`). It found that the substrate locks onto its first high-confidence link and never explores (`41_substrate_primary_exploration.md:15`).
   - **Exp 41: VOID** (`README.md:203`). 40 runs, 10 seeds per arm, 18 turns. First-third harm was 0.016 and 0.029, under the 0.10 floor. The agent did try the harmful action, feel pain, and stop: harm reached 0 by the last third. Exploration did not make the difference, and runs barely varied across seeds (`41_…md:186-195`, `:207-216`).
   - **Exp 42: GRADUATE (T1-6), re-validated 2026-09-01** (`README.md:204`). Frozen run: 10 seeds per arm, two counterbalanced arms, 30 turns (corrected from 40), `cost=$0` (`42_…md:78`, `:162`). With no LLM, the agent learned to prefer the safe warmth source over the harmful one: safe_pref 0.990 and 0.986, identity flip +0.975 (`42_…md:66`). Scope is narrow: discrimination only, not overriding an LLM prior (`README.md:204`). Two caveats:
     - Drive-gating (B7) turned out not to matter and is now Dormant (`42_…md:70`).
     - The run needed two fixes first. Introspection tools had to be excluded, and an apparatus fix (B8) was needed (`42_…md:62-64`). One of these exclusions is marked in the code as a tracked BAND-AID: the experiment-scoped whitelist of allowed tools (`substrate_proposal.py:709-725`).
   - **Exp 42b** kept the graduation. Its metric is saturated, so it catches breakage but not moderate degradation (`README.md:205`).
   - **Exp 43:** a scripted feasibility study with no production claim (`README.md:206`). Operant gaze 0.88 vs yoked 0.08. Visual-category generalization 0.94 synthetic and 0.92 with a real encoder, "the only result that strictly requires the substrate" (`43_gaze_operant_substrate.md:92-101`).
   - **Related earned rows, all with no LLM in the action path:**
     - T1-7: Reachy orienting (`README.md:209`).
     - T1-9: nurture, taught 0.878 vs controls about 0.44 (`:219`).
     - T1-13: Exp 60, learned drowning avoidance in Minecraft, 1.0 vs 0.0 (`:231`). **Demoted to PARTIAL** by the B1 floor. A tabular Q-learner also surfaces 8/8; FEAR > Q is not shown, p = 1.0 (`:237`).

   Taken together: substrate-primary is shown to learn simple operant and Pavlovian approach and avoidance over a small, named action set. For the most game-like task (drowning), it is not shown to beat a table-based Q-learner.

3. **Running with no LLM backend.** The sim path is supported. The harness passes no LLM worker (`loop_state.py:426-428`), and a test checks that the proposer does not import the LLM router (`test_substrate_primary_aut.py:791`). No guard requires an LLM on this path. The Exp 41 and 42 runs still used a smollm narrator to drive the scene (`42_…md:162`). In my run (below) the narrator failed and fell back to defaults, and the sim completed anyway.

4. **What it can do without language:**
   - Pick among discrete tools using drive affinity, causal links and cluster-keyed reward bias (`test_substrate_primary_aut.py:280-393`).
   - Learn from pain (Exp 41 and 42) and from relief or reward (Exp 52).
   - Carry what it learned across sessions and agents (T1-11, Exp 56).
   - Have its scene affordances picked. Entity affordances are registered as tools per entity, such as `warmth_beta_safe_warm_self` (seen in my run), so the choice of target is built into the tool name.

   **Gap: no parameters.** `recommend_action` always returns `"params": {}` (`src/maxim/decisions/nac.py:2643`, `substrate_proposal.py:884`). Any tool that needs a target fails. I measured this below. Overdrive's `docs/plans/body_standard_note.md:57` already records it.

   **Gap: wall-clock time.** The proposal cadence is the wall-clock `llm_submit_interval`, 0.5 s (`loop_state.py:418-438`; `overdrive_refactor_candidates.md:358`). Body drive drift also uses `time.time()` deltas (`src/maxim/embodiment/body.py:293-297`). A world-stepped, deterministic creature needs Maxim's world-clock work (`docs/plans/world_clock_a_pre.md`).

5. **Cost.** Maxim has no benchmark of per-step CPU, memory or latency comparing substrate-only and LLM agents. I searched `docs/`, `docs/limits/`, `scripts/` and `src/` for terms combining substrate or LLM-free with ms, MB, latency and wall time.
   - The only cost statements are "$0, no LLM calls" (`39_…md:21`, `41_…md:97`).
   - One wall-clock note says substrate-primary turns are bound by a 30 s turn timeout (`19_roy_2pc.md:42`).
   - The hybrid plan's figures for the LLM arm: about 87 s to centre per trial, about 3 h of LLM time per powered slice (`hybrid_arbitration.md:431-433`).
   - `scripts/survival_world/loop_tick_probe.py` is a profiling tool, not a recorded benchmark.

6. **Plans:**
   - **`hybrid_arbitration.md`, PROPOSED 2026-11-11, plan only.** The substrate acts by default and the LLM deliberates and can override. It is claimed as efficiency: "non-inferior to llm-primary at a fraction of the LLM calls" (`DECISIONS.md:170-176`). No `src/` before 1.4.0 (M89), and the target is a 1.5 *exploratory* result (`docs/plans/README.md:105-118`).
   - **`deferred/hybrid_substrate_reflex_runtime.md`: DEFERRED** until a second robot body exists. Overdrive proposes re-keying that trigger to include simulated bodies (`realtime_lanes_coop.md` item 17).
   - **`deferred/agent_backed_entities.md`: DEFERRED.** It proposes `cognition: passive|narrated|agent` for creatures and states "not every alive entity should be a Maxim" (`:28`, `:69-92`). It assumes every agent-backed entity queues on the `LLMRouter`; it has no substrate-only tier.
   - **Maxim ships creature components** (`_data/components/creatures/`: wolf, dragon, giant_spider, cyberdog and others) as SEM data, not as agents.
   - **DECISIONS G1:** "Body world first (Minecraft and the cradle, substrate-primary)" for the 1.4 grounding line (`DECISIONS.md:802`).
   - **Searched, nothing found:** any plan for animal or non-linguistic *agents* as a population, or for per-creature cost budgets. Terms: animal, creature, non-human, non-linguistic, insect, worm, crowd, per-agent cost.

## What the run showed (this machine; load average 69–150, heavily loaded, so wall times are inflated)

**Setup.** I cloned the repo into `<scratchpad>/maxim-sp-run/maxim-sp` at `109f07901d55`, with its own Python 3.12 venv (`pip install -e '.[test]'`, no LLM extras installed) and HOME/TMPDIR inside the scratch directory.

**Endpoints closed.** `MAXIM_LLM_ENABLED=0`, `MAXIM_AUTO_SPAWN_LLM_SERVER=0`, `MAXIM_LLM_CLOUD_ENABLED=0`, `MAXIM_LANE_{SMALL,MEDIUM,LARGE}_REMOTE_URL`, `OPENAI_BASE_URL`, `ANTHROPIC_BASE_URL` and `OLLAMA_HOST` all set to `http://127.0.0.1:9`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, API keys unset. The CLI probed the large lane and logged `connection_refused, url=http://127.0.0.1:9`, which confirms the closed port was the target.

- **Tests:** `pytest tests/integration/test_substrate_primary_aut.py tests/unit/test_substrate_primary_{scene_harm,wake}.py tests/behavioral/test_exp4{1,2}_pipeline.py`: **97 passed in 93 s.**
- **Full CLI sim with no LLM:** `maxim --sim cradle_pref_a --aut-mode substrate-primary --embodiment bodies/infant_humanoid_cold --interactive false --sim-max-turns 6 --seed 42 --research`, with the Exp 42 environment (explore weight 1.5, drive gate 1).
  - Exit 0. Every turn logged "Narrator generation failed … 'NoneType' object has no attribute 'generate_json'", and the narrator used defaults.
  - Report: `language_model ''`, `cost_usd 0.0`, `total_input_tokens 0`, 6 turns, 64 actions, 110 causal links, 69 memories.
  - **55.6 s wall, 5.1 s user CPU, 1.3 s system, 98 MB max RSS, 86 MB peak footprint** for the whole process, imports and startup included. Wall time is paced by the 0.5 s cadence, not by compute.
  - Behaviour: one exploration pass over every tool (each warmth affordance once), then 43 of 64 actions were `listen`. This looks like the always-succeeding-tool fixation that Exp 42 §3a describes, but I did not verify the cause. A 6-turn run with no narrator is not an Exp 42 replication.
- **Full loop against the fake Minecraft bridge:** `scripts/survival_world/loop_tick_probe.py --fake --seconds 20`. 29 substrate ticks at 0.50–0.55 s gaps. **No proposal was ever made**, because a fresh `minecraft_player` on the shore has no drive deficit, so the agent stayed idle by design. The loop thread stopped cleanly.
- **Micro-benchmark** (`evidence/maxim_substrate/bench.py.txt`: NAc, executor and body only, not the full bio stack; propose, then execute, then `record_outcome`):
  - `infant_humanoid` with hunger set to 0.8: the agent proposed `pick_up` with `params {}`, the call failed with "Missing required input: object", it failed again, and the agent then stayed idle for the remaining 198 of 200 ticks. That is the parameter gap from Finding 4, end to end.
  - Propose time: median 0.14–0.28 ms, p95 1.6–6.3 ms.
  - Execute plus record: median 0.25–4.4 ms.
  - 20 agents: about 1.3 s each to build (loading component YAML); max RSS 52 to 53 MB, so the minimal stack costs very little memory per agent.

## What it would mean for creature NPCs (facts only)

- **Capability:**
  - A creature can run with no LLM today. It picks among a discrete action set and learns approach and avoidance from pain and relief.
  - Learned bias can be shared between agents.
  - It does nothing unless a drive is above threshold or a bias has been learned.
- **Gaps:**
  - **No parameters.** Targets have to be separate tools per entity.
  - **Lock-on.** It can lock onto an always-succeeding tool (an experiment-scoped whitelist, marked BAND-AID, is the current mitigation).
  - **Wall-clock time.** Cadence and drive drift run on wall-clock time.
  - **No planning or sequencing** beyond what NAc credits.
  - **Weak margin over simple RL.** On the drowning task it did not beat tabular Q (B1).
- **Cost:**
  - Measured here: sub-millisecond to a few milliseconds of CPU per proposal on the minimal stack.
  - Full sim process: about 5 s of CPU and about 98 MB RSS for 64 actions.
  - Maxim has recorded no comparison against LLM agents.

## Open plans and issues

`hybrid_arbitration.md` (PROPOSED, no `src/` before 1.4.0), `deferred/hybrid_substrate_reflex_runtime.md`, `deferred/agent_backed_entities.md`, `overdrive_refactor_candidates.md` C3 (escalation-triggered deliberation in place of the 0.5 s wall-clock cadence), `world_clock_a_pre.md`, and `deferred/transition_based_drive_pain.md` (B8's scope, `42_…md:70`).

## Claims not verified

- Per-agent RSS and CPU for the **full** bio stack (EC, Hippocampus, MemoryHub) at N agents.
- Any Exp 42 replication.
- Whether `listen` won because of fixation.
- Robot-runtime substrate-primary (`agentic_runtime.py`): read, not run.
- Maxim GitHub issues: not searched.
