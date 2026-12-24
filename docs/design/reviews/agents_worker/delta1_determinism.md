# Delta 1: Determinism and replay

Reads the fold `a970b28e..e5ebdce1` (`fold.diff`) from the export `<export>` of e5ebdce1. Interpreter
`<venv>/bin/python`, numpy 2.5.5. As in round 1, the export has no `spikes/`, so the `MUST_SCAN_SPIKES` assertion in
`test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism` was disabled in the export's working tree
only. Every plant was appended to the named file, run with `PYTHONDONTWRITEBYTECODE=1`, and restored with
`git checkout`. The baseline was green: the scan subset (`-k "hidden_sources or step_path or philox"`) passed, the
streams module gave 17 passed, and `lint-imports` kept all 16 contracts.

## Round 1 findings: status read from the tree

| Finding | Status | What I ran |
|---|---|---|
| DR-S1 unseeded Philox at its allowed site | **fixed** | Re-ran the round 1 plant `np.random.Generator(np.random.Philox())` in `streams.py`: the scan went red (1 failed). With `"Philox"` removed from `SEEDED_CONSTRUCTORS`, the new `test_an_unseeded_philox_in_the_per_npc_streams_is_refused` went red. The fold's test can fail. |
| DR-S2 `HOST_CLOCK` reachable from any module | **fixed** for direct imports. The transitive residual is DR-D1 | Re-ran the round 1 plants. `from ...clock import HOST_CLOCK` in `sem/bridge.py` and in `host/sessions.py` each broke `agents-clock-is-the-hosts` (15 kept, 1 broken), and so did `import simcore.adapters.agents.clock` in `host/server.py`, an aliased `import ... as _c` in `streams.py`, and a clock import in a new subpackage `adapters/agents/sched/step.py`. `import time` in that subpackage broke `agents-step-path-sealed` and the scan. `test_tooling_config.py -k "planted or hosts_channel"`: 15 passed. |
| DR-S3 nothing pins the draws | **fixed** for the derivation. The shipped keys are DR-D2 | Re-ran the round 1 mutation `AGENT_NAMESPACE = 2`: the golden went red (1 failed). `npc_word` as little-endian turned both the word test and the golden red. The pinned doubles are exactly `(raw >> 11) * 2**-53` of the pinned raw words (I recomputed them). |
| DR-S4 CLAUDE.md restated §3.4 wrongly | **fixed** (the text). The new guard is weak, DR-D3 | The rule now says "every NPC stream is keyed by stable identity from the same run seed, never by spawn order" and links §3.4 as its one owner. It no longer says Philox, or claims Maxim's streams. That summary is true of both kinds of stream in §3.4. `lint_standards.py` was not rerun. The author reports the gate passed. |
| DR-S5 percept noise's keying can't be expressed | **deferred** (by this reviewer). Trigger: `npc_stream`'s first caller, which must key each draw by `(tick, sensor)` as well (§3.4). Reason: there is no caller today, and the false claim in the data is gone | `streams.yaml`'s provenance no longer claims the keying. The deferral is recorded only in the fold table and in a YAML provenance string. Neither `npc_stream`'s docstring nor `docs/plans/checklists.md` carries it (`grep -rn "npc_stream\|tick and sensor" docs/plans` finds nothing). Put it in one of them, so the author of the first caller reads it before writing the call. |
| DR-N1 spawn-key words collide past 2³² | **deferred**. Trigger: the first stream key ≥ 2³² in `data/agents/streams.yaml`, or any edit to `STREAM_KEY_MAX` | The shipped keys are 1 and 2, so nothing collides today. `STREAM_KEY_MAX`'s comment ("fits a SeedSequence spawn key word") is unchanged and still false. The cheap fix is still to cap the key below 2³². |
| DR-N2 the World's namespace is `spawn()`'s first child | **deferred**. Trigger: the World's generator landing, or the first `spawn()` on the simulation path | The plant `np.random.SeedSequence(7).spawn(3)` in `streams.py` stays green, as in round 1. No generator exists yet. |
| DR-N3 the run seed validated in one consumer only | **fixed** | `hash_seed` now refuses a `bool`, a non-int, and anything outside 0 to 2⁵³−1. The bound is one constant, `simcore.core.agent_data.RUN_SEED_LIMIT`, and both consumers import it. The refusal happens before `Popen`, inside the `try` that closes the socketpair. Disabling the check turned `test_a_run_seed_that_is_not_a_whole_number_below_2_to_the_53_is_refused` red (4 failed). The single entry type I suggested was not adopted. What remains is NIT DR-D4. |
| DR-N4 a seed of `None` is OS entropy | **deferred**. Trigger: the next edit to `_call_findings`, or the World's generator landing, whichever comes first | Still green, rerun on e5ebdce1: `np.random.Philox(None)`, `np.random.Philox(seed=None)` and `np.random.PCG64(None)` in `streams.py` each passed the scan, the streams tests and `lint-imports`. |

## New findings in the fold's diff

### DR-D1 SHOULD-FIX: the protected contract sees direct imports only, so once the channel imports the clock, every host module can reach it through the channel

- **Where:** `pyproject.toml` (contract `agents-clock-is-the-hosts`, and its comment),
  `tests/test_determinism.py::NOT_SIMULATION`
- **Defect:** import-linter's `protected` contract checks direct imports only, and the fold's own comment says so.
  The contract's design gives the clock exactly one importer, `simcore.host.agent_channel`. Any module that may
  import the channel, which is every host module, can then reach `HOST_CLOCK` through it. The hidden-sources scan
  can't see that, because it looks for `time`, not for the clock object. The comment above the contract says "only
  the host's channel reaches that clock ... at any depth". That is true of module depth (subpackages), and false of
  import chains.
- **Failure scenario:** this is round 1 DR-S2's own scenario, moved by one hop. Part 3 makes the channel import
  `HOST_CLOCK` for the worker's ceilings, which is its designed role (npcs_and_sem.md §1, inference_placement.md §6.4).
  Part 8's host loop then writes `from simcore.host.agent_channel import HOST_CLOCK` and reads it to pace frames.
  Wall time reaches the world unlogged, and every check stays green.
- **Evidence:** I appended `from simcore.adapters.agents.clock import HOST_CLOCK` to `host/agent_channel.py`, and
  `from simcore.host.agent_channel import HOST_CLOCK; _C = HOST_CLOCK.monotonic_s()` to `host/sessions.py`. The result
  was `lint-imports` 16 kept, 0 broken, and the hidden-sources scan 1 passed. The step path itself is sealed: layers
  forbid `adapters` and `protocol` from importing `host`, and the subpackage plant was caught. The hole is the host
  side only.
- **Trigger:** the channel's first import of the clock (not on this branch). It may be deferred to that trigger as a
  checklist row for the part that adds the import.
- **Fix (unverified):** either a test that no module but `clock` binds the clock as a module-level name, and that the
  channel hands it out only as an argument (the spikes' `_clock_shape` / `_clock_references` rule, applied to
  `src/`), or an indirect `forbidden` contract from the host loop's modules to `simcore.adapters.agents.clock`.
  Separately, correct the comment's "reaches".

### DR-D2 SHOULD-FIX: the golden pins the test's literal stream keys, not the shipped ones, so renumbering a shipped key passes

- **Where:** `tests/test_agents_worker_streams.py::test_one_npcs_first_draws_are_pinned` (it uses the module's literal
  `KEYS`), `data/agents/streams.yaml`
- **Defect:** the test's comment says a changed "key word" turns it red. That holds for the NPC word, which is
  pinned. The stream's word comes from `streams.yaml` in production, but the golden builds its keys from the literal
  `StreamKeys({"percept_noise": 1, "speed_trait": 2})`. No test reads the shipped keys' values.
- **Failure scenario:** an edit renumbers `speed_trait` from 2 to 9, perhaps to tidy the numbering or to make room
  for a new stream. Every NPC's speed trait in every recorded run moves. A tier-2 rerun of an old log diverges, and
  so does a saved home's stream state. Nothing goes red, which is the DR-S3 class of failure through the one input
  the golden doesn't cover.
- **Evidence:** with `key: 2` changed to `key: 9` in `streams.yaml`, `test_agents_worker_data.py`, `test_validation.py`,
  `test_formats.py`, `test_agents_worker_streams.py` and `test_agents_worker_units.py` gave 4105 passed. Changing
  `key: 1` to `5` failed only `test_two_streams_sharing_a_key_are_refused`. That failure is incidental: the test
  builds its collision on the value 1, and it pins nothing.
- **Fix (verified):** add
  `assert dict(maxim_overdrive.data.agents().streams.keys) == {"percept_noise": 1, "speed_trait": 2}` to the streams
  module. It passed on the tree (18 passed), and the 2-to-9 renumbering turned it red (1 failed, 17 passed).
  Alternatively, build the golden from the shipped keys.

### DR-D3 NIT: the guard CLAUDE.md now names stays green under spawn-order keying

- **Where:** `CLAUDE.md` (Determinism, `Guard:`),
  `tests/test_agents_worker_streams.py::test_adding_an_npc_or_a_stream_leaves_every_other_npcs_draws_bit_identical`
- **Defect:** the test draws `vera` first and only then builds `ada` and `zed`. Its comment says "built before and
  after, in either order", but nothing is built before `vera`. Keying by first-seen order therefore gives `vera` the
  same word every time, and the test passes. That is the roster-order bug "never by spawn order" names. A per-call
  counter would be caught, and a memoized order is not.
- **Evidence:** I replaced the spawn key with `(AGENT_NAMESPACE, _order.setdefault((npc_word, stream_key),
  len(_order)))`. The named guard passed, both alone and in its module. The module as a whole went red, through
  `test_a_stream_is_philox_under_the_agent_namespace_never_the_worlds` and the golden. So the rule is held, but not
  by the test CLAUDE.md cites.
- **Fix (verified as a mutation):** add `test_one_npcs_first_draws_are_pinned` to the `Guard:` list, since it went red
  under this mutation, and correct the test's comment. `lint_standards.py` was not rerun.

### DR-D4 NIT: one input still has two refusals of different kinds, and an out-of-range int is a `TypeError`

- **Where:** `src/simcore/host/agent_channel.py::hash_seed`, `src/simcore/adapters/agents/streams.py::npc_stream`,
  `src/simcore/core/agent_data.py::RUN_SEED_LIMIT`
- **Defect:** a run seed of 2⁵³ raises `TypeError` from `hash_seed` and `Refused(OUT_OF_RANGE)` from `npc_stream`.
  For `hash_seed(-1)`, the value has the right type and the wrong value, so `ValueError` would be the conventional
  class. Also, `RUN_SEED_LIMIT` sits under the comment that introduces `WORKER_LIMITS` ("A worker's hard limits ...
  The bounds are the formats' sanity range"). That comment now reads as if it described the run seed.
- **Failure scenario:** a host caller that catches `ValueError` around spawning, as the conventional class for a bad
  value, lets a bad seed's `TypeError` escape as a crash rather than a reported refusal. The risk is small, because
  the seed is the host's own value.
- **Fix (unverified):** raise `ValueError` for the range, or validate once where the seed enters, as round 1
  suggested. Move the constant above or below the `WORKER_LIMITS` comment.

### DR-D5 NIT: the doubles pin `Generator.random`, but percept noise will draw from another distribution

- **Where:** `tests/test_agents_worker_streams.py::test_one_npcs_first_draws_are_pinned`
- **Defect:** the pinned raw words cover Philox and `SeedSequence`, whose streams numpy keeps stable short of bug
  fixes. The doubles cover `Generator.random`. numpy promises no stream stability for `Generator`'s distributions
  across versions, and percept noise is presumably normal. A numpy change to `standard_normal` (its ziggurat) would
  move every noisy percept, and pass. Today nothing draws a normal.
- **Fix:** the first caller of `npc_stream` (DR-S5's trigger) pins its first draws from the distribution it actually
  uses. Unverified.

## Summary

- **Round 1:** 4 SHOULD-FIX fixed (DR-S1 to S4) and 1 deferred with its trigger (DR-S5). Of the NITs, 1 is fixed
  (DR-N3) and 3 are deferred with triggers (DR-N1, N2, N4).
- **New in the fold:** 0 BLOCKER, 2 SHOULD-FIX, 3 NIT.
  - DR-D1: the channel is a transitive route to the clock for host modules. It is open until the channel imports the
    clock, and may be deferred to that trigger.
  - DR-D2: the shipped stream keys are unpinned. The fix is verified and costs one assertion.
- The step path's seal holds:
  - against direct imports, aliased imports and subpackage imports of the clock;
  - against `time` in a subpackage;
  - and Philox is now seeded-only.
