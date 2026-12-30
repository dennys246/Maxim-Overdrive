# Trust boundary lens: agent line part 1 (phase1/agents-stimuli), round 1

- Lens: Trust boundary (`docs/code_review.md`)
- Commit: `126efab0`, on main `05556530`
- Date: 2026-12-28
- Read: the commit message; the diff; in EXPORT `src/simcore/core/stimuli/{wire,schema,receipts,timing}.py`,
  `core/checks.py` (`shown`, `whole_number`, `known_keys`, `identity_key`), `core/schema.py` (`ListOf`, `Format.read`,
  `read_version`), `core/body/store.py` (`PointsDraft`), `core/law.py` (`HeldFor`, `StoreReader`), `core/physics.py`
  (`check_laws`, `run_tick`), `scripts/gate_rows_agents.py`, `scripts/lint_gates.py` header, `boundaries.md` §5.4,
  `sem_stimuli.md` §4.1–§4.3, `tests/test_stimuli_wire.py`, `tests/test_stimuli_rows.py`, the O269 tests in
  `tests/test_laws.py`.
- Ran (all in `<scratchpad>/mut_trust`, a copy of EXPORT; `simcore.__file__` checked to point there):
  - Hypothesis fuzz of `read_bound_frame` (3,000 examples), `read_binding_table` (3,000) and `read_hex_float` (2,000)
    over recursive JSON-like values (non-string keys, bools, ints to ±2^70, floats, unicode, fullwidth hex digits),
    whole documents and one-field edits of a valid one. Zero uncoded exceptions. Reach: frames hit `accepted` 0.58%,
    `bad_shape`, `unknown_field`, `bad_version`, `bad_identity_key`, `not_int`, `missing_field`, `unknown_kind`,
    `out_of_range`; tables hit `accepted` 0.95% and `bad_shape`, `bad_identity_key`, `bad_version`, `unknown_field`,
    `missing_field`. The fuzz did not reach `duplicate_key` or `over_budget` on tables; I hit those by hand (below).
  - Hand probes: 10^6-entry value list, 2×10^5 receipts, 10 MB digest and npc_key, ints of 401 and 5,001 digits,
    200,000-deep nested lists and dicts in every field, duplicate sensor and site, 257 bindings and sites, 10^6
    bindings, non-string keys, `version: true`/`0`, an unknown row name. All refused with a code except as reported.
  - Branch coverage of the four modules under `test_stimuli_wire.py` and `test_stimuli_rows.py`: 100% (wire,
    schema, receipts, timing).
  - Mutation and probe runs named in each finding.

## Findings

### TB-1 SHOULD-FIX `src/simcore/core/stimuli/wire.py::read_bound_frame`: the count-before-read cap's boundary is untested, and a truncating mutant passes

The reader slices the value list to `MAX_BINDINGS + 1` before reading any hex, so the constructor's `> MAX_BINDINGS`
check fires on an oversized list without reading all of it. No test sends the document path more than 256 values
(the Hypothesis round trip draws `max_size=MAX_BINDINGS`; the oversize test hits the constructor with `np.zeros(257)`).

Failure scenario, run: mutate the slice to `[:MAX_BINDINGS]` (an easy off-by-one). `tests/test_stimuli_wire.py`: 53
passed. Then `read_bound_frame({...valid frame..., "value": ["3ff0000000000000"] * 300})` returns a `BoundFrame`
with 256 values: a 300-value frame is silently truncated and accepted, so its values no longer line up with a
table that had them all. Fix (unverified): a document-path case with 257 values asserting `out_of_range`, and the
mutant must turn it red.

### TB-2 SHOULD-FIX `src/simcore/core/physics.py::Physics.run_tick` (with `core/body/store.py::PointsDraft._check_read`): a law that writes no `body_points` field reads the store unrefused

O269's runtime check fires only while the store is narrowed, and only store laws narrow it. Every other per-tick
law gets `inputs` unchanged: `store` is the open window, not narrowed, so `_check_read` passes everything, and
`held` is the raw `Found`, not a `HeldFor`. `check_laws` forbids such a law from declaring `store_reads`, so its
lane can't be keyed on what it reads either. The commit's claim ("the store refuses any other read") holds for store
laws only; for a cell law the rule "only a store law reads body_points fields" is declared but not enforced.

Failure scenario, run (probe in my copy, using `test_laws`' `_probe_store` and `_StoreLaw`): a per-tick law with
`writes=()`, `store_reads=()`, whose step calls `inputs.store.read("t.other", 1)` and `inputs.held.read("t.own", 1)`,
in a tuple beside a store law; `run_tick(cells=False, ...)` reads both rows and raises nothing. A later cell law
coupling cells to bodies (for example heat reading skin temperature) would make a row's lane miss a producer without
any error. Fix (unverified): hand a non-store law `replace(inputs, store=None, held=None)` or a zero-field `HeldFor`
plus a store narrowed with empty `reads`, and a test of each that goes red without it.

### TB-3 SHOULD-FIX `src/simcore/core/stimuli/wire.py::Receipt.__post_init__`, `::BoundFrame.__post_init__`, `src/simcore/core/stimuli/timing.py::apply_tick`: range refusals echo the raw integer

Each range message formats the integer with a bare f-string (`got {seq}`, `got {tick}`, `got {observed}`,
`got {latency}`), not `checks.shown`. §5.4 requires bounded echo for a registered gate.

Failure scenario, run: `read_bound_frame({... "tick": 10**400})` → `out_of_range` with a 448-character message (it
grows with the digits). With `tick = 10**5000`, `Receipt(10**5000, None, "accepted")`, a receipt
`seq = -10**5000`, or `apply_tick(observed_tick=-10**5000, ...)` / `latency_us=-10**5000`, the message's
`int.__str__` raises `ValueError: Exceeds the limit (4300 digits)` with no code, from four gates registered "meets".
Reach: a JSON parser refuses such an integer first (`json.loads` stops at 4,300 digits, and `strict_json` at 2^53),
so the wire can't carry it today. The constructors and `apply_tick` take `object`, though, and the gate rows claim
the contract on any input. Fix (unverified): `shown(seq)` and the like in the four messages, plus a 5,000-digit case.

### TB-4 SHOULD-FIX `scripts/gate_rows_agents.py::AGENT_GATES`: four statuses claim "meets" for code that doesn't meet §5.4

§5.4 says a gate that meets the contract raises one exception type (`ValueError` or a subclass), "never
`KeyError`/`TypeError` escaping", and refuses repeated keys through one strict loader.
- `schema.py::row` ("meets", `_ROWS`): `row("nope")` raises a bare `KeyError` (run). No test sends it an unknown name;
  the only call in the test is `row("core_temperature")`. Either it takes no input (then "no input") or it's a gate
  and needs a coded refusal and a test. If part 4 resolves a join's row name through it, that `KeyError` escapes.
- `schema.py::StimulusRow` ("meets"): it is built only from code constants and refuses only with `TypeError` (its own
  test expects `TypeError`). By the contract that is "no input".
- `receipts.py::receipt_kind` ("meets"): typed internal values (`RefusalCode`, `Stage`), only `TypeError`, and the
  commit itself calls an impossible pair a caller's error. That is "no input".
- `wire.py::read_bound_frame` and `schema.py::read_binding_table` ("meets"): they read already-parsed mappings, so the
  repeated-key half of §5.4 belongs to the codec (part 3) and to the intent-log reader. "partial: repeated keys are
  the codec's (agents part 3)" would be true. "meets" isn't.

Failure scenario: the registry tells the next reader that `row` is a hardened gate, so part 4 calls it on a logged
join's row name; a hand-edited log with an unknown row raises an uncoded `KeyError` in replay instead of
`bindings_invalid`. (`validate_bindings` itself uses `_BY_NAME.get`, so it is safe today.)

### TB-5 NIT `src/simcore/core/stimuli/schema.py::validate_bindings`: the stray-site list is echoed without `shown`

`f"names {stray}, ..."` prints every stray site. Run: 256 stray 64-character sites → a 16,940-character
`bindings_invalid` message. The bound comes from the table's own caps, not from `shown`. A join's refusal is logged,
so each invalid join can write a line that size. Fix (unverified): `shown(stray)`.

### TB-6 NIT `src/simcore/core/stimuli/wire.py::read_bound_frame` and `BoundFrame`: receipts have no count cap at the reader

Values are capped before they are read; receipts are not capped at all. Run: a frame with 200,000 receipts is
accepted in 1.7 s, every one built. §4.3 says `ActionLimits`' per-step intent cap bounds receipts at the producer,
and the host is the more trusted side of this channel, so it's defence in depth. But §5.4 ("budgets checked before
allocation") is what the "meets" row claims. Fix (unverified): a receipt cap derived from the intent cap × the
largest cognition divisor (a header constant, §4.3), counted before the loop.

### TB-7 NIT `wire.py::Binding`/`BindingTable` against `schema.py::BINDING_TABLE`: one rule, two refusal codes

257 bindings, or 257 sites in a binding, are refused `over_budget` by the document reader (`ListOf`) and
`out_of_range` by the constructors (run, both). An agent-facing or logged refusal for the same fact depends on the
path it took. The codes are a closed vocabulary that receipts and logs key on. Fix (unverified): pick one code
(probably `over_budget`, the schema's) in the constructors.

### TB-8 NIT `src/simcore/core/physics.py::Physics.run_tick`: `held and HeldFor(...)` relies on the reader's truthiness

The orchestrator wraps the held store only if it is truthy. `StoreReader` is a protocol, so any implementation with
`__len__` or `__bool__` (for example a held view whose length is its actor count, 0 before the first join) is passed
unwrapped. Run: a `StoreReader` with `__len__` returning 0, held to `_StoreLaw(store_reads=("t.own",),
held_read="t.other")`: `run_tick` raises no `UndeclaredRead`. Today's `Found` is a plain dataclass, always truthy, so
nothing is broken on the shipped path. Fix (unverified): `None if held is None else HeldFor(...)`.

### TB-9 NIT `src/simcore/core/stimuli/timing.py::apply_tick`: no ceiling, so the result can leave the wire's integer domain

`apply_tick(observed_tick=2**60, latency_us=10**30, tick_us=100_000)` returns `10000001152921504606846976` (run). No
cap on `L_us` or `observed_tick`, and no check on the result against 2^53 (`boundaries.md` §9.1). The design states no
`L_us` ceiling either (`sem_stimuli.md` §4.1, `npcs_and_sem.md` §9). If `L_us` is ever model-supplied, one intent can
be scheduled for a tick that never comes, and kept in a queue forever. Fix (unverified): a ceiling on `L_us` (a
contract number, so a design point for part 4) and a refusal of `apply_tick >= 2**53`.

## Checked and clean

- Every rejection path of the four modules is covered (100% branch), and the Hypothesis fuzz found no uncoded
  exception from `read_bound_frame`, `read_binding_table` or `read_hex_float` on any JSON-shaped input, including bools
  as ints, non-string keys, extra keys, deep nesting (200,000 levels, refused at the first type check without
  recursion) and non-ASCII hex digits. `version: true` is refused, a `str` subclass kind is refused, and a numpy
  `bool_` seq is refused.
- `read_hex_float` refuses NaN and both infinities by bits, and keeps -0.0's sign.
- `BINDINGS_INVALID` is registered (stage 2), raised only by `validate_bindings`, and each of its four causes is
  tested with the code asserted.
- `UndeclaredRead` inside a store law's narrowing (window `read`, `writable`, held) is enforced and tested; the
  commit's deletion proofs match the tests' shape. Bypass through `HeldFor.held` or `PointsDraft.rows` is a mypy
  error, since laws see only the `StoreReader`/`StoreDraft` protocols. `has` is not read-checked, by design ("narrows
  only reads").

## Status

| id | severity | where | status |
|---|---|---|---|
| TB-1 | SHOULD-FIX | `wire.py::read_bound_frame` | open |
| TB-2 | SHOULD-FIX | `physics.py::Physics.run_tick` | open |
| TB-3 | SHOULD-FIX | `wire.py::Receipt`, `::BoundFrame`, `timing.py::apply_tick` | open |
| TB-4 | SHOULD-FIX | `gate_rows_agents.py::AGENT_GATES` | open |
| TB-5 | NIT | `schema.py::validate_bindings` | open |
| TB-6 | NIT | `wire.py::read_bound_frame` | open |
| TB-7 | NIT | `wire.py::Binding`/`BindingTable` | open |
| TB-8 | NIT | `physics.py::Physics.run_tick` | open |
| TB-9 | NIT | `timing.py::apply_tick` | open |
