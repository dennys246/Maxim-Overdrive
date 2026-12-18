# SEM 5a code round, delta round 2: Executor lens (fold 10ebea5 and golden 078f79a; diff cd165af..078f79a)

**Summary.** The fold fixes E1, E2, E3, N1, N2 and N3, and every guard I planted went red. E4 is deferred to
checklist "Step 5b" with a reason. E5 is still open: the arm64 half is measured on `v1/`, but the two x86 halves are
not, and a test docstring still says they were. The fold adds one defect. The new at-rest branch in
`Physics.run_tick` skips the check that a law declares its reads, so a per-tick law with `reads=None` runs on quiet
ticks and raises on every other tick. **Counts: 0 BLOCKER, 2 SHOULD-FIX (E5 still open, X1 new), 2 NIT (X2, X3).**

All runs used my export of 078f79a at `<scratchpad>/delta2_executor/`, with `PYTHONDONTWRITEBYTECODE=1`. The baseline
(test_sem_lanes, test_intent_log, test_replay, test_simulation, test_fields, test_laws, test_formats, test_checkpoint,
test_tick_digest) gave **2,899 passed**. In my coverage run over these modules, replay.py, physics.py, lanes.py,
intent_log.py, recorder.py, log_step.py and fields.py had no missed line or branch.

## Fold status of my findings

| Finding | Status | Evidence (plants each on a fresh copy, then discarded) |
|---|---|---|
| E1 (reserve unguarded) | **fixed** | Plant `tick_line_bytes(header.lanes)` → `tick_line_bytes(())` in `Recorder.__init__`: `test_the_recorder_reserves_a_tick_line_with_every_lanes_chain` red (1 failed, 168 passed). See X2 for what the test still lets through. |
| E2 (equal-keyed lane diverges, replay exact) | **fixed** | (a) `_whole` also requiring both headers to list the same lanes: 2 red. (b) Tail never marked: 3 red. (c) `unchecked_from` not cleared at a `lane_chains` line: 2 red. (d) Only the first named set kept: 1 red. (e) `exact` ignoring `lanes_unchecked_from`: 2 red. My original 60-tick case (one lane's key changed, another moved at tick 50) is now `test_a_short_log_with_a_changed_key_is_unchecked_from_its_second_tick`, which expects `exact=False` and an unchecked tail from tick 2. Replay advances its chains only on published ticks, as the recorder does, so placement can't drift between the two. |
| E3 (producers miss Topology) | **fixed** (as O195 item 2 rules) | Plant `_writes` → `set(law.writes)`: 3 red. Plant `_declared` with no refusal: `test_a_law_requesting_a_world_edit_the_registry_doesnt_list_is_refused` red. |
| E4 (per-tick law: no `prepare`, `Changes` dropped) | **deferred** | Reason: a per-tick law's input contract is the first per-tick law's to set (O195; the `run_tick` docstring now states the limit). Trigger: checklist "Step 5b", the new "first per-tick law" line, which I confirmed is in `docs/plans/checklists.md`. `run_law` still applies the requests itself, and a per-tick law gets no loads, so its effects are empty; nothing is silently lost today. |
| E5 (DE N6, re-measure on v1) | **open** (partly done) | See below. |
| N1 (header past line budget) | **fixed** | Plant: the size check in `header_of` disabled → `test_a_header_line_past_its_budget_is_refused_before_it_is_written` red. The `MAX_LANES` comment is corrected. |
| N2 (`struct.error`) | **fixed** | Plant: the int64 check disabled → both new `past an int64` cases red, raising `struct.error`. |
| N3 (contract list) | **fixed** | `intent_log_v0`, `lane_chains` and `log_step` are listed, and the equality test holds the list. `core.stimuli.lanes` is held by `sealed-core` (which forbids `maxim`) and by the layer contract, not by accident. |

### E5, still open: SHOULD-FIX, tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_where_its_bits_match and docs/plans/checklists.md "Step 5a"

The golden commit measures the arm64 half on `v1/`, and the known gap now says "the x86 dispatch and ubuntu-version
comparisons are unmeasured on `v1/`". The arm64 claim also holds transitively. The diff of `v1/alley.log` changes only
line 1 (the header's `registry`), so every tick line equals the previous v1 golden, which I measured on arm64 in round
1 (only tick 3 differs). Two things are still wrong:

- The test's docstring (lines 380–383) still states, of `GOLDEN = v1/alley.log`, that it was recorded "under
  emulation dispatching numpy at X86_V3" and that "X86_V2 and X86_V3 gave equal digests on every tick". The known
  gap the fold edited now says this is unmeasured on `v1/`. One of the two documents is false.
- The checklist item (line 233) still says the measurements "are rerun on `v1/` (DE N6)", and nothing names a trigger
  for the two x86 halves.

**Failure scenario:** a reader trusts the docstring and treats X86_V2/V3 agreement as established for the current
golden. A CI runner with other CPU features then disagrees, and the disagreement reads as a regression rather than
as an unmeasured case. **Fix (unverified):** either run the two x86 measurements on `v1/`, or correct the docstring
to "measured on `v0/`" and give the checklist item a status with its trigger.

## New defects

### X1 SHOULD-FIX: src/simcore/core/physics.py::Physics.run_tick: the at-rest branch skips the "a law declares its reads" refusal, so the same law runs or raises depending on the tick

The `cells=False` branch calls `law.step` inside `self._grid.reading(reads=law.reads)`, bypassing `_step_with`. Its
`law.reads is None` refusal therefore never runs. `writers.narrow` treats `reads=None` as "any field" (Topology's
case), and `check_laws` does not refuse `reads=None`.

**Failure scenario:** a per-tick law that writes no cell field and declares `reads=None` steps on every quiet tick,
reading any field, so the undeclared-read guard (sim_core §5) is off. On the first tick with a record or physics
(`cells=True`), it raises `ValueError`, and the tick rolls back. Each later physics tick rolls back the same way. A
recording logs a run of published ticks followed by periodic `rolled_back`, instead of the immediate, uniform refusal
the in-window path gives. This is the kind of law O195 item 3 was written for.

**Evidence (probe, `<scratchpad>/delta2_executor/p_probe/tests/test_zz_probe.py`, using `test_simulation._Logged`
with `reads=None` and `physics_every=5`):** ticks 1–4 `ok` with `windows_opened=0`, and ticks 5 and 6 raise
`ValueError: test.tick declares no reads`. No test covers it: every per-tick test law declares `("material",)`.

**Fix (verified):** I added the same `reads is None` refusal before `reading(...)` in the at-rest branch. The probe
then raises on ticks 1–6 alike, and test_simulation, test_laws and test_sem_lanes pass (164 passed). Moving the
refusal into `check_laws`, or into a helper both paths share, would do the same; that choice is the author's.

### X2 NIT: tests/test_intent_log.py::test_the_recorder_reserves_a_tick_line_with_every_lanes_chain: holds the reserve only above the lane-free size, not to "every lane"

The test sets `MAX_LOG_BYTES` to header + `tick_line_bytes(())` + 1 and expects a refusal, so any reserve larger than
the lane-free one passes. **Plant:** `tick_line_bytes(header.lanes[:1])` (drops the 40-character second lane's chain).
test_intent_log, test_sem_lanes and test_replay: **169 passed, green.** **Failure scenario:** a refactor that reserves
for the first lane, or a fixed number of lanes, under-reserves by about 150 bytes per extra lane, which is E1's
original failure at the 64 MiB bound. **Fix (unverified):** also assert that the step is refused at
`tick_line_bytes(lanes) - 1` above the current size and fits at exactly `tick_line_bytes(lanes)`.

### X3 NIT: src/simcore/core/topology.py::kind_of: the `paint` and `name_region` names are tied to `fields.REQUEST_KINDS` by nothing

Nothing calls `kind_of` except `physics._declared`, and every law that requests anything requests `destroy`.
**Plant:** return `"pant"` and `"nameregion"`. test_laws, test_simulation, test_fields and test_sem_lanes: **279
passed, green.** **Failure scenario:** a future law is listed in `REQUESTS` with `("paint",)` but is refused at its
first paint because `kind_of` spells the kind differently. The refusal is loud, so the harm is a confusing error, not
a silent one. **Fix (unverified):** a test that `kind_of` maps one request of each type onto `REQUEST_KINDS`,
bijectively.

## What I checked

- **The fold's diff:** every hunk in `src/`, `tests/`, `scripts/gate_rows.py` and `pyproject.toml`; the fold notes;
  O195; the checklist line added for 5b; and the known-gap and golden diffs.
- **Plants, red:** E1 (lane-free reserve); E2 (a)–(e); E3 (closure without requests); `_declared` with no refusal;
  `_ticking_cells = bool(ticking)`; `_ticking_cells` without the requests term; the header size check; the int64
  check; `_check_lanes` (all three cases red).
- **Plants, green:** X2 (reserve over the first lane only) and X3 (`kind_of` misspelled).
- **Probe:** X1 (`reads=None` per-tick law, before and after the verified fix).
