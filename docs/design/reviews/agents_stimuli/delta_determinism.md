# Delta review: Determinism and replay

- Lens: Determinism and replay (bit-identical reruns, integer clock, digests, lane keys, replay logs)
- Round: delta 1 (the second and last round)
- Head: `5f57d17a` (fold of round 1 over `126efab0`), branch `phase1/agents-stimuli`
- Read: `round1_determinism.md`, `round1_fold.md`, the fold diff `126efab0..5f57d17a` (`<scratchpad>/fold.diff`),
  with attention to `core/physics.py` (`run_tick`, `_check_store_reads`), `core/law.py` (`HeldFor`),
  `core/stimuli/timing.py`, `core/stimuli/wire.py` (`bindings_digest`, `check_digest`, the frame document),
  `core/stimuli/lanes.py` (unchanged), `sem_stimuli.md` §5 and `sim_core.md` §5's hunks, and the v1 golden
  `bound_frame.json`.
- Ran, in my own copy (`<scratchpad>/delta_det_copy`, `simcore.__file__` checked to point into it; deleted after):
  - `test_stimuli_rows.py` 85 passed; `test_laws.py` 73 passed; `test_sem_lanes.py` 46 passed; `test_replay.py`
    37 passed; `test_tick_digest.py` 16 passed; `test_determinism.py` 134 passed.
  - Plant: `apply_tick` as `math.ceil((observed * tick_us + latency) / tick_us)`. Red, 2:
    `test_an_agent_intent_applies_after_the_tick_it_observed[9007199254740990-1-9007199254740991]` and
    `test_an_agent_intent_that_would_apply_at_or_past_tick_2_53_is_refused[9007199254740991-1]`. Restored.
  - Plant: drop `store_reads` from `lanes.lane_key`'s closure. Red, 1 each:
    `test_laws.py::test_a_lane_is_keyed_on_a_law_upstream_only_through_store_reads` and
    `test_stimuli_rows.py::test_each_thermal_row_is_keyed_on_tissue_and_warmth_through_the_store`;
    `test_sem_lanes.py` stays green (46 passed). Restored.

## Status

| id | round-1 severity | status | evidence |
|---|---|---|---|
| DR-1 | NIT | fixed | `tests/test_stimuli_rows.py::test_an_agent_intent_applies_after_the_tick_it_observed` gains the case `(2**53 - 2, 1, 2**53 - 1)`; the float-quotient mutant of `simcore.core.stimuli.timing::apply_tick` turns it red (run above). The fold also adds an upper bound the round-1 report noted was missing: `apply_tick` refuses an observed tick outside `[0, 2**53)` and an applied tick at or past `2**53` (`OUT_OF_RANGE`), held by `test_an_agent_intent_that_would_apply_at_or_past_tick_2_53_is_refused` and `test_the_apply_rule_refuses_a_bad_observed_tick_and_a_bad_tick_size`. |

None of the four proposed deferrals (TB-6, EX-5, BF-3, ARCH-6) is mine; I set no status on them.

## Checked in the fold diff, no finding

- **Non-store laws are handed no store** (`physics.Physics.run_tick`, `blind`). This strengthens the lane-key
  argument of round 1: a lane's key closes over `reads` and `store_reads`, and a law that writes no `body_points`
  field now receives `store=None, held=None`, so it cannot read a body row its key does not name. It changes what a
  law may read, never a value: the replay, tick-digest and determinism tests pass unchanged, and no committed replay
  or tick-digest golden is in the diff.
- **`_check_store_reads`'s new rule** (a store law's `store_reads` include the rows it writes). No shipped law's
  `store_reads` changed in the diff (`tissue.py`, `needs/run.py` are untouched), so no shipped lane key moves; a law
  is in its own key already, so the added self-read adds nothing to a key. `test_sem_lanes.py`'s format fixture holds.
- **`HeldFor._held`**: a rename, no behaviour change; its `read` still raises `UndeclaredRead` for an undeclared
  field, so an under-declaration still fails loudly rather than leaving a key short.
- **`bindings_digest`** moved to `wire.py` and is still `digest(binding_table_document(table))`, `sha256/c14n-1`,
  so its value for a given table is unchanged by the move. The table document still keys `"version"`, as every
  declared `Format` does (`schema.py`'s envelope), so the digest's input did not move either.
- **`check_digest` in `BoundFrame`**: refuses a scheme other than `sha256/c14n-1` as `bad_version`. Both digests a
  frame carries are c14n-1 in the design and the golden. A replay that logs a frame cannot now hold a digest made
  another way, which is the right direction for replay: a digest's meaning is fixed by its scheme.
- **The v1 `bound_frame.json` golden** changed its version key to `schema_version`. The golden was added on this
  branch (`126efab0`) and is not on `main`, so no committed old fixture breaks; the hex values are untouched, so the
  float bits (including `-0.0`, `8000000000000000`) still round-trip.
- **`_deep_frozen` / `read_bound_frame`'s `frozen(...)`**: no copy and no rounding; the values are the hex-decoded
  bits. No ordering, hashing, clock or RNG enters.
- **No `hash()`, clock or unseeded RNG** in any hunk; `core.digest` uses `hashlib.sha256` over canonical text.
- **Docs**: `sem_stimuli.md` §5 now owns the lane closure over store reads and `sim_core.md` §5 points to it; one
  owner, consistent with the code.

## Commit message claims in my lens

- "The lane-closure plant turns red `test_laws.py::test_a_lane_is_keyed_on_a_law_upstream_only_through_store_reads`
  and the real-laws test in `test_stimuli_rows.py`. It does not turn the stub test red." Holds: rerun above, 1 red in
  each of the two named files, `test_sem_lanes.py` green.
- "apply_tick's ceiling off: 2 red; a float quotient: 2 red." The float-quotient half holds (2 red, named above). I
  did not run the ceiling-off plant.
- "a case at `2**53 - 2` holds the integer rule." Holds.
- "refuses an observed or applied tick at or past `2**53`." Holds (read in `timing.py`; the refusal tests pass).

## New findings

None.

## Verdict

DR-1 is fixed and its guard is proven by the mutant. The fold introduces no determinism or replay defect: no
per-tick digest, replay golden or shipped lane key moves, and the store-access change narrows what a law can read
to what its lane key already names. Clean for this lens.
