# Architecture, delta on fc081f9d: fuel-objects into fuel-store

Reader: Architecture lens, with the brief's wire and digest questions added. Copy: `<scratchpad>/delta_fsmerge/architecture/`, an export of fc081f9d. Interpreter: `<venv>/bin/python` with `PYTHONPATH=src:.` and `PYTHONDONTWRITEBYTECODE=1`. `simcore.__file__` resolved inside the copy.

## Answers

**1. The refusal numbers.** The order is right. In the merged tree `REFUSAL_NUMBER` gives `no_spawn` 63, `agent_down` 64, `bindings_invalid` 65 (main's published number, kept), and `unknown_recipe` through `object_ids_exhausted` 66–74 (printed from `tick_digest.REFUSAL_NUMBER`).

- **Stale artifacts.** I grepped every fuel code name and `bindings_invalid` across `tests/fixtures`, `client/tests/fixtures`, `tests/*.py` and `docs/generated`. Hits are limited to `tests/test_refusals.py` (the `SHIPPED` pin), `test_fuel_objects.py` and `test_scene_fuel.py` (they assert `code is RefusalCode.BAD_AXIS`, by identity, not by number), `test_stimuli_rows.py` (the same for `bindings_invalid`), the generated `refusals.md`, and one decisions index line. No replay log (`tests/fixtures/replay/v*/`), intent-log header or wire fixture names a fuel code, and none encodes a code number. The only tests that read numbers are `test_tick_digest.py:98-99`, and they read the enum's positions generically. The golden tick bytes in `test_tick_digest.py` record a crate lit at tick 1, which is not a refusal. No test pins `len(RefusalCode)` or a literal code number. The client reads codes by name (`client/tests/fixtures/wire`), and the protocol and host modules carry codes by value.
- **Can a tick record a fuel code?** No. Every fuel code is raised in `fuel.judge` or `FuelDraft.refuse_past_objects` (`fuel.py:117-172`), `scene_fuel.requests` (`:136,141`) or `fuel_geometry.axis_of` (`:85,109`), and all of them are reached only through `topology.apply(..., fuel=draft)`. The only caller that passes a draft is `scene.build` (`scene.py:470`) from `world_of_inputs.constructed`, which is construction, not a tick. The tick-path callers in `physics.py:121,134,204` pass no draft, so an `InsertFuel` there is a `TypeError` (`topology.py:109`), never a coded refusal. Every fuel code is classed `load` only (`refusals.CLASSES`). The one exception is `bindings_invalid`, which is stage 2 and tick-recordable once a join applies a binding table. It kept 65, so this resolution is the one that keeps everything published on main stable.

**2. The import-linter contracts.** `lint-imports` (through `box_quiet`) reports 18 kept, 0 broken. Against main, this branch adds eight core modules: `fuel`, `fuel_geometry`, `fuel_rows`, `overlap`, `overlap_index`, `scene_fuel`, `world_limits`, `world_of_inputs`. I checked that each is absent from main's `agents-reads-body-frames` list (the `-` side of `vs_fuel_objects.diff`) and present in the tree. I counted with tomllib over the merged `pyproject.toml`, against 91 core modules plus the root package:

| Contract | Forbidden | New modules listed | New modules left out | Duplicates | Names no module |
|---|---|---|---|---|---|
| `skip-layer` | 59 | 7 | `world_limits` | 0 | 0 |
| `membrane-reads-frames` | 83 core + `adapters.loaders` | all 8 | none | 0 | 0 |
| `agents-reads-body-frames` | 86 core + `sem.bridge` | all 8 | none | 0 | 0 |

`skip-layer` leaving out `world_limits` is correct: it sits in `CORE_PUBLIC_SURFACE` as `WorldLimits`' new home, and the membrane surface subtracts it. Each side's additions survive the merge:
- Main's side: `stimuli.receipts` and `stimuli.timing` in `skip-layer`, and `stimuli.receipts`, `.schema`, `.timing` and `.wire` in the membrane list.
- This branch's side: seven modules in `skip-layer`, eight in the membrane list, and `world_of_inputs` in both.

`tests/test_tooling_config.py` passes 51 tests and fails 3, and all 3 fail on `git ls-files` because the export is not a repository. The 51 include the exact-set and each-once checks for `skip-layer`, the membrane and agents lists, and the grimp closure of `AGENTS_SURFACE`. Nothing was dropped or duplicated.

**3. `tests/test_formats.py`.** It keeps both imports: main's `stimuli.schema` (`BINDING_TABLE`, `binding_table_from_document`) and this branch's `world_limits`, which replaced the `limits` import of `WORLD_LIMITS`. Both samples are kept: the binding table and the scene with its fuel objects. `held == ["intent log", "body instance", "binding table"]` is kept, and so is `set(SCENE.refused) == {0, 1, 2}`. The docstring carries both sentences. The walk reaches `("scene", "fuel/1")`. The file passes 4271 tests.

**4. The generated files.**
- `docs/generated/refusals.md` equals `refusals.render()` on the merged tree.
- For `decisions_index.md` and `known_gaps.md`, I ran `records.load_records` and `records_index.generate` over `docs/` in a scratch script, since `records.py index` needs git. That gives 599 records, 0 problems and 17 generated files, and all 17 are byte-identical in the tree, these two included.
- `docs/generated/fields.md` equals `fields.render()` and `protocol.md` equals `registry.render()`. Neither changed in the merge, and neither is stale.

**5. What a textual merge would not show.**
- `check_gates` and `check_contracts`, run over the tree's files (through `box_quiet`), print no problem. That covers the gate registry and the registered `refusal.codes` vocabulary.
- These single files pass, run serially: `test_refusals` (36), `test_tick_digest` (22), `test_stimuli_rows` (88, the stage-2 sweep `_EXPECTED_STAGE_2`), `test_stimuli_wire` (62), `test_fields` (13), `test_wire` (321, 1 skipped), `test_scene_fuel` (55, 2 xfailed), `test_fuel_objects` (75), `test_inputs` (88), `test_replay` (39), `test_checkpoint` (33), `test_intent_log` (166).
- `test_validation` fails 2 and `test_records` fails 1, all on `git ls-files` in the export, as in question 2.
- What is missing is a guard on the append-only rule across branches (As1).

**6. The PR (4) note in `checklists.md`.** Its facts are accurate: 65 for `bindings_invalid`, 66–74 for the fuel codes, none on main, no tick could record one (checked under question 1), and `imagine`d fuel as the trigger. Its last clause is confusing (As2).

Plant: in `refusals.py` and `SHIPPED` I moved `bindings_invalid` after `object_ids_exhausted` (to number 74) and regenerated `refusals.md`. The only failure was `test_refusals::test_every_code_has_a_class_in_enum_order...`, and only because I hadn't reordered `CLASSES`. `test_tick_digest`, `test_stimuli_rows`, `test_stimuli_wire`, `test_replay`, `test_intent_log` and `test_wire` stayed green. Every plant is restored: `refusals.py` and `test_refusals.py` are back from their backups, `refusals.md` is regenerated from the restored module, `REFUSAL_NUMBER[bindings_invalid]` is 65 again, and `test_refusals` passes 36.

## Findings

**As1, SHOULD-FIX: nothing holds `RefusalCode`'s order to main's** (`tests/test_refusals.py::SHIPPED`, `test_the_codes_are_append_only`). This predates the merge, and this merge is the first case that needed the guard.
- **Defect.** The append-only rule, and with it every number in member 5, is held only by the `SHIPPED` tuple and the order of `CLASSES`. A merge resolver edits both together with the enum. No check compares the enum with the base branch.
- **Failure scenario.** A later two-sided merge puts a branch's code before a stage-2 code main has already published. The published code's member-5 number moves. An intent log held by others, which carries tick digests over a refused record of that code, no longer replays, and the gate stays green unless a committed fixture happens to record that code. The plant shows it: with `bindings_invalid` moved to 74 and `SHIPPED` and `CLASSES` edited to match, every digest, replay, log and wire test listed above passes.
- **Fix (unverified).** A base ratchet in the style of `lint_sizes.check_size_ratchet`: the base's `RefusalCode` values must be a prefix of the tree's. Alternatively, a backlog row whose trigger is PR (4), the first time fuel codes become tick-recordable.

**As2, NIT: the note's last clause reads backwards** (`docs/plans/checklists.md`, the "PR (4), the fuel refusal codes' numbers" bullet).
- **Defect.** "A later merge puts main's new codes after them, never before" describes something append-only order already does once the fuel codes are on main. Before they land, the rule this merge followed is the reverse (main's codes go first). A reader can take the clause as a rule to put main's codes after the fuel codes before #200 lands, which would renumber a published code.
- **Fix (unverified).** "Until #200 is on main, main's codes go before them in any merge; once it is, their numbers are frozen like any other."

0 BLOCKER, 1 SHOULD-FIX, 1 NIT
