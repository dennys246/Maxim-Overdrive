# Wire integrity: agent line part 1 (`phase1/agents-stimuli`), delta 1

- **Lens:** Wire integrity (`docs/code_review.md`)
- **Round:** delta 1 (the round-1 fold)
- **Head:** `5f57d17a` (fold diff `126efab0..5f57d17a`, 32 files)
- **Read:** `fold.diff` in full for `src/`, `scripts/`, `tests/`, O268, O270, `sem_stimuli.md` and `sim_core.md` hunks;
  `core/digest.py::check_digest`; `core/readonly.py::frozen`; `core/lines.py::TICKS`, `Join`;
  `host/intent_log.py::MAX_LINE_BYTES`; `host/recorder.py`'s line checks; `core/simulation.py`'s `registry` digest;
  `host/log_header.py::SCHEMES`; `core/intents.py`'s `schema_version` key; `sem_stimuli.md` §3.2, §4.2;
  `boundaries.md` §6.2 (the `join` line); `agent_channel.md` §4 and the codec's repeated-key line.
- **Ran** (in `<scratchpad>/delta_wire_copy`, `simcore.__file__` confirmed inside it, copy deleted after):
  `test_stimuli_wire.py` (62 passed), `test_stimuli_rows.py` (85 passed); a probe (`<scratchpad>/wire_probe.py`) of
  table and frame sizes, the empty frame, the old `version` key, frozen views; mutations, each restored and the
  `src/` tree diffed clean against the export afterwards:

| Mutation | Result |
|---|---|
| `read_bound_frame` sliced `[: MAX_BINDINGS]` | `test_stimuli_wire.py` 1 failed |
| both `check_digest` calls in `BoundFrame` removed | 4 failed |
| `check_digest` replaced by round 1's shape-only regex (any scheme) | 2 failed (the md5 and raw-1 cases) |
| frame document keyed `version` again (writer, reader, `_FRAME_KEYS`) | 4 failed (wire + the formats golden) |
| `_JOIN_ONLY = frozenset()` | `test_stimuli_rows.py` 2 failed |
| `apply_tick`'s `applies >= TICKS` check off | 2 failed |
| `BINDING_TABLE_VERSION = 2` | 31 + 7 + 1 = 39 failed (formats, rows, wire) |
| `MAX_BINDINGS = 767` | 1 failed |

## Status of round 1's findings

| Id | Round-1 severity | Status | Evidence |
|---|---|---|---|
| WI-1 | SHOULD-FIX | **fixed** | `wire.py::BoundFrame.__post_init__` calls `core.digest.check_digest` for both digests; `_DIGEST`/`_digest` are gone (grep: no regex copy left in `wire.py`). `AGENTS_SURFACE` gains `simcore.core.digest` (`test_tooling_config.py`, `pyproject.toml`, §7.3 row, O270 bullet). Held by `test_stimuli_wire.py::test_a_bound_frame_refuses_what_its_fields_refuse` (`md5/c14n-1:` and `sha256/raw-1:` cases → `bad_version`); a shape-only checker turns those 2 red (run). The frame's `registry_digest` is the header's `registry`, made by `digest()` (`simulation.py:260`), so c14n-1 is the right and only scheme for both slots. |
| WI-2 | SHOULD-FIX | **fixed**, with a caveat | O268 now says each site is an `{id}` object, as `_SITE`, the format and the golden do; §3.2 names no element form, so no second statement to drift. The caveat: this rewords an owner ruling on the coordinator's agreement, with the owner told, not asked. If the owner refuses the reword, WI-2 reopens, and the fix is then a format change before any log holds a table. |
| WI-3 | SHOULD-FIX | **fixed** | `schema.py::BINDING_TABLE`'s comment and `test_formats.py::test_only_the_intent_log_and_what_it_carries_are_held_by_others…`'s docstring now say the table carries and is read at its own version (O268). `boundaries.md` §6.2's `join` text says "at the header's version" only of the body instance, so nothing contradicts it. |
| WI-4 | SHOULD-FIX | **fixed** | `test_stimuli_wire.py::test_a_frames_document_holding_more_values_than_bindings_is_refused_not_cut` (812 values → `over_budget`). The one-short slice turns it red (run, 1 failed). |
| WI-5 | NIT | **fixed** | `wire.py::bound_frame_document`, `read_bound_frame` and `_FRAME_KEYS` key it `schema_version`, as `intents.py`'s record does (lines 297, 345); the golden `tests/fixtures/formats/v1/bound_frame.json` follows; a document keyed `version` is refused `unknown_field` (probe). The golden was edited in place at v1 with no bump, which is fine only because no released log or main ever held it (it was added in `126efab0` on this branch). |
| WI-6 | NIT | **fixed** | `receipts.py::_JOIN_ONLY` makes `no_spawn` and `bindings_invalid` at stage 2 a `TypeError`; the sweep's `_EXPECTED_STAGE_2` lists every stage-2 code with no `.get` default, so a new stage-2 code is a `KeyError` in the sweep until classed. `test_stimuli_rows.py::test_every_code_an_intent_can_be_refused_with_maps_to_its_kind`; dropping `_JOIN_ONLY` turns 2 red (run). |
| WI-7 | NIT | **fixed** | `timing.py::apply_tick` refuses an observed tick outside `[0, 2**53)` and an applied tick at or past it, using `lines.TICKS`, the same bound `lines.Join.apply_tick` holds. `test_stimuli_rows.py::test_an_agent_intent_that_would_apply_at_or_past_tick_2_53_is_refused` and the `2**53` case in `test_the_apply_rule_refuses_a_bad_observed_tick_and_a_bad_tick_size`; the ceiling off turns 2 red (run). |
| WI-8 | NIT | **fixed** | The fold message states 39, split 32/6/1, which is what I measured at `126efab0`. At `5f57d17a` the total is still 39 but the split is 31/7/1 (run); the message describes `126efab0`, so it holds. |

No deferral proposed by the author is mine (TB-6, EX-5, BF-3 and ARCH-6 belong to other lenses). Where one touches my
lens: EX-5 (no reader for `RECEIPT_VERSION`, `STIMULUS_SCHEMA_VERSION` until part 8) is the same header-slot gap my
round-1 contract table already listed; I have no objection, and the trigger I'd name is the part-8 PR that fills
`receipt_version` and `stimulus_schema_version` in the log header. TB-6 (a receipt cap at the codec, part 3) is
consistent with N-WI-1 below: both rest on a byte budget the carrier enforces.

**Counts:** 8 fixed, 0 deferred, 0 rejected, 0 open.

## New findings on the fold diff

### N-WI-1 SHOULD-FIX: the binding table's new 768-binding limit admits a table no `join` line can carry

- **Where:** `src/simcore/core/stimuli/wire.py::MAX_BINDINGS` (with `MAX_SITES`), `schema.py::BINDING_TABLE`, and
  O268's new sentence "A table holds at most 768 bindings"; against `host/intent_log.py::MAX_LINE_BYTES` (2**20) and
  `host/recorder.py`'s line checks.
- **Defect:** the fold triples the table's binding cap and writes it into an owner decision record as a contract
  number, but the table rides inline in a `join` line (`boundaries.md` §6.2), and a line has a 1 MiB budget, enforced
  by both the recorder (`over_budget`) and the reader. Nothing bounds the table's encoded size. Measured (probe, c14n
  text, short ids `s<i>`/`p<j>`): one binding over 256 sites is about 3,578 bytes, so the largest table the format and
  `BindingTable` accept is **2,729,388 bytes, 2.6× the line budget**; about 293 full-site bindings fit. At round 1's cap
  of 256 the same table was about 0.92 MB, just under the budget, so the fold moved this from "barely fits" to "does
  not fit". Longer ids (`Identity` allows 64 characters) make it worse. `validate_bindings` doesn't stop it: no rule
  forbids several sensors over the same sites, so an archetype with 256 skin points accepts such a table.
- **Failure scenario:** once part 4 fills `lines.Join.bindings` (today `None`), a join whose table passes the format
  and `validate_bindings` but holds more than about 293 area-mean bindings (or fewer with long ids, plus the inline body
  instance in the same line) fails at the recorder with `over_budget` on the join line itself. That is not §3.2's path
  (join logged, stage 2 refuses `bindings_invalid`, `agent_failed(build)` follows): the line is never logged, so no
  id is consumed and no `agent_failed` is recorded, and replay has nothing to say about the attempt. The 768 in O268 is
  a limit a producer can read and rely on, and it can't be reached.
- **Fix (unverified):** state a bound the carrier can hold, in one owner: either a total-sites cap across the table
  (about 1 MiB less the join's other fields, divided by the per-site cost, measured), or a statement in O268/§3.2 that
  a join line's byte budget also bounds the table, with the join writer refusing an over-budget table `over_budget` at
  stage 2 so §3.2's logged-refusal path still holds. **Deferral I would accept:** to agent line part 4, the PR that makes
  `lines.Join.bindings` carry a table, with that PR's trigger being a test that builds the largest table the format
  accepts and shows the join takes §3.2's path, never an unlogged recorder refusal. If deferred, O268's "768" sentence
  should say that the line budget also applies, so the record isn't wrong in the meantime.

Checked and not a finding:

- **Two version keys in one module.** The frame document keys `schema_version` (the field-name rule of
  `agent_channel.md` §4); the binding table keys `version` (a `Format` envelope, O268, §3.2's `{version, bindings}`).
  Each follows its own owner's rule, and the table's dataclass has no version field to name.
- **`bindings_digest`'s move to `wire.py`.** No reference to `schema.bindings_digest` remains in `src/`, `scripts/`,
  `tests/` or the designs (grep); the gate row moved with it; the digest is still `digest(binding_table_document(t))`,
  and `test_stimuli_wire.py::test_a_tables_digest_is_its_documents_and_one_a_frame_accepts` and
  `test_stimuli_rows.py` pin that.
- **Deep-frozen values.** `read_bound_frame` freezes what it reads; an empty frame (`[]`) round-trips (`frozen` of an
  empty array has a `bytes` base, probe); a strided view of a frozen array is accepted; a 768-value frame round-trips.
- **The two `partial` gate rows** cite the channel codec's repeated-key refusal, which `agent_channel.md` (the codec's
  line, "repeated keys") owns; the join's carrier, `intent_log`, decodes strictly too. Part 3 builds the codec; the
  rows say so honestly.
- **Count codes.** Every count limit now refuses `over_budget` (constructor and document paths), and `schemas.txt`
  moves only by the bindings limit (256 → 768), as the message says.

## The fold commit message, where it touches this lens

| Claim | Holds? |
|---|---|
| WI-8: "39 tests red, not 36: 32 in test_formats, 6 in test_stimuli_rows, 1 in test_stimuli_wire" | Yes for `126efab0`. At the fold head it is 39 split 31/7/1 (run). |
| "the bound frame's over-long value list had no test, and a one-short slice passed every test… It has one now" | Yes (run: 1 red under the slice). |
| `md5/c14n-1:` and `sha256/raw-1:` refused `bad_version` by name; `wire.py`'s regex copy gone | Yes (tests and grep). |
| "a lenient any-scheme digest check in wire.py: 2 red" | Yes (run: 2 failed). |
| "read_bound_frame sliced [:MAX_BINDINGS]: 1 red; MAX_BINDINGS = 767: 1 red" | Yes, both (run). |
| "apply_tick's ceiling off: 2 red" | Yes (run). |
| "_JOIN_ONLY dropped: 2 sweep cases" | Yes (run: 2 failed). |
| O268 reword "is what the format and golden already did" | Yes; round 1 found the same. |
| "MAX_BINDINGS = 768 … every receptor class of v1's rows bound alone at every point" | The arithmetic holds and a test ties it to the body (`test_the_wires_counts_are_the_bodys`), but the cap is not carriable on a `join` line: N-WI-1. |
| "256 single-site bindings plus one core binding are now a valid table" | Constructs as a `BindingTable` (the test); it is not run through `validate_bindings` against an archetype, so "valid" means type-valid. A wording point, not a defect. |
| "The document keys the version schema_version… as an intent record does" | Yes (`intents.py` keys records `schema_version`). |

## Verdict

All eight round-1 findings are fixed in the tree, each held by a test that I turned red by breaking what it guards.
WI-2's fix rests on an owner record reworded with the coordinator's agreement and the owner told, not asked, so it
holds only until the owner says otherwise.

The fold adds one new SHOULD-FIX, N-WI-1. The table's cap went from 256 to 768 bindings and is now written in O268,
but the largest table that cap admits is 2.6 times the `join` line's 1 MiB budget. It is latent, because no shipped
`join` carries a table yet. I accept deferring it to part 4 with the trigger named above, provided O268 says now that
the line budget bounds the table too. Otherwise it should fold in this branch. No BLOCKER.
