# Standards guards

Each rule under `AGENTS.md`'s first principle and its engineering standards, and what holds it, keyed by the rule's bold
title (O292). What a guard may cite is `AGENTS.md`'s, in its "Engineering standards" preface;
`scripts/lint_guards.py::check_guards` joins this table to the rules. The rows moved here so `AGENTS.md` fits the 32 KiB
Codex loads by default (owner, 2026-12-28).

| Rule | Guard |
|---|---|
| No sycophancy, no sugar-coating. | B16 |
| Raise a problem the moment you see it. | B16 |
| Report results exactly as they are. | B16 |
| Disagree when you disagree. | B16 |
| No band-aids. | `docs/code_review.md` (the Architecture lens asks this of every diff), B1 |
| The one exemption: a marked, scheduled band-aid. | `scripts/lint_markers.py::check_markers` |
| When debugging stalls, audit the layer beneath. | B1 (review asks how a fix was found) |
| Every behaviour change ships with its tests in the same commit. | `scripts/prepush.sh::diff_cover` (changed lines must run under a test), B1 (same commit, red first) |
| Critical functionality is tested exhaustively, by kind. | `tests/test_cross_tier.py`, `tests/test_imagination.py`, `tests/test_determinism.py`, `scripts/lint_gates.py::check_gates`, B3, B4, B12 |
| Coverage only ratchets up. | `pyproject.toml::fail_under`, `scripts/lint_coverage.py::check_coverage_ratchet`, `scripts/lint_markers.py::check_markers`, `scripts/prepush.sh::diff_cover`, `tests/test_tooling_config.py::test_coverage_measures_branches_over_src_and_scripts` |
| Prove a guard by deleting what it guards. | `docs/code_review.md` (Executor lens), B10 |
| Known-broken behaviour gets a strict red gate, | `tests/test_tooling_config.py::test_red_gates_are_strict_and_warnings_are_errors`, B34 |
| Every outcome bar on physics or NPC behaviour is one of three kinds | B30, B10 |
| A future bar is tracked, never dropped | `tests/test_tooling_config.py::test_red_gates_are_strict_and_warnings_are_errors` (strict), B31, B34 |
| Property tests for invariants over input spaces | B9 |
| Tests are deterministic and fast. | `tests/test_determinism.py::test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism` (RNG, clock, sleep), `tests/test_hypothesis_profile.py::test_every_test_runs_under_the_profile_with_fixed_examples_and_no_local_constants`, `tests/test_hypothesis_profile.py::test_no_test_file_seeds_derandomizes_off_or_loads_another_profile`, B1 (network and LLM calls), B47 (slice tests that wait on server code the scan exempts) |
| Every branch that changes code gets a pre-push review round: | B1 |
| A design that changes the architecture is reviewed before code, | `docs/code_review.md` ("Design reviews"), B1 |
| A design document holds the contract | B32 |
| One owner per contract | `scripts/lint_contracts.py::check_contracts` (the registered vocabularies and signatures, and no fold or decision table in a design), B36 (prose restatements), B98 (its fences) |
| Review finds; it doesn't design | B33 |
| A reviewer, not the author, sets each finding's fold status | B23 |
| Documents have a word budget | B24 |
| `scripts/prepush.sh` must print `prepush: PASS <sha>` for the exact commit handed over. | `scripts/prepush.sh::HEAD_SHA`, B11 |
| Determinism. | `tests/test_determinism.py::test_runs_in_processes_with_different_hash_seeds_agree`, `tests/test_determinism.py::test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism`, `tests/test_agents_worker_streams.py::test_adding_an_npc_or_a_stream_leaves_every_other_npcs_draws_bit_identical`, `tests/test_agents_worker_streams.py::test_one_npcs_first_draws_are_pinned` |
| Replays are first-class. | `tests/test_replay.py::test_bar_4_replay_from_construction_equals_every_tick`, `tests/test_replay.py::test_replay_names_the_first_tick_a_one_quantum_law_change_moves`, `tests/test_digest_numbers.py::test_the_committed_table_is_the_digests_numbering`, `scripts/lint_digest_numbers.py::check_number_ratchet` (digest member 5's numbers, O296), B2, B101 |
| Every format is versioned: | `tests/test_validation.py::test_every_shipped_data_file_is_at_its_formats_current_version`, `tests/test_formats.py::test_every_format_refuses_a_version_it_does_not_know`, B3, B4 |
| The client is untrusted input. | `tests/test_imagination.py::test_the_world_refuses_impossible_objects`, `tests/test_input_allowlist.py::test_every_layer_imports_only_the_externals_its_allowlist_names`, `tests/test_input_allowlist.py::test_code_outside_the_gates_takes_only_their_api`, `scripts/lint_inputs.py::check_inputs`, B3, B14 |
| Performance has budgets, measured, not guessed: | B5 |
| Client standards (Godot). | `scripts/godot_check.py`, `tests/test_godot_gate_fixtures.py`, `tests/test_client_project.py::test_every_gdscript_warning_is_an_error_and_none_is_exempt_by_directory`, B6, B7 |
| Exit tests are automated where they can be: | `scripts/golden_run.py`, `scripts/golden_compare.py`, `.github/workflows/golden.yml`, B7 |
| Dependencies are locked | `scripts/check_lock.py`, `tests/test_check_lock.py::test_every_ci_python_has_a_lockfile_and_ci_installs_from_it`, `tests/test_check_lock.py::test_every_lockfile_pins_one_numerical_stack`, `tests/test_check_lock.py::test_the_drift_job_runs_on_a_schedule_and_unpinned`, `tests/test_check_lock.py::test_only_the_scheduled_drift_job_may_skip`, B66 (a lock move before step 6c) |
| Data and assets. | B8, B12 |
| Lint, format and type-check clean: | `scripts/prepush.sh`, `tests/test_tooling_config.py::test_mypy_is_strict` |
| No silent exception swallows. | `tests/test_tooling_config.py::test_the_no_silent_swallow_rules_are_selected_and_not_ignored`, B13 |
| Separation of concerns; no god functions. | `scripts/prepush.sh::lint_imports`, `tests/test_tooling_config.py::test_every_package_under_src_is_a_root_of_the_import_graph`, `tests/test_ownership.py::test_every_function_that_writes_the_world_is_in_the_core`, `docs/code_review.md` (the Architecture lens asks it of every diff), B19 |
| Flow runs one way: declared, ordered writers, and one resolver per input kind | `scripts/prepush.sh::lint_imports` (the laws-independent contract), `tests/test_tooling_config.py::test_the_laws_independent_contract_covers_every_law_in_the_tuple`, `tests/test_laws.py::test_a_law_reads_and_writes_only_what_it_declares`, `tests/test_ownership.py::test_only_each_writers_owner_narrows_claims_or_names_its_token`, `tests/test_ownership.py::test_the_applier_writes_no_outcome_field`, `tests/test_ownership.py::test_only_topology_edits_the_world`, `tests/test_fields.py::test_every_input_kind_has_one_resolver_and_it_is_a_law`, B43 |
| Size tripwires. | `scripts/lint_sizes.py::check_sizes`, `scripts/lint_sizes.py::check_size_ratchet`, `tests/test_tooling_config.py::test_ruff_enforces_each_complexity_cap_at_its_threshold`, `tests/test_tooling_config.py::test_ruff_lints_every_tracked_python_file` |
| Push invariants into types. | `docs/code_review.md` (Architecture lens), B1 |
| A fix ships with a caller. | `docs/code_review.md` (Wire integrity lens), B1 |
| Branches and commits. | B1 |
| CI reruns need the owner's go | B96 |
| Stack dependent branches with GitHub alone | `.github` ruleset "session-branches: no force-push", B74 |
| Assume other agents are working in this repository right now. | `scripts/prepush.sh::refuse_main_branch`, `tests/test_isolation.py::test_nothing_writes_outside_its_worktree_or_binds_a_fixed_port`, `tests/test_prepush.py::test_the_tests_cannot_reach_a_repository_named_in_the_environment`, B20 |
| Sealed sets stay unread | `scripts/lint_agent_docs.py::check_sealed_ignore` (rg-based tools only), `tests/test_sealed_set.py::test_the_gate_never_takes_a_sealed_run_and_the_baseline_takes_only_them`, `tests/test_sealed_set.py::test_only_the_owners_commands_read_the_sealed_set_or_run_age`, `tests/test_sealed_set.py::test_each_command_refuses_a_caller_without_a_terminal`, `tests/test_sealed_set.py::test_anything_raised_while_reading_the_sealed_runs_is_named_by_its_type_alone`, B95 (done: the set is an archive only the owner's keys open) |
| One instructions file | `scripts/lint_agent_docs.py::check_agent_docs`, B97 (a file inside a wholly ignored or a symlinked folder) |
| Keep Maxim untouched from here. | `docs/roadmap.md`, B1 |
| Run Maxim when integration needs it | B44 |
| Push back on Maxim where the game shows it's wrong. | `docs/code_review.md` (the Bio-faithful integration lens asks it), B15 |
| Search Maxim before proposing to it. | `docs/code_review.md` (the Bio-faithful integration lens asks it of every upstream draft), B22 |
| Record lessons as they're learned. | `scripts/lint_ids.py::check_lessons` (lesson numbers and citations), B18 |
| A record id names one record | `scripts/lint_ids.py::check_decisions`, `scripts/lint_ids.py::check_lessons`, `scripts/lint_ids.py::check_roadmap_ids`, `scripts/lint_guards.py::check_guards`, `scripts/lint_records.py::generated` |
| No personal details in the tree. | `scripts/lint_paths.py::check_paths` (home paths), B45 (account names outside a path, hostnames, addresses) |
| Engine choices get a one-line why | B1 |
| Teach game engineering as you go. | B17 |
