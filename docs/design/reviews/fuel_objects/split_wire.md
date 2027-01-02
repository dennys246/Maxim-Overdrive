# Wire integrity, round 1: the grid.py split (42f6e0a0)

## What I checked

- I read the whole diff and the commit message. Then I looked outside the hunks for every producer and consumer of each
  name that left `simcore.core.grid` (`REGION_NAME`, `MAX_REGION_ID`, `Bounds`, `Footprint`, `RegionEntry`, `Region`,
  `Point`, `CellState`) and of `exposure.Point`.
  - I searched `src/`, `tests/`, `scripts/`, `spikes/`, `tools/`, `client/`, `conftest.py`, `docs/` (design, known
    gaps, generated, decisions) and `CLAUDE.md`. I looked for `from … import`, module aliases (`grid as cells`,
    `grid_module`), attribute access, and string monkeypatch targets (`"simcore.core.grid.X"`).
  - I compared the same search against the base export to confirm that every base importer was repointed.
- Static checks, run in my own copy (`wire_copy`; `simcore.__file__` confirmed to point into the copy):
  - `lint-imports` kept all 13 contracts.
  - `mypy` over `src scripts tests` (the gate's scope) found no issues in 240 files.
  - `ruff check` passed.
- Tests:
  - The full default suite with `-n 8`: 7868 passed, 10 xfailed, 50 skipped, 10 failed. All 10 failures come from the
    environment, not the diff. Eight call `git ls-files` in a tree that is not a repository. Two
    (`test_imagination_corpus`, `test_isolation::…sites_that_exist`) need `spikes/specgen1b`, which the export leaves
    out.
  - The import-linter lists are enforced.
    `test_tooling_config::test_the_skip_layer_contract_forbids_every_core_module_outside_the_public_surface` and its
    membrane twin require `forbidden_modules == core modules − surface`. Adding `regions` to both lists is therefore
    forced and checked, not just a convention.
- Ownership scans:
  - `_all_writers()` on HEAD finds `grid.py::MaterialGrid._new_region` and no writer in `regions.py` (`new_row` writes
    nothing). `KNOWN_WRITERS` holds.
  - `applier_outcome_writes` still finds nothing.
  - `WORLD_EDITORS` (topology.py, grid.py) is unaffected: `regions.py` makes no `paint`/`destroy`/`name_region` calls.
- The `frozen` monkeypatch: `test_ownership.py:218` patches `"simcore.core.grid.frozen"` with a fail-on-second-call spy.
  `Region.cells` now calls `regions.frozen`, not `grid.frozen`, so I checked whether the test's call count moved. A
  probe spied on both modules during `_heat_and_light`. It found 5 `grid.frozen` calls, all in
  `CellStore._prepare_commit`, and 0 `regions.frozen` calls. The planted failure still lands in the commit freeze it was
  written for.
- The commit message's mutation claims, re-run in my copy:
  - With `new_row`'s cap hard-coded to `2**16 - 1`, `test_ownership::test_a_world_out_of_region_ids_refuses_another_region`
    goes red.
  - With `judge`'s cap hard-coded,
    `test_imagination::test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records` goes red.
  - Each mutation reddens only its own test. Both are green again after restoring.
- Other commit claims:
  - "Point had two definitions": confirmed. The base has exactly two `= tuple[float, float, float]` aliases, in grid.py
    and exposure.py. HEAD has one, in geometry.py.
  - "drops to 422 lines": confirmed (base 499).
  - The new "z up" comment on `Point` agrees with grid.py's module docstring and `tile_and_client.md` §1.
- Digests: `tick_digest.footprint_digest` and the member-4 rows read `.id`, `.solid` and `.footprint` only. No digest,
  `repr` or error path in `src/` uses a class's `__module__` or `__qualname__`. Moving the classes changes no digest
  byte and no replay golden.

## Contract table

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets, before → after |
|---|---|---|---|
| `REGION_NAME` (the one region-name rule; owner: regions.py's own comment, citing D-S1/D-S2) | `grid.REGION_NAME` → `regions.REGION_NAME` (same `Text(reserved=MAXIM_TARGET_ALIASES)`) | `scene.py`, `imagination.py` (`_named`, `parse`), `grid._new_region` → `scene`, `imagination` (import from regions), `regions.new_row` | The same object and the same convert/refusal. Docstrings and `kinematics.md` repointed. |
| `MAX_REGION_ID` (module global, read at call time, monkeypatched by tests) | `grid.MAX_REGION_ID` → `regions.MAX_REGION_ID` | `grid._new_region` (global), `imagination.judge` (`cells.MAX_REGION_ID`), two tests patching `grid` → `regions.new_row` (global), `judge` (`regions.MAX_REGION_ID`), two tests patching `regions` | Both readers resolve the patched value at call time, as before. No other patch site in tests, scripts or spikes (grep). `grid` no longer has the name, so a stale `setattr(grid, "MAX_REGION_ID")` would raise rather than silently miss. |
| Region-row rule: name clash under `entity_key`, `rid = len + 1`, cap, `RegionEntry(rid, footprint, solid)` | `MaterialGrid._new_region` inline → `regions.new_row` (pure), with `_new_region` inserting the row | `Topology`'s name requests, `paint`/`name_region` via `_new_region` | The same messages, the same `RefusalCode`s (`NAME_TAKEN`, `OUT_OF_RANGE`) and the same id sequence. The window still writes `self._regions` only in `_new_region`. |
| `Bounds`, `Footprint`, `RegionEntry`, `Region` (types; `Region.cells` reads `frozen`) | `grid` → `regions` (the same dataclasses, fields, flags, `__post_init__`, `cached_property`) | checkpoint, frames, kindle, scene, topology, tick_digest, imagination; tests `_cells`, `test_validation`, `test_tick_digest`, `test_scene_v1`, `test_ownership` → all import from `regions` | The same objects (equality and `repr` unchanged). `grid` still binds `Footprint`, `Region` and `RegionEntry` because it uses them. Typed code can't import them through `grid` (mypy strict, no implicit re-export). No untyped importer exists. |
| `Point` alias | `grid.Point` and `exposure.Point` (two definitions) → `geometry.Point` (one), with `exposure` binding it by import | applier, physics, law (from grid), deposit (from exposure), scene (from grid) → all from `geometry` | Identical type. `geometry` is already forbidden to adapters, protocol and host, and was forbidden before through grid and exposure, so no new reach. |
| `CellState` Protocol | `grid.CellState` → `reductions.CellState` | `reductions.region_integrity` / `region_breached` (only user) → same | Identical protocol. Its `regions` member is typed with `regions.Region`. |
| import-linter `skip-layer`, `membrane-reads-frames` | grid listed → grid and regions listed | `lint-imports`; `test_tooling_config` (both lists must equal core − surface) | Both kept. The tests require `regions` in both lists. `frames` now imports `regions` directly; the membrane reaches it only indirectly (`allow_indirect_imports = true`), as it did grid. |
| Ownership scans (`KNOWN_WRITERS`, `OUTCOME_MODULES`, `WORLD_EDITORS`, the `grid.frozen` patch) | unchanged | `test_ownership` | Same findings (probe above). `regions` holds no writer, no world edit and no outcome call. |
| Digest member 4 / checkpoint rows | the same fields from the same classes | `tick_digest.footprint_digest`, checkpoint `RegionEntry` rows | Byte-identical: no module name enters any digest. |
| Prose claims | `CLAUDE.md` layout, `fire_solid.md` §2 table, `kinematics.md` ×2, imagination and test docstrings | readers | Repointed, with two misses (N1, N2). |

## Findings

### BLOCKER
None found.

### SHOULD-FIX
None found.

### NIT

**N1. NIT — `docs/known_gaps/world-text-taint-is-permanent.md` (and the generated `docs/known_gaps.md:613`).**
- **Defect:** the gap still cites ``(`src/simcore/core/grid.py`, `RegionEntry`)`` as where "region ids are given from 1
  and never reused". Both `RegionEntry` and the id rule (`rid = len(table) + 1`) now live in `src/simcore/core/regions.py`
  (`RegionEntry`, `new_row`). The commit message says "Prose references follow", and this one did not.
- **Failure scenario:** a Trust-boundary reviewer re-checking whether the gap's premise still holds ("no region is ever
  removed") opens grid.py. They find only `self._regions[region] = row`, with no rule, no docstring and no `RegionEntry`
  definition. They either miss the rule or re-derive it. A later edit to `new_row`, for example one that reuses ids,
  would not show up as touching the cited file, so the gap would not be revisited.
- **Fix (unverified):** repoint the gap to ``(`src/simcore/core/regions.py`, `new_row`)``, then regenerate
  `docs/known_gaps.md` with `scripts/records.py index` rather than editing it by hand.

**N2. NIT — `src/simcore/core/regions.py::Region` docstring, and O212's citing-file list.**
- **Defect:** the moved docstring still cites "world_v2.md §2.4's one accessor". O212 rules `world_v2.md` superseded and
  asks that each citation be repointed to a live owner "on the next edit of each citing section". The live copy of that
  clause is `world_model.md` §3, lines 126–128 ("reached through one accessor"). This diff did edit (move) that citing
  docstring, so the trigger fired. In addition, O212's record now names `core/grid.py` among the citing files, but
  grid.py no longer cites `world_v2` (grep: zero hits), while the uncited `regions.py` does.
- **Failure scenario:** whoever works through O212's item checks grid.py, finds nothing, and marks it done. The
  `world_v2` citation then survives in `regions.py`, pointing a reader at a superseded design.
- **Fix (unverified):** repoint the docstring to `world_model.md` §3 (the "regions become one `region_id` array"
  bullet). Leave the O212 record alone: records are historical, and the repoint itself closes that row's item for this
  file.

**N3. NIT — `docs/design/fire_solid.md` §2, the "is something here" table.**
- **Defect:** the table is introduced as "Each consumer that asks 'is something here', read at 396ae10". Its first row
  now names `regions.Region.solid`, a module that did not exist at 396ae10. The row is right about today's code but
  contradicts its own "read at" stamp.
- **Failure scenario:** a reader checking the table against 396ae10 finds no `regions` module and doubts the rest of the
  table.
- **Fix (unverified):** either leave the row as `grid.Region.solid` (true at the stamp), or update the stamp and note the
  move.

**N4. NIT, pre-existing and not caused by this diff — `src/simcore/core/imagination.py::judge` vs `regions.new_row`.**
- **Defect:** `judge` still restates `new_row`'s two rules (the `entity_key` clash and `len(grid.regions) >=
  MAX_REGION_ID`, the complement of `rid = len + 1 > MAX`). Now that `new_row` is pure and importable from a module
  `judge` already imports, the rule has a callable single owner, but stage 2 keeps its copy. The copies agree today, and
  each is guarded by its own mutation-proven test (re-run above). The earlier imagine_intent reviews
  (`delta_architecture.md`) accepted this duplication.
- **Failure scenario:** a later change to the id rule (for example, reusing freed ids after removal) edits `new_row`
  only. `judge` then refuses or admits on the old rule, and a Topology refusal aborts the tick (round 1 T1 again).
- **Fix (unverified):** a candidate for 6.0b PR (4), which touches `judge` for `region_ids_exhausted`. Have `judge` call
  `regions.new_row(grid.regions, …)` and map `Refused` to `SpecRejected`, keeping its own wording if the record format
  needs it. Not required in this split.

## Counts

BLOCKER 0, SHOULD-FIX 0, NIT 4 (one of them, N4, pre-existing).
