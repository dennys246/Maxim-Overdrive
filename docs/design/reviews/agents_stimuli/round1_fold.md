# Agent line part 1, review round 1: the author's folds

Round 1 read `126efab0` through six lenses (the `round1_*.md` reports here): 0 BLOCKER, 19 SHOULD-FIX, 16 NIT. This
note says what the author did with each finding, in the fold commit that follows `126efab0`. **The statuses are the
reviewers' to set in the delta round (O25)**; the column below is the author's claim, to be checked in the tree.

| Finding | The author's action | Where |
|---|---|---|
| ARCH-1, TB-2, EX-1 | a law writing no `body_points` field is handed neither the store's window nor the held store | `physics.py::Physics.run_tick`; `test_laws.py::test_a_law_that_writes_no_body_field_is_handed_no_store` |
| EX-2 | `check_laws` refuses a store law whose `store_reads` leave out a row it writes | `physics.py::_check_store_reads`; the tuple test's third case |
| TB-8 | the held view is built when the held store `is not None`, never on its truth | `run_tick` |
| EX-6 | `HeldFor`'s store is `_held`, so reaching round it is a ruff SLF001 failure in `src/` | `law.py::HeldFor` |
| ARCH-2 | `sem_stimuli.md` §5 states the closure over store reads; `sim_core.md` §5 points to it | both §5s |
| ARCH-3 | `receipts.py` and `timing.py` in §7.1's table, in §7.3's `stimuli-layers` order, and §6.2 names `stimuli.receipts` | `sem_stimuli.md` |
| ARCH-4, EX-7 | three counts: `MAX_SITES` (256, a binding's sites), `MAX_BINDINGS` (768, a table's bindings and a frame's values), each tied to the body by a test | `wire.py`; `test_stimuli_rows.py::test_the_wires_counts_are_the_bodys` |
| ARCH-5, WI-1 | owner ruling (a), recorded in O270: `AGENTS_SURFACE` gains `digest`; `wire.py` checks digests with `check_digest`, its regex copy gone, and holds `bindings_digest` for the worker to recompute | `wire.py`, `pyproject.toml`, `test_tooling_config.py`, §7.3, §7.1 |
| ARCH-6 | proposed deferred: the models allowlist lands with the tissue row's PR, which decides `CORE_TEMPERATURE`'s warmth import then | none |
| TB-1, WI-4 | a test sends 812 values; a one-short slice turns it red | `test_stimuli_wire.py::test_a_frames_document_holding_more_values_than_bindings_is_refused_not_cut` |
| TB-3, TB-5 | every echoed integer or list goes through `shown` | `wire.py`, `schema.py::validate_bindings`, `timing.py`; a 10**5000 test |
| TB-4 | `StimulusRow`, `row` and `receipt_kind` are "no input"; the two document readers are "partial" (repeated keys are the strict JSON codec's) | `gate_rows_agents.py` |
| TB-6 | proposed deferred: a frame is a channel message, so its receipts are bounded where the codec bounds a message's size; trigger: agent line part 3, the codec (`agents_3_codec.md`) | none |
| TB-7 | every count limit refuses `over_budget`, document or constructor | `wire.py` |
| TB-9, WI-7 | `apply_tick` refuses an observed or applied tick at 2**53 or more | `timing.py`; two tests |
| DR-1 | the apply rule's case at `2**53 - 2`; a float version turns it red | `test_stimuli_rows.py` |
| EX-3 | `receipt_kind` reads a code or stage given as its logged string as its member | `receipts.py::_member`; a test |
| WI-6 | `no_spawn` and `bindings_invalid` (a join's alone) have no receipt kind; the sweep lists every stage-2 code by hand, no default | `receipts.py::_JOIN_ONLY`; the sweep |
| EX-4 | a frame refuses a value array not deep frozen, never copying it (§4.2); a scan holds that only `core.stimuli` builds one | `wire.py::_deep_frozen`; two tests |
| EX-5 | proposed deferred: `RECEIPT_VERSION` and `STIMULUS_SCHEMA_VERSION` get a reader with the log header's fields, agent line part 8 | none |
| WI-2 | O268's wording made true to the format: each site an `{id}` object, as an archetype lists one (the declarative `ListOf` reads objects only); the owner's ruled field set is unchanged | O268 |
| WI-3 | the comment and docstring say the table carries and is read at its own version | `schema.py`, `test_formats.py` |
| WI-5 | the frame's document keys its version `schema_version`, its field's name, as an intent record does; §4.2's field name stands | `wire.py`, the golden |
| WI-8, DR (commit) | the fold commit's message corrects `126efab0`'s: 39 tests, not 36; the lane plant's red test is `test_laws`', not the stub's; and the >256-value path was untested | the fold commit |
| BF-1 | a test pins each row's reads | `test_stimuli_rows.py::test_each_row_reads_its_one_physical_source` |
| BF-2 | the gap's `closes_at` compares at the row's site as it then stands, naming the slow-node gap | the known gap |
| BF-3 | proposed deferred: whether 0.01 °C is finer than human central sensitivity is checked at O288's quantum re-derivation, with a cited value | none |
| BF-4 | §7.4's lint exemption reads "the module declaring it", which covers a row (schema) and a need (its module) | `sem_stimuli.md` §7.4 |

Not a finding, carried to the hand-off: nothing on the shipped path calls `npc_stream` yet, so the host's name-to-key
lookup is untested end to end until agent line part 2's integration (Determinism).
