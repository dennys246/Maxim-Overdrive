# NPCs and SEM: time, thought, action and perception (design part 2, v3.4, 2026-11-19)

**Status:** v3.5: §1 and §9 accepted (O204); §2–§7 folded by the agent line's part 0 (`reviews/agents_design/`), which
reads `reviews/npcs_v3_1/` against them (TB-S5) and settles every agent format's fields, for the owner's acceptance.
O36's reopen of §6 is closed: v7 of the contract folds Maxim's review of v6 (O45). Maxim citations re-read at pymaxim
1.3.5 (`reviews/agents_audit/citations_135.md`).

**History.** v1 (4f7a754) went to the seven-lens foundations review (`reviews/foundations_v1/`); v2 folded it with
O6 (mode (a) dropped for a host-driven contract; the cognitive reserve replaced by a mental-fatigue drive) and the
answers OA1–OA5. v3 folded Maxim's two answers and our review of them (`reviews/maxim_response_1/`; O11a, O13–O15a).
v3.1 folded the five-lens npcs_v3 review into §6.6, with the correction that NAc's traces decay per loop tick (`reviews/maxim_response_1/correction_1.md`, `erratum_1.md`). The
fold tables (Review records, at the end) map each round's findings.

Part 2 of three: part 1 is `world_model.md` (the world), part 3 will be `lab_and_core_loop.md`. This part carries the
detail `boundaries.md` defers. Where it changes a boundaries interface, boundaries is changed in the same fold and
this part says so; it never quietly extends one (Arch S7).

**Sources:** `research/time/` (neuroscience, the Maxim time audit, the engine mapping, the skeptic);
`research/signals/`; `docs/maxim_upstream/` (the world-clock and SEM drafts); roadmap Phase 3; the foundations,
boundaries, world_v2 and real-time reviews; the lessons doc (`docs/lessons_maxim_in_games.md` on `phase1/standards`);
Maxim's `origin/main` at 7084f561 (§6 re-checked on f0b1cea4, then 95af47d2), read with `git show`, never its working tree (MP-S14).

**Numbers:** each names its source. *Verified* means a reviewer checked it against the primary source; *to verify*
means recalled from memory, to be checked before it enters `data/`.

**Tags, by when a mechanism lands:**
- **[now]:** a foundation built in Overdrive's Phase 1 PRs, tested against the scripted test-double agent (§6.2);
- **[after A]:** needs Maxim's tier A (the world-clock release and the embeddable agent contract); until then, a
  strict red gate against real Maxim where there is code;
- **[earned]:** built only if a pre-registered experiment earns it (§10);
- **[Phase 4]:** lands with the first NPC bodies.

## 0. Decisions this part rests on

This document's decisions (42 rulings) are kept as records, with their dates, owner sections and status, in `decisions/npcs_and_sem.md`.

## 1. Three clocks, and who owns them

| Clock | What it is | Owner | Exact? | Reaches cognition? |
|---|---|---|---|---|
| **World time** | the integer tick × `tick_us` | `Simulation` | exact | never |
| **Body time** | drive drift, fatigue, sleep pressure, reflex latency | the agent substrate, fed the true world `dt` by `AgentPort.step` | exact | never as a number; only through what the body feels |
| **Perceived time** | durations, order and time of day as the NPC believes them | modelled time senses (§3) | coarse, biased, noisy | yes, as estimates |

Inside the game the universal time is the world tick. The wall clock belongs to the machine running the universe,
and no NPC may sense it, or the dial (skeptic.md §1, engine_mapping.md §1). Body time is exact because physics
doesn't estimate. Only perception is coarse.

**Where wall time remains (host only):**
- the pacing loop that turns the dial into ticks per wall second;
- measuring dilation (§4.5);
- the thinking lane's wall timeouts on the model calls it executes. **A failed call retries (`inference_placement.md` §2.6), and past a host ceiling the thought
  ends as a logged `thought_failed`** (§4.4). A timeout never silently "frees a worker" and never fails a thought on
  its own (BF2-8, TB2-B3);
- network timeouts, meters, log flushing.

None of these values crosses `AgentPort` **[now]**. The agent step path (`engine.adapters.agents` minus one named
host-only module for timeouts) is a second sealed set under the core's banned list and AST scan, and the tripwire
runs on the agent lane's thread too (DR-S10, `boundaries.md` §3).

**Today's violation, for the record** (maxim_time_audit.md; counts settled by the Executor on `main`, X-3):
- about 880 host-clock reads in about 215 files on the older `main` the time audit read (on 7084f561: 608
  `time.time()`, 145 `time.monotonic()`, 20 `datetime.now`; §12.2); 36 `uuid4` calls, 27 global-`random` calls and 36
  `default_factory=time.time` stamps in 19 files;
- substrate cadences on the wall: `llm_submit_interval` 0.5 s, the Default Network at 30 Hz, the `ReactionBus`
  refractory 0.5 s; and wall-clock staleness that drops thoughts whatever the world says: `LLMWorker(stale_threshold_s
  =5.0)`, `_STALE_PROPOSAL_AGE_S = 35.0`, the orchestrator's 15, 30 and 60 s (world_v2 BF-5.4);
- the prompt carries the exact host date and time (`agents/prompt_builder.py:229`, `:1122-1124`, and `:159`'s
  identity section), and
  `context_pool.py:468, :493` stamps every recent observation `[HH:MM:SS]` in host local time, which reaches the
  planning prompt (`agent_loop.py:2979`) (X-2).

The hippocampus de-duplication's builtin `hash()` is **not** a determinism break: the dict is in memory, never
persisted, and read in insertion order. Its 30 s **wall** window is the break (X-4).

Every real-Maxim run is an OPEN divergence until tier A (§12.2).

## 2. The body: substrate in world time

### 2.1 Every process is Δt-invariant **[now for Overdrive's side; after A for Maxim's]**

- **Rule:** every body process advances by closed-form updates in world `dt`: decay is `x *= exp(-k·dt)`, never
  `x -= k·x·dt`; linear drift is `x += r·dt`, clamped. This is the agent's version of the resolution rule
  (neuroscience.md §8.2).
- **Δt invariance keeps the outcome class; fixed schedules keep the bits (DR-S1).** `dt_ticks` passed to
  `AgentPort.step` is a pure function of the actor's rate divisor and phase, never of lag. A host that catches up by
  passing a larger `dt` keeps the outcome class and loses bit identity, so it never does.
- **Threshold crossings are scheduled, not sampled (DR-S1).** At each step the process computes its next crossing in
  closed form and schedules a wake-up at that tick. Anything that changes its rates (an intent, a percept)
  reschedules. The crossing time is floored once to integer microseconds from the step-start state, never carried as
  a float. This is part 1's "reconstruct, decide at the point, integrate" applied to the body.
- **Discrete percept events accumulate** as an event list since the last step, so a coarse-rate process never misses a
  flash that lived one tick (DR-S1).
- **The step-size invariance test:** each process over one world hour at step sizes of 1, 2, 5, 10 and 50 ticks.
  - Continuous state agrees within a **relative 1e-9** (closed form measured 1.25e-12; Euler 6.8e-4; X-11).
  - Discrete events land on the same tick, gated with an outcome margin as `world_model.md` §3 requires of binary
    outcomes.
  - The planted Euler update goes in an **exponential** process with `k·dt_max` ≥ 1e-3; in a linear process Euler is
    exact and the plant can't go red (X-11).
  - Maxim's half has no owner in tier A yet: no exit test there varies the world step size. That is a new upstream
    ask (§8.2).
- **Coupled drives** integrate the source's crossing in closed form before the coupled drive's step; a naive
  per-step multiplier fails the test at 50-tick steps (BF2-1).
- **Multi-rate is allowed; thinning is not.** A process may run at an integer divisor of the tick with a per-actor
  phase. When the host can't keep up, the world dilates; it never lowers an NPC's substrate rate to keep pace.

### 2.2 Drives: homeostatic and entropic

Maxim has the split in `embodiment/sem.py`:

| Spec | Behaviour | Examples | Relief |
|---|---|---|---|
| `HomeostaticDriveSpec` | pulled back toward `set_point` at `drift_rate` | temperature, pressure | the body, once the force is removed |
| `EntropicDriveSpec` | drifts away at `drift_rate`; only an action resets it | hunger, thirst, stamina | eating, drinking, resting |

- **`drift_rate` means per world second.** Today it reads host elapsed time with no reset across a pause and no cap
  (`body.py:293-298`), so a paused NPC gets hungry. The additive path is OD-C1 (#1361 S4 plans `Embodiment.advance(dt)`,
  absent at 1.3.5), plus a docstring and test stating the unit. A rename to carry the unit follows
  Maxim's alias-plus-`DeprecationWarning` precedent (MP-B3), not a breaking batch. **[after A]**
- **Overdrive never models a drive twice.** A drive the world simulates (skin temperature from part 1's heat field)
  is world-owned and pushed through `world_set_axis` (§7.2). A Maxim `self_effect` applies only to drives the world
  doesn't simulate, each listed as an ANALOG divergence.

### 2.3 Mental fatigue, stamina and sleep pressure (OA5; BF2-1, BF2-9)

- **Mental fatigue is a drive that rises with deliberation load** (entropic, `drift_direction: up`), recovered by rest
  and sleep. It is `[engineering]`: *consistent with* accumulation accounts of cognitive fatigue (Wiehler et al. 2022,
  *verified*: about 40 people, 6.25 h of work, lateral-PFC glutamate up; opportunity-cost accounts, Kurzban et al.
  2013, *to verify*), not a measured biological variable.
- **Per-kind load weights** live in `data/agents/fatigue.yaml`, tagged `[engineering]`: effortful control (planning,
  holding back, careful recall) weighs more than a familiar reply. Load is modelled world time in P1, P1c and Pn
  (§4.2) × the kind's weight, never late or real time.
- **There is no reserve that drains.** That is the strength (resource) model of self-control, which failed
  replication (Hagger et al. 2016, *verified*: 23 labs, N = 2,141, d = 0.04 [−0.07, 0.15]; Vohs et al. 2021, *to
  verify*). The name "cognitive reserve" is also taken (Stern 2002: a long-term trait), so it is dropped.
- **Stamina stays a separate drive** (`base_humanoid.yaml` declares `stamina`, physical, relieved by `rest`; Maxim has
  no `fatigue` drive today). An optional, marked cross-coupling may join them later (Marcora et al. 2009, *to
  verify*: mental fatigue cut time to exhaustion).
- **Sleep pressure** follows Process S: it rises with time awake (τ ≈ 18.2 h) and clears in sleep (τ ≈ 4.2 h) (Daan,
  Beersma & Borbély 1984, *verified* by the reviewer). Mental fatigue **feeds it through a small, marked
  `[engineering]` load term** (OA5, O4), on use-dependent sleep evidence (Huber et al. 2004; Porkka-Heiskanen et al.
  1997; both *to verify*).
- **What fatigue does** (both candidates for OD-X2, §10): the NPC **deliberates less often** and picks cheaper,
  more immediate options, handing more to the substrate (the Wiehler effect); and its onsets get **slower and more
  variable** with time on task (vigilance decrement; Boksem et al. 2005, *to verify*).
- **Maxim can't express this additively through `coupled_to`.** `CouplingSpec` is `{sensor, below, multiplier}`, a
  step on drift, and load-driven accumulation is graded. The additive path is a drive advanced by an internal writer
  (the thought gate), as `world_set_axis` is for the world. Graded coupling is a new upstream ask (§8.2). **[after A;
  effects earned by OD-X2]**

### 2.4 Sleep is gating, not a slower substrate (BF2-5)

- A sleeping brain gates sensory input and raises arousal thresholds, while salient stimuli still get through (one's
  own name, a cry; Oswald et al. 1960 and Portas et al. 2000, *to verify*).
- **Model:** per-channel arousal thresholds by sleep stage in `data/`, a salient-stimulus bypass, and the wake path's
  detection at the full rate. Drive drift during sleep may step rarely, since it is closed-form.
- A sleeping NPC doesn't deliberate, so the "sleep" fast-forward preset still scales. That is a **performance
  property, labelled `[engineering]`**, not biology. How fast an NPC wakes in a fire is set by thresholds, never by a
  step rate chosen for speed.

## 3. Perceived time: coarse, by scale

### 3.1 The rule, and its tests

**No time field reaches cognition.** Agent-facing percepts, receipts, memory text and prompts carry no tick, receipt
or deliver time, deadline, dial, dilation, host date, host time zone or wall time. A receipt is matched by an opaque
id, and a delay is felt only by when the receipt arrives.

- **Who enforces it.** The adapter strips what *it* builds **[now]**. Maxim builds the prompt, so the adapter can't
  strip the prompt: that waits for tier A's prompt-time and `context_pool` rows, and for Overdrive declaring **no
  calendar** to Maxim (BF2-7, X-2). **[after A]**
- **`SensorReading.timestamp` is body machinery,** stamped from the injected clock (OD-C2), never rendered into a
  prompt verbatim. It is the schema test's one named exemption (X-12).
- **In-world clocks are percepts, not oracles.** A wall clock, a phone, a newsfeed or the sky is an object in the
  world, perceived through B-13's channels (§7).
- **The tests (X-12, DR-S6):**
  - **Schema test:** no agent-facing field is named as a time (a name rule), with the exemption list in the test; plus
    a **value-level** check on every metadata key the membrane emits, since a free dict can hide `apply_tick`.
  - **Prompt test:** render the same prompt in two processes with `TZ` set 13 h apart (`time.tzset()`), and assert
    byte-identical output; and no host path, file name, user or host name appears (TB2-B1). Regex for clock strings
    misses `%I:%M %p` and `[HH:MM:SS]`.
  - **Dial-invisibility test:** the test double, in its spawned worker behind the channel (§6.6), driven through the
    host's thinking lane with a seeded **wall-delay schedule** (some segments early, some late at each dial) and an
    injected fake wall clock (no sleeps). Percepts, receipts, kinds and the worker's agent-state digest must be
    bit-identical at 1× and 20×. The double's `think` folds its step count and staleness verdict into its output.
    - **Negative control:** the same run under `latency_policy: abandon` must differ between dials.
    - **Plant:** `if dial > 10: skip hold` must go red.
  - **Against real Maxim:** the prompt and dial-invisibility tests run as `xfail(strict=True)` red gates until tier A
    ships the prompt-time, `context_pool`, calendar and stepping rows. Only the test-double variants are green
    **[now]**.

### 3.2 The senses, scale by scale

Numbers from neuroscience.md §3 and §8.4; "approx." there is *to verify* here.

| Scale | What the NPC perceives | Mechanism | Lands |
|---|---|---|---|
| under ~10 ms | nothing as time; fine timing arrives as a feature (sound direction) | the world converts it before the percept | [Phase 4], with sound |
| ~10–40 ms | events within ~30 ms are simultaneous, order unknown (central order threshold ~20–40 ms) | an order-threshold window on event percepts | [earned] |
| ~40–100 ms | one perceptual moment: events within ~100 ms bind | the integration window | [earned] |
| 0.1–3 s | a "now"; reaction 150–250 ms simple, 300–600 ms choice | P0 reaction latency (§4.2) | [now] as data; [earned] as state-dependent |
| seconds to minutes | prospective intervals with scalar noise, CV ~0.1–0.2, biased by arousal (sign a tunable) | an interval sense; Maxim's Weber machinery (`math/ips.py`, 0.15) may be reused | [earned], OD-X2 |
| minutes to hours | retrospective duration from the density of salient events, tens of % off and content-biased (Ornstein 1969; Block & Zakay 1997, *to verify*) | counting salient changes, **extrapolated upward** from Roseboom et al. 2019, whose clips were 1–64 s (*verified*, BF2-4) | [earned] |
| time of day | to minutes with light or a clock; without them the SCN drifts ~11 min/day (period 24.18 h, SD 0.15 h; Czeisler 1999) | an SCN oscillator entrained by world light (§3.3) | [earned], OD-X1 |
| days | a count of sleeps; in isolation off by days to weeks (Siffre) | a sleep counter feeding the date belief | [earned] |

**Until the senses are earned, a coarse interim readout, not nothing (BF2-7).** Without it an NPC has no time sense
at all, and an LLM asked "what time is it?" invents a precise answer, which is further from the owner's tenet than a
coarse bin. **[after A, `[engineering]` ANALOG]:**
- time of day in six bins, only when a light or clock percept is present;
- recency in log bins (just now, minutes, hours, days);
- listed in §12.2 and replaced by the earned estimators.

**Calendar oracles to close:** besides the SCN phase, Maxim's oscillator network has weekly, monthly and annual
scales (`docs/time.md`), and `TemporalSignature` takes them from `weekday()`, `day` and `tm_yday`
(`temporal_signature.py:66-76`). Humans have no biological clock behind those; they are social calendars learned from
cues. Overdrive declares them off (no calendar), and closes them later through perceived cues (a newsfeed, a shift
roster), not through the SCN work (BF2-7, X-9).

**Two biases are tunables, not facts:** arousal's effect on felt intervals (contested sign: Soares et al. 2016), and
"fear slows time", which is denser memory, not finer perception (Stetson et al. 2007).

**Not built:** a perceptual frame rate (alpha/theta sampling is contested: Buergers & Noppeney 2022, Brookshire
2022); a waking 90-minute cycle; felt time speeding up with age.

### 3.3 The SCN **[earned, OD-X1; OD-B8]**

- **Today:** a calendar index. Its phase comes from host local time via `datetime.fromtimestamp`, with 86,400 s
  hard-coded (`temporal_signature.py:62`); `zeitgeber_strength` is declared and never set; the oscillator advances
  one hour per observed event (`oscillator.py:193-194`). Maxim records this as "host calendar by design" (#1361 §(g)),
  amended 2026-11-24 (D-WC2): calendar text asks the perceived-time port first, and under no-calendar mode emits none.
- **Target:** a free-running period a little over 24 h, held in `data/`; entrained by a world light percept
  (half-maximum ~100 lux for a ~6.5 h exposure, Zeitzer 2000; individual sensitivity varies by an order of magnitude,
  Phillips et al. 2019, *to verify*); phase exposed only as an estimate.
- **Windowless doesn't mean drifting (BF2-13).** Room light is near the half-maximum, so NPCs entrain to whatever
  lighting schedule the arcology runs, which may not match the outer day. Bright night-shift lighting shifts people
  partly; only dim light or darkness (forced-desynchrony protocols use under ~15 lux, *to verify*) free-runs. Captives
  in the dark drift, which OD-X1's third arm tests.
- **Two recorded Maxim decisions this argues against, named (MP-S5, MP-B2):**
  - `bio_faithful_roadmap.md`'s row "entrainment inputs | ANALOG | 4 scales is the deliberate scope", where
    "revisiting requires a new argument". The argument is this section plus OD-X1.
  - #1361 §(g)'s "host calendar by design".
- **Path:** feeding the oscillator elapsed time instead of a fixed `dt=1/24` per observation changes its dynamics even
  on the host clock, so it is a bio-mechanism change: **tier B (OD-B8), not tier A** (MP-B2). Tier A only moves the
  phase's
  *source* from the host calendar to the injected clock, still an oracle (exact world phase); OD-B8 adds the entrained
  oscillator and its estimate.

### 3.4 Where the noise comes from **[now]**

- **Never the World's generator,** so a noisy sense never changes a fire's outcome.
- **Keyed by stable identity, not by order (DR-S4, Wire S3):**
  - `SeedSequence(run_seed, spawn_key=(NS_AGENT, npc_key, stream_key))`, never `spawn()`, which numbers children by
    spawn order (Overdrive's own streams; Maxim's derive by O40);
  - `npc_key` is the persisted NPC identity from the roster (stable across saves and roster edits), not the actor
    allocator's integer; it and every stream name contain no `:` (Maxim's owner: `make_agent_rng` keeps exactly
    `sha256(f"{base_seed}:{agent_id}")`, so a `:` would make it ambiguous), refused at load;
  - `stream_key` from a registry of fixed integers in `data/` (or the first 8 bytes of SHA-256 of the name), never
    `hash()`;
  - the World's generator is `spawn_key=(NS_WORLD,)` from the same run seed, so the two trees can't overlap.
- **Counter layout survives rejection sampling.** One normal draw consumes a variable number of Philox outputs, so
  `(tick, event)` goes in the high counter words, or a bit generator is built per `(tick, event)` key. Percept noise is
  keyed by `(npc, stream, tick, sensor)`, never by a running counter, so it can't depend on how often Maxim pulls a
  sensor.
- **Who owns the seed path:** the host derives the agent namespace from the log header's run seed and hands each
  stream to `simcore.adapters.agents`; the game's NPC-authoring code never touches it. Stream state that must persist
  is saved with the agent home (save v1).
- **Two kinds of stream, and one accepted cost (DET-S8, BD-13).** Overdrive's own streams (percept noise, the speed
  trait) stay keyed Philox counters as above. Maxim's internal streams are a `random.Random`
  per stream from `make_agent_rng` with a stream argument (until it exists, `agent_id` is `"npc_key:stream"`), keyed
  by `npc_key` and stream, never Maxim's ordinal, `base_seed` from this tree's run seed (O40). Each stream's state is
  saved pickle-free in the agent home. That fixes
  isolation across NPCs and streams, but **within** a stream Maxim's draws stay sequential, so a change in how often
  Maxim draws (a cadence change) shifts that stream's later draws. Accepted: §2.1's Δt test keeps bit identity only
  under fixed schedules for Maxim's streams, and paired substrate arms (§4.8) lose correlation within a stream from
  the first change in draw count. `NUMPY_RANDOM_ALLOWED` is amended for Philox for Overdrive's streams only.
- **Test:** adding an NPC, or a stream, leaves every other NPC's draws bit-identical.
- **CLAUDE.md's rule** ("one seeded `numpy.random.Generator` owned by `World`") and
  `tests/test_determinism.py::NUMPY_RANDOM_ALLOWED` (which admits `PCG64`, not `Philox`) are amended when this lands
  (BF2-15, Wire S3); `boundaries.md` §11.2 lists both.

## 4. Thought cost

### 4.1 The problem, and the decision

LLM latency is the machine's, in wall seconds. If thoughts cost no modelled time, a 3 s thought is 0.75 world
seconds at 0.25× and 60 at 20×, and competence depends on the dial and the GPU: the same class of bug as
rig-dependent physics (lesson 1).

**Decision (O4):** a thought costs **modelled world time, by phase.** An early result is held until its time; a late
one dilates the world in wall time, reported by cause. The NPC lives through exactly the modelled time on its
substrate. This needs the host to own every LLM call, which the request/reply cut gives it: `think` returns each model request
as a value and the host executes it (§6.1). **[after A]** with real Maxim, **[now]** with the test double.

**Two channels the cost model doesn't remove, stated (BF2-8):**
- **Model capability.** The placement table decides each function's model (`inference_placement.md`), so a bigger GPU
  or a cloud model gives cleverer NPCs at every dial. It can't be modelled away. It is the agent analogue of a rig
  profile: each reply records its placement, and the Known gaps record that **the outcome class is not promised
  across model profiles.**
- **The kind may depend on the NPC's state and context, never on host load or the dial.** Test: the same scene at
  1× and 20× with the test double at varied wall latencies gives the same kinds.

### 4.2 The phases

A thought is a sequence of segments, each landing at a modelled world time. **Every segment's world time is computed
by the host from the cost model, never parsed from model output** (TB2-S5). Times are integer world microseconds,
applied at tick boundaries in canonical order (§9).

| Phase | Who produces it | World-time cost | Basis |
|---|---|---|---|
| **P0 reaction** | the substrate, no LLM | a reaction latency from `data/`: ~150–250 ms simple, ~300–600 ms choice | reaction-time norms (neuroscience.md §3.1); backchannels, gaze and fillers live here (§5) |
| **P1 gap / onset** | the LLM, modelled | **in conversation:** `D_gap(turn_type)` from the end of the other speaker's turn, mode ~200 ms with a right-skewed tail; **otherwise:** `D_onset(kind)` for a choice or plan, ~0.6–2 s (*to verify*) | Stivers et al. 2009 (*verified*: mode 0–200 ms; language means ~7–470 ms; polar answers); Kendrick & Torreira 2015 (*verified*: gaps ≥ ~700 ms mark dispreferred replies); Torreira, Bögels & Levinson 2015 (*verified*: in-breath answers ~576 ms modal) |
| **P2 speech** | the LLM's stream, timed by the body | each syllable stamped at speech rate (§5.3) | conversational English ~150–190 wpm, ~4–6 syllables/s (*to verify*) |
| **P1c deliberation cycle** | the LLM, when the first proposal isn't ready to act (PFC) | a modelled cycle cost per cycle, no speech; at most `max_cycles` (Maxim: 2, or 3 with a percept source) and capped in `thought_budget.yaml` | `runtime/loop_request.py:738` at 1.3.5; `[engineering]` cost |
| **P3 act** | an action the thought chose | the action's own world time, through the pipeline | — |
| **Pn next thought** | the LLM, after a receipt (the follow-up) or a percept | another modelled onset | think → act → perceive; each step sees the world's actual response |

- **Production latency is hidden, not added (BF2-2).** Levinson & Torreira 2015 (*verified*): gaps are ~200 ms while
  producing even one word takes over 600 ms, so responders plan **during** the incoming turn and launch on turn-final
  cues. The LLM's real latency is absorbed by dilation, and by starting the thought early (§4.5).
- **Landing may depend on content, deterministically (BF2-2).** Under the dilate policy the host holds the world at
  the segment's earliest landing (`T + D_min`) until the result exists, reads its content class (a refusal, a hard
  answer), then sets the landing from it (later, with an "um" or an in-breath in the gap). That is still a pure
  function of the run, independent of the dial. Only the abandon policy can't do it.
- **Kinds (OA1, TB2-S5).** The kind comes from the closed vocabulary of `data/agents/timing.yaml`'s keys (for example
  `polar_answer`, `open_reply`, `dispreferred`, `choice`, `plan`), chosen by the agent's policy **before** the call,
  frozen in the request and logged. A result never changes it. A host-only settings table may scale each kind's cost
  (a multiplier, or a "conversation pace" preset: natural, brisk, snappy); it is labelled a game-feel knob, logged as
  a control record (§4.7), and pinned to the defaults in experiments.
- **Deliberation cycles are content-dependent delay (O9).** Whether the model asks for another cycle depends on its
  output, so each cycle may only make speech land later, is capped, and counts against the session's dilation budget.
- **`next_actions` chains** (one reply committing later actions with no further model call, `llm_worker.py:1366-1369` at 1.3.5)
  are validated step by step, each when it dispatches, never once at proposal time.
- **Speech length is not part of a deadline.** Speaking is an action that takes world time in proportion to its
  length, like walking.
- **Calibration:** the hybrid draft's latency sweep sets `D_onset` for non-conversational kinds. It is calibration,
  so it can't earn anything (MP-S9).

### 4.3 Interruption and barge-in **[interfaces now; behaviour after A and Maxim's interruptibility work]**

- **`cancel_on`** lists the world events that end a thought in flight: pain above a threshold, a salient percept,
  being spoken to, being addressed by name. Cancellation is decided at a tick and logged (kind `thought_cancelled`,
  `boundaries.md` §6.1). Cancellation sources are world events only, rate-limited per source, so a guest can't cancel
  every NPC's thought by talking repeatedly (TB2-S7).
- **Speech is interruptible mid-stream.**
  - The stop is a P0 reaction (overlaps resolve within a syllable or two; Schegloff 2000, *to verify*), not an
    instant drop (BF2-11).
  - **Memory records what was actually said**, the delivered prefix the `cancelled` reply carries (§6.6); the
    receipt is `sem_stimuli.md` §6.2's and carries no text.
  - **The unsaid remainder is dropped** (TB3-S5: unvalidated model text never reaches cognition), so BF2-11's "as I
    was saying…" is lost: a §12.2 divergence (DB-S7) until OD-A25's streaming validates the remainder.
- **A cancelled thought's late result** is dropped and logged as cancelled.
- **Maxim's side** builds on its own plans instead of duplicating them: `sem_interruptibility.md` (HA-O12, which says
  nothing can cancel a running action today), and Maxim's own plans for cancellable deliberation; roadmap Phase 3
  retired its own C9 in their favour.
  Both are under M89 ("no `src/` before the 1.4.0 cut" for the hybrid family).

### 4.4 Late thoughts **[now with the test double; after A with real Maxim]**

**Policy by context (O11, O11a):** live play **holds the floor** and keeps real time; experiments, the lockstep
reference and unattended runs **dilate**. Floor-holding needs Maxim's turn-taking substrate (OD-H5), so until it lands
the Phase 4 interim policy is O16's: **dilate in single-player**, shown on the three-handed clock, since only that
player pays for the slower world; **silent late landing in co-op**, where dilation's cost would fall on other players.
Late replies there land as a new turn, logged and tier 3, with lateness metered per machine. Under **dilate** the host
doesn't step past a segment's modelled time until it has arrived. This is the wall-time hold that two earlier reviews rejected (lanes concurrency BLOCKER 3, world_v2 DLP-B2) when built
without their fixes. It is built with them (Arch B2):
- **The wait is a state of the simulation lane** on its one multiplexed inbox, which carries `stop` and lane-crash
  messages. `stop` ends the wait at once and joins every thread.
- **The host's thinking lane executes request values.** `think` returns a `Pending(request)`; the lane runs it and
  the host resumes `think` with the reply. `Simulation.step` never calls a model.
- **Dispatch is by deadline,** not by priority then age, so the host never waits on a request queued behind
  later-due ones.
- **No-deadlock invariant, by construction:** no worker is ever held by an agent. An agent with an outstanding
  request is a value holding a `Pending`; a worker is held only by a model call in flight, and the host's wait set
  counts only those. Test: one worker, two NPCs, a thought due after a queued one.
- **Liveness:** under every policy, a thought past its liveness ceiling, counted from enqueue (`inference_placement.md` §2.5), ends as `thought_failed(reason=timeout)`, a
  logged record, so the world always moves again; the run is flagged tier 3 (TB2-B3, DR-S11).
- **Machine-decided failures** (an LLM error, refusal, out-of-memory) are cached as `inference_placement.md` §2.6 and
  §4.2 say, and flag the run tier 3 (DR-S11).
- **Early replies are held by the host,** text included and saved with its header (`inference_placement.md` §4.2), and `think` resumes only at the segment's modelled landing tick (§6.6). The
  continuation's host-owned header lives in the host and its agent-owned body agent-side, saved with the agent home
  (save v1), never in the world log, which holds only the intents they produce and the host records (world_v2 DLP S-1).
- **A floor:** the loader requires `D(kind) ≥ D_min(kind) > 0`. Zero is allowed only in a named reference arm of a
  pre-registered experiment ("lockstep reference") (world_v2 BF-5.1).
- **`latency_policy: abandon`** is the explicit alternative for runs that value wall pace (a long unattended
  fast-forward). It is a host-only **control record**, logged when it changes, not only a header field (DR-S11,
  TB2-S7). Abandon runs are tier 3.
- **In flight, the NPC is a statue until Maxim's reflex layer exists.** The DN is camera-only, `ReflexRegistry` is
  keyword-on-text, and drives keep drifting. The world doesn't wait, but the NPC effectively does. The meter
  "in-flight ticks with no substrate action" lands with the lanes, and this stays OPEN until the hybrid line's
  substrate exists (world_v2 BF-5.2).
- **Floor-holding in live play (O11a) [after OD-H5]:** a content-free filler, then an account ("let me think") whose
  onset is a parameter in 600–1000 ms (`[engineering]`: our 600–700 ms, Maxim's ~1 s), then a yield after about 1 s of
  silence following the last filler or account (`[engineering]` after an account), each threshold a per-world
  parameter in world time, with §4.7's cap on floor-holding acts per turn and its total hold ceiling. The **first** filler is chosen from the modelled predicted delay (Clark & Fox Tree 2002, *verified*: *uh*
  announces a minor delay, *um* a major one), ideally from a metacognitive feeling-of-knowing signal (Smith & Clark
  1993, *verified* in BD-3), never from hardware. What follows may track real lateness: logged, tier 3, and counted
  by a **lateness meter** (gaps caused by lateness, per machine), because listeners hear long gaps as reluctance (BD-4; Roberts et al. 2006). A
  yield never feeds fatigue, credit or learning. Under dilate, BF2-10 still holds: no filler from a stalled stream.

### 4.5 Latency and throughput, honestly (DR-B5)

Under dilate, **latency binds first:** while a thought is pending,
the world can't pass `T + D` until the result arrives, so with wall latency L above `D / dial` it runs at most `D / L`,
however many workers exist. Over a world interval:

`effective dial ≈ 1 / ( f · L/D + (1 − f) / dial_max )`, and never above the throughput bound,

where f is the fraction of world time covered by at least one pending window. Each model call pays L again: up to
`max_cycles` PFC cycles before the first speech, and one more L for every follow-up after a receipt. An action can't
act on a partial stream, so it pays the full latency.

Recomputed with the documents' own numbers (D = 1 s, L = 3 s, dial_max = 20):

| Scene | Latency bound |
|---|---|
| One NPC talking to the player | **about 0.33×, below real time,** while it deliberates |
| The same, through 3 PFC cycles before speaking (the default maximum; the ratio leaves out P1c's modelled cycle cost, which §4.2 adds to D, so it is a lower bound on the wait) | **about 0.11× under dilate;** under floor-holding a ~9 s wall wait, past any yield ceiling, so the NPC yields and answers as a new turn |
| Ten idle NPCs, 2 thoughts per world minute each | about 6.7× |
| Hosted, 16 parallel, 2 s, 20 NPCs, 2 per world minute | about 1× |
| Everyone asleep | physics-bound, ~20× |

**What this means for players:** any deliberation slower than its modelled onset puts the world below 1×, including
for other players in co-op. The levers, in order of size:
1. **Start the thought during the other speaker's turn,** on streamed speech, as people do. The player's utterance is
   the NPC's lead time. **Typed text arrives all at once and gives no lead;** streamed voice input does.
2. **Small, fast prompts for the first word** of a reply, and a faster model for speech turns than for plans.
3. **Streaming the first token** (unavailable until OD-A25; O50) for P2 speech, so the gap closes on time-to-first-token, not on the whole reply.
4. P0 carries the gap with gaze and backchannels. That changes the feel, not the arithmetic.

**Meters (B5 rows, DR-S9):** wall latency to first token and to the complete reply, per placement and function; PFC cycles per
thought; follow-ups per triggering input; effective dial by cause; under floor-holding, the lateness meter (§4.4).

### 4.6 Coupling to the body: mental fatigue and sleep pressure, not hunger **[after A; effects earned by OD-X2]**

- **Biology:** the brain uses ~20 W at rest, and task-evoked increases are under ~5% of baseline (Raichle & Gusnard
  2002, *to verify*). So thought charged to calories would be unfaithful, and **hunger is not coupled** (small studies
  of mental work and later food intake, Chaput & Tremblay 2007, *to verify*, aren't strong enough to change that).
- **The loop:** load (world time in P1 and Pn × the kind's weight) raises mental fatigue (§2.3). Mental fatigue feeds
  sleep pressure through the marked load term. Rest and sleep recover it. Once OD-X2 earns them, fatigue makes the NPC
  deliberate less often and its onsets slower and more variable.
- **Never from `LLMEnergyTracker`.** It counts tokens and wall latency, the machine's costs: an NPC would tire faster
  on a slower GPU.
- **The Phase 5 energy and homeostasis plan** gets three limits on the same drive machinery: body energy, the heat
  budget (what Overdrive spends) and mental fatigue.

### 4.7 Thought budgets and authority (TB2-B3, TB2-S5, TB2-S7)

- **A thought budget in `data/agents/thought_budget.yaml`,** under the gate contract (`boundaries.md` §5.4): PFC
  cycles per thought; `parallel_actions` per reply (also as a grammar `maxItems`, the advisor's pattern); `next_actions`
  chain length; **follow-up chain length per triggering input**, keyed by the input's id, so an injected prompt that
  makes every reply request one more action can't monopolise an NPC tick after tick, **and** per NPC per world
  minute, so thoughts without a speech trigger (percepts, idle) are budgeted too, and a new message doesn't reset the
  window; tokens per model call (passed as the generation limit and enforced again as a stream cut-off **before**
  buffering); held-buffer bytes; memory writes and their bytes; continuation-body and agent-home bytes, checked
  before the host stores them and at save (ATR-S10); floor-holding acts per turn and the total hold in world time
  (DB-S6); `cancel_on` length; a ceiling on `D` per kind; the
  liveness ceiling per kind (`inference_placement.md` §2.5); and the host's per-park wall ceiling (this document's §6.6). Under
  floor-holding, holds are rate-limited per triggering speaker, so one guest can't keep an NPC permanently mid-hold.
- **Exceeding any cap ends the thought** as `thought_failed(reason=budget)`, logged, keeping the spoken prefix as an
  interruption does.
- **Authority:**
  - only the host changes the dial, `latency_policy` and the pace table; dilation is never a lever a guest can
    request;
  - thought requests come from the agent lane only; percepts may trigger them, rate-limited per speaker;
  - cancellation comes from world events only, rate-limited per source.
- **Rejection tests** for each cap, and a liveness test: a model that never returns, under dilate, still lets the world
  advance after the ceiling.

### 4.8 Reproducing runs with real thoughts **[after A, and after the agent barrier]**

The response cache (canonical request, occurrences, entries, the three modes, pairing, saves and branches) and the
rerun manifest's inference items are owned by `inference_placement.md` §4.2–§4.3.

## 5. Conversation in hybrid mode

### 5.1 The split, and whose line it is (OA3)

| Behaviour | Produced by | Why |
|---|---|---|
| Turn-taking: gaze, nods, backchannels, fillers, accounts, yielding the floor, starting to answer | Maxim's substrate, P0 (OD-H5) | gaps of ~200 ms (Stivers 2009, *verified*) are faster than content can be planned, so people plan in overlap and signal with fast routines |
| Content: what to say and do | the LLM, P1 onward | deliberation |
| Speaking it | the body, at speech rate, interruptible | speech is an action |
| Being interrupted | the substrate first (stop, look), then the LLM | barge-in (§4.3) |

- **Overdrive builds no repertoire of its own** (OA3). A game-side repertoire would be a second substrate competing
  with Maxim's, the workaround the push-back rule forbids. Phase 1 lays only the interfaces: segment kinds, the
  `speak` kind, backchannel and filler intents in the vocabulary, and the timing fields.
- **Build on Maxim's hybrid plans, not beside them.** `hybrid_arbitration.md` (Maxim `origin/main`; HA-O1–O16,
  decided 2026-11-11 and -12): a third `aut_mode` ("arbitrated"), the substrate acting by default after a hold *h*
  with asymmetric pre-emption under a safety floor (HA-O2, HA-O16), one shared NAc with credit per chooser (HA-O8).
  Its family (`idle_dmn_coordinator.md`, `learned_hold_window.md`, `foreign_advice_layer.md`,
  `sem_interruptibility.md`) is under **M89: no `src/` before the 1.4.0 cut.** Phase 4's conversation timeline is
  bound to that, and the owner accepted the coupling (OA3).
- **Floor-holding is proposed to Maxim as a fifth hybrid split-out plan (OD-H5),** not inside
  `learned_hold_window` (Maxim's answer; BD-1). It reuses §A.1b's held slot, but not its conflict-scaled hold or
  HA-1's claim, because addressed speech is the case Maxim's own plan calls degenerate for the arbiter (BD-2). It
  enters as `[engineering]` with its evidence cited: response planning starts in the middle of the other speaker's
  turn (EEG, Bögels et al. 2015) and a planning network is active in conversation (intracranial, Castellucci et al.
  2022), so "not a neural mechanism" is too strong (BD-9). Any claim needs a pre-registration on a measurable outcome
  (gap distribution, overlap rate, repair rate). It is a paper plan in the 1.5 line, so Phase 4 lives without it for a
  long time.
- **No claims, structurally (BD-6).** Fillers and accounts come from a closed vocabulary with an empty proposition
  field; the speaker never stores them as utterances and never credits them. A listener stores the hesitation as a
  feature of the speech percept (§6.6's coarse category and a filler-present flag), not as words.
- **The speed trait (O12) scales the modelled onset, never the yield threshold** (BD-5). A filler-propensity trait is
  a candidate (Bortfeld et al. 2001, *to verify*).
- **A late answer after a yield returns to the earlier sequence** ("about what you asked…"), a new turn, not a
  conversation-analytic misplacement (BD-8).
- **Partner barge-in needs a social cancel source.** `sem_interruptibility.md` covers cancels from the LLM or a
  danger; a partner interrupting a filler has no cancel path today (BD-10). Part of OD-H5.
- **Overdrive supplies:** the body (gaze, nodding, posture as affordances), the test scenes, and measurements for the
  hybrid line's pre-registered experiments.
- **Starting to think before the other speaker finishes** is proposed to the hybrid line as an experiment: it is the
  largest latency lever (§4.5) and it is bio-faithful (Levinson & Torreira 2015).
- **A push-back the plans reveal:** `learned_hold_window.md` uses "the observed LLM latency" in its waiting cost. In
  an embedded world that makes the hold depend on the player's hardware and the dial, the bug §4.1 removes. The ask:
  embedders supply the modelled latency (§8.2).

### 5.2 Speech as a world input (TB2-S1, TB2-S2, DR-S8, Wire S5)

- **A `speak` kind** (`boundaries.md` §6.1): any actor; an NPC only through a thought, a player only through a
  protocol message. It carries the text, through §6.6's guest-text gate and a per-session rate limit at stage 1,
  validated per chunk (over the held reply until OD-A25) before it reaches any player (Arch 2.6).
- **Memory provenance (TBR-8; O14):** every memory formed from speech records the speaker (§6.6), so a prompt-injected
  memory can be traced to a guest and purged.
- **It is logged:** replay must reproduce who heard what and which thoughts it cancelled. That is the one exception to
  "LLM text stays out of the log", and its privacy cost is `boundaries.md` §6.2's (bug reports redact `speak` text).
- **Its receipt** is `sem_stimuli.md` §6.2's, carrying no text; what was said is the delivered prefix (§6.6).
- **What another NPC hears is an arrival** (Phase 4, with sound): its worker hands the agent Maxim's
  `publish_arrival(state, text, *, source=, origin=, addressed=)` (`agents/base.py:40`; #1729, #1928; in pymaxim 1.3.6,
  so the lock moves before Phase 4; at 1.3.5 it takes `source` only). The worker builds nothing Maxim's own loop
  wouldn't: `text` the gated words; `source` the channel, `"speech"` or `"narration"`; `addressed` from the world's
  named listener (O199), never inferred (the listener's half is Maxim's, lesson 79). `origin` is a closed
  `InputSource` (`utils/input_source.py`), mapped by speaker:

  | Speaker | `origin` | Trust it grants |
  |---|---|---|
  | a player, the host's included | `UNKNOWN` | voice-gated, as Maxim binds game chat: satisfies no approval |
  | another NPC | `UNKNOWN` | the same, as Maxim binds another agent (`npc_turn`, `voice_turn_gate_1519_approach.md:219`) |
  | world narration from authored content | `SIM` | a human approver (`HUMAN_APPROVERS`); never on text that renders a guest string, which is `UNKNOWN` |

  No player is the NPC's operator, so none is `OPERATOR`. Searched Maxim (`origin/main` `c4d5e637f`) for an origin
  naming another agent: its own `UNKNOWN` binding is the answer, so no Phase 3 question is needed.
- **The client renders speech as plain text, BBCode off:** Godot's `RichTextLabel` interprets `[img]` (loading `res://`
  and `user://` paths) and `[url]`.
- **Speech timing is stamped by the server only;** client-supplied speech timing is a refused field (TB2-S6).

### 5.3 Syllable stamps (OA4; DR-S8)

- **The server stamps syllables from a model, not from audio.** A deterministic syllabifier in the engine splits each
  word; stamps come from a modelled speech rate with stress and pauses, tunable in `data/agents/speech.yaml`. The
  timeline is a pure function of the text and the NPC's state, independent of the dial and the machine.
- **Stamps never depend on stream chunking.** A word is stamped only once the following delimiter arrives (the last
  at stream end), so a provider that splits "hel" | "lo" never stamps "hel". The syllabifier is pinned and its version
  goes in the rerun manifest.
- **The client conforms.** A text-to-speech engine's own timing varies by machine, so the client stretches audio,
  lip sync and subtitles to the server's syllable times, never the reverse. Phonemes and visemes stay client-only.
- **Caveats:** English syllabification is imperfect (hyphenation dictionaries aren't syllable dictionaries), and the
  library's licence must be checked and listed before it is committed (CLAUDE.md, Data and assets). Word stamps are the
  fallback if the library fails that check.
- Syllables are about 200–250 ms (~4–6 per second, *to verify*), about two ticks at 0.1 s, so they need the sub-tick
  stamps of §9.

### 5.4 What the player sees: the three-handed clock (OA2; Wire S7)

- **An analogue clock, no digits.** Hour and minute hands show world time of day. A **smooth-sweep second hand**
  shows the world's actual rate against real time; a faint **ghost second hand** sweeps at the requested rate, so the
  gap between them is the dilation.
- **Colour plus motion, never colour alone** (CLAUDE.md): blue for slowed, red for fast-forward, always paired with the
  sweep speed.
- **Aliasing:** above a tunable threshold (~60×) the second hand fades into a motion-blurred disc and the minute hand's
  sweep carries the rate.
- **The cause is shown diegetically** on the thinking NPC (a visible pause, a glance away), as a purely visual client
  effect.
- **Dilation by cause** reaches the client through a host status channel (a protocol message and a field-registry
  channel), and is log metadata the `Simulation` never reads (`boundaries.md` §6.3).
- The clock is player-facing UI only; it never reaches an NPC. Part 3 owns its layout.

## 6. The action contract, under O6

### 6.1 The embeddable agent contract (O6; Arch B3, DR-B2, Wire B3, TB2-B1, TB2-B2)

What Maxim must offer for Overdrive to run real NPCs, all **[after A]** and drafted upstream as part of tier A:

| Piece | What it is | Why |
|---|---|---|
| **Host-called `step`, `think` and `settle`** (O39) | Overdrive's port and Maxim's function, in §6.6's one signature; `settle` the only writer, applying the host-gated writes (Maxim's cand. A6) and the credit through the agent bus; the continuation split into a host-owned header and an opaque agent-owned body (§6.6); nothing runs on its own thread | the host owns time and order; generate vs apply (OD-A15, OD-A18). Maxim has no inner tool loop (a tool result waits for the next model call, `runtime/loop_execute.py:272-281` at 1.3.5), so `think` waits only on model calls, up to 3 PFC cycles by default (`runtime/loop_request.py:738`; `llm.deliberation_max_cycles` overrides it, so the host's cap governs) |
| **The request/reply cut** | the request is a value (`inference_placement.md` §2.1, §4.2), cut at `LLMRouter._complete_text` (`router.py:1067` at 1.3.5), the function's envelope feeding the `PromptBudgeter`; the reply is `complete(text)`, with reserved `cancelled(prefix)` and `truncated(prefix, reason)` variants that bypass the parse-failure template; speech is a top-level field emitted first | the lane sits above the backends and no router is built; the host holds, stamps, cancels and caches (Arch 2.1, 2.5, 2.6) |
| **The deliberation continuation** | a frozen, versioned, pickle-free value, split by owner (§6.6) | `step` runs while a thought is out, so resume decides staleness against the current agent (Arch 2.2, 2.3) |
| **World tools vs cognition tools** *(proposed; not adopted)* | cognition tools go through follow-ups like world tools until Maxim's C1 experiment decides an inner loop (§6.6) | a recall through a follow-up costs a full L (Arch 1.2, Arch S3) |
| **A closed tool roster** | the membrane's affordances plus reviewed cognition tools, sealed with the advisor's patterns (`ToolPolicy`, the `Effect` ceiling) | the default registry holds file tools and `BashTool` (`runtime/bootstrap.py:133-138` at 1.3.5); internet tools join only under the launch cap (`:256-277`); player speech is in the prompt |
| **`AgentHome`** | one per-agent object routing every store, over `AgentFactory`'s `persistence_dir` | the core stores are per agent (`runtime/agent_factory.py:1083-1090`); ten families are still global, and the ConceptExtractor thread starts at construction (`runtime/bio_stack.py:656-660`) |
| **No pickle on the load path** (OD-I3) | fixed in 1.3.5 (#1685: `np.load(allow_pickle=False)`, `similarity/semantic.py:682`) | the embedding store is still one global file (`memory_hub.py:246`), an `AgentHome` family |
| **The clock seam, split in two** | OD-A2 and OD-A3: the machinery clock, and the **perceived-time port** the host supplies; the tests are §6.6's | 1.3.5 ships the types (`time/agent_time.py`: `MachineryClock`, `PerceivedTime`, `NoCalendar`) with no production caller; host-clock swapping alone would hand cognition exact world time (BD-12) |
| **Keyed substreams** (O40) | OD-A7 (§3.4) | `seed_all` reseeds the process (BD-13) |
| **The leak closure** (OD-A17) | side doors folded into dispatch (OD-A18) | prefetch reads files under the working directory on every input (`loop_controller.py:1101-1104` at 1.3.5), past every tool rule (TBR-3, TBR-7) |
| **World-time staleness** | every staleness and deadline on the machinery clock | §1's wall thresholds drop thoughts whatever the world says |
| **Credit at settle** | OD-A18; robots settle right after dispatch | the cerebellum trains on sensors read during the call (`embodiment/tool_bridge.py:864-891`); dopamine's window is 0.3–2 s (Yagishita et al. 2014, *verified* in BD-19); NAc's traces decay ×0.9 **per loop tick** (`decisions/nac.py:3707`), so this depends on #1361 S3a and S3b (OD-A1, §6.6) |
| **Valence per D53** | the adapter always self-reports: `neutral` when the measured effect is nil or unverifiable, drive deltas through `measured_drive_transitions` | absent a report, mechanical success books POSITIVE (`runtime/tool_dispatch.py:332-366`); a strike that changed nothing would teach "striking steel doors works" (BF2-3) |
| **The robot path drives the same `think`** | a thin driver; the robot keeps `_complete_text_abandonable` | one deliberation path (Arch 2.4), gated by OD-EA14 and OD-EA15 |
| **Consolidation, its own bounded host call** (Maxim's owner, 2026-11-19) | world time decides when (the NPC's sleep, §2.4); deterministic units bound the compute; the wall clock only as a logged, typed abort; `save()` separate | 1.3.5's `MaximHandle.rest()` (`console/handle.py:743`) consolidates without ending the session but isn't bounded by deterministic units; `stop` (`:790`) takes a `Deadline` |

**Front gate: what Maxim already has, which tier A must build on, not beside (MP-B1):** `AgentFactory` and its
`persistence_dir`; the advisor's patterns, not the advisor itself (it is a quarantine with one hard-coded tool, no
injected backend and a process-wide offline latch); `ExperienceClockDriver` and
its stepped-world declaration (#1361 S2, Q8; #1361 "adds no clock"); `seeding.py::make_agent_rng`; `_StepClock` and
`LockstepTime`, which already patch `time` for lockstep runs; `tool_failure_credit.md` (#1200, TF1–TF3) and the D53
NEUTRAL tier, which propose and settle amend; `ENTITY_FORMAT_VERSION`; `sem_interruptibility.md`.

### 6.2 What Overdrive builds now **[now: the agent line, cut in parts by `reviews/agents_audit/audit.md` §3, O228]**

- **`AgentPort`: `step`, `think` and `settle`, all called by the host (O39), in §6.6's signature and codec.**
- **`StepOutput`, `Pending`, `Reply` (with `cancelled(prefix)` and `truncated`), `ThoughtOutput`, receipts and thought
  requests** as frozen, versioned types with golden fixtures; the continuation as an opaque, versioned blob in the
  agent home, with a save/load round trip.
- **The host thinking lane** that executes request values by deadline, with the response cache, cancel as a reply,
  the wall ceiling ending a thought as `thought_failed`, and the follow-up-chain budget.
- **Speech validation and syllable stamping** over the held reply at its landing tick (streamed after OD-A25).
- **`data/agents/` timing, speech, fatigue and thought-budget files,** each loaded through a gate.
- **The scripted test double:** an agent that implements `AgentPort` from a script and runs through the real
  thinking lane, barrier and log. It is a real state machine, so the hard cases are exercised: multi-cycle PFC
  deliberation, follow-ups after receipts, `next_actions` chains, partial and cancelled replies, and stale thoughts.
  It may script fillers as fixed outputs for interface tests only, and the tests say so (OA3). Every [now] test in this part runs
  against it. It is a test double, never shipped as an NPC, and the tests say so.
- **Real Maxim** behind `simcore.adapters.agents` is a **strict red gate** (`xfail(strict=True)`) until tier A ships,
  with the reason naming the missing piece. The lane never uses Maxim's router; its backends are the transports (O46, `inference_placement.md`).
- **The membrane's synchronous path.** Today `StructureModulator.execute` applies the act within the call. After the
  boundaries split it calls the applier synchronously with no log, under a TEMPORARY marker scheduled for
  `phase1/agents` (Arch S5), whose part 8 replaces it: `execute` only parses, checks the
  bound actor and appends the intent to the stepping agent's outbox, returning a pending, `neutral` result.

### 6.3 The agent lane and the barrier (Arch B1, DR-B1)

- **One worker process per real agent (O13).** Each real Maxim agent runs in its own fresh interpreter, never forked
  (§6.6's `Popen`; the offline latch refuses `fork` and `forkserver`), with prefetch off. Model calls stay host-side, in inference
  gateways (O47; `inference_gateway.md` §2). The process boundary contains the leak paths Maxim hasn't closed yet:
  they reach an empty directory and a refused socket, not the host (TBR-5). The channel, the environment, the codec
  and failure handling are §6.6's.
- **One owner per agent.** Its `step`, `think`, `settle`, `consolidate` and any push into its body run serialised in its worker.
  With generate vs apply nothing writes agent state from anywhere else.
- **The barrier.** The host steps tick T+1 only when every agent is **parked**: returned from `step`, `think` or
  `settle` (an agent with an outstanding request is parked, holding a `Pending`). Released work (a reply at its time,
  a receipt) runs to its next park before the tick advances, in canonical order (§9).
- **Agent isolation.** The worker process gives it by construction for real agents. Tier A still proves it inside
  one process (OD-EA6: one agent's digest is the same alone, alongside another, reversed and concurrent; DR-S5),
  because Maxim's own simulation hosts several agents in one process.
- **Meters (B5):** park and release per NPC per tick, a channel round trip (§6.6 gives its cost, budget and levers), and **memory per worker** (both measured before Phase 4 commits to O13), adapter
  push and strip, thinking-lane overhead.

### 6.4 Propose, receipt, settle (Wire S12, Arch S13, X-6)

- **The engine's contract:** an intent produces one receipt, `sem_stimuli.md` §6.2's for the agent and
  `tile_and_client.md` §3.3's `intent_result` on the wire.
- **Each receipt is credited exactly once,** through `settle` (stale: `sem_stimuli.md` §6.2). A test asserts it. Under
  O6 there is no second path (`execute`'s return) to double-book, once Maxim folds its parallel and agent-fallback
  dispatch into the same split (tracked exceptions at 1.3.5: `execute_parallel_actions`, `tool_dispatch.py:784`;
  `book_agent_fallback_failure`, `:1419`; TBR-6).
- **Every minted pid settles exactly once (Maxim's review of v5; OD-EA16).** Each invocation pid an agent mints
  comes back in exactly one terminal receipt, executed or a typed refusal; no receipt arrives without a minted pid;
  a refusal receipt is the pid's outcome, not a physical event, and a refusal's pid never appears in a GL3.B2 row
  (Maxim's review of v6). The host's refusals, deferrals past a budget and
  drops all end in a typed refusal receipt carrying the pid, so none is orphaned; a dead worker's in-flight pids get
  `agent_down` receipts (O44; `sem_stimuli.md` §6.2).
- **Settle feeds NAc's existing eligibility traces,** not a second credit path. Dispatch/settle is an engineering
  refactor behind a bit-identical state-digest parity guard, with robots settling right after dispatch; delayed settle
  happens only when a host chooses it (O15a). A delay sweep that measures credit accuracy must include intervening
  actions, or the measurement is trivial (BD-19).
- **Slow effects.** Ignite's effect arrives over many physics steps. Credit at a single settle frame learns "ignite
  barely changes temperature". Until tool-level settle can carry a horizon (OD-A16), slow-effect credit is an **OPEN
  divergence; a red gate will hold it once the agent PR lands one.** The sensors used for credit are restricted to those the affordance declares it
  affects, so an entity dominated by an ongoing process (a crate in a fire) doesn't train the cerebellum on the
  world's drift (BF2-3).
- **The credit path never reads instruments.** Per-actor binding gives each NPC perceiver-relative sensors, so B-13
  and credit agree (Arch S13).
- **Stale is context, never credit** (lesson 9). At 1.3.5 Maxim books a modulator's `success=False` as NEGATIVE, while
  its gate refusals book nothing (`_learning_nac`, `tool_dispatch.py:629-636`, #1315). The refusal-kind key (OD-A16)
  must be **promoted** through the bridge, because `embodiment/tool_bridge.py:580-582` drops `result.metadata` on
  failure and `tool_dispatch.py:622-623` books NEGATIVE before any valence is read; the same holds for any settle key
  (X-6). v1 sends no stale refusal and withholds its credit (`sem_stimuli.md` §6.2), so stale's divergence is closed
  for v1; the promotion is still needed for `call_error`, `wrong_target`, and a later `stale` kind.
- **A malformed call is a cognitive error, not a tool failure** (lesson 7).

### 6.5 Per-actor binding and identity (TB2-S8, MP-S12, Arch S3)

- Each NPC gets its own entity and modulator, bound to its actor; `name` and `full_path` stay identical across actors,
  since the cerebellum and NAc key on them (lesson 10).
- **The adapter refuses a call whose modulator's bound actor isn't the agent it is stepping.** Test: two NPCs and a
  deliberately shared entity go red without the check.
- **The NPC builder's capabilities** are `sem_stimuli.md` §6.1's: its `BoundFrame` source and outbox, never `World`.
- **Maxim-side:** an acting-entity context reaches `execute` only **opt-in**, declared by the modulator (for example a
  class attribute `accepts_actor = False` that the bridge checks). Injecting a new key into every modulator's
  `params` would make strict modulators, Overdrive's included, refuse every call after an upgrade (MP-S12).

### 6.6 The contract's edges (v3.1, folded at v3.5 with `reviews/npcs_v3_1/`)

v3 named the mechanisms; the npcs_v3 review found where their edges weren't pinned, and the v3.1 delta
(`reviews/npcs_v3_1/`) where the pins failed. This section pins them; where it and an earlier section differ, it wins.

**The worker channel is a registered gate (Exec B1, TB3-B1, Arch S4, S7; `boundaries.md` §5.3, §5.4)** **[now]**
- **The process:** `subprocess.Popen([sys.executable, "-s", "-P", "-m", <worker entry>], env=<allowlist>,
  cwd=<agent home>, stdin=DEVNULL, stdout=DEVNULL, stderr=<a bounded file in the agent home>, close_fds=True,
  pass_fds=(<child end>,))` over a `socket.socketpair()`; the host closes its copy of the child end at once and reaps
  with `wait()` (ATR-N1). Never `-I`: it implies `-E`, which ignores `PYTHONHASHSEED` (ATR-B1); `-s -P` keeps the
  agent home, which the model can write, off `sys.path`. Never `multiprocessing`: its `Connection.recv()` unpickles.
  The scans ban `multiprocessing`, `pickle`, `marshal` and `shelve` in `simcore.host` and `simcore.adapters`.
- **The environment is an allowlist, not a scrub:** only named variables pass: `PYTHONHASHSEED` (pinned per log
  lineage and recorded in the header, so a restore keeps it; DB-S4), `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
  `MKL_NUM_THREADS` = 1, a minimal `PATH`, and `HOME`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`, `XDG_DATA_HOME`, `TMPDIR`
  and `HF_HOME`, each set under the agent home, since an unset `HOME` falls back to the real one (ATR-B2). No keys, no
  `MAXIM_*`. The worker sets its own `RLIMIT_AS`, `RLIMIT_NOFILE` and `RLIMIT_FSIZE` before importing Maxim (ATR-S10),
  and engages the offline latch after the channel opens.
- **The codec:** length-prefixed frames, each one closed-schema JSON object through the strict decoder
  (`boundaries.md` §9.1), sized before allocation, carrying `codec_version` (1), `kind` and `actor_id`. The kinds and
  their whole field sets (no later part adds a field; each kind bumps `codec_version` to change):

<!-- contract: codec.kinds: load hello step step_output resume pending thought_output settle consolidate save purge shutdown ack error | not: -->
| Kind | Direction | Fields |
|---|---|---|
| `load` | to worker, first on every spawn | `npc_key`, `session_id` (sim_core §14), the function envelopes, `registry_digest`, `bindings_digest`, `snapshot` (the agent-home snapshot's digest, or null for a fresh agent) |
| `hello` | to host, the reply to `load` (ATR-N2) | `pymaxim`, the roster seal's digest, `hash_flag` and `hash_probe` (`sys.flags.hash_randomization` and the hash of a fixed string, refused unless they match a reference child's), `threads` (the baseline name multiset, `sem_stimuli.md` §4.4) |
| `step` | to worker | `now_tick`, `dt_ticks`, `frame`: the actor's own `BoundFrame` (`sem_stimuli.md` §4.2), never the published world (ATR-S9) |
| `step_output` | to host | `intents` (each `boundaries.md` §6.2's record less the ticks the host stamps, with its `pid`), `speak`, `requests` (thought requests), `writes`, `checks` (below) |
| `resume` | to worker | `thought_id`, `reply`: null to start a thought, else `complete(text)`, `cancelled(prefix)` or `truncated(prefix, reason)` (ATR-N2, Exec N4) |
| `pending` | to host | `thought_id`, `request` (`inference_placement.md` §2.1's canonical request), `checks` |
| `thought_output` | to host | `thought_id`, `outcome` (`done` or `abandoned`), `speech`, `intents`, `writes`, `retrievals`, `checks` |
| `settle` | to worker | `receipts` (`sem_stimuli.md` §6.2), `writes` (gated, in canonical order) |
| `consolidate` | to worker | `units` (its deterministic bound, §6.1) |
| `save` | to worker | none: the worker snapshots its home atomically (write, then rename) |
| `purge` | to worker | `source_actor`, `source_session` (ATR-S6) |
| `shutdown` | to worker | none |
| `ack` | to host | `of` (the kind acknowledged); for `save`, `snapshot` and `body` (the continuation bodies' bytes, within their budget); for `purge`, `purged` (the record ids removed); `checks` |
| `error` | to host | `code`, from the codec's closed vocabulary |

- **The pid** is Maxim's frozen `PhysicalEventId` (`agent_id`, `session_id`, `seq`; join form
  `"{agent_id}:{session_id}:{seq}"`, `docs/plans/autonomic_layer.md:325-335` at Maxim `c4d5e637f`), sent in join form or
  null. No Maxim release mints one yet (`EventSequencer` is G17's), so real Maxim sends null; the double mints one
  (§6.4). A non-null pid whose `agent_id` isn't the channel's `npc_key`, whose `session_id` isn't the host's, or whose
  `seq` doesn't rise is refused; the host copies it, never mints it. Each receipt and frame event an intent causes
  carries it as `caused_by` (`sem_stimuli.md` §4.2, §6.2).
- **`checks`** carries what the host can't see inside the worker: the thread names at the park (ATR-S5), a count of
  calls per model door (ATR-S4, below), and the value-check bites (`sem_stimuli.md` §4.4).
- **One actor per channel,** bound at spawn: every frame's `actor_id` must equal it.
- **Everything from the worker is untrusted input.** Stage 1 (`simcore.core.intents`, the guest-text gate, the
  memory-write gate) runs **in the host** on decoded values; an `Entity` target arrives as a stable id and is
  re-checked there (`boundaries.md` §5.4). The continuation body is bytes the host stores and returns, never decodes.
- **A protocol violation ends the agent; a refused value doesn't (ATR-S3).** Framing, an unknown kind, field or
  version, the wrong actor, an oversize frame, a pid that fails the check above or a reply contradicting the host
  header end it (`agent_failed(protocol)`). A value a well-formed frame carries and stage 1 refuses (an intent, a
  line the guest-text gate refuses, a write over budget or for another NPC) gets its refusal receipt or
  `thought_failed(reason=validation)`, and the agent lives, so no guest can switch an NPC off by talking to it.
- **Tests [now]:** golden rejection frames for every refusal; a planted pickle frame refused unread; a frame from the
  wrong actor refused; the double runs behind this channel in a spawned worker, so every [now] determinism test
  exercises the shipped path (DET-S3).
<!-- contract: agent_failed.reasons: hung crashed protocol build | not: `agent_failed(npc, reason)` agent_ready data/agents/thought_budget.yaml sem_stimuli.md agent_down save load -->
- **A hung or dead worker never freezes the world (Arch S6, TB3-S10, DET-S4).** A worker that doesn't park within
  its ceiling (per message kind, so a large `save` or `load` isn't `hung`; `data/agents/thought_budget.yaml`), exits,
  or commits a protocol violation is killed. The host logs `agent_failed(npc, reason)`, treats the NPC as parked and
  inert (its body halts, `sem_stimuli.md` §4.5; tissue goes on), cancels its intents not yet applied and its
  thinking-lane requests, each pid settling as `agent_down`, and flags the run tier 3. The closed reasons are `hung`,
  `crashed`, `protocol` (a byte budget breached included) and `build` (a refused worker build or binding table,
  `sem_stimuli.md` §3.2, §4.5). Restarting from the last snapshot (never the live, possibly torn home; ATR-S8) is a
  host control record that opens a new log segment (O45); `agent_ready` is logged when the worker is ready and at
  each restart.
- **The worker is a container, not a sandbox (TB3-S6).** It runs as the user and can read what the user can, the
  per-install HMAC key that guards agent homes included, so it could forge a home a later load trusts (ATR-N7). It
  contains Maxim's default paths (working directory, home, environment, keys, outbound network); a hostile process
  needs an OS sandbox (O30; roadmap Phase 4): with guests present, real NPCs need one, and on a platform without one
  guest sessions with real NPCs are refused.
- **The host never latches itself (TBR-4, TB3-S7):** it refuses to start with `MAXIM_OFFLINE` set. Who imports
  `maxim` is `boundaries.md` §8.1's; after the split, a test asserts `maxim` is absent from the host's `sys.modules`.
- **Its cost (Exec S4):** a round trip per park, 0.2–0.8 wall seconds per second at 20 NPCs × 200 ticks × 50–200 µs,
  budgeted in B5; only agents due this tick (§2.1) get one. Inlining agents would undo O13 (Arch N1).

**Who writes, and who owns the continuation (Arch B1, B2, S1)**
- **The port, in one signature (Exec N7, Arch N3, DET-N1).** `step(now_tick, dt_ticks, frame) -> StepOutput`;
  `think(thought_id, reply | None) -> Pending(request) | ThoughtOutput`; `settle(receipts, writes) -> ack` (O39), in
  integer ticks. Maxim's embedded function is `step(agent, world_dt_us, frame)`; the adapter converts through §9.
- **`settle` is the only writer, host-called (O39).** Memory writes, retrieval strengthening and any other store change
  leave `step` and `think` as values; the host gates them (own memory only, provenance, budget), orders them (§9) and
  passes them to `settle`, which publishes through Maxim's agent bus (cand. A6). A write inside the worker that isn't a
  value (a background thread, a strengthening on a model door) is shown by `checks` and an agent-home digest across
  `step` and `resume` in tests (ATR-S5); OD-A12's thread and OD-A18's census gate removing the real-Maxim red gate.
- **The continuation is split by owner.** The **host-owned header** never leaves the host: thought id and kind, the
  triggering input id, the budget counters, the PFC cycle index and `max_cycles`, `basis_seq` (O38), each segment's
  landing tick, cancel status, the delivered prefix, the requests not yet landed and any `held_reply`, saved in the
  save's host header (`inference_placement.md` §4.2; O230). The **agent-owned body** (partial proposal, transcript,
  enrichment, loop locals) stays in the worker and reaches the host only as `ack.body` for saving. The host enforces
  budgets from its header; a reply that contradicts it, or a `ThoughtOutput.speech` that isn't the delivered speech
  (host-delivered speech is authoritative; ATR-S2), is a protocol violation.
- **The lifecycle:** a request (from `StepOutput` or a follow-up) is stamped by the host with its kind's deadline and
  landing ticks (outside the cache key; DET-N2) → the call runs in the thinking lane → the host holds the reply → at
  the landing tick the host sends `resume` → another `Pending` (counted) or a `ThoughtOutput` → its intents, speech
  and writes pass their gates → intents apply → receipts → `settle` → any follow-up is a new request under the same
  triggering input's budget.
- **Staleness is Maxim's hybrid §A.1b.5 (O38).** A reply is stale only when a non-self-caused event on a tracked right
  arrives after `basis_seq`, the agent's afferent high-water seq (`thalamic_relay.md` §5.5, `preempted_since`): the
  header holds a copy, never computes it; LLM-proposal staleness waits on GL3.B7. Tracked rights are declared
  preemption rights (TR6; today only `nociceptive_fast`'s). **The embedded efference copy:** attribution (GL3.B2's pid
  join, §5.2) needs every receipt and frame event an intent causes to carry its pid (above). B2's dispatch draws it
  from the agent's `EventSequencer` inside the worker; the executor's `invocation_id` (`uuid4`) is never the pid. On a
  stale reply the agent returns a re-plan `Pending` (counted) or `ThoughtOutput(abandoned)`.

**Determinism at the edges (DET-B1 to B3, S1, S2, S5 to S7)**
- **`resume` comes only at the segment's landing tick,** never on arrival; replies are held whole until OD-A25
  streams them, so the landing tick is the resume tick (DB-S1). Late under dilate, it lands where the world waited;
  under floor-holding, at the tick logged as `reply_landed(thought, tick)`. Test: with the double folding its step
  count into `think` (§3.1), a plant that resumes on arrival goes red at 1× against 20× (Exec B2, DB-B3).
- **`cancelled(prefix)` and `truncated(prefix)` carry the delivered speech** (reasons: `inference_placement.md`
  §2.6): the validated syllables stamped before the cancel tick plus the P0 stop latency (§4.3; DB-N3). Tokens beyond
  them never reach cognition (TB3-S5). A chunk the guest-text gate refuses ends the reply as
  `truncated(prefix, reason=validation)` (Arch N6).
- **The planted-render guard plants in the machinery clock** (an unusual instant, TZ pinned, in raw, clock and date
  forms). End to end, an **offset-only** test: runs whose machinery clocks differ by an offset render byte-identical
  prompts; offset and scale only at render level, on a frozen store with the perceived-time port stubbed (DB-S3). A
  planted pair 5 ms apart must render unordered.
- **Floor-holding events are host records:** `floor_event(npc, filler | account | yield, tick, cause = modelled |
  lateness)`. A rerun feeds `floor_event` and `reply_landed` instead of re-deciding them, so a floor-holding session
  reruns at tier 2 (DB-S2, DET-S1; `boundaries.md` §6.3).
- **Cache repeats are numbered** by `inference_placement.md` §4.2's occurrence rule (DET-S2).
- **Resume equivalence:** saving and loading an agent mid-thought, then continuing, gives the same digest as a
  continuous run; tested with the double [now] and a strict red gate against real Maxim (DET-S5, DB-S4).
- **Lateness reaches listeners as what they hear (DB-S5, option (a)).** A listener perceives the speech that happened,
  accounts and late turns included; the gap itself reaches it only as a coarse category from the perceived-time port.
  So lateness enters other NPCs' memories through words: a Known gap, metered by the lateness meter (§4.4), cured only
  by latency. Fatigue load counts modelled durations only (DET-S7).
- **One derivation for Maxim's agent randomness (Exec S3, DET-N4; O40)** is §3.4's.
- **Replay ids and the step thread (O43, O45):** `session_id` and the segment are the log's (`sim_core.md` §14); O44's
  floor stays only as a host test that no new pid equals a logged one; the sequencer's high-water seq is saved in the
  agent home (save v1). Maxim scopes determinism to single-threaded loop paths (`thalamic_relay.md` §5.5), so one
  worker steps one agent on one thread.
- **The machinery clock's zero (DET-N5):** OD-I1 shipped in 1.3.5 (#1684), leaving one residual, `memory/base.py:31`'s
  `timestamp or datetime.utcnow()`, so world µs still map onto Maxim's seconds with a fixed nonzero offset until it goes.

**The model has more doors than `think` (Arch S2, ATR-S4)**
- `AdaptivePlanner(llm=...)` (`runtime/bootstrap.py:624`), the `ToolPainBridge` reflection (`bridges/tool_pain_bridge.py:814`,
  its error swallowed) and `FearAgent(fear_llm)` (`agents/fear_agent.py:311`) call a model outside `think`. **The worker
  holds no backend:** each model slot holds a refusing sentinel that counts its calls by door, reported in `checks`
  and logged as `model_door_refused(npc, door)`, since a swallowed refusal or a `None` slot shows nothing from outside;
  at each park no backend module is in `sys.modules`. Each door becomes a request through the cut or is off; the
  silently different planning until then is a §12.2 divergence. OD-A17 names them.
- **Cognition tools inside `think` would be an inner tool loop** (Maxim's cand. C1). Until an experiment decides it,
  they go through follow-ups; if adopted, each resolution is a counted cycle with a modelled cost.

**Parse failures and guest text (TB3-S1, S3, S4, N4)**
- **Any parse failure ends the thought as `thought_failed(reason=parse)`.** The parse-failure template echoes the
  guest's words (`agents/llm_fallback.py::generate_llm_fallback`, `:265`, templates `:294-303` at 1.3.5; after #1691 a
  fallback books no credit, but still echoes), so the embedded path never reaches it. OD-A17 says so.
- **One gate for guest text, `simcore.core.text.player_text`** (`boundaries.md` §5.3's row: decode, then NFC, then the
  cap, ATR-N3), for `speak` and every guest string that can reach a prompt. The log keeps the text it returned, and no
  reader re-checks it: replay reads stage 1's canonical params, so the interpreter's Unicode tables judge only live
  input, and the header's environment records `unicodedata.unidata_version`.

**Memory provenance (O14 gate 5; TB3-S2, ATR-S6)**
- Every memory write carries the set of actors whose words it derives from, each with its session id and the host's
  index (TBR-8); a derived write carries the union of its sources'. The worker reports the set, so the host computes a
  **lower bound** per thought (the triggering input, the percepts sent for it, the traces it reports reactivating, from
  a host-side provenance index), and a claimed set below it is a protocol violation. `purge(source_actor,
  source_session)` removes every record whose set holds it from the agent's stores and continuation bodies; the
  response cache, saves and the log are purged by the host (redaction records, `boundaries.md` §6.1). Exit test: a
  guest's line, relayed by a second NPC and extracted into a concept, leaves no trace. Types in `phase1/agents`,
  behaviour in Phase 4.

**Receipts** are `sem_stimuli.md` §6.2's, which supersedes v3.1's full and projected receipts; every thought budget
is §4.7's (TB3-S9).

**Biology at the edges (BF3-1 to BF3-6, BF3-8)**
- **Credit's real dependency (BF3-1).** NAc's eligibility traces decay by ×0.9 **per loop tick**
  (`decisions/nac.py:3707`, from `_NAC_PER_TICK_DECAYS`, `runtime/agent_loop.py:730-762` at 1.3.5), and NAc normalises
  credit, so a lone trace is credited fully at any step rate. The step-rate effects are how credit is shared among
  traces and when a trace expires into the temporal-anchor fallback, which reads the host clock (`nac.py:3625-3640`,
  `:3715`). Dispatch/settle (OD-A18) depends on #1361 S3a and S3b (OD-A1); the anchor's calendar read is OD-A20,
  declined (§12.2). Its exit test credits several traces at two divisors and checks their shares match.
- **The settle horizon (BF3-2):** dopamine's 0.3–2 s window supports immediate credit only; a horizon for slow effects
  (OD-A16) is `[engineering]`, through NAc's 300 s causal-link buffer, not the traces.
- **At the design's own latency, live replies yield (BF3-4).** With L = 3 s every live reply passes the yield, so O11a's
  yield is the common path. **Known gap:** players hear lateness as reluctance (Roberts et al. 2006, listeners rating
  recordings, *verified* in BD-4; players are an extrapolation); the fix is latency (§4.5).
- **P1c counts (BF3-5):** a deliberation cycle's modelled duration × its kind's weight enters mental-fatigue load,
  and the speed trait (O12) scales P1c's modelled cost as it scales decision onsets.
- **Retrieval strengthening survives a host-called `think` (BF3-6):** a recall returns a `retrieval` write (the trace
  ids reactivated) stamped at the cycle's modelled time and applied at `settle`, which drops and counts one whose
  trace was pruned meanwhile; the agent, not the host, checks the ids (DB-N4).

**Fairness and naming (BF3-9 to BF3-13)**
- Clark & Fox Tree 2002's *uh*/*um* signalling is contested on acoustics (O'Connell & Kowal 2005, *to verify*), and it
  picks the first filler, so the choice is a parameter. Kendrick & Torreira 2015 is a production statistic; the
  perception claim is Roberts et al. 2006. A per-NPC filler-propensity trait joins §12.1 item 5. "PFC deliberation" is
  Maxim's ANALOG label, not a prefrontal claim of ours.
- Tests with the double: a filler-only turn adds no utterance record and no credit event while the listener's percept
  carries the hesitation category (BD-6); the settle path stamps the chooser and excludes yields (BD-19).

## 7. Perception

### 7.1 B-13: percepts through physical channels; instruments are devices (BF2-6)

- **A percept, an instrument and today's region sensors** are `boundaries.md` §4.4's. A thermometer reads its own
  temperature where it is.
- **Today's omniscient region sensors** (a crate's interior maximum, to anyone, anywhere): their interior maximum also
  grows with resolution; it becomes a surface temperature over an area in metres (world_v2 NIT-2).
- **Each world sensor declares how it reaches a perceiver** (N9, perceivability: world_v2 BF-2): its receptor, or the
  device it needs.
- **This shrinks our own Maxim ask.** With instruments as world objects, Maxim may need nothing beyond the existing
  `modality:` on a visual percept, and "using one" is a world fact (in hand, in sight). OD-C8 is re-checked
  against that before it is filed.

### 7.2 The push path **[Phase 4; per-part sensors after C8]**

- Maxim bodies perceive by push; the push path and `world_set_axis` are `sem_stimuli.md` §4.4's.
- Every body sensor the world simulates is world-owned, so an NPC is never burned twice.

### 7.3 Which frame a pull reads (Wire S6)

- **An agent reads only its own `BoundFrame`,** the one its last `step` carried (`sem_stimuli.md` §4.2, which owns
  its lifetime and supersedes v3's per-agent pinned world frame); an intent's `observed_tick` is that frame's tick.
- **Leaks removed:** `extra={"cell_size_m": dx}` on every reading and `metadata["cell_size_m"]` on the entity are
  dropped (`boundaries.md` §4.4).

### 7.4 The receptor-first rule **[now, as a review rule]**

- Every sense names its human receptor or drive, or it is an instrument (lesson 5). An NPC feels rising CO₂ as air
  hunger, never "low O₂".
- **"Every hazard has a cue before harm" is a game-design rule, not biology** (BF2-14). Humans have no receptor for
  carbon monoxide, nitrogen asphyxia or ionising radiation. A cueless hazard is allowed only together with an in-world
  instrument (a CO alarm).

## 8. SEM refinement

### 8.1 Items, by roadmap Phase 3's ids

The additive-first policy under CC3 is roadmap Phase 3's ("Ids") (MP-B3, X-5). Ids are roadmap Phase 3's
`OD-` ids (the Phase 3 fold renumbered them; its "Was" column maps the old A, B, C and SEM S-ids).

| Roadmap | Here |
|---|---|
| OD-I1 | §1 |
| OD-I2 | §6 |
| OD-I3 | §6.1 |
| OD-A1–OD-A9 | §1, §3.1 |
| OD-A10–OD-A12, OD-A14, OD-A15, OD-A17, OD-A18 (OD-A13 moved to OD-I3; OD-A19 withdrawn) | §6.1 |
| OD-A16 | §6.4 |
| OD-B8 | §3.3 |
| OD-B9, OD-B10 | §3.2 |
| OD-B12 | §2.3, §4.6 |
| OD-B13 | §3.2 |
| OD-C1 | §2.2 |
| OD-C2 | §3.1 |
| OD-C3 | §6 |
| OD-C4 | §6.5 |
| OD-C5 | §6.4 |
| OD-C6 | §6 |
| OD-C7 | `boundaries.md` §5.1 |
| OD-C8 | §7.1 |
| OD-C9 | §6 |
| OD-C10 | §7.2 |
| OD-H1–OD-H3, OD-H5 | §5.1 |

Each row's content and path are the roadmap's; "Here" is the section that uses it.

### 8.2 Upstream asks this fold reveals

Most are now roadmap Phase 3 rows (the Phase 3 fold added them); the rest are for that fold to place.

| Ask | Roadmap |
|---|---|
| The embeddable agent contract: entry point, closed tool roster, `AgentHome`, the request/reply cut, the stepped `think`, the leak closure, dispatch/settle | OD-A10–OD-A12, OD-A14, OD-A15, OD-A17, OD-A18 |
| `context_pool.py:468, :493` in the prompt and observation time row, with no host time zone | OD-A3 |
| A world calendar on the injected clock, or "no calendar" (X-9, BF2-7) | OD-A2, OD-B13 |
| A per-modulator valence default instead of D53's silent POSITIVE (BF2-3) | OD-A16 |
| A mental-fatigue drive; `CouplingSpec` can't carry graded load (BF2-1), arguing against the SHAPE-FROZEN rationale about `extra` (fair about `extra`, but the shape fixes coupling as binary) | OD-B12 |
| Embedder-supplied modelled latency for the learned hold window | OD-H2 |
| Deliberation started during the other speaker's turn | OD-H5 (folds in OD-H4) |
| **Keyed RNG substreams,** not sequential ones (DR-S4, BD-13) | OD-A7 |
| **Step-size-invariant decay,** with its exit test (X-11; BF3-1 makes it load-bearing, since NAc's traces decay per loop tick) | OD-A1 (#1361 S3a, S3b; OD-A19 withdrawn as a duplicate), the anchor similarity OD-A20 (declined by Maxim's owner, §12.2); exit test OD-EA12 |
| **Retrieval strengthening as a returned write** on a host-called `think` (BF3-6), arguing against the draft's read-only think as Maxim accepted it | OD-A15 |
| **World-time staleness thresholds** (`LLMWorker`'s 5 s, `_STALE_PROPOSAL_AGE_S`, the orchestrator's 15, 30 and 60 s; world_v2 BF-5.4) | not yet placed explicitly; nearest OD-A15 |

Each names the decision it argues against when drafted, and follows Maxim's process. The owner's 2026-11-16
decision to refine SEM is recorded in Maxim's `DECISIONS.md` by the plan PR, not only here (MP-S13).

## 9. The tick and sub-tick time (for `phase1/sim-clock`)

- **The question:** at `tick_us` = 100,000 (0.1 s), the fastest response is one tick. A withdrawal from a burn fits:
  the nociceptive withdrawal reflex's RIII component is above ~90 ms and RII 50–90 ms (Thorell et al. 2023,
  *verified*). The reflex below a tick is the **acoustic startle** (~30–50 ms EMG onset, *to verify*), not the
  stretch reflex v1 cited (BF2-4). Turn gaps of ~200 ms are two ticks, and syllables about two.
- **Integer microseconds end to end (DR-S2).** Agent events (percepts, crossings, intents, syllables) carry an
  integer `apply_us` within the tick; ticks are derived only at apply. Timing data stays in microseconds and is never
  converted to ticks at load.
- **The apply rule:** `apply_tick = ceil((observed_tick·tick_us + L_us) / tick_us)`, in integers; a stamp exactly on a
  boundary applies at that tick.
- **The ordering key is `boundaries.md` §6.2's.** **Player intents are stamped by the host:** `observed_tick` is the
  last frame sent to that session, and `apply_us` is 0. Client-supplied tick, sub-tick and speech-timing fields are
  refused (TB2-S6, DR-S3).
- **If reflexes need to act below a tick,** the substrate steps k times within a tick on the same frame, for reflexes
  only; the alternative is a smaller tick. Under k substeps, the injected clock advances exactly by the stepped dts,
  so drift and stamps read one time (Wire S1).
- **If neither lands,** a reflex latency below one tick is a Known gap, with numbers.
- **Lane hand-off counts inside the modelled latency:** an intent's apply time is `observed_tick + L_bio`, and a
  configuration where `L_bio` is shorter than the lane's minimum is refused.

**World config** (integers, frozen per run; from `realtime_lanes_coop.md` §2.2, whose values for the tick are
`tile_and_client.md` §6.1's T3):

| Field | Proposed | Meaning |
|---|---|---|
| `tick_us` | 100,000 | world time per tick (0.1 s) |
| `physics_every_ticks` | 5 | physics runs every 5 ticks (0.5 s) |
| `day_length_ticks` | 864,000 | 24 hours at 0.1 s per tick |
| `epoch_us` | an integer, UTC, with no time zone | the world's date and time at tick 0 |

- Time of day is `(epoch_us + tick × tick_us) mod (day_length_ticks × tick_us)`, in integers (realtime D7).
- World config lives in `data/world/` and is hashed into the log header.

## 10. Experiments (Maxim cradles, off the game ledger)

Pre-registered in Maxim's process, run as cradles with an engine-only fixture body. Game runs never go on Maxim's
ledger. Ids are Overdrive-scoped, since T1, T2, E1–E3 and B1–B4 already name Maxim's own release thresholds,
experiments and floor chain (MP-S9). Vocabulary is Maxim's: these are `[behavioral]` claims, and rows go to
`behavioral_graduation_candidates.md`.

**The harness is Maxim-owned** (docs-contracts ruling 55; moved from `boundaries.md` §8.4):
- it imports only the engine and its own Apache-2.0 fixtures (a fixture body, event pool and scene). Neither the
  engine nor the game imports it.
- **A ledger record pins** the engine SHA, the pymaxim version, the membrane and agent contract versions (including
  any interim `neutral` behaviour, which is part of the treatment), the placement digests (`inference_placement.md`
  §4.3), and the Phase 3 items present.

| Exp | Question | Arms | Kill criterion |
|---|---|---|---|
| **OD-X1** | Does perceived time of day carry behavioural weight? | exact SCN phase; the entrained oscillator with light; the same with light removed for N days; **floor arms `tabular_q` and `random`** (BF2) | if the oscillator arm can't match the exact arm on food anticipation within the margin, the exact phase stays a marked ANALOG and the gap is a Maxim finding |
| **OD-X2** | Does state-dependent timing change what is learned? | fixed latency; latency and deliberation frequency modulated by mental fatigue and circadian phase; a shuffled control with the same latencies but no link to state; floor arms | if the modulated arm doesn't beat the shuffled control by a pre-registered effect size, state dependence is game feel only (`[engineering]`) |
| hybrid latency sweep | At what world-time latency does competence collapse? | stub latency 0, 1, 3, 10, 30 world s | calibration, not a claim: it sets `D_onset` and earns nothing |

**Paired replays (DET-N3, BD-16):** a paired analysis estimates d_z, not d, and the seed stays the unit; the estimand
(a paired JZS on d_z) is pre-registered, and each pair reports its divergence tick, the first tick at which the two
arms' states differ, so a reader can see how much of the run the pairing actually covered.

Without floor arms, either experiment could reach only `PARTIAL (narrow: floor matched)` under Maxim's BF2 rule
(2026-10-10). The refractory and habituation curves are manipulation checks. Both go to `docs/experiments/` only after
a four-lens design review.

**When a game-earned result can move a Maxim claim (BD-17, Arch 4.6).** Only through a Maxim-owned harness, under a
pre-registration frozen before data, with engineering invariants (bit-identical replays, parity digests) kept apart
from behavioural claims, which stay PARTIAL until a transfer check passes on a Maxim-owned task or the robot, and with
every world-only affordance declared. The caution cuts both ways: Maxim's robot defaults never become game constants;
floor thresholds, *h* and filler timing are per-world parameters on the listener's clock.

## 11. What this supersedes

### 11.1 In `realtime_lanes_coop.md`

| There | Here |
|---|---|
| §4.1 "the simulation lane owns Simulation (and through it World and agents)"; "agents step inside the simulation lane's tick" | agents are outside `Simulation`, one owner thread each, stepped by the host behind a barrier (§6.3) |
| §4.2 `(tick, host_seq)` assigned on arrival | one canonical key in `boundaries.md` §6.2; arrival never orders (§9) |
| §4.2 request ids "assigned by the simulation lane" | thought request ids: `boundaries.md` §6.1 |
| §4.3 "applies on the first tick after it arrives" | each segment lands at its modelled time; early results are held (§4.2) |
| §4.3 thinking speed "depends on the dial … measured rather than hidden" | modelled and dial-independent; late thoughts dilate (§4.1, §4.4) |
| §4.3 abandonment by `max_age_ticks` as the default | the policy by context is §4.4's; abandon is a logged host control |
| §4.3 a stale refusal is "something it can learn from" | context, never credit; closed for v1 (§6.4) |
| §4.3 "a thought result is a pure value" | holds under O6's contract, from tier A (§6.1) |
| §4.4 tier 3 "live models aren't reproducible" | reruns reproduce after tier A and the barrier (§4.8); replays were always exact, and reproduce the world only (`boundaries.md` §6.2) |
| §9 Q1 "don't hold the world for a late thought" | held in wall time, never in world time, with DLP-B2's fixes (§4.4) |

Still standing in §4.3: one thought in flight per NPC, the meters, and the fixed-latency stub (now the test double).

### 11.2 In `world_v2.md` §6

| There | Here |
|---|---|
| "thought results and worker failures" are log inputs | a thought is never a world-log input; its intents are, and failures that end a thought are logged `thought_failed` records; results themselves are agent-side (`boundaries.md` §6.2) |
| the `Simulation` decides abandonment and cancellation | abandonment is a host policy; cancellation is decided from world events at a tick (§4.3, §4.4) |
| live results apply at `max(T + d_min, first tick after arrival)`; "the world never waits" | §4.4's latency policies, with a floor `D ≥ D_min > 0` |
| the world-time latency mode for headless cradles only | §4.4's policy by context, with DLP-B2's fixes |

### 11.3 In v2 of this part (after Maxim's answers)

v3 replaced v2's split `AgentPort`, host service protocol and `request_thought` with three host calls (§6.2, O39),
its cancellable backend with the request/reply cut (§6.1), tool-call caps with PFC cycles and follow-up chains
(§4.7), one injected clock with two (§6.1), and in-process agents with a worker per agent (§6.3).

## 12. Open questions and divergences

### 12.1 For the owner (items 1, 3, 4 and 5 answered or deferred by name in O30, 2026-11-17)

1. **Guest sessions with real-Maxim NPCs: decided (O14).** They wait for roadmap Phase 4's gates. Provenance and
   lane-decision JSONL currently write guests' words into the owner's `~/.maxim` (TBR-13), which `AgentHome` and the worker's environment allowlist close. Maxim deleted the shortcut
   (#1689). **Each gate now has a home**
   (§6.6; roadmap Phase 4, with its red gate).
2. **Local or remote LLM: decided (O18;** TB2-S9).
3. **The stale-refusal fix gates Phase 4.** Roadmap Phase 3's exit now requires OD-A16, so the first NPCs never learn
   from stale refusals (Arch S14). Confirm that ordering, since it puts the credit amendment on Phase 4's critical
   path.
4. **Bug reports and dialogue.** `speak` text is redacted from bug reports by default (§5.2). Is that the right
   default, or should the reporter choose?
5. **The speed trait's structure (O12), from `research/speed/individual_differences.md`.** Proposed:
   - **Age shifts the median, not the spread.** Decision onset slows about 0.5–0.8% per adult year, simple responses
     about half that; spread within an age doesn't shrink (*verified*: Der & Deary 2017, Woods et al. 2015).
   - **One general factor plus a residual per domain** (decision onset, speech onset):
     `m = exp(σ·(λ·z_g + √(1−λ²)·z_d))`, λ ≈ 0.75 (simple and choice RT correlate 0.59, about 0.75 corrected for
     reliability; *verified*, the λ form `[engineering]`).
   - **Turn gaps come mostly from the dialogue and the pair, not the speaker.** In the Fisher corpus the pair explains
     41.5% of a speaker's gap variance and the speaker 12.8% (*verified*: Cavalcanti & Skantze 2025). The trait gets a
     weak loading on gaps at most; no study links lab speed to conversational gaps.
   - **Filler propensity** (`[engineering]`, BD-5, BF3-11): a per-NPC trait for how often an NPC fills a pause, from
     the same keyed draw, since filler rates differ between speakers (Bortfeld et al. 2001, *verified* abstract).
   - **Optional slow tail** (`[engineering]`): real populations have a heavier slow tail than a lognormal; a small
     slow group (about 5% of NPCs, twice the sigma) would give it.
6. **Phase 4's interim live-play policy: decided (O16);** its numbers are §4.5's.
7. **Retention of guest speech agent-side (TBR-13): decided (O17, O26).**

### 12.2 Known OPEN divergences (each with a red gate when there is code)

- **Inference placement's divergences** are owned by `inference_placement.md` §6.2.
- **An interrupted NPC drops what it hadn't said** (§4.3; DB-S7), until OD-A25 validates the remainder.
- **Model doors outside `think` are refused in the worker** (§6.6; ATR-S4), so an embedded NPC plans unlike a robot
  until each door is a request through the cut (OD-A17).
- **Co-op lateness is heard (O27):** until OD-H5 and latency close it, a co-op listener hears a late NPC's whole
  silence, modelled part and host lateness together, so the host's speed reaches other NPCs' memories. Accepted as
  a known gap; the alternative was an oracle.

- Real Maxim reads the host clock on the live path (608 `time.time()`, 145 `time.monotonic()`, 20 `datetime.now`
  on 7084f561); determinism closes with tier A's machinery clock on the ~30 step-path files.
- Real Maxim's prompt carries host time, time zone and the workspace manifest. **This closes only with the
  perceived-time port and the planted-render test, not with the machinery clock** (BD-15), so landing tier A's clock
  doesn't retire the O4 gate.
- The prompt and dial-invisibility tests against real Maxim; red until tier A.
- Two clocks reach one agent (the membrane stamps world seconds, Maxim's sensors epoch seconds); closes with SEM S2
  and OD-A2.
- Memory writes are ungated LLM output until generate vs apply (OD-A18) gives the game a value to check, through the
  host's `settle` (§6.6; TB2-S3).
- Memory authority ("an NPC writes only its own memory") is OPEN until per-agent homes and pickle-free persistence
  land (TB2-B2).
- Stale refusals: closed for v1 (§6.4); OD-A16 still closes `call_error` and `wrong_target`.
- Slow-effect credit; closes with OD-A16's settle horizon.
- The NPC is a statue while a thought is in flight; closes with the hybrid line's substrate.
- Real NPCs wait for the stepped `think` (O15a); until then every agent test runs on the test double.
- LLM-bypassing replies on the core path (prefetch, and the parse-failure template, which does echo the guest's
  words; Maxim deleted the short-question shortcut, #1689); closes with OD-A17, whose parser bypass covers every reply, not only cancelled ones
  (TB3-S1), and the worker process contains them meanwhile.
- Credit depends on the tick rate, because NAc's traces decay per loop tick; closes with OD-A1 (#1361 S3a), the
  anchor fallback's age and expiry with S3b; its similarity's calendar read stays (next item).
- **Delayed credit follows the host's calendar and timezone (OD-A20, declined by Maxim's owner 2026-11-19).** NAc's
  anchor path credits a node whose trace has expired (below 0.01: 44 passes at ×0.9, 1.5–4.4 s at 10–30 Hz today,
  about 22 s of experience time after #1361 S3a) by `0.3 × similarity × activation`, counted only above 0.01
  (`decisions/nac.py:3622-3640`); the similarity compares host-calendar signatures (circadian, weekly, monthly
  `(day−1)/31`, annual). Credit is normalised, but the calendar moves more than sharing (v3.2's erratum was too
  narrow; Maxim's delta review): (a) it can drop a node below 0.01, so a receipt whose only node drops books nothing;
  (b) anchor-only nodes set at different host times split differently; (c) `TemporalSignature.from_timestamp` uses
  local time (`time/temporal_signature.py:60`), so a local midnight (similarity about 0.018 lower) or a DST change
  moves credit, and **a replay in another timezone differs** (OD-WC1). The 300 s window is wall time today
  (`nac.py:3715`), so a pause past it prunes the anchor until #1361 S3b. Anchors are session-scoped (`nac.py:875`).
  No workaround (no faked time or pinned `TZ` in production). Run at 1.3.5 with Maxim's clock frozen
  (`reviews/agents_design/od_a20_probe.md`): (a) and (c) are red; the agent line's part 5 lands the two gates
  (`checklists.md`) to re-raise OD-A20. Phase 4's replay exit carries this divergence.
- **What an NPC forgets follows the wall clock** (Maxim's delta review; stays with #1361 Q5, which keeps it as a
  stated inconsistency). `Hippocampus.sleep` scores retention on `time.time()` against `accessed_at`
  (`memory/hippocampus_consolidation.py:117`). On the default access-based strategy (score `0.5 × (1 − age/7 d) +
  0.2 × min(1, accesses/5) + 0.3 × min(1, edges/20)`, removed below 0.3), a memory accessed once with no edges is
  removed once its access is more than 3.36 wall days before the pass; with 20 edges it is never removed. So a
  paused week erases such memories, and a replay paced unlike the live run forgets differently. No workaround.
  Recorded from the code and arithmetic, not a run; a strict red gate will carry it once the agent PR lands it.
- Model calls outside `think` (`AdaptivePlanner`, the `ToolPainBridge` reflection, `FearAgent`); they fail closed in
  the worker, which holds no backend, and close with OD-A17.
- Maxim has no turn-taking substrate (gaze, backchannels, fillers, floor-holding); closes with OD-H5 if Maxim takes it
  (OA3, revised).
- The SCN phase is an oracle (host calendar today, exact world phase after tier A); closes with OD-B8 if OD-X1 earns it.
- Weekly, monthly and annual phases are calendar oracles; Overdrive declares them off.
- The coarse interim time readout is an `[engineering]` ANALOG until the senses are earned.
- Region sensors are omniscient; they are test and lab instruments only, until B-13's perceiver half (Phase 4).
- Outcome class is not promised across model profiles (§4.1).

### 12.3 Source inconsistencies

- v1's §12.3 note that `boundaries.md` §9.3 still carried two wrong asks was stale at 4f7a754 and is removed.
- The counts are settled (X-3), and both sides now agree: on Maxim `main`, 36 `uuid4` code lines in 24 files, 27
  global-`random` calls, 36 `default_factory=time.time` stamps in 19 files (plus one `time.monotonic` at
  `tools/registry.py:146`). The roadmap's "39 global `random`" had no basis. The count of `MAXIM_*` names read depends
  on the search pattern (122–213); "far more than 50" is what holds.
- The skeptic's brief drew perceived-time noise from "the world RNG"; the per-NPC streams of §3.4 supersede it.

## Review records

This document's fold tables are kept with their reviews: `reviews/foundations_v1/fold_npcs_and_sem.md`, `reviews/world_v2/fold_npcs_and_sem.md`, `reviews/npcs_v3/fold.md`.
