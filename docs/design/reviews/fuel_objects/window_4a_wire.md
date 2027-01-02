# 6.0b PR (4a), the composed window: round 1, Wire integrity

Reader: Wire integrity. Read from `w4a_full1.patch` applied to 4fe800e3, in the reader's own export (`<export>`).
The sealed set was not in the export and was excluded from every search.

## What was run

- Import proof: `python -c "import simcore; print(simcore.__file__)"` printed `<export>/src/simcore/__init__.py`.
- Tests (PYTHONPATH=src, PYTHONDONTWRITEBYTECODE=1, `-p no:cacheprovider`, `-n 4` at most), all green on the patch:
  `test_fuel_objects`, `test_ownership`, `test_scene_fuel`, `test_scene_v1` (362 passed, 2 xfailed);
  `test_replay` (46), `test_inputs` (90), `test_tick_digest` (22), `test_checkpoint` (34), `test_digest_numbers` (5),
  `test_golden_fuel` + `test_fuel_fixtures` (57).
- `scripts/lint_standards.py`: PASS, 0 findings. `ruff check` on every changed Python file: clean.
- `lint_gates.check_gates` over src, scripts and tests: `[]`. With the row renamed back to `FuelStore.draft` it reports
  both "`FuelStore.drafting` is an entry point with no row" and "`FuelStore.draft` names no public callable", so the
  renamed row is right and checked.
- Mutation probes (each restored and diffed clean afterwards):
  1. Fuel window moved inside the grid's (`World.writing`): `test_the_fuel_commits_only_after_the_cells_have` red.
  2. `drafting` commits in `finally` (commits on a raise): 4 red (two store tests, two world tests, and
     `test_scene_fuel::test_a_refused_entry_leaves_the_store_unchanged`).
  3. `drafting`'s one-at-a-time check removed: `test_the_store_has_one_window_at_a_time` red.
  4. `World.writing` without the fuel window: 4 red in `test_fuel_objects`.
  5. `drafting` always commits and bumps the version (even unchanged): 3 red in `test_fuel_objects` and 4 red in
     `test_tick_digest`, including `test_the_digest_of_one_tick_of_a_world_with_fuel_is_its_golden_bytes` and
     `test_ticks_that_leave_the_store_rehash_none_of_member_10_...`. So the shipped tick path's "version moves only
     when the tables do" is held by the golden digests.
  6. The grid's own one-owner check (`window.py::_refuse_a_second_owner`) disabled: see W1.

## Contract table

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets |
|---|---|---|---|
| Call `FuelStore.draft` / `FuelStore.commit` (removed) | `fuel.py` → gone | `world_of_inputs.constructed`, tests → none. Search of src, scripts, tests, tools, client, docs (outside reviews and decision records) for `FuelStore.draft`, `FuelStore.commit`, `store.draft`, `.draft()`, `store.commit`: no caller left. `body/world.py` and `simulation.py` `draft()`/`commit(` are the body stores', unrelated | — |
| Call `FuelStore.drafting` (new context manager) | `fuel.py` | `World.writing` (every tick that runs, via `Simulation._run`), `world_of_inputs.constructed` (via `from_scene` and `from_documents`), tests | a `FuelDraft`; commit on clean exit iff the tables changed, version + 1 |
| Lifecycle: the store's window | — → `_open` set after the draft is built, cleared in `finally` on every exit | — | a raise before `yield` leaves it closed; a raise in the body clears it and skips the commit |
| Gate row `fuel.py::FuelStore.draft`, `::FuelStore.commit` → `::FuelStore.drafting` | `gate_rows_fuel.py` | `lint_gates.check_gates` | verified above |
| Ownership scan `OWNED_CALLS` | + `drafting` (world.py, world_of_inputs.py), `constructed`, `check_documents` (simulation.py) | `test_only_each_writers_owner_...`, `test_each_owned_call_is_made_...`, `test_the_token_scan_catches` (three new plants) | src only, by call name |
| Test helper `tests/_fuel.py::draft_of` | new | 17 call sites in tests | a `FuelDraft` no store will adopt |
| Claims: module docstrings of fuel.py, world.py, world_of_inputs.py; `Scene.build`, `World.writing`, `FuelDraft`, `FuelStore.drafting` docstrings; checklist entries PR (4a), PR (4b) | | | checked below |

Shipped path: `Simulation.step` → `_run` → `self._world.writing(cells=...)` → `self._fuel.drafting()` around
`grid.writing`/`grid.holding`; `from_scene`/`from_documents` → `world_of_inputs.constructed` → `store.drafting()`
around `scene.build` (which opens `constructing`). Both are the paths the tests exercise (the world-window tests build
their world through `Simulation.from_documents`, then drive `World.writing` directly; the tick path is covered by the
digest goldens in probe 5). Restore builds its store with `FuelStore.restored`, whose `__init__` sets `_open = False`.

Digest and replay: no change. A tick's fuel window commits nothing (the world's draft has no writer yet), so the
version and member 10 are untouched; replay and tick-digest goldens pass unchanged.

Claims checked and true: the checklist's PR (4a) entry (commits only if the body returns, one at a time, Tx1; held
around the grid's window and around construction's; the scan holds `drafting` to those two modules and `constructed`
and `check_documents` to `Simulation`; the world's draft has no writer until 4b); `World.writing`'s order (fuel, then
sources, after the cells); `world_of_inputs`'s "nothing else calls them" (no caller in src, scripts or tests outside
`test_ownership.py`'s plants); `FuelDraft`'s "one built anywhere else changes no store" (no API takes a draft).
Ar4's trigger ("the next part's check, or the size lint") matches `raw4_fold.md`; `simulation.py` is not touched.

## Findings

### W1 NIT: `tests/test_ownership.py::test_the_world_window_has_one_owner_at_a_time_too` is now met by the fuel guard, not the grid's

Before the patch, a nested `World.writing` was refused by the grid's window (`window.py::_refuse_a_second_owner`).
Now the outer `World.writing` opens `FuelStore.drafting` first, so the nested one is refused by the fuel store's
guard before it reaches the grid. Both messages contain "one owner at a time", which is what the test matches.
Probe 6 (grid check disabled): this test still passes; only
`test_the_grid_window_and_the_sources_window_share_one_owner` goes red. The grid guard is still covered, so nothing
is unguarded today, but the world-window test silently changed which mechanism it proves. Failure scenario: a later
change that moves the fuel window inside the grid's (or makes it re-entrant for 4b's `imagine`) and also breaks the
world's shared ownership would be caught only by the other test, not this one. Suggested fix (unverified): match the
message that names the mechanism intended, or assert both guards by name (e.g. `match="write window"` here and a
separate fuel case).

### W2 NIT: `tests/test_fuel_objects.py::test_a_world_window_that_raises_commits_no_fuel`, `::test_the_fuel_commits_only_after_the_cells_have` assert with `world.fuel == before`

`FuelSnapshot` and `Tables` are frozen dataclasses holding numpy arrays. Equal snapshots compare equal only through
tuple identity short-circuiting (same `Tables` object); different ones raise `ValueError` ("truth value of an array
is ambiguous") instead of returning `False`. Probe 1 went red as `<string>:16: ValueError`, not an assertion
failure. The tests do fail when they should, but the red reads as a crash in the test, not as "fuel committed", and
the check is really `is`. Suggested fix (unverified): `assert world.fuel.tables is before.tables and
world.fuel.version == before.version`, as the neighbouring tests do with `(objects_count, version)`.

### W3 NIT: `tests/test_fuel_objects.py::test_a_draft_built_outside_the_stores_window_reaches_no_store` overstates

The docstring says a forged draft "changes nothing, however a window is opened around it". The test opens one empty
window and asserts `draft is not forged`, which cannot fail (the draft is built inside `drafting`), and that the store
is unchanged. The property is structural: no public method takes a `FuelDraft` any more. The test is not vacuous
(probe 5 turns it red through the version), but what it guards is "an empty window keeps the version", which
`test_a_window_that_raises_changes_nothing_and_an_unchanged_one_keeps_the_version` already holds. Failure scenario: a
reader takes this test as the guard against forged drafts; a later API that accepts a draft (4b's `imagine` handing a
draft around, say) would not turn it red. Suggested fix (unverified): state the real guard (no public entry takes a
draft; the gate rows list `FuelStore`'s public surface) or drop the `is not` assertion and the "however" clause.

### W4 NIT: `docs/design/decisions/fire_model/O290-world-hands-readers-a-fuel-snapshot.md` (and its row in `docs/design/decisions/fire_model.md`) still states the limit 4a closes

The live record's "The limit" says code that keeps a store "can still commit to it; no ownership scan sees
`FuelStore.commit` until PR (4)". After 4a, `FuelStore.commit` does not exist and `drafting` is held by the scan in
src, without `imagine`. The checklist was updated; the decision record was not. Failure scenario: a reader of
fire_solid §1.1's decision log believes the path is still open and names a removed API. Records are point-in-time, so
the project's form is a dated note, not a rewrite (AGENTS.md: correct a published claim with a dated note). Fix
unverified; whether a decision record takes such a note is the owner's call.

### W5 NIT: `tests/test_ownership.py::token_uses` holds `drafting` by call name only

`o = store.drafting; with o():` and `with getattr(store, "drafting")():` in `simcore/core/applier.py` both pass the
scan (verified: `token_uses` returns `[]` for each). SLF001 stops `w._fuel`, but not a store a module holds under its
own name. This is the existing pattern for every `OWNED_CALLS` entry, so it is noted, not new; the checklist's "holds
its callers to those two" is true only for direct calls in src. Also, with two owners listed,
`test_each_owned_call_is_made_by_one_of_its_owners` stays green if either one stops calling `drafting`. No fix
proposed.

### W6 NIT: `src/simcore/core/fuel.py` module docstring: "a tick that raises anywhere changes nothing here"

The rewritten paragraph keeps this claim. It holds for the window only. `Simulation.step`'s own docstring says a
publication that raises comes after the commit and "the tick stands"; a raise in `_run` after the `with` (e.g.
`self._body.commit(t)`) also leaves the fuel (and sources) committed. Today nothing writes fuel in a tick, so no
value differs; from 4b, a tick whose `imagine` commits and whose publication then raises keeps the object, as
`step` intends. Failure scenario: 4b's author reads "anywhere" and relies on it. Suggested fix (unverified): "a
window that raises anywhere changes nothing here", matching `world.py`'s wording.

## Counts

BLOCKER 0, SHOULD-FIX 0, NIT 6 (W1–W6). No stale caller of `FuelStore.draft` or `FuelStore.commit` in src, scripts,
tests, tools, client or non-review docs (O290's record excepted, W4); the gate row rename is right and checked; the
shipped tick and construction paths go through the new window; digests and replay are unchanged.
