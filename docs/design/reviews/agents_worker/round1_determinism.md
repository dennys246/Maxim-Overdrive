# Round 1: Determinism and replay

Branch `phase1/agents-worker` at a970b28e, read from the export `<export>` (one commit) and `branch.diff`. Lens:
Determinism and replay (`docs/code_review.md`). Interpreter `<venv>/bin/python`, numpy 2.5.5; `import simcore`
resolves to the export. The export has no `spikes/` (the sealed set is left out), so
`test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism` fails on `MUST_SCAN_SPIKES` before any
mutation. For the mutation runs below, that one assertion was disabled in a local commit of the export only. Every
mutation was appended to the named file, run with `PYTHONDONTWRITEBYTECODE=1`, and restored with `git checkout .`.

## What holds (proved by mutation)

| Plant | Scan (`test_determinism.py -k "hidden_sources or step_path or philox"`) | `lint-imports` |
|---|---|---|
| none (baseline) | 9 passed | 15 kept |
| `import time; time.monotonic()` in `streams.py` | red | `agents-step-path-sealed` BROKEN |
| `hash('x')` in `streams.py` | red | kept (the scan alone holds it) |
| `import random; random.random()` in `streams.py` | red | BROKEN |
| `from ...agents.clock import HOST_CLOCK` in `streams.py` | green | `agents-step-path-has-no-clock` BROKEN |
| `np.random.Philox(1)` in `core/world.py` (numpy imported) | red | kept |
| `from numpy.random import Philox as P; P(1)` in `host/sessions.py` | red (the `numpy.random` import rule) | kept |
| `np.random.Philox(1)` / `np.random.SFC64(1)` in `host/sessions.py` | red | kept |
| `import time; time.monotonic()` in `host/sessions.py` | red | kept |
| `AGENT_NAMESPACE = 0` (equal to the World's) | `test_agents_worker_streams.py` red | n/a |
| `npc_word` little-endian, UTF-16, or bytes 8 to 16 | `test_agents_worker_streams.py` red | n/a |

So the identity keying holds: there is no `spawn()` counter, a stream's key comes from the data file, and the NPC
word is the first 8 bytes of SHA-256, not `hash()`. The Philox allowance is confined to its two sites. The worker's
`PYTHONHASHSEED` derivation (`agent_channel.py::hash_seed`) matches its one owner, `boundaries.md` §6.3, and it is
never 0. Its range is 1 to 4294967295, which is inside CPython's accepted 0 to 2³²−1. `agent_channel.md` §3 links to
§6.3 instead of restating it. The rows that stayed green are the findings below.

## Findings

### DR-S1 SHOULD-FIX: an unseeded Philox at the one site allowed to name it passes every check

- **Where:** `tests/test_determinism.py::SEEDED_CONSTRUCTORS` (with `NUMPY_RANDOM_ALLOWED` and `PHILOX_SITES`)
- **Defect:** `Philox` was added to `NUMPY_RANDOM_ALLOWED`, whose comment reads "seeded construction only". It was not
  added to `SEEDED_CONSTRUCTORS`, the set `_call_findings` uses to refuse a constructor called with no arguments. Inside
  `PHILOX_SITES`, `_philox_findings` returns nothing, so nothing checks that construction there is seeded.
- **Failure scenario:** a later edit to `streams.py` writes `np.random.Generator(np.random.Philox())`, for example as a
  fallback when there is no run seed. Philox then seeds itself from OS entropy. Every NPC's percept noise differs on
  every run, so a tier-2 rerun diverges, and the scan, the import contracts and the streams tests all stay green.
- **Evidence:** appending `_G = np.random.Generator(np.random.Philox())` to `streams.py` left the scan at 9 passed and
  `lint-imports` at 15 kept.
- **Fix (verified):** add `"Philox"` to `SEEDED_CONSTRUCTORS`. With that change the baseline stays green (9 passed). The
  same plant then goes red with `streams.py:41: calls np.random.Philox() with no seed (seeded from OS entropy)`.
- **Status:** open

### DR-S2 SHOULD-FIX: `HOST_CLOCK` passes wall time to any module outside `simcore.adapters.agents` without the scan seeing it

- **Where:** `src/simcore/adapters/agents/clock.py::HOST_CLOCK`, `tests/test_determinism.py::NOT_SIMULATION`, and
  `pyproject.toml` (`agents-step-path-has-no-clock`)
- **Defect:** the whole of `clock.py` is exempt from the hidden-sources scan, and it exports a module-level object
  that reads `time.monotonic`. The only contract that keeps it out is `agents-step-path-has-no-clock`, and its sources
  are just `simcore.adapters.agents` and `.streams`. Every other module under `src/` can import `HOST_CLOCK` and read
  wall time, and neither the scan nor `lint-imports` notices. `NOT_SIMULATION`'s own comment says the host stays
  scanned "since its pacing loop will feed the world". The existing exempt-clock rule for spikes (`_clock_shape`,
  `_clock_references`) forbids handing a clock out through a global for exactly this reason. The new exemption has
  neither guard.
- **Failure scenario:** part 8's host loop, or the SEM bridge, writes `HOST_CLOCK.monotonic_s()` to decide when to
  publish a frame or to stamp a percept. Wall time then reaches the world or an agent's observation without being
  logged, and replay diverges. The CLAUDE.md rule "Time comes from `Simulation.step`'s integer tick, never the wall
  clock" is then kept by luck, not by a check.
- **Evidence:** I appended `from simcore.adapters.agents.clock import HOST_CLOCK` and `_C = HOST_CLOCK.monotonic_s()`
  to `src/simcore/adapters/sem/bridge.py`, and the same lines to `src/simcore/host/sessions.py`. Both left the scan at 9
  passed and `lint-imports` at 15 kept. The control plant, `import time; time.monotonic()` in `sessions.py`, went red.
- **Fix (verified as a probe):** a `protected` contract on `simcore.adapters.agents.clock` whose `allowed_importers`
  lists only the host modules that build lanes. With `allowed_importers = ["simcore.host.agent_channel"]` as a
  placeholder, the tree kept 16 contracts, and the bridge plant broke the new one. The real importer list is the
  author's choice, and `tests/test_tooling_config.py`'s checks on contracts were not rerun against the probe.
- **Status:** open

### DR-S3 SHOULD-FIX: nothing pins the actual draws, so a change to the derivation or to numpy passes

- **Where:** `tests/test_agents_worker_streams.py` (the module as a whole), `src/simcore/adapters/agents/streams.py::npc_stream`
- **Defect:** every streams test compares draws inside one process: the same call twice, one NPC against another, or
  the constant against itself. `test_a_stream_is_philox_under_the_agent_namespace_never_the_worlds` asserts
  `spawn_key == (AGENT_NAMESPACE, ...)` through the constant, so it can't detect the constant changing. No committed
  value ties `(run_seed, npc_key, stream)` to its numbers. Yet §3.4 puts the run seed in the log header so that an
  agents' rerun reproduces the draws, and stream state is saved with the agent home (save v1). This is the
  "a test that cannot fail" shape for the claim "the same three give the same draws on every run".
- **Failure scenario:** a refactor renumbers `AGENT_NAMESPACE` to 2. Alternatively, the weekly drift job installs a
  numpy whose `SeedSequence` or `Philox` output changed (numpy promises stream compatibility only per bit generator,
  not forever). Every recorded run's NPC streams then change, an agents' rerun of an old log diverges from its first
  noisy percept, and every test stays green. The drift job, whose purpose is to surface exactly this, can't.
- **Evidence:** with `AGENT_NAMESPACE = 2`, `test_agents_worker_streams.py` gave 16 passed.
- **Fix (verified):** commit a golden: for example, the first four `integers(0, 2**63)` of
  `npc_stream(run_seed=7, npc_key="vera", stream="percept_noise", keys=StreamKeys({"percept_noise": 1}))`, which
  are `[5483014872663412317, 1829268648445288399, 1470774046889459824, 1629948140818894123]` on numpy 2.5.5. I added it
  to the export: it passed, and the `AGENT_NAMESPACE = 2` mutation then failed (1 failed, 16 passed).
- **Status:** open

### DR-S4 SHOULD-FIX: the CLAUDE.md edit says all of an NPC's randomness comes from Philox streams, which contradicts its owner

- **Where:** `CLAUDE.md` (Game engineering, **Determinism**)
- **Defect:** the edited rule reads "an NPC's [randomness] from keyed per-NPC streams (`Philox`,
  `simcore.adapters.agents.streams`)". Its owner, `npcs_and_sem.md` §3.4 ("Two kinds of stream"), says only
  Overdrive's own streams (percept noise, the speed trait) are Philox. Maxim's internal streams are a `random.Random`
  per stream from `make_agent_rng`, keyed by `npc_key` and stream, with `base_seed` from the run seed (O40). The
  sentence also restates part of §3.4's contract (the bit generator, the module, "never by spawn order") where a link
  would do. Separately, the rule's `Guard:` list still names only the two older tests. Neither checks per-NPC keying,
  so the new clause has no guard of its own (`test_adding_an_npc_or_a_stream_leaves_every_other_npcs_draws_bit_identical`
  is the obvious one).
- **Failure scenario:** a session follows CLAUDE.md and routes Maxim's `random.Random` streams through
  `streams.py`. Or it reads `make_agent_rng` as a breach of the rule and works around O40 in this repo. Either way the
  game's derivation splits from Maxim's, and §3.4's accepted-cost analysis (within-stream sequential draws) no longer
  describes the code.
- **Evidence:** the `CLAUDE.md` hunk in `branch.diff`, set against `docs/design/npcs_and_sem.md` lines 266 to 275 of
  the export. `boundaries.md` §11.2's prescribed wording, "the World's generator plus keyed per-NPC streams from one
  run seed", doesn't name Philox or claim Maxim's streams.
- **Fix (unverified):** scope the clause to "Overdrive's per-NPC streams", link to §3.4 for which streams these are,
  and add the streams test to `Guard:`. `scripts/lint_standards.py` was not rerun.
- **Status:** open

### DR-S5 SHOULD-FIX: percept noise's required keying, (npc, stream, tick, sensor), can't be expressed through `npc_stream`

- **Where:** `src/simcore/adapters/agents/streams.py::npc_stream`, `data/agents/streams.yaml` (`percept_noise` provenance)
- **Defect:** §3.4 requires that "Percept noise is keyed by `(npc, stream, tick, sensor)`, never by a running counter".
  It also requires that `(tick, event)` go into the high counter words, or that a bit generator be built per key.
  `npc_stream` builds one sequential `Generator` per `(npc, stream)` and takes neither a tick nor a sensor. The data
  file's provenance for `percept_noise` nevertheless says "keyed (npc, stream, tick, sensor)". So the shipped data
  describes a keying the code doesn't provide, and the only API offered is the running-counter shape §3.4 forbids.
  `npc_stream` has no caller yet, so nothing is wrong on the shipped path today.
- **Failure scenario:** the first percept-noise consumer calls `npc_stream(..., stream="percept_noise")` once per NPC
  and draws a value each time Maxim pulls a sensor. When Maxim changes how often it pulls a sensor (a cadence change),
  every later percept-noise value shifts. Paired substrate arms then lose correlation, and §2.1's Δt test loses bit
  identity for a stream §3.4 promises is immune to that.
- **Evidence:** the `npc_stream` signature, and the `streams.yaml` provenance string.
- **Fix:** none proposed (design is the author's). Either the API takes the per-event key words, or the provenance
  and docstring stop claiming the keying and a checklist item for the consumer's step carries it. Trigger if
  deferred: the first caller of `npc_stream`.
- **Status:** open

### DR-N1 NIT: different spawn keys can collide, because numpy doesn't encode a spawn key one-to-one

- **Where:** `src/simcore/core/agent_data.py::STREAM_KEY_MAX`, `src/simcore/adapters/agents/streams.py::npc_word`
- **Defect:** `STREAM_KEY_MAX`'s comment says a stream key fits "a SeedSequence spawn key word: a whole number that
  fits in 64 bits". numpy instead turns each spawn-key integer into as many 32-bit words as it needs and joins them
  end to end, so the encoding isn't one-to-one. With stream keys allowed up to 2⁶³−1, the keys `(1, w, k)` and
  `(1, w_lo, w_hi | k<<32)` give the same state.
- **Failure scenario:** a stream key of 2³² or more is added. An NPC whose word happens to be below 2³²
  (probability 2⁻³² per NPC) then draws exactly the numbers of another NPC's other stream. The risk is negligible
  today, but the rule as written is false.
- **Evidence:** `SeedSequence(7, spawn_key=(1, w, 3))` and `SeedSequence(7, spawn_key=(1, 0x1234, 0x5678 | 3<<32))`,
  with `w = 0x5678<<32 | 0x1234`, gave the same `generate_state(4)`. `StreamKeys` accepts the key 12884924024.
- **Fix (unverified):** use a fixed width. Either cap stream keys below 2³², or split `npc_word` into two 32-bit words
  explicitly. Either way, correct the comment.
- **Status:** open

### DR-N2 NIT: the World's namespace `(0,)` is the first child of `spawn()` on the run seed

- **Where:** `src/simcore/adapters/agents/streams.py::WORLD_NAMESPACE`
- **Defect:** the module docstring says the two trees "can't overlap". That holds between the World's generator and
  the agent streams. But `SeedSequence(run_seed).spawn(1)[0]`, or `default_rng(run_seed).spawn(...)[0]`, has
  `spawn_key (0,)`, which is the World's generator exactly. The scan doesn't refuse `.spawn(` anywhere (a plant of
  `np.random.SeedSequence(7).spawn(3)` in `streams.py` stayed green).
- **Failure scenario:** a future helper, for example a test fixture or a law, spawns children from the run seed. Its
  first child then draws the World's numbers, so a "different" random source is correlated with the fire's outcome.
- **Evidence:** `SeedSequence(7, spawn_key=(0,))` and `SeedSequence(7).spawn(1)[0]` gave the same state.
- **Fix (unverified):** a namespace word that `spawn()` won't reach in practice, or a scan rule against `spawn` on
  the simulation path.
- **Status:** open

### DR-N3 NIT: the run seed is validated in a consumer, and only in some of them

- **Where:** `src/simcore/host/agent_channel.py::hash_seed` and `spawn_worker`; `src/simcore/adapters/agents/streams.py::RUN_SEED_LIMIT`
- **Defect:** `npc_stream` refuses a run seed outside 0 to 2⁵³−1, and a `bool`. `hash_seed` and `spawn_worker` accept
  anything: `hash_seed(True)` is `"2"`, `hash_seed(-1)` is `"4294967295"`, and `hash_seed(2**60)` is `"268435457"`.
  One input therefore has two validators, and §6.3's bound is restated as a constant in a consumer.
- **Failure scenario:** a caller passes a run seed of 2⁵³ or more, or `True`. Workers spawn, and the run fails only
  later, at the first stream. Or a worker's hash seed comes from a value the log header would refuse.
- **Fix (unverified):** validate the run seed once where it enters (the header or lineage), as a type that
  `hash_seed` and `npc_stream` both take.
- **Status:** open

### DR-N4 NIT (pre-existing, widened): a seed of `None` is still OS entropy

- **Where:** `tests/test_determinism.py::_call_findings`
- **Defect:** the check for an unseeded constructor refuses only a call with no arguments. `np.random.Philox(None)`
  in `streams.py` stayed green, and so would `PCG64(None)` or `SeedSequence(None)`. The branch adds one more
  constructor reachable this way.
- **Fix (unverified):** refuse a literal `None` as the first argument or as the `seed=` keyword.
- **Status:** open

## Not checked

- The checklist's line 673 test (two workers under two `PYTHONHASHSEED`s diverge, and agree under one) and the
  first-frame hash probe are part 3's, and are not on this branch.
- `src/simcore/host/environment.py` records the host's own `PYTHONHASHSEED`, not the workers' derived one. It
  predates this branch and the run seed is logged, but whether the header should name the workers' hash seed is for
  part 11's lens.
