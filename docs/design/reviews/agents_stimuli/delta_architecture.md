# Delta review, Architecture lens: agent line part 1 (`phase1/agents-stimuli`)

- **Lens:** Architecture (separation of concerns, layers and import contracts, one owner per contract, band-aids,
  invariants in types).
- **Round:** delta 1. **Head:** `5f57d17a` (fold of `126efab0`).
- **Read:** my round-1 report, `round1_fold.md`, the fold diff (`<scratchpad>/fold.diff`, every `src/`, `scripts/`,
  `pyproject.toml`, `tests/_imports.py` hunk and the `sem_stimuli.md`, `sim_core.md`, O268, O270 hunks in full), and in
  the export: `core/lines.py`, `core/readonly.py`, `core/digest.py` imports, `tests/test_tooling_config.py`'s
  `AGENTS_SURFACE`, the new tests in `test_laws.py`, `test_stimuli_rows.py`, `test_stimuli_wire.py`.
- **Ran** (in my copy `<scratchpad>/delta_arch_copy`, `simcore.__file__` confirmed there; copy deleted afterwards):
  `tests/test_laws.py` (73 passed), `tests/test_stimuli_rows.py` (85 passed), `tests/test_stimuli_wire.py` (62 passed),
  `tests/test_tooling_config.py -k "agents or surface or membrane"` (11 passed), `lint-imports --no-cache` (18 kept, 0
  broken; no cache written). Plants: ARCH-1's fix reverted (`blind` back to `inputs` in both non-store branches):
  `test_a_law_that_writes_no_body_field_is_handed_no_store` red in both cases; `MAX_SITES = 255`:
  `test_the_wires_counts_are_the_bodys` red. A grimp probe of `simcore.core.stimuli.timing`'s imports (NEW-1).

## Status of round-1 findings

| Id | Round-1 severity | Status | Evidence |
|---|---|---|---|
| ARCH-1 | SHOULD-FIX | fixed | `core/physics.py::Physics.run_tick` hands every non-store per-tick law `blind = replace(inputs, store=None, held=None)` in both the cell-window and no-window branches. Held by `tests/test_laws.py::test_a_law_that_writes_no_body_field_is_handed_no_store` (both cases); I reverted the fix in my copy and both went red. |
| ARCH-2 | SHOULD-FIX | fixed | `sem_stimuli.md` §5 now says the closure runs over "declared reads, store reads, writes and Topology requests (O195, O269)"; `sim_core.md` §5's `store_reads` bullet points to `sem_stimuli.md` §5 for lanes and no longer states the rule. Code side held by `tests/test_laws.py::test_a_lane_is_keyed_on_a_law_upstream_only_through_store_reads`. |
| ARCH-3 | SHOULD-FIX | fixed | `sem_stimuli.md` §7.1 gains the row `core/stimuli/receipts.py`, `timing.py`; §7.3's `stimuli-layers` order reads `frame \| schema \| receipts \| timing` above `wire`, which matches the code (`receipts` imports `wire`; `timing` imports nothing in `stimuli`); §6.2 names `stimuli.receipts`. Documentation only; the contract that enforces it lands with the tissue row's PR, as before. |
| ARCH-4 | SHOULD-FIX | fixed | `core/stimuli/wire.py::MAX_SITES` (256) bounds a binding's sites and `MAX_BINDINGS` (768) a table's bindings and a frame's values; `schema.py::_BINDING` uses `MAX_SITES`. Held by `tests/test_stimuli_rows.py::test_the_wires_counts_are_the_bodys` (`MAX_SITES == body.spec.MAX_POINTS`, `MAX_BINDINGS == receptors × MAX_POINTS`, and my round-1 failure case, 256 single-site bindings plus a core binding, now builds); `MAX_SITES = 255` turned it red. The 768 value is recorded in O268. |
| ARCH-5 | SHOULD-FIX | fixed | Owner ruling (a), recorded in O270. `simcore.core.digest` is off `agents-reads-body-frames`' forbidden list and in `tests/test_tooling_config.py::AGENTS_SURFACE`; `digest.py` imports only stdlib and `refusals`, so the surface stays closed (`test_..._closed_under_imports` passes, and I checked its imports). `wire.py::bindings_digest` and `check_digest` replace `schema.bindings_digest` and the regex copy `_digest`; no other caller of the old name remains in `src/`, `tests/` or `scripts/`. Held by `tests/test_stimuli_wire.py` (recompute test at its line 137) and the surface tests. |
| ARCH-6 | NIT | deferred (accepted) | Proposed deferral accepted: today's code doesn't hit the conflict, and the models allowlist doesn't exist yet. **Trigger:** the tissue row's PR, which lands the §7.3 models allowlist and must say whether `core_temperature`'s model reads warmth's field through its row in `schema.py` or the allowlist admits need modules. Caveat: the deferral is recorded only in `round1_fold.md`; nothing in `docs/plans/checklists.md` under the tissue row carries it, so whoever builds that PR won't see it unless they read this review. A one-line checklist item there would make the trigger real (author's call, as it is a NIT). |

Counts: 5 fixed, 1 deferred, 0 rejected, 0 open.

The other proposed deferrals (TB-6, EX-5, BF-3) aren't mine; I set no status on them.

## New findings in the fold diff

### NEW-1 NIT `src/simcore/core/stimuli/timing.py::apply_tick`: the tick ceiling comes from `core.lines`, so agent-intent timing now depends on the lifecycle-lines module and, through it, the body

**Defect.** The fold adds `from simcore.core.lines import TICKS`. `lines.py` holds the `join`/`leave`/`agent_ready`/
`agent_failed` lines and imports `simcore.core.body.spec` (a join carries a body instance). The grimp probe gives the
chain `stimuli.timing -> core.lines -> core.body.spec`, a new edge the fold doesn't mention. `apply_tick` computes an
**intent's** apply tick, and an intent's tick bound is `core.intents._TICKS` (private). The 2**53 bound now has six
spellings in `src/` (`intents._TICKS`, `lines.TICKS`, `wire.SEQ_LIMIT`, `checks.RUN_SEED_LIMIT`,
`host/log_header.TICK_MAX`, `strict_json.JSON_INT_MAX`). Most were there before; the fold adds one consumer and picks
the owner whose concern is furthest from this one. No contract breaks: `body-protected` allows `simcore.core.stimuli`,
and `timing` is off the adapters' surface.

**Failure scenario.** A later change to a line's tick range in `lines.py` (lines are keyed differently from intents,
`apply_tick` there starts at 1) moves the agent-intent ceiling with it, and `apply_tick` then accepts an intent the
intent log refuses, or the reverse, with no test comparing the two. Separately, when §7.3's `stimuli-layers` lands, a
reader of `timing.py` (the "pure function, no state" module) finds that it reaches the body through `lines`.

**Fix, unverified.** One public home for the wire's integer ceiling (boundaries.md §9.1) in a module everything here
may already import, `core.checks` (on `AGENTS_SURFACE`), and have `timing.py`, `wire.SEQ_LIMIT`, `lines.TICKS` and
`intents._TICKS` take it. Failing that, at least import the intent's own bound rather than the lines'. NIT because the
values agree today and no contract is broken; a narrower step only for this branch is to say in the fold note that the
edge exists.

### NEW-2 NIT `src/simcore/core/stimuli/wire.py::_deep_frozen`: the test for "nothing can make this writable" lives outside `core.readonly`, which owns how such an array is made

**Defect.** `readonly.frozen` defines a frozen array by its construction (a copy whose memory is an immutable
`bytes`, `np.frombuffer(...).reshape`). `wire._deep_frozen` re-encodes that construction from the other side (walk
`.base` while it's an ndarray, every level not writeable, end in `bytes`). One property, two modules that each know
the implementation.

**Failure scenario.** `readonly.frozen` changes its backing (a read-only `memoryview` or an `mmap`, say, which also
can't be made writable). Every `BoundFrame` built from `frozen(...)` then fails `__post_init__` with
`TypeError: a BoundFrame's value is an array readonly.frozen made`, because the predicate in `wire.py` still demands a
`bytes` base. Tests would go red at once, so it's a maintenance trap, not a silent bug.

**Fix, unverified.** Put the predicate in `core/readonly.py` beside `frozen` (say `is_frozen`), and have
`wire._values` call it. `readonly` is already on `AGENTS_SURFACE`, so the surface doesn't change.

### Checked, no finding

- `physics._check_store_reads`: split along its concern, under the size limits; the third case
  (`a-store-law-not-reading-its-own-row`) refuses at construction what would otherwise raise `UndeclaredRead` on the
  first tick.
- `law.HeldFor._held`: SLF001 is selected for `src/` and waived only for tests (`pyproject.toml` lines 86 and 93), so
  the commit's claim holds for engine code. The only constructions are positional (`physics.py`, `test_laws.py`), so
  the rename broke no caller.
- `receipts.py`: normalizing a logged string with `RefusalCode(...)`/`Stage(...)` follows `Refused.__init__`'s
  precedent; the `_JOIN_ONLY` hand list is held by the sweep with no default, so a new stage-2 code can't be classed
  by accident.
- `tests/_imports.py` gains `numpy.ndarray` for the core, needed by `_values`' `isinstance`; nothing broader.
- The `gate_rows_agents.py` reclassification follows the moved symbols (`bindings_digest` row now under `wire.py`).
- `sem_stimuli.md`'s cut "Bars" paragraph now points to the standards' three kinds rather than restating them, which
  is the one-owner direction; I checked that no rule from it is lost (CLAUDE.md states all of them).

## Fold commit message, claims on this lens

| Claim | Holds? |
|---|---|
| `run_tick` hands a law writing no `body_points` field neither the store's window nor the held store | Yes; plant red in both cases. |
| `_check_store_reads` split from `check_laws`, also refusing a store law that leaves out a row it writes | Yes. |
| The held view is built when `held is not None` | Yes (`view = None if held is None else HeldFor(...)`). |
| `HeldFor`'s store is `_held`, so reaching round it fails ruff SLF001 in `src/` | Yes, for `src/` (tests are exempt by config). |
| `AGENTS_SURFACE` gains `digest`, which imports only `refusals`; the regex copy is gone; `bindings_digest` moves to `wire.py`; the forbidden list, surface test, §7.3 and §7.1 follow | Yes, all checked in the tree. |
| `MAX_SITES` = 256 and `MAX_BINDINGS` = 768, each tied to the body by `test_the_wires_counts_are_the_bodys`; 256 single-site bindings plus a core binding now valid | Yes; plant red. |
| `sem_stimuli.md` §5 owns the lane closure over store reads, `sim_core.md` §5 points to it | Yes. |
| §7.1 and §7.3 name `receipts.py` and `timing.py`; §6.2 names `stimuli.receipts` | Yes. |
| `lint-imports` 18 kept | Yes (my run). |
| "Both designs within budget (5,872 of 5,873; 3,737 of 3,737)" | Not checked: I didn't recount words. |
| (omission) `apply_tick`'s ceiling comes with a new import of `core.lines` | Not stated; see NEW-1. |

## Verdict

Every Architecture finding from round 1 is fixed or deferred with a trigger: 5 fixed, ARCH-6 deferred to the tissue
row's PR (accepted). The fold adds no BLOCKER and no SHOULD-FIX on this lens. It adds two NITs, both about which module
owns something: NEW-1 (`timing.py` takes the 2**53 bound from `core.lines`, so it now reaches the body) and NEW-2
(`_deep_frozen` belongs in `readonly`). Both are the author's call. From the Architecture lens, nothing here needs
another round.
