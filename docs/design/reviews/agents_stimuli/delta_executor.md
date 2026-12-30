# Delta review, agent line part 1: Executor lens

- Lens: Executor (does the code do what it claims; can each test fail; were the plants real). Round: delta 1.
  Head `5f57d17a` (fold of `126efab0`).
- Read: `round1_executor.md`, `round1_fold.md`, the fold diff (32 files), the fold commit message; in EXPORT
  `core/physics.py`, `core/law.py`, `core/body/store.py` (`PointsDraft`, `Found`), `core/stimuli/{wire,receipts,
  timing,schema,lanes}.py`, the changed tests, `docs/plans/next_steps/agents_4_log.md`.
- Ran, in `<scratchpad>/delta_executor_copy` (`simcore.__file__` confirmed inside it; single files, no `-n`):
  `test_stimuli_wire` (62 passed), `test_stimuli_rows` (85 passed), `test_laws` (73 passed), `test_formats`
  (4069 passed), `test_tooling_config -k agents` (8 passed). Mutations applied one at a time by a script that
  restores the file after the run (`PYTHONDONTWRITEBYTECODE=1`); `diff -rq` of `src/` and `tests/` against EXPORT was
  empty before the copy was deleted. Round-1 probes rerun against the head: `<scratchpad>/exec_tools/probe_cell_law.py`,
  `probe_noactor.py`; new: `probe_delta.py`, `probe_rows.py` (same folder).

## Status of round-1 findings

| Id | Round-1 severity | Status | Evidence |
|---|---|---|---|
| EX-1 | SHOULD-FIX | **fixed** | `physics.py::Physics.run_tick` hands both non-store branches `blind` (`store=None, held=None`). The round-1 probe now raises `AttributeError: 'NoneType' object has no attribute 'read'` instead of reading. Held by `test_laws.py::test_a_law_that_writes_no_body_field_is_handed_no_store[a-cell-window]` and `[no-cell-window]`: I planted `inputs` back into each branch separately, and each turned its own case red. |
| EX-2 | SHOULD-FIX | **fixed** | `physics.py::_check_store_reads`' second check. The round-1 probe now fails at `check_laws` ("t.law writes ['t.own'], but its store reads [] leave them out") instead of on the first tick with an actor. Held by `test_the_tuple_refuses_store_reads…[a-store-law-not-reading-its-own-row]`, which turns red with the check off. The store's own line behind it, `PointsDraft.writable`'s `_check_read`, is held by the new `test_a_narrowed_store_hands_out_a_row_to_write_only_if_it_is_declared_read`, which turns red without that line. |
| EX-3 | SHOULD-FIX | **fixed** | `receipts.py::receipt_kind` → `_member`. `receipt_kind("no_igniter", "stage 2", hand_empty=False)` gives `act_not_offered`, `("coalesced", "stage 1, value")` gives `superseded`, and an unknown string or `3` raises `TypeError`. Held by `test_stimuli_rows.py::test_a_code_or_stage_given_as_its_logged_string_maps_as_its_member`, red with `_member` dropped. |
| EX-4 | SHOULD-FIX | **fixed** (a new NIT on the scan, D-EX-2) | `wire.py::_values`/`_deep_frozen` now refuse rather than copy, matching §4.2. Held by `test_a_bound_frame_refuses_values_not_deep_frozen…`: dropping the whole check turns 3 red, and weakening it to "not writeable" turns `[mutable-memory]` red. A frozen slice, a reversed view, an empty array and `np.frombuffer(bytes)` are accepted. `memoryview(bytes)` is refused, which is stricter than it needs to be but sound. A bytes-backed array refuses `setflags(write=True)`. `dataclasses.replace` with a writable array is refused. The scan, `test_only_the_stimulus_core_builds_a_bound_frame`, exists and is red on the commit's direct-call plant, but see D-EX-2. |
| EX-5 | NIT | **deferred** (by this reviewer), trigger **agent line part 4**, not part 8 | I refuse the proposed trigger. `RECEIPT_VERSION` and `STIMULUS_SCHEMA_VERSION` are read by the log header, and `agents_4_log.md` item 4 fills `receipt_version` and `stimulus_schema_version` "from part 1's versions" (item 6 refuses an unknown version by name). No `agents_8` brief exists. Trigger: part 4's start. The tie test (version paired with its vocabulary) lands there. The deferral exists only in `round1_fold.md` today. Record it in part 4's brief or `checklists.md` ("The agent line's PR") so part 4 inherits it. |
| EX-6 | NIT | **open** (half fixed) | `law.py::HeldFor._held` is private, so `inputs.held._held` is a ruff SLF001 failure in `src/` (`pyproject.toml` selects SLF001 and waives it only under `tests/**`). The finding's other half stands: `store.py::PointsDraft.rows` is public. `probe_rows.py` runs a narrowed store law with `store_reads=("t.own",)`: `inputs.store.rows["t.other"][1]` returns `[0.0, 0.0]` unrefused, while `inputs.store.read("t.other", 1)` raises `UndeclaredRead`. Only mypy stands in the way (`StoreDraft` has no `rows`), which is where `HeldFor.held` stood before. Fix, unverified: make `PointsDraft.rows` private and give `Bodies`/`commit` the accessor they need. Or record why the window's own rows stay public. |
| EX-7 | NIT | **fixed** | `wire.py::MAX_SITES`, `MAX_BINDINGS` (comment re-derived). `test_stimuli_rows.py::test_the_wires_counts_are_the_bodys` turns red at `MAX_SITES = 255` and at `MAX_BINDINGS = 767`. A 768-value frame round-trips through its document. A 768-binding document reads through `read_binding_table`. |

Counts: fixed 5, deferred 1, open 1, rejected 0.

## Fold-commit claims (my lens)

| Claim | Holds? |
|---|---|
| Lane plant (drop `store_reads` from `lane_key`) turns red `test_a_lane_is_keyed…` and the real-laws test, not the stub's | **Holds.** Red: `test_laws::test_a_lane_is_keyed_on_a_law_upstream_only_through_store_reads` and `test_stimuli_rows::test_each_thermal_row_is_keyed_on_tissue_and_warmth_through_the_store`. `test_sem_lanes` stays green. |
| `BINDING_TABLE_VERSION=2` turns 39 red: 32 formats, 6 rows, 1 wire | **Total holds, split doesn't** at the head. I measured 31 in `test_formats`, 7 in `test_stimuli_rows` and 1 in `test_stimuli_wire` (39). The split was probably taken before the fold added the version-carrying row test. Wire lens to judge. Not a defect. |
| Non-store laws handed full inputs: both cases red | Holds (each branch planted on its own). |
| `_check_store_reads`' new check off: the tuple test's third case | Holds. |
| `_check_read` removed from `writable`: the direct test | Holds. |
| `_JOIN_ONLY` dropped: 2 sweep cases; `_member` dropped: the string test | Holds (`no_spawn`, `bindings_invalid`; the string test). |
| `apply_tick` ceiling off: 2 red; float quotient: 2 red | Holds (the `2**53-2` case and the `(2**53-1, 1)` case for the float quotient). The observed-tick bound is a separate matter: see D-EX-1. |
| `read_bound_frame` sliced `[:MAX_BINDINGS]`: 1 red | Holds. |
| `MAX_BINDINGS = 767`: 1 red | **Understated, harmless.** 2 red: the counts test, and `test_formats::test_every_formats_schema_is_the_one_committed` (`schemas.txt`). |
| `_deep_frozen` bypassed: 3 red | Holds when the whole `if … raise` is removed (3). Removing only the `_deep_frozen` half gives 2. |
| A `BoundFrame(` call planted in `streams.py`: the scan red | Holds for a direct call. See D-EX-2 for the spellings it misses. |
| "Every reader refusal path tested" was false; the >256-value path has a test now | Holds: `test_a_frames_document_holding_more_values_than_bindings_is_refused_not_cut` turns red under the one-short slice. |

I did not rerun the CORE_TEMPERATURE→SKIN or lenient-digest plants, or the 4,907-test, mypy and lint totals.

## New findings

### D-EX-1 NIT: `core/stimuli/timing.py::apply_tick`'s observed-tick upper bound can't fail any test
**Defect.** The fold changed `observed < 0` to `not 0 <= observed < TICKS`. Because `L_us >= 1`, the result is always
greater than `observed`, so an observed tick at or past `2**53` is also refused by the new `applies >= TICKS` check,
with the same code. The only test of it, `test_the_apply_rule_refuses_a_bad_observed_tick_and_a_bad_tick_size`'s
`(2**53, OUT_OF_RANGE)` row, asserts only the code.
**Failure scenario (run).** Plant: `if not 0 <= observed:` (upper bound dropped). `test_stimuli_rows` and
`test_stimuli_wire` stay fully green, and `observed_tick=2**53` is then refused with `field="L_us"` and a message
blaming the latency. A caller that reads `.field` to tell the agent which input was wrong gets the wrong one. A test
that cannot fail is the Executor charter's concern. This one is a NIT because both paths refuse.
**Fix, unverified.** Assert `caught.value.field is None` (or the observed message) in that row, so the bound has a
red. Or drop the redundant bound and say the ceiling covers it.

### D-EX-2 NIT: `tests/test_stimuli_wire.py::test_only_the_stimulus_core_builds_a_bound_frame` misses an aliased constructor and `dataclasses.replace`
**Defect.** The scan matches a call whose `func` is a `Name` or `Attribute` spelled `BoundFrame`. It also scans only
`src/`, not `scripts/`.
**Failure scenario (run).** Two plants, each in a copy of `src/simcore/adapters/agents/streams.py`. The first,
`from simcore.core.stimuli.wire import BoundFrame as _Made; _Made(...)`, leaves the scan green. The second,
`dataclasses.replace(frame, tick=2)`, also leaves the scan green. Each builds a `BoundFrame` outside `core.stimuli`,
which is what §4.2's scan promises to catch. Values stay safe because `__post_init__` refuses a non-frozen array on
every path (I checked `replace`). So what leaks is only the provenance claim "only `core.stimuli` builds one".
**Fix, unverified.** Resolve import aliases (an `ImportFrom` alias of `BoundFrame` adds its `asname` to the watched
names), flag `replace(`/`dataclasses.replace(` outside `core.stimuli` in modules that import `BoundFrame`, and scan
`scripts/` as well. Or narrow §4.2's wording to what the scan holds.

No BLOCKER or SHOULD-FIX found in the fold diff. Under this lens I also checked these, and they are sound:
- `run_tick`'s `blind` keeps `tick`.
- `view = None if held is None else …` (TB-8).
- `read_bound_frame` freezes before construction, so the document path never meets `_values`' `TypeError`.
- `_member` turns an unknown string into `TypeError` rather than a wrong kind.
- the 257-binding table is valid at the constructor (in the test) and a 768-binding one at the document reader
  (probe).

## Verdict

The fold holds under the Executor lens. Five of my seven round-1 findings are fixed, each with a test I turned red by
deleting its mechanism. EX-5 is deferred, but to agent line part 4 (the log header's SEM slots), not part 8, and the
deferral needs to be written where part 4 will read it. EX-6 is half fixed: `PointsDraft.rows` still lets a narrowed
store law read an undeclared row unrefused at runtime. The commit message's plant claims hold. Two count details
differ (31/7/1 rather than 32/6/1; 2 red rather than 1 for `MAX_BINDINGS = 767`), and neither hides a defect. The two
new findings are NITs. Nothing here blocks hand-off. Before hand-off: fold or record EX-6's remainder, record EX-5's
deferral with the part-4 trigger, and fold or defer D-EX-1 and D-EX-2.
