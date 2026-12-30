# Pre-push review, round 1: Determinism and replay

- Lens: Determinism and replay (`docs/code_review.md`)
- Commit: `126efab0` on main `05556530`, branch `phase1/agents-stimuli`
- Date: 2026-12-28
- Read: the commit message; the diff for `core/stimuli/{lanes,wire,schema,timing}.py`, `core/law.py` (`HeldFor`,
  `Law.store_reads`), `core/physics.py` (`check_laws`, the store-law branch of the tick), `core/body/store.py`
  (`PointsDraft.narrow`, `read`, `writable`, `_check_read`), `core/body/tissue.py`, `core/body/needs/run.py` (every
  store access in `NeedLaw` and `CouplingLaw`), `core/checks.py`, `core/agent_data.py`, `adapters/agents/streams.py`,
  `host/agent_channel.py`; `tests/test_agents_worker_streams.py`, `tests/test_sem_lanes.py`,
  `tests/test_stimuli_rows.py`, the new store-read tests in `tests/test_laws.py`; `npcs_and_sem.md` §3.4.
- Ran, in my own copy (`<scratchpad>/mut_determinism`, `simcore.__file__` checked to point into it):
  - `test_stimuli_rows.py`, `test_sem_lanes.py`, `test_agents_worker_streams.py`: 146 passed.
  - `test_laws.py`: 70 passed. `test_warmth.py`: 67 passed, 1 skipped, 8 xfailed.
  - `test_replay.py`: 37 passed. `test_tick_digest.py` + `test_intent_log.py`: 182 passed (committed replay
    fixtures v0 to v2 and the tick-digest goldens all hold).
  - Plant: drop `store_reads` from `lane_key`'s closure. Red: `test_laws.py::test_a_lane_is_keyed_on_a_law_upstream_only_through_store_reads`
    and `test_stimuli_rows.py::test_each_thermal_row_is_keyed_on_tissue_and_warmth_through_the_store`, as the
    commit says; `test_sem_lanes.py` stays green (its stub defaults `store_reads=()`), so the "stub test" in the
    commit message is `test_laws.py`'s, not `test_sem_lanes.py`'s. Restored.
  - Probe: `lane_key` over all 24 orders of a four-law tuple (a store-read chain, a cell-read law, a bystander)
    gives one key. Order-independent, as the fixpoint closure and the final `sorted` imply.
  - Plant: `apply_tick` in float (`math.ceil((o*t+L)/t)`). All 79 tests in `test_stimuli_rows.py` stay green (DR-1).

## What holds (checked, no finding)

- **Lane keys.** `lane_key` is a monotone fixpoint over sets, and `producers` is `sorted(found.items())` with law
  names unique (`check_laws`), so no set or dict iteration order reaches the key (probed above). The closure now adds
  `store_reads`, and every store access in the shipped store laws goes through a declared path: `NeedLaw` reads its own
  fields, `module.reads` (window or held) and plant inputs (held), all in its `store_reads`; `CouplingLaw` reads
  `module.reads` and `writes`; `Tissue` reads only its writes. `writable` counts as a read, and `HeldFor` wraps the
  held view, so an under-declaration raises on the first tick that takes the read rather than leaving a lane
  key short in silence. A read on a branch never taken leaves no trace in the state, so the key isn't wrong about it.
  `has`, `actors` and `archetype` are unchecked, but they answer membership the applier's join sets, which no law
  writes. A law could only bypass the check through `PointsDraft.rows` or `HeldFor.held`, and both sit outside the
  `StoreDraft` and `StoreReader` protocols a law is typed against, so mypy strict refuses that path.
- **No key moves on shipped worlds.** Shipped worlds build no rows (O191). The probe rows in the lane fixtures read
  cell fields, and every non-store law declares `store_reads = ()`, so their keys are unchanged. `test_sem_lanes.py`'s
  format-fixture test passes unchanged.
- **No per-tick digest or replay golden moves.** `store_reads`, the read check and `HeldFor` change what may be read,
  never a value. The only fixtures the diff touches are the two new v1 goldens (`binding_table.json`,
  `bound_frame.json`) and `schemas.txt`'s added binding-table block. The replay fixtures, the tick-digest tests and
  the shipped warmth Simulation tests pass on the branch. The commit message doesn't say "no digest moves" in so many
  words, but there is nothing to declare.
- **`bindings_digest`** is `digest(binding_table_document(table))`, c14n-1, so key order inside objects is canonical.
  It depends on binding order and site order, and it should: binding order is `BoundFrame.value`'s order, and site
  order is the summation order of an `area_mean` pool, which can change float bits. `Binding` refuses repeated sites
  and `BindingTable` repeated sensors, so one table has one document.
- **Wire floats.** `hex_float` writes the `>d` bits, `read_hex_float` refuses NaN and inf, and `-0.0` round-trips. The
  Hypothesis round trip is bit for bit.
- **`npc_stream`'s int key.** The spawn key is `(AGENT_NAMESPACE, sha256-word(npc_key), stream_key)`, the same words
  as before: `KEYS.key("percept_noise")` is 1, as `keys.key(stream)` was. The pinned raw words and doubles in
  `test_one_npcs_first_draws_are_pinned` are byte-identical in the diff (only the call lines changed), so the golden
  still proves the int path draws what the name path did. It stays meaningful: a changed namespace, word or key
  moves it. `STREAM_KEY_MAX` is one constant shared by the format's `Whole` bound and `npc_stream`'s check, and
  `RUN_SEED_LIMIT` is one constant for streams and the channel. The name-to-key refusal stays tested in
  `test_agents_worker_data.py`.
  Note, not a finding: nothing on the shipped path calls `npc_stream` yet, so the host's resolution from
  `streams.yaml` to the key is untested end to end. That is the trigger for the worker's integration step (part 2 or
  later), where a host passing a wrong key would move an NPC's draws with no refusal.
- **No `hash()`, clock or unseeded RNG** in `core/stimuli/` or `streams.py`. The core's scan in `test_determinism.py`
  rglobs `core/`, so it covers the new package.
- **`apply_tick`** is exact integer arithmetic (`-(-(o*t + L) // t)`). `whole_number` refuses bools, floats and
  strings, and `tick_us` is `type is int`. See DR-1 for the guard.

## Findings

### DR-1 NIT `tests/test_stimuli_rows.py::test_an_agent_intent_applies_after_the_tick_it_observed`: integer exactness unguarded

**Defect.** The docstring of `timing.apply_tick` and `npcs_and_sem.md` §9 state the rule "in integers", but every
test case uses ticks of 5 or less, where float and integer ceil agree. Replacing the body with
`math.ceil((observed * tick_us + latency) / tick_us)` leaves all 79 tests in the file green (run above).

**Failure scenario.** With `tick_us=100_000` and `latency_us=1`, the float version gives the wrong tick from about
`observed_tick = 10**11`. The probe printed `10**12 -> 10**12` (want `10**12 + 1`) and `2**53-2 -> 2**53-2` (want
`2**53-1`). The function puts no upper bound on `observed_tick`, and the wire bounds ticks only below `2**53`. An
intent at that tick would apply at the tick it observed, breaking the §4.1 overlap guarantee, and a replay on a
different implementation would disagree. At 10 Hz, `10**11` ticks is about 317 years, so this isn't reachable in
play today. That is why this is a NIT and not a SHOULD-FIX: the shipped code is right and only its guard is missing.

**Fix (verified by probe).** Add a parametrize case `(2**53 - 2, 1, 2**53 - 1)`, which the float mutant answers
`2**53 - 2`. I ran the mutant on that input, not the edited test.

## Status

| id | severity | where | status |
|---|---|---|---|
| DR-1 | NIT | `tests/test_stimuli_rows.py::test_an_agent_intent_applies_after_the_tick_it_observed` | open |
