# Pre-push review, agent line part 1: Executor lens

- Lens: Executor (`docs/code_review.md`). Commit `126efab0` on main `05556530`. Date 2026-12-28.
- Read: the commit message; the diff; in EXPORT, `core/stimuli/{wire,schema,receipts,timing,lanes,__init__}.py`,
  `core/law.py`, `core/physics.py` (`check_laws`, `run_tick`), `core/body/store.py` (`PointsDraft`),
  `core/body/tissue.py`, `core/body/needs/run.py`, `adapters/agents/streams.py`, `scripts/gate_rows_agents.py`, the two
  goldens, `tests/test_stimuli_{wire,rows}.py`, the O269 block of `tests/test_laws.py`, the agents blocks of
  `tests/test_tooling_config.py`, `sem_stimuli.md` §3.2, §4.2, §6.2, and the plan.
- Ran (in `<scratchpad>/mut_executor`, `simcore.__file__` confirmed there, one file group at a time, no `-n`):
  `test_stimuli_wire`, `test_stimuli_rows`, `test_laws`, `test_sem_lanes` (248 passed); `test_warmth`, `test_tissue`,
  `test_need_laws`, `test_formats`, `test_agents_worker_streams`, `test_refusals` (4256 passed, 1 skipped, 8 xfailed);
  `test_tooling_config`, `test_bodies_guards`, `test_heat` (127 passed; 3 failed only because the export isn't a git
  checkout: `git ls-files` exits 128). I mutated with a script that applies one textual change, runs the tests and
  then restores the file. After all the runs, `diff -rq` of `src/` and `tests/` against EXPORT was empty.

## Guard proofs (each removed, then restored; all red as the commit claims)

| Mechanism removed | Red |
|---|---|
| `PointsDraft.read`'s `_check_read` | `test_laws::…store_reads_declare[window]` |
| `PointsDraft.writable`'s `_check_read` | `[writable]` |
| orchestrator's `HeldFor` (`held=held`) | `[held]` |
| `check_laws` store-read check (whole) | both `test_the_tuple_refuses_store_reads…` cases |
| `check_laws`, only the "law writing none" half | `[a-law-writing-no-row]` |
| `store_reads` in `lanes.lane_key` | `test_a_lane_is_keyed…`, `test_each_thermal_row_is_keyed…` (core_temperature) |
| NeedLaw `store_reads` without module reads | 12 `test_warmth` Simulation tests |
| NeedLaw `store_reads` without plant inputs | 12 `test_need_run` tests (warmth has no plant inputs, so only the probe need covers this) |
| CouplingLaw `store_reads` → `()`, or without reads, or without writes | `test_need_run` (7, 2 and 2 failures). `test_need_laws`, `test_warmth` and `test_laws` stay green: only the probe coupling exercises it |
| Tissue `store_reads` without exchanges | 2 `test_tissue` tests |
| `_values` finiteness; `read_hex_float` finiteness | 2 `not_finite` cases; the hex test |
| BindingTable duplicate sensor; Binding duplicate site | their cases |
| `validate_bindings` stray-site check; SINGLE check | 2 cases; the single-site test |
| `read_bound_frame`'s `_version` | 3 `bad_version` cases |
| `receipt_kind` stage check; `hand_empty` check | the refusal test, at each assert |
| `_DIGEST` → `.+`; pid `isprintable`; receipts type check; reader's events check | each its case |
| closure test: `wire.py` importing `body.spec`; `checks.py` importing `digest` | `test_the_agents_surface…closed_under_imports` |

Edge cases probed and fine: `-0.0`, the smallest subnormal and the largest finite value round-trip bit for bit; a
NaN or ±inf hex is refused; uppercase, short, long and `str`-subclass hex are refused; a big-endian `>f8` or an
int array is refused `bad_shape`; an empty value array and an empty binding table both round-trip; a 257-entry value
list is refused after truncation; through the document path, a doubled sensor or doubled site is
`duplicate_key`, a float or bool version is `bad_version`, and 257 bindings is `over_budget`;
`apply_tick` at `L_us = 1` gives `observed + 1` and refuses 0, −1, `1.0`, `True` and a bad `tick_us`;
`npc_stream` takes `2**63 - 1` and refuses `2**63`. Every stimuli function's only callers are tests, as the plan
says (part 8 adds the shipped caller), so I don't count that as a no-caller finding.

## Findings

### EX-1 SHOULD-FIX: `core/physics.py::Physics.run_tick`, where non-store per-tick laws get the raw store and held view
**Defect.** O269 says "the store refuses any other read". It only does so for a law in `_store_laws`. A per-tick law
that writes no `body_points` field is handed the base `inputs`, `LawInputs(tick, store=store, held=held)`: the store
un-narrowed (so `_check_read` is off, since `_narrowed is None`) and `held` unwrapped. `check_laws` forbids such a law
from *declaring* store reads, but nothing stops it from *making* them, and `lane_key` never sees those reads.
**Failure scenario (run).** `<scratchpad>/exec_tools/probe_cell_law.py` builds a per-tick law with
`writes=()` and `store_reads=()`, which passes `check_laws`. In its step it calls `inputs.held.read("t.other", 1)` and
`inputs.store.read("t.own", 1)`. Both reads return `[0.0, 0.0]` and nothing is refused. A future per-tick cell law
(a body-to-air exchange, say) that reads `warmth.core` this way would feed a lane whose key leaves warmth out. That is
the A2 hole O269 closes for store laws. No shipped law does this today: `DEFAULT_LAWS` holds no per-tick cell law.
**Fix, verified.** I handed the two non-store branches `replace(inputs, store=None, held=None)`.
`test_laws`, `test_simulation`, `test_warmth` and `test_need_run` all stayed green (229 passed, 1 skipped,
8 xfailed), and the probe's read then raises.

### EX-2 SHOULD-FIX: `core/physics.py::check_laws` refuses a store law missing its own writes from `store_reads` only on a tick with a body
**Defect.** `writable` is a read (the commit says so), so every field a store law writes must be in its
`store_reads`. `check_laws` doesn't require that. Its docstring says it refuses "here, once, so a law is refused alike
on every tick", but this omission surfaces only when an actor holds a row.
**Failure scenario (run).** `<scratchpad>/exec_tools/probe_noactor.py`: a store law writing `t.own` with
`store_reads=()` passes `check_laws`, and a tick with no actors runs green. The first tick with one actor raises
`UndeclaredRead: t.law read 't.own'…` inside the window. So a world or test with no bodies passes, and the game stops
on the first join.
**Fix, verified.** I added `set(law.writes) & points <= set(law.store_reads)` to `check_laws`. The shipped laws
(tissue, need, coupling) pass across `test_laws`, `test_need_run`, `test_tissue`, `test_need_laws` and `test_warmth`.
The only red is `test_a_store_law_reads_only…[writable]`, which deliberately builds that law. It would have to probe
`writable` with `check_laws` bypassed, or the row could move to `check_laws`.

### EX-3 SHOULD-FIX: `core/stimuli/receipts.py::receipt_kind` gives a wrong kind for a code passed as its wire string
**Defect.** `CLASSES[code]` and `_SELF_STATE.get(code)` match a plain `str` by equality, but the branches compare by
identity (`code is _C.NO_IGNITER`, `code is _C.COALESCED`, `stage is Stage.SHAPE`). `Refused.__init__` normalizes
with `RefusalCode(code)` for exactly this reason. `receipt_kind` doesn't.
**Failure scenario (run).** `receipt_kind("no_igniter", Stage.STAGE_2)` returns `accepted`. It should be
`empty_handed`/`act_not_offered`, or refused for the missing `hand_empty`. `receipt_kind("coalesced",
Stage.VALUE)` returns `limit` where it should be `superseded`. `receipt_kind("coalesced", "stage 1, value")`
raises `AttributeError`. A stage-2 refusal is logged (`STAGES[STAGE_2].logged`), so layer 6 mapping from a logged
record's code string (part 9, or a replay) would silently deliver the wrong percept. mypy catches a literal, but not
a value decoded from JSON and typed loosely.
**Fix, unverified.** Normalize at entry with `RefusalCode(code)` and `Stage(stage)`, or refuse non-enum input with
`TypeError`.

### EX-4 SHOULD-FIX: the `sem_stimuli.md` §4.2 "constructor-site scan" for `BoundFrame` isn't built or tracked
**Defect.** §4.2 says "a constructor-site scan holds 'only `core.stimuli` builds one'" and that `__post_init__`
*refuses* writable arrays and arrays not on immutable `bytes`. `BoundFrame` now exists. No test scans its
construction sites (grep of `tests/` finds it only in `test_stimuli_wire.py`), and no checklist row, plan item or
backlog row schedules it. `__post_init__` also copies through `frozen()` instead of refusing. The copy is safe, but
it isn't what the design states.
**Failure scenario.** `simcore.adapters.agents` has `stimuli.wire` on its allowed surface, so worker code can call
`BoundFrame(...)` directly with a value it made itself, and nothing goes red. The design promises a guard that
doesn't exist, and nothing records the gap.
**Fix, unverified.** Either a scan test, or a deferral with its step as the trigger. Also correct §4.2's "refuses"
to say "copies" as an erratum, or make it refuse.

### EX-5 NIT: `core/stimuli/wire.py::RECEIPT_VERSION` and `schema.py::STIMULUS_SCHEMA_VERSION` have no reader and no tie
**Defect.** Both constants are defined and exported, but nothing reads or tests them. The plan's item 3 says
"Versions … for … `Receipt`, each refused when unknown". A receipt is refused only through `BoundFrame`'s version,
and nothing refuses an unknown `RECEIPT_VERSION`. Unlike `schemas.txt`, which pins each format's line together with
its version, nothing pins the receipt kinds or the row names together with their version.
**Failure scenario.** Add a receipt kind and update the §6.2 marker, or drop a row and update
`test_v1s_rows…`, and the tests go green with both versions still at 1. The log header's `receipt_version` (part 4)
then can't tell the two vocabularies apart.
**Fix, unverified.** One test asserting `(RECEIPT_VERSION, [k.value for k in ReceiptKind])` and
`(STIMULUS_SCHEMA_VERSION, row names)` as literal pairs, so a change to one forces a deliberate edit of the other.

### EX-6 NIT: `core/law.py::HeldFor.held` is a public field, so the unrestricted reader is one attribute away
**Defect.** `HeldFor` stores the raw `StoreReader` as a public dataclass field. `PointsDraft.rows` is public too.
Static typing hides both from a law (`LawInputs.held: StoreReader`), but nothing stops them at runtime, whereas the
cell gate keeps its gate private.
**Failure scenario.** A law that writes `inputs.held.held.read("warmth.core", a)` (or goes through `cast`) reads
past O269 unrefused, and its lane key misses the read.
**Fix, unverified.** Make the field private (`_held`), as the grid does with its gate.

### EX-7 NIT: `core/stimuli/wire.py::MAX_BINDINGS` is tied to `body.spec.MAX_POINTS` only by a comment, and its stated rationale is wrong
**Defect.** The comment says "a body declares at most 256 points per site set: one binding each". But `wire.py`
can't import `spec`, no test asserts `MAX_BINDINGS == MAX_POINTS`, and one point can feed two bindings
(`thermo_skin` and `noci_heat`), so "one binding each" doesn't bound the table.
**Failure scenario.** An archetype with 200 skin points that binds each point to both receptors needs 400
single-site bindings, which `validate_bindings` would accept. It is refused at `BindingTable` (`out_of_range`) or in
the document (`over_budget`). Separately, raising `MAX_POINTS` leaves a whole-skin `area_mean` binding over its
sites refused, and nothing goes red. The human has 58 skin points today, so nothing fails now.
**Fix, unverified.** Add a test pinning the relation, and correct the comment's derivation.

## Status

| Id | Severity | Where | Status |
|---|---|---|---|
| EX-1 | SHOULD-FIX | `core/physics.py::Physics.run_tick` | open |
| EX-2 | SHOULD-FIX | `core/physics.py::check_laws` | open |
| EX-3 | SHOULD-FIX | `core/stimuli/receipts.py::receipt_kind` | open |
| EX-4 | SHOULD-FIX | `core/stimuli/wire.py::BoundFrame` (§4.2 scan) | open |
| EX-5 | NIT | `wire.py::RECEIPT_VERSION`, `schema.py::STIMULUS_SCHEMA_VERSION` | open |
| EX-6 | NIT | `core/law.py::HeldFor` | open |
| EX-7 | NIT | `core/stimuli/wire.py::MAX_BINDINGS` | open |
