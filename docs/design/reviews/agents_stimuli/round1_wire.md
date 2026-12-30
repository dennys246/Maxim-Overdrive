# Wire integrity: agent line part 1 (`phase1/agents-stimuli`), round 1

- **Lens:** Wire integrity (`docs/code_review.md`)
- **Commit:** `126efab0` on main `05556530`
- **Date:** 2026-12-28
- **Read:** the commit message; the diff; `core/stimuli/{wire,schema,receipts,timing,__init__}.py`; `core/digest.py`,
  `core/checks.py` (`whole_number`, `identity_key`, `known_keys`), `core/readonly.py`, `core/schema.py::Format`,
  `core/lines.py` (join), `host/log_header.py` (SEM slots, `body_instance`), `adapters/agents/streams.py`,
  `core/agent_data.py`, `host/agent_channel.py`; `sem_stimuli.md` §2.1, §2.2, §3.2, §4.1–§4.3, §5, §6.2, §7.1, §7.3;
  `agent_channel.md` §4; `boundaries.md` §6.3 ("One digest form"); O268; the plan; `tests/test_stimuli_wire.py`,
  `tests/test_stimuli_rows.py`, the test_formats and test_refusals hunks; the goldens `bound_frame.json`,
  `binding_table.json` and the `schemas.txt` hunk; `scripts/gate_rows_agents.py`'s stimuli rows.
- **Ran** (in `<scratchpad>/mut_wire`, `simcore.__file__` confirmed there): `test_stimuli_wire.py`,
  `test_stimuli_rows.py`, `test_refusals.py` (167 passed); `test_formats.py` (4069 passed); probes of digest schemes,
  site form, key naming, receipt count, `apply_tick` bounds; mutations: drop the reader's value slice, slice to
  `MAX_BINDINGS`, `BOUND_FRAME_VERSION = 2`, `BINDING_TABLE_VERSION = 2`, each events check off (each restored).

## Contracts the diff touches

| Contract | Owner | Producers before → after | Consumers before → after | What each consumer gets |
|---|---|---|---|---|
| `BoundFrame` document (wire) | `sem_stimuli.md` §4.2; encodings `agent_channel.md` §4 | none → `bound_frame_document` (tests only) | none → `read_bound_frame` (tests only) | new; see WI-1, WI-4, WI-5 |
| Binding table document (persisted, held by others) | §3.2 / O268 | none → `binding_table_document` | none → `BINDING_TABLE` / `read_binding_table` (tests only; `lines.Join.bindings` still `None`) | new; see WI-2, WI-3 |
| `bindings_digest` | §3.2, O268 | none → `schema.bindings_digest` | none (load, frames: later parts) | `sha256/c14n-1` over the `{version, bindings}` document |
| `ReceiptKind` vocabulary | §6.2 marker | none → `wire.ReceiptKind` (marker test holds it) | `receipt_kind` | WI-6 |
| `RefusalCode.BINDINGS_INVALID` | `refusals.py` (append-only) | none → `validate_bindings` | `docs/generated/refusals.md`, `test_refusals.SHIPPED`, `receipt_kind` sweep | appended last; client reads codes by shape only (`net_session.gd`), unaffected |
| `npc_stream(..., stream_key: int)` (call) | O270 | — | tests only (grep: no src caller) | all call sites updated |
| `RUN_SEED_LIMIT`, `STREAM_KEY_MAX` move to `checks` | `checks.py` | `agent_data` → `checks` | `streams`, `agent_channel.hash_seed`, `agent_data._STREAM` | same values; no stale `agent_data.` import left (grep src/tests/scripts) |
| `StoreWindow.narrow(..., *, reads)` / `Law.store_reads` | `sim_core.md` §5, O269 | — | `physics.Physics` and every test call site (grep: 15 sites, all pass `reads=`) | required keyword, so a missed site is a TypeError |
| `apply_tick` (call) | §4.1 | — | tests only | WI-7 |
| Header slots `bound_frame_version`, `receipt_version`, `stimulus_schema_version` | `boundaries.md` §6.3 | still null (nothing fills them from `BOUND_FRAME_VERSION`, `RECEIPT_VERSION`, `STIMULUS_SCHEMA_VERSION`) | replay's SEM judge | unchanged; the constants have no reader yet, as the plan's "callers are tests until part 8" allows |

Callers: every new path's only caller is tests, as the plan states ("Its only callers are tests until part 8", O19),
so no "fix without a caller" finding.

Canonical encodings, checked: a float has one form (16 lowercase hex, uppercase and wrong width refused, every NaN
payload and both infinities refused, `-0.0` kept as `8000000000000000`, distinct from `0.0` by design and round-tripped
bit for bit); integers are `int` only (`whole_number` refuses bool and float); `events` only `[]`; `pid` null or
printable ASCII. The exceptions are WI-1 (digest scheme) and WI-5 (key name).

## Findings

### WI-1 SHOULD-FIX: the frame's digest check is a second copy of the digest contract, and accepts any scheme

- **Where:** `src/simcore/core/stimuli/wire.py::_digest` (and `_DIGEST`)
- **Defect:** `boundaries.md` §6.3 ("One digest form"): "a new hash or serialisation is a new prefix, refused by name.
  One canonicalizer, in `simcore/core/digest.py`", whose `check_digest` refuses an unknown scheme `bad_version`.
  `wire.py` copies `digest.py`'s regex and keeps only its shape, so any `x/y-N:` prefix passes. The rule now lives
  in two places (B36), and the copy has already dropped half of it.
- **Failure scenario:** `read_bound_frame(golden | {"bindings_digest": "sha256/raw-1:" + "ab"*32})` (a tick digest in
  the wrong slot), or `"md5/c14n-1:…"`, or a future `sha256/c14n-2:…`: each is read as a valid frame (probe output:
  "frame accepts …" for all three; `check_digest` refuses each `bad_version`). The worker's equality check then
  refuses it as a table mismatch, not as an unknown version, so the error names the wrong cause. If `digest.py`'s
  form changes, `wire.py`'s copy refuses every new digest.
- **Fix (unverified):** call `digest.check_digest` (it imports only `refusals`, so adding `core.digest` to
  `AGENTS_SURFACE` keeps the surface closed; the closure test would show it). That's a surface change for
  Architecture to rule on.

### WI-2 SHOULD-FIX: the binding table's site form is not the one the owner's ruling states

- **Where:** `src/simcore/core/stimuli/schema.py::_SITE`, `BINDING_TABLE`; `wire.py::binding_table_document`;
  `tests/fixtures/formats/v1/binding_table.json`
- **Defect:** O268 (owner, the ruling §3.2 cites) states each binding's `sites` is "a non-empty list of site ids". The
  format reads and writes a list of objects, `[{"id": "body"}]`. That choice appears only in a code docstring ("as an
  archetype lists one"), not in §3.2 or O268. The element shape is contract: it is what the `join` line carries, and
  it is inside `bindings_digest`, so changing it later changes every digest a log or `load` holds.
- **Failure scenario:** a part 3/8 producer that follows O268 and writes
  `{"sensor": "c", "row": "core_temperature", "sites": ["body"], "receptor": "thermo_core"}` is refused `bad_shape`
  (probe; `test_the_binding_tables_document_is_refused_on_every_path` even asserts that refusal).
- **Fix:** make one of the two match the other before any log holds a table: the owner amends O268 / §3.2 to say
  `{id}`, or the format takes strings. Unverified either way.

### WI-3 SHOULD-FIX: "read at the header's version" is claimed for the binding table, but nothing does that

- **Where:** `src/simcore/core/stimuli/schema.py::BINDING_TABLE` (comment `held_by_others=True,  # … read at the
  header's version as its body is`); `tests/test_formats.py::test_only_the_intent_log_and_what_it_carries_are_held_by_others…`
  docstring ("so is a join's binding table")
- **Defect:** the body instance follows Wire S4: its document carries no version, and `lines.read_line` puts the
  header's `body_instance` version in. The binding table does the opposite: O268 makes it `{version, bindings}`,
  `Format.read` reads that inline version, the golden carries `"version": 1`, and `log_header` has no slot for a
  binding table version. So the claim in the comment and the test docstring is false, and two rules for "which version
  governs a held inline document" now stand side by side.
- **Failure scenario:** part 4 wires the join's table following the comment, the way `body_instance` works: it strips
  `version` from the inline table and looks for a header slot that doesn't exist. Either the header format grows a
  slot this design never planned, or the inline version stays and the comment was wrong. Both lose the review that
  should have settled this now, on a format other people hold.
- **Fix (unverified):** state which rule holds (O268's inline version seems to be the ruled one) and correct the
  comment and docstring to match.

### WI-4 SHOULD-FIX: the reader's value cap has no test; an off-by-one silently truncates a frame

- **Where:** `src/simcore/core/stimuli/wire.py::read_bound_frame` (`[: MAX_BINDINGS + 1]`); `tests/test_stimuli_wire.py`
- **Defect:** no test feeds a document with more than 256 values. Only the constructor's cap is tested
  (`np.zeros(MAX_BINDINGS + 1)`). The commit says "every reader refusal path tested", which this contradicts.
- **Failure scenario (run):** mutate the slice to `[: MAX_BINDINGS]`. All 132 tests in `test_stimuli_wire.py` and
  `test_stimuli_rows.py` pass, and a 300-value document reads as **256 values, accepted**: an NPC's frame silently
  drops its last bindings and shifts nothing visible. The shipped code refuses the same document `out_of_range`
  (checked). Dropping the slice altogether also stays green (that one only costs decode time).
- **Fix (verified by the probe above, not as a committed test):** a document case with `MAX_BINDINGS + 1` values,
  expecting `OUT_OF_RANGE`. Under the truncating mutation it reads instead of refusing, so it would go red.

### WI-5 NIT: the frame document's `version` key is not its field name, against §4's encoding rule

- **Where:** `src/simcore/core/stimuli/wire.py::bound_frame_document`, `read_bound_frame`, module docstring
- **Defect:** `agent_channel.md` §4 (the encoding's owner) and `wire.py`'s own docstring say "a dataclass as an object
  keyed by its field names". The field is `schema_version`, but the key is `version`. The other seven keys follow
  the rule.
- **Failure scenario:** part 3's channel codec encodes dataclasses generically by field name, as §4 tells it to,
  and emits `schema_version`. `read_bound_frame` refuses it `unknown_field` (probe). Either the rule or the key needs
  an exception written down. Using `version` matches every other format's envelope, so amending the rule may be the
  better fix.

### WI-6 NIT: a join's refusal maps to `accepted`, and the sweep can't catch a new code mapped wrong

- **Where:** `src/simcore/core/stimuli/receipts.py::receipt_kind`;
  `tests/test_stimuli_rows.py::test_every_code_an_intent_can_be_refused_with_maps_to_its_kind`
- **Defect:** `BINDINGS_INVALID` is a stage-2 code, so `receipt_kind(BINDINGS_INVALID, STAGE_2)` returns `accepted`.
  §3.2 answers a refused join with `agent_failed(build)`, not a receipt, and the module's docstring treats a load as
  "no receipt kind, a programming error". The sweep's oracle `_expected` copies the implementation's default
  (`.get(code, ACCEPTED)`), so its comment "a new code lands here with no mapping to forget" doesn't hold: this
  commit's own new code was mapped to `accepted` without anyone deciding it.
- **Failure scenario:** part 9 computes a receipt for every stage-2 outcome in a merge. A refused join then yields a
  `(seq, null, "accepted")` receipt that the NPC can perceive, saying its join succeeded.
- **Fix (unverified):** raise `TypeError` for codes that never answer an agent's intent (join and leave codes), as
  is already done for stages.

### WI-7 NIT: `apply_tick` can return a tick outside the wire's integer range

- **Where:** `src/simcore/core/stimuli/timing.py::apply_tick`
- **Defect:** no upper bound on the result. A record's `apply_tick` is a wire and log integer below 2⁵³
  (`boundaries.md` §9.1).
- **Failure scenario (run):** `apply_tick(observed_tick=5, latency_us=2**80, tick_us=100000)` returns
  12089258196146291753, and `observed_tick=2**53-1, latency_us=1` returns 2⁵³. Neither is refused. The first strict-JSON
  writer or reader downstream fails, far from the cause. It's a NIT only because the source of `L_us` (agent or data)
  isn't fixed yet.

### WI-8 NIT: the commit's version-bump count doesn't reproduce

- **Where:** the commit message ("Binding table: at version 2, 36 of its format tests go red")
- **Defect / scenario (run):** `BINDING_TABLE_VERSION = 2` turns **39** red across `test_formats.py` (32),
  `test_stimuli_rows.py` (6) and `test_stimuli_wire.py` (1). The guard holds. The number is just wrong, or names an
  unstated file set. The BoundFrame claim reproduces: at version 2 the golden test goes red, 1 failed.

## Status

| Id | Severity | Where | Status |
|---|---|---|---|
| WI-1 | SHOULD-FIX | `wire.py::_digest` | open |
| WI-2 | SHOULD-FIX | `schema.py::BINDING_TABLE` / O268 site form | open |
| WI-3 | SHOULD-FIX | `schema.py::BINDING_TABLE` comment, `test_formats` docstring | open |
| WI-4 | SHOULD-FIX | `wire.py::read_bound_frame` value cap | open |
| WI-5 | NIT | `wire.py::bound_frame_document` key | open |
| WI-6 | NIT | `receipts.py::receipt_kind` | open |
| WI-7 | NIT | `timing.py::apply_tick` | open |
| WI-8 | NIT | commit message | open |
