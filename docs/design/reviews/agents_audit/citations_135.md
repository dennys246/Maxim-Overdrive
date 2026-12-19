# Maxim citations re-read at the locked pymaxim (v1.3.5 = 36b4fd95)

**Counts (128 rows): HOLDS 82, MOVED 34, CHANGED 11, GONE 0, UNVERIFIABLE 1.** MOVED = the thing is still there and behaves as cited, at another line or path. The "Not checked" list below says what was not verified.

Method: every check is `git -C <Maxim> show v1.3.5:<path>` or `git grep v1.3.5`; nothing fetched, nothing run. Line
numbers below are v1.3.5's. Sources: `docs/design/npcs_and_sem.md` §2–§7, `docs/design/inference_placement.md` (whole),
`docs/design/inference_gateway.md` (whole), in the agents-audit worktree.

**Not checked:** GitHub issue/PR numbers as such (#1361, #1200, #1691, #1315, #1227 ...) except where a v1.3.5 doc or
comment states their status; Maxim candidate ids (A1–A6, B1, B2, C1/C10) beyond `overdrive_refactor_candidates.md`
lines cited; external-library claims (httpx 0.28.1 `get_environment_proxies`, `urllib.request.getproxies`, Godot);
"DN is camera-only"; §7.1's visual-percept `modality:`; `LLMEnergyTracker`'s internals (existence only); the claim
"the router fails over inside one call" (IP §1.2) beyond the cited lines; the Anthropic SDK client's wrapping by the
#1902 cancel backend; every Overdrive-internal citation (O-ids, OD-ids as Overdrive rows, `boundaries.md`, etc.).

| doc § | citation as written | status | evidence at v1.3.5 |
|---|---|---|---|
| N §2.2 | `embodiment/sem.py`: `HomeostaticDriveSpec` (set_point, drift_rate) / `EntropicDriveSpec` | HOLDS | sem.py:183, :204-205; :213, :240 (`drift_rate` "per-second") |
| N §2.2 | drift reads host elapsed time, no pause reset, no cap (`body.py:293-298`) | HOLDS | body.py:293 `now = time.time()`, :294-298 `drift_dt = now - self._last_poll` → `tick_vital_drift` |
| N §2.2 | "#1361 S4 already routes drift through `Embodiment.advance(dt)`" | CHANGED | No `Embodiment.advance` in src. S4 is a plan row only (`docs/plans/experience_clock_decay.md`:431; header :3 "PROPOSED ... No `src/` change yet"); body.py:293 still reads `time.time()` |
| N §2.3 | `base_humanoid.yaml` declares `stamina`, relieved by `rest`; no `fatigue` drive | HOLDS | `_data/components/{npcs,bodies}/base_humanoid.yaml`:16 stamina, :120-122 rest; no `fatigue:` drive under `_data` |
| N §2.3 | `CouplingSpec` is `{sensor, below, multiplier}`; `coupled_to` | HOLDS | sem.py:146, :161-163; `coupled_to` :245 ("1.0 interface, deferred") |
| N §3.1 | `SensorReading.timestamp` | HOLDS | sem.py:39 class, field `timestamp: float` (:64) |
| N §3.1 | tier A's `context_pool` row | HOLDS | `maxim.agents.context_pool` exists (agents/__init__.py:74) |
| N §3.2 | Weber machinery `math/ips.py`, 0.15 | HOLDS | ips.py:41 `weber_fraction: float = 0.15` |
| N §3.2 | `docs/time.md` weekly, monthly, annual scales | HOLDS | time.md:48-50, :96 |
| N §3.2 | `TemporalSignature` from `weekday()`, `day`, `tm_yday` (`temporal_signature.py:66-76`) | HOLDS | time/temporal_signature.py:69 weekday, :73 day, :76 tm_yday |
| N §3.3 | phase via `datetime.fromtimestamp`, 86,400 s hard-coded (`temporal_signature.py:62`) | HOLDS | :62 `datetime.fromtimestamp(ts)`, :66 `/ 86400.0` |
| N §3.3 | `zeitgeber_strength` declared, never set | HOLDS | only `models/bio_context.py:199` (declaration) in src |
| N §3.3 | oscillator advances one hour per observed event (`oscillator.py:193-194`) | HOLDS | time/oscillator.py:193-194 `for _ in range(integration_steps): self.step()`; `integration_steps=1` :69, `dt=1/24` :66 |
| N §3.3 | fixed `dt=1/24` per observation | HOLDS | oscillator.py:66-67 |
| N §3.3 | #1361 §(g) "host calendar by design" | CHANGED | still recorded (experience_clock_decay.md:289) but **amended 2026-11-24** (D-WC2): calendar/SCN text reaching the model asks the perceived-time port first and under no-calendar mode emits nothing; host default unchanged |
| N §3.3 | `bio_faithful_roadmap.md` row "entrainment inputs \| ANALOG \| 4 scales is the deliberate scope"; "revisiting requires a new argument" | HOLDS | docs/plans/bio_faithful_roadmap.md:36, :14 |
| N §3.4 | `make_agent_rng` keeps `sha256(f"{base_seed}:{agent_id}")`; no stream argument yet | HOLDS | utils/seeding.py:79, :97 |
| N §3.4/§6.1 | `seed_all` reseeds the process | HOLDS | utils/seeding.py:28-45 (random, numpy, torch, PYTHONHASHSEED) |
| N §4.2 | P1c: `agent_loop.py:521`, `:3086-3125` (7084f561); `max_cycles` 2, or 3 with a percept source | MOVED | agent_loop.py is 1,914 lines. `_run_deliberation_cycles` :481 (default `max_cycles=3` :493); the 2-or-3 choice `runtime/loop_request.py:738` (display copy agent_loop.py:1368); override `llm.deliberation_max_cycles` (config_loader.py:143, :559). Behaviour holds |
| N §4.2 | `next_actions` chains (`llm_worker.py:1355`) | MOVED | agents/llm_worker.py:1366-1369, passed :1393 |
| N §4.3 | `sem_interruptibility.md` (HA-O12): nothing can cancel a running action | HOLDS | docs/plans/sem_interruptibility.md:4, :19 |
| N §4.3/§5.1 | M89: no `src/` before the 1.4.0 cut | HOLDS | DECISIONS.md:128; hybrid_arbitration.md:25; plans/README.md:105 |
| N §4.4 | `ReflexRegistry` is keyword-on-text | HOLDS | embodiment/reflex.py:166-167 "evaluates them against percept text" |
| N §4.6 | `LLMEnergyTracker` | HOLDS | energy/llm_tracker.py:69 (existence only) |
| N §5.1 | `hybrid_arbitration.md` HA-O1–O16 (2026-11-11/-12); third `aut_mode` "arbitrated"; HA-O2, HA-O16, HA-O8 | HOLDS | hybrid_arbitration.md:6, :483, :489, :548, :518 |
| N §5.1 | family `idle_dmn_coordinator.md`, `learned_hold_window.md`, `foreign_advice_layer.md`, `sem_interruptibility.md` | HOLDS | all four in docs/plans/ |
| N §5.1 | §A.1b held slot; plan calls the case degenerate | HOLDS | hybrid_arbitration.md:214, :219 (held slot), :211/:449 (degenerate) |
| N §5.1 | `learned_hold_window.md` uses "the observed LLM latency" | HOLDS | learned_hold_window.md:19 |
| N §6.1 | no inner tool loop (`agent_loop.py:2172`, `:2264`) | UNVERIFIABLE | both lines past EOF (1,914 lines; body split into `runtime/loop_*.py`, #1323); claim not re-derived |
| N §6.1 | PFC up to 3 by default (`:3110-3111` on f0b1cea4); `llm.deliberation_max_cycles` overrides | MOVED | see P1c row: loop_request.py:738; config_loader.py:143 |
| N §6.1 | `LLMRouter._complete_text` cut (`router.py:958`) | MOVED | models/language/router.py:1067 (signature: system, user, temperature, max_tokens, provider_hint, request_context, tools, thinking, stream; no function) |
| N §6.1 | `PromptBudgeter`; `docs/lessons/sim-n-ctx-config-drift.md` | HOLDS | agents/prompt_budgeter.py:84; lesson file exists |
| N §6.1 | `ToolPolicy`, the `Effect` ceiling | HOLDS | runtime/tool_policy.py:53; tools/base.py:118; advisor/_session.py:160-161, :238-240 |
| N §6.1 | file tools (`runtime/bootstrap.py:132-135`), `BashTool` (`:27`) | HOLDS | bootstrap.py:133-137 register file tools, :138 BashTool (import :27) |
| N §6.1 | CLI and embodied runtime add internet tools (`:255-276`) | CHANGED | :256-277, now **only under the launch cap**: `internet_launch_enabled` is a REQUIRED param (:59, :83), getter :259 returns None when capped |
| N §6.1 | `AgentFactory`'s `persistence_dir` | HOLDS | runtime/agent_factory.py:58, :1204-1212 |
| N §6.1 | core stores per agent (`agents/agent_factory.py:1168-1172`) | MOVED | no `agents/agent_factory.py`; it is `runtime/agent_factory.py`; per-agent dir into `build_bio_stack` :1083-1090 (1168-1172 is executor wiring) |
| N §6.1 | ConceptExtractor thread starts at construction (`runtime/bio_stack.py:654`) | MOVED | :656-660 `memory_hub.start_background_workers()` at the end of `build_bio_stack`; still at construction |
| N §6.1 | `_restore_on_open` → `EmbeddingStore.load` → `np.load(allow_pickle=True)` (`memory_hub.py:719-727`, `semantic.py:662`) | CHANGED | similarity/semantic.py:682 `np.load(path, allow_pickle=False)` (#1685); v1 pickle files refused :684-694. Chain memory_hub.py:701, :726. Still a global file (:246 `util/semantic_embeddings.npz`). OD-I3/#1685 closed in 1.3.5 (release_1_3_5.md:13, :39, :230) |
| N §6.1 | prefetch reads files under the working directory on every input (`agent_loop.py:1571`) | MOVED | :1571 is now the preemption hold check; prefetch is agent_loop.py:1452 → loop_controller.py:1101-1104 `prefetch_for_input(cli_text, cwd=os.getcwd())` |
| N §6.1 | cerebellum trains on sensors read during the call (`agents/tool_bridge.py:864-892`) | MOVED | path is `embodiment/tool_bridge.py` (no agents/ copy); lines :864-891 hold |
| N §6.1/§6.6 | NAc traces ×0.9 per loop tick (`decisions/nac.py:3707` `decay_eligibility`) | HOLDS | nac.py:3707 `def decay_eligibility(self, factor: float = 0.9)` |
| N §6.1 | D53 block: absent a report, mechanical success books POSITIVE (`runtime/tool_dispatch.py`) | HOLDS | tool_dispatch.py:332-366; `_learn_valence` :619-626 |
| N §6.1 | `measured_drive_transitions` | HOLDS | embodiment/tool_bridge.py:678-679 |
| N §6.1 | robot keeps `_complete_text_abandonable` | HOLDS | router.py:1118 |
| N §6.1 | `integration/session_end.py::end_session`; `_consolidate` stages skipped by `_fits` on a wall allowance | HOLDS | session_end.py:78, :241, :253-283 |
| N §6.1 | "today consolidation runs only at session end" | CHANGED | `MaximHandle.rest()` (console/handle.py:743) consolidates (`hippocampus.sleep[_with_clustering]`) **without** ending the session. Not bounded by deterministic units |
| N §6.1 | `MaximHandle.stop` blocks on it (`console/handle.py:741`) | MOVED | `stop` at :790, now takes `deadline: Deadline \| None` and returns False when what it waited for didn't finish |
| N §6.1 | advisor: quarantine, one hard-coded tool, no injected backend, process-wide offline latch | HOLDS | advisor/_session.py:10, :95, :240 (pinned `propose_tool`); _offline.py |
| N §6.1 | `ExperienceClockDriver`; stepped-world declaration (#1361 S2, Q8; "adds no clock") | HOLDS | runtime/experience_time.py:36; experience_clock_decay.md:102 (Q8), :77 ("adds no clock") |
| N §6.1 | `_StepClock` and `LockstepTime` patch `time` | HOLDS | tests/unit/_loop_harness.py:171; scripts/survival_world/scripted_water.py:79 (test/script code, not src) |
| N §6.1 | `tool_failure_credit.md` (#1200, TF1–TF3); D53 NEUTRAL tier | HOLDS | tool_failure_credit.md:3, :56-62; tool_dispatch.py:45, :332 |
| N §6.1 | `ENTITY_FORMAT_VERSION` | HOLDS | sem.py:30 `= "1.1"` |
| N §6.1 | the clock seam, split in two (OD-A2/A3; perceived-time port) | CHANGED | Maxim shipped the types in 1.3.5: `maxim/time/agent_time.py` (`MachineryClock` :48, `PerceivedTime` :57, `NoCalendar` :95) — **no production caller** at v1.3.5 (git grep finds none outside the module) |
| N §6.3 | offline latch refuses `fork` and `forkserver` | HOLDS | _offline.py:13-16 |
| N §6.4 | parallel and agent-fallback dispatch (`tool_dispatch.py:1290-1291`) | MOVED | :1291 is now `capped_execute_and_learn`. `execute_and_learn` docstring :1608-1610 names both as tracked exceptions; `execute_parallel_actions` :784, `book_agent_fallback_failure` :1419 |
| N §6.4 | "Maxim books every `success=False` as NEGATIVE" | CHANGED | narrowed: gate refusals (`GATE_REFUSAL_KINDS`, tools/base.py:79-89, produced only by runtime/executor.py) book no NAc (`_learning_nac`, tool_dispatch.py:629-636, #1315). A modulator's `success=False` still books NEGATIVE (`_learn_valence` :622-623) |
| N §6.4 | `agents/tool_bridge.py:580-582` drops `result.metadata` on failure | MOVED | path is `embodiment/tool_bridge.py`; :580-582 hold (`ToolOutput(success=False, error=result.error)`) |
| N §6.4 | `runtime/tool_dispatch.py:370` books NEGATIVE before any valence is read | MOVED | :365 `_learn_valence(...)`; NEGATIVE on `not success` at :622-623 before `outcome_valence` |
| N §6.6 | `MAXIM_OFFLINE` latches at `import maxim` | HOLDS | maxim/__init__.py:20-31 |
| N §6.6 | `MAXIM_DATA_HOME` | HOLDS | api.py:166-179 (exists) |
| N §6.6 | `PhysicalEventId` built at Maxim's G17 | HOLDS | thalamic_relay.md:650-655; not in src at v1.3.5 (no `embodiment/event_id.py`) |
| N §6.6 | staleness is hybrid §A.1b.5 | HOLDS | hybrid_arbitration.md:117 and §A.1b item 5 ("Staleness, defined") |
| N §6.6 | `thalamic_relay.md` §5.5, `preempted_since`, `basis_seq` high-water | HOLDS | §5.5 at :969; `preempted_since` :1000; basis stamp :1084; not built in src |
| N §6.6 | LLM-proposal staleness waits on GL3.B7 | HOLDS | thalamic_relay.md:1031, :1421-1422 |
| N §6.6 | TR6; today only `nociceptive_fast`'s right | HOLDS | thalamic_relay.md:2106, :902 |
| N §6.6 | GL3.B2's pid join, `thalamic_relay.md` §5.2 | HOLDS | :647-658, :1713-1718 |
| N §6.6 | `EventSequencer`; B2's dispatch, the `_run_started` equivalent | HOLDS | plan :64, :744, :759; `Executor._run_started` runtime/executor.py:555; `EventSequencer` not built |
| N §6.6 | executor's `invocation_id` (`uuid4`, `executor.py:512`) | HOLDS | runtime/executor.py:512 |
| N §6.6 | determinism scoped to single-threaded loop paths (`thalamic_relay.md` §5.5) | HOLDS | thalamic_relay.md:767-769 (text in §5.2 pointing at §5.5/§5.10) |
| N §6.6 | 0.0 makes five `x or time.time()` sites swap in the wall clock (until OD-I1) | CHANGED | OD-I1 = #1684 shipped in 1.3.5 (release_1_3_5.md:13, :39, :229). No `x or time.time()` left in src; one residual `timestamp or datetime.utcnow()` at memory/base.py:31 |
| N §6.6 | `AdaptivePlanner(llm=...)` (`runtime/bootstrap.py:623`) | HOLDS | :624, `llm=llm` :631 |
| N §6.6 | calling `adaptive_planner.py:487` | HOLDS | planning/adaptive_planner.py:487 `self._llm.generate_structured` |
| N §6.6 | `ToolPainBridge` reflection (`tool_pain_bridge.py:806`, error swallowed) | MOVED | bridges/tool_pain_bridge.py prompt :802-811, call :814 (now under `role_scope`; `role=` CallRole required with `llm=`, :78-81, #1227), swallow :816-818 |
| N §6.6 | `FearAgent(fear_llm)` `_analyze_with_llm` (`fear_agent.py:317`) | HOLDS | agents/fear_agent.py:311, `self._llm` :318 |
| N §6.6 | `agents/llm_fallback.py::generate_llm_fallback`, `:267`, templates `:296-304` echo `'{question}'` | HOLDS | :265 def, :273-276 triggering_input, templates :294-303 |
| N §6.6 | after #1691 a fallback books no NAc credit | HOLDS | tool_dispatch.py:639-660 (`is_fallback_proposal`, `_fallback_context`) |
| N §6.6 | `_loop_bio_tick_maintenance`, `runtime/agent_loop.py:800-840`, five sibling decays | MOVED | agent_loop.py:740-762; `_NAC_PER_TICK_DECAYS` :730-737 (decay_eligibility + five siblings) |
| N §6.6 | `nac.py:1162` is the 300 s causal-link buffer | HOLDS | `record_event` :1146-1175 (`now = time.time()` :1162); `temporal_window_seconds = 300.0` :439 |
| N §6.6 | temporal-anchor fallback reads host clock (`nac.py:3625-3640`, `:3715`) | HOLDS | :3625-3640 `TemporalSignature.now()`; :3715 `now = time.time()` |
| N §6.6 | #1361 S3a and S3b | HOLDS | experience_clock_decay.md:429-430 (plan, not built) |
| N §7.2 | `world_set_axis` (push path) | HOLDS | embodiment/audio_localization.py:694 |
| IP §1.1 | `maxim/peer/` | HOLDS | src/maxim/peer/ |
| IP §1.1 | `LOCAL`, `CLOUD`, `PEER` (`runtime/worker_pool.py:72`) | MOVED | `Origin` :121-123; `ProviderPlacement` :135 |
| IP §1.1 | `mesh/__init__.py`: networked modules deleted 2026-04-12 | HOLDS | mesh/__init__.py:5-9 |
| IP §1.2 | `archive/lane_capability_placement_split.md`; tier assigned by `FunctionRouter` | HOLDS | docs/plans/archive/lane_capability_placement_split.md; runtime/function_router.py |
| IP §1.2, §9 | `docs/agents/llm-routing.md:73` "rides on ... failover — NOT a new resolver" | MOVED | llm-routing.md:82 |
| IP §1.2 | `last_used_*` (`router.py:285-316`); `call_accounting.ServedCall` | MOVED | router.py:362-388; ServedCall call_accounting.py:42 |
| IP §1.2 | `router.py:77` reads an env var | MOVED | :80 (`MAXIM_INFERENCE_LOCK_TIMEOUT_S`) |
| IP §1.2 | `:201` builds its own `CostTracker` | MOVED | :248 |
| IP F1 | no backend streams to caller (`anthropic_backend.py:473-480`, `openai_backend.py:547-559`, `maxim_peer_backend.py:987`) | MOVED | anthropic `_parse_response` :463-474, `_stream_response` :483-575; openai :561-600, :601-681; peer :993, :1164. Behaviour holds |
| IP F1 | `overdrive_refactor_candidates.md:268-270` "the token iterator … later" | HOLDS | :268-270 |
| IP F2 | `LLMResponse(content="")` on missing key/client, shutdown, exhausted retries (`anthropic_backend.py:377`, `:384-409`; `openai_backend.py:358-360`, `:505`) | MOVED | anthropic :337, :380, :407, :412, :480; openai :411, :559. Behaviour holds (OD-I9/#1766 did not ship) |
| IP F2 | missing SDK raises (`:230`) | MOVED | anthropic :233, openai :299 (`require_optional_dependency`) |
| IP F2 | `llm_path_fast_failover.md:771` | HOLDS | docs/plans/archive/llm_path_fast_failover.md:771 |
| IP F3 | broken OpenAI stream raises into the retry loop (`:547-627`, `:442`); `llm_routing.md:686` stale | MOVED | `_stream_response` :601-681, called inside the try :461-462; docs/architecture/llm_routing.md:686 still says partial text |
| IP F4 | timeouts bound each socket read (`utils/http.py::TimeoutPolicy`) | HOLDS | http.py:160-176; a whole-request deadline (#1715, :629-637) exists but only `fetch_url` sets it, not backend calls |
| IP F4 | 4 hard-coded gateway retries (`:391`) | MOVED | openai_backend.py:442 |
| IP F4 | SDK clients retry by default (`openai_backend.py:450`) | MOVED | comment :503-505; client kwargs :318-322 set no `max_retries` |
| IP F5, §2.5, §9 OD-A23 | peer checks cancel only before/after (`:566`, `:937`); "no transport frees a slot early on cancel" | CHANGED | checks at :575, :955; **#1902 (shipped in 1.3.5, release_1_3_5.md:16-17)**: every endpoint client and address-checked client gets a backend whose socket reads poll a bound cancel event every 0.25 s and raise `_CancelledRead`, closing the connection (http.py:549-555, :688-750); openai's retry loop also stops on `is_cancelled()` (:452-455). An abandoned non-streamed read can now end early when a cancel event is bound |
| IP F6 | no seed, top-p, top-k or per-call deadline (`backend_protocol.py:72-84`) | HOLDS | :72-84 `complete_with_usage` |
| IP F7, IG §5 | `BackendError` has seven subclasses (`types.py:146-270`), none a refusal | CHANGED | nine direct subclasses, types.py:156-303: Overloaded, Down, Timeout, AuthFailed, ModelMissing, `LocalModelUnavailable` :223, `AutRouterUnavailable` :269, InferenceBroken :292, ContextOverflow :303. None a refusal. IG §5's table has no row for the two `*Unavailable` |
| IP F8 | Anthropic logs cache writes but leaves them out of `LLMResponse` (`:416-422`, `:546-571`) | MOVED | cache_creation :421-422 unused in `LLMResponse` :463-474; stream `_log_cache_usage(cache_write=)` :553-559; `LLMResponse` (types.py:44-54) has no cache-write field |
| IP F9 | proxies mounted from httpx env lookup (`utils/http.py:839-843`) | MOVED | `_proxy_mounts` :1006-1013 |
| IP F9, §9 OD-I10 | `HTTPEndpoint.strict_address_check` (`:228`, `:875-881`); ask "expose `strict_address_check` to backend callers" | CHANGED | field :231; now "never route through an env proxy" on every endpoint (#1782, :226-230; proxyless client :527-529); exposed per provider entry (`provider_strict_address_check`: openai :327-329, peer :801-804). #1782 fixed by #1822 in 1.3.5 (release_1_3_5.md:371; D16 :176) |
| IP §2.1 | `FunctionSpec.name` | HOLDS | function_router.py:61 |
| IP §2.1 | `FunctionRouter.resolve` depends on hardware (`runtime/lane_models.py:412`) | MOVED | runtime/function_router.py:199, via `_tier_available` :260 (available tiers + health check) |
| IP §2.1 | `submit_function`, `get_backend_for_function` have no callers; `_complete_text` takes no function | HOLDS | defs worker_pool.py:765, lane_backends.py:1036; no call sites in src; router.py:1067 |
| IP §2.1 | `agent_inference` "never degrade" (`function_router.py:57-58`) | MOVED | :75-80 (`fallback=()`), doc :54-55 |
| IP §2.1 | `PromptBudgeter(total_budget, response_reserve, token_counter, …)` (`prompt_budgeter.py:73`) | MOVED | class :84, `__init__` :92-100; adds a required keyword `builder_gate` (#1042) |
| IP §2.2 | maxim_peer pool of 10 (`utils/http.py:67`) | HOLDS | :68 `DEFAULT_POOL_PER_ENDPOINT = 10` |
| IP §2.2 | in-process llama.cpp not thread-safe (`router.py:192`) | MOVED | router.py:238 |
| IP §4.1 | `hybrid_arbitration.md:97-98` asks for the same record | HOLDS | :97-98 |
| IP §9 | `DECISIONS.md:1150-1192`, `:1188` (private `get_environment_proxies`) | HOLDS | :1150 heading, :1188 |
| IP §9 | `http_deadline_1715.md` | HOLDS | docs/plans/http_deadline_1715.md |
| IP §9 | `llm_path_fast_failover.md:43`, `:769`, `:771` | HOLDS | :43 empty-LLMResponse row, :768-771 lessons |
| IP §9 | OD-A25: `complete_with_usage` chunk sink | HOLDS | backend_protocol.py:72; streaming deferred after 1.4.0 (release_1_3_5.md:416) |
| IG §1 | `maxim.models.language` backends and types; `LLMRouter` | HOLDS | models/language/ |
| IG §2 | `LLMConfig`, `load_llm_config` | HOLDS | models/language/config.py:812, :981 |
| IG §2 | request id and protocol version still sent (`utils/http.py:1029-1031`) | MOVED | :1265-1266; agent/session/lane only when set :1268-1272 |
| IG §2 | peer backend's call-time import of `llm_worker` | HOLDS | maxim_peer_backend.py:592 |
| IG §2 | `~/.maxim/config/llm.json` | HOLDS | cli.py:197 |
| IG §5 | stop reason None→"None" (`openai_backend.py:542`, `anthropic_backend.py:467`), peer → "" (`:958`) | MOVED | openai :596, anthropic :470, peer :976 |
| IG §7 | https gets no connect-time check (`utils/net.py:94-106`) | HOLDS | :96-110 (`"any"` for https with local allowed) |
| IG §7 | cloud backends echo model and provider key (`anthropic_backend.py:464`, openai `_parse_response`) | HOLDS | anthropic :467-469; openai `_parse_response` :561 |
| IG §8 | `types.py::resolved_entry_key` | HOLDS | types.py:350 |
| IG §8 | maxim_peer literal `api_key` (`maxim_peer_backend.py:791-802`) | MOVED | `_get_api_key` :806-817 (literal :814-815); `_api_key_override` set :791 |
| IG §2.2 | Maxim's `Origin` | HOLDS | worker_pool.py:121 |

**Not a citation, but found:** Maxim's 1.3.5 line-6 item 5 approach note `docs/plans/embedder_backend_call_approach.md`
(DRAFT v5.1, #1763, carries OD-A24 and OD-A14; release_1_3_5.md:43, :370) answers IP §9's OD-A24/OD-A14 rows; neither
design doc cites it.
