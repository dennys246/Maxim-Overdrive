# Architecture, delta on 4d2c7d6b: main into fuel-objects

Reader: Architecture lens, one independent reader. Copy: `<scratchpad>/delta_fomerge/architecture/` (export of
4d2c7d6b; `test ! -e .../spikes/specgen1b` printed clean before work). Interpreter: `<venv>/bin/python`, run from the
copy's root with `PYTHONPATH=src:.`, `PYTHONDONTWRITEBYTECODE=1`; `simcore.__file__` resolved inside the copy.

## Answers

**1. Is every core module this branch adds placed in every contract that must list it, and nowhere it must not be?**
Yes. Counted from the tree: the copy's `src/simcore/core/` holds 83 modules (packages by their `__init__`, the
`simcore.core` layer itself excluded, as `_core_modules()` counts them). Main's side, reconstructed from the
resolution diffs (main's agents list is the merged list less `regions`, 78 entries = 82 core modules − 5 in
`AGENTS_SURFACE` + `adapters.sem.bridge`): 82. The branch adds exactly one core module against main,
`simcore.core.regions`, which matches the message. It is in all three fail-closed lists (`skip-layer`, 52 entries;
`membrane-reads-frames`, 76; `agents-reads-body-frames`, 79) and in none of the surfaces (`CORE_PUBLIC_SURFACE`,
`MEMBRANE_SURFACE`, `AGENTS_SURFACE` in `tests/test_tooling_config.py`), which is right: the branch already
classified it outside the public surface, and the agents surface is closed by O270, so a new module belongs in the
agents list by construction. The three set-equality tests pass in the copy (`tests/test_tooling_config.py`, 51 passed;
the 3 failures there need `git ls-files`, which the export has no repository for). The `sealed-core` contract covers
`regions` through its package source, and `lint-imports` reports 18 kept, 0 broken.

Guard proved: removing `"simcore.core.regions"` from `agents-reads-body-frames` alone turns
`test_the_agents_contract_forbids_every_core_module_outside_its_surface_and_the_membrane` red; restored, byte-equal
(`cmp`), green again.

**2. Did the resolution drop or duplicate anything?** No. Parsed `pyproject.toml` with `tomllib`: no contract has a
duplicate in `forbidden_modules`, `source_modules`, `layers`, `ignore_imports`, `modules`, `allowed_importers` or
`protected_modules`. Token diff of `R/resolution_vs_main.diff`: the only name added is `simcore.core.regions` (three
times, one per list); every other removed line reappears reflowed. Token diff of `R/resolution_vs_branch.diff`: every
name main brought is present (`body.tissue`, `body.reservoir`, `body.needs.{linear,module,shipped,warmth}`,
`provenance` in the membrane list, `stimuli.{receipts,timing,schema,wire}`, the whole `agents-reads-body-frames`
contract, `body-layers` now `["tissue | needs", ...]`), and the only "dropped" token is the old `"needs"` layer name,
replaced by `"tissue | needs"`. Nothing from the branch side was lost.

**3. Do the generated files equal what `scripts/records.py index` produces?** Yes. `records.py index` itself refuses
without a git repository (`rev-parse --show-toplevel`), and wrote nothing (the docs tree compared identical to a copy
taken before). I ran its generator directly (`records_cli.tree_files`, `load_records`, `generate`, `headers_of`) on
the copy: 17 generated files, 594 records, no load problems, nothing missing, and every one of the 17 equals the
committed text, `docs/generated/decisions_index.md` (O264, O265 rows) and `docs/known_gaps.md` (the `regions.py`,
`new_row` citation) included. This matches the message's "17 files, 594 records". The hand-edit check
(`edit_found` against known generations) needs git history and was not run.

**4. Anything else a textual merge would not show?** Nothing found.
- `mypy` (strict, `src scripts tests conftest.py`, through box_quiet): no issues in 280 files, so no main-side code
  (#207's stimuli and agents modules) refers to a name the branch moved from `grid.py` to `regions.py`.
- `lint-imports`: 18 kept, 0 broken.
- 25 test modules that enumerate modules, writers, inputs, fields, laws, records and the stimuli and agents surfaces
  (`test_ownership`, `test_input_allowlist`, `test_determinism`, `test_fields`, `test_laws`, `test_records`,
  `test_lint_contracts`, `test_lint_gates`, `test_lint_ids`, `test_lint_inputs_corpus`, `test_lint_standards`,
  `test_isolation`, the four `test_agents_worker_*`, `test_sem_bridge`, `test_sem_compat`, `test_sem_lanes`,
  `test_stimuli_rows`, `test_stimuli_wire`, `test_scene_v1`, `test_tick_digest`, `test_validation`,
  `test_simulation`), `-n 4` through box_quiet: 2096 passed, 1 skipped, 7 failed. All 7 are the export's environment,
  none the merge: five need `git ls-files` (`test_lint_ids`, `test_lint_standards`, `test_records`, two in
  `test_validation`); `test_isolation::test_the_allowlist_names_only_sites_that_exist` needs the spike the export
  leaves out on purpose; `test_agents_worker_seal::test_a_worker_runs_the_code_under_test` refuses because the venv's
  editable install points at the worktree, not the copy (its own check that the worker runs the code under test).
- `docs/design/sem_stimuli.md` §7.3 (the agents contract's owner row) states the list as a rule
  (`_core_modules() − AGENTS_SURFACE` plus the bridge), not an enumeration, so it needs no edit for `regions`.
  `CLAUDE.md`'s layout already names `regions.py`.

Not checked here: the full fast suite and the gate (the message's counts are the author's; the merge's PASS line must
still come from `scripts/prepush.sh` on the committed tree), the records hand-edit check and RL12, which need git.

All plants are restored (`pyproject.toml` `cmp`-equal to its pre-plant copy; `records.py index` wrote nothing).

## Findings

None. The resolution is the exact union of both sides in every import contract, the one semantic consequence the
textual merge missed (`regions` in `agents-reads-body-frames`) is folded and guarded by a test shown to fail without
it, and both generated files equal the generator's output on the merged tree.

0 BLOCKER, 0 SHOULD-FIX, 0 NIT
