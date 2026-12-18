# The planning sweep: the retired checklist sections

Scope item 5 of `docs/plans/next_steps/planning_sweep.md`, and O178 Q12 for "Step 5a". Each item of
`docs/plans/checklists.md`'s "Step 1, the merge", "Step 3b, gates", "Step 4, verify" and "Step 5a" is done (its PR, the
merge on `main` and a test or file that holds it today), re-homed (the section that owns it now), or dropped (with the
reason). Every test named here was checked to exist at 9815992, and again by round 1's reviewers at 041cdce. Items 1.x, 3b.x and 4.x are numbered in section order;
Step 5a's are numbered by their line in `checklists.md` at 9815992.

"Step 1", "Step 3b" and "Step 4" are deleted. "Step 5a" keeps only what is still open, rewritten to say what is left;
each such row reads "kept in Step 5a".

## Step 1, the merge

| Item | First words | Disposition | PR and merge | Test, file or new home |
|---|---|---|---|---|
| 1.1 | Map act-validation's Phase 3 items 10 and 11 onto | done | #2 e70ffa3 | roadmap OD-A16 (item 10) and OD-C3 (item 11), mapped in e703454 |
| 1.2 | Keep design-v2's newer versions of the three shared documents | done | #3 52557b9 | merge 148fd1b's message: main's versions kept |
| 1.3 | Drop marker-lint exemption for docs/plans/reviews/ with MARKER_EXEMPT_DIRS | done | #3 52557b9 | `test_lint_standards.py::test_markdown_code_is_a_quotation_not_a_marker` |
| 1.4 | O32 and O33 on phase1/standards: lockfile per Python, drift | done | #1 5a03d7b | `test_check_lock.py::test_every_ci_python_has_a_lockfile_and_ci_installs_from_it` |
| 1.5 | Merge four intent-log header specs into boundaries §6.3 | done | #37 98e2342 | `boundaries.md` §6.3 owns the header; `sim_core.md` §14 links it |
| 1.6 | Write the lessons design-v2 owes: OD-A19, -I/PYTHONHASHSEED, HOME, pipe, | done in part | #1 5a03d7b | lesson 13 is the duplicate ask; four lessons are unwritten (README, open items) |
| 1.7 | Flip design documents' status lines from DRAFT to accepted | done in part | #4 8c36da5 | `boundaries.md`'s status line now says merged and built, not accepted: no decision records acceptance (CS-S6 asks for one); four more designs (README, open items) |
| 1.8 | Amend realtime §7's v0 client-message table (DC-B2); boundaries §4.2 | done (all three parts) | #3 52557b9 | `realtime_lanes_coop.md` §7, `boundaries.md` §4.2, `architecture.md` |
| 1.9 | Merge commit's prepush: PASS from CI's prepush workflow on | done |  | `prepush` push runs green on 5a03d7b, e70ffa3, 52557b9, 8c36da5 |

## Step 3b, gates

| Item | First words | Disposition | PR and merge | Test, file or new home |
|---|---|---|---|---|
| 3b.a1 | done: the StructureModulator split: gate half stays, write half | done | #18 67e96ad | `test_ownership.py::test_the_applier_writes_no_outcome_field` |
| 3b.a2 | done: then the skip-layer forbidden contract (adapters, protocol ↛ | done | #18 67e96ad | `test_tooling_config.py::test_a_planted_violation_fails_the_gates_import_command` |
| 3b.a3 | done: §3's writer non-vacuity test: every function assigning into... | done | #18 67e96ad | `test_ownership.py::test_every_function_that_writes_the_world_is_in_the_core` |
| 3b.a4 | done: B-4's input-primitive allowlist and banned unsafe calls; B-10; | done | #18 67e96ad | `test_input_allowlist.py::test_every_layer_imports_only_the_externals_its_allowlist_names` |
| 3b.b1 | done, no shipped caller until 5b/8: scene v1, v0's | done | #32 5c054f6 | `test_scene_v1.py::test_the_committed_v1_scene_still_loads_and_builds` |
| 3b.b2 | done: one schema and one reader per data format; | done; its remainder re-homed | #32 5c054f6, #114 27a36da | `test_formats.py::test_every_declared_format_has_a_sample_and_every_sample_builds`; stage-1 intent parsing onto the schema: step 7 |
| 3b.b3 | done: one small migration mechanism (read_version plus Format.migrations) | done (and since extended) | #32 5c054f6 | `test_formats.py::test_a_format_other_people_hold_migrates_an_old_document_step_by_step` |
| 3b.b4 | done, no shipped caller until 5a's log header: digests | done | #32 5c054f6, #120 cf6f01b | `test_refusals.py::test_a_digest_names_its_hash_and_its_canonical_form` |
| 3b.b5 | done: content stores time in world units, never ticks | done | #32 5c054f6 | `test_formats.py::test_content_stores_time_in_seconds_never_ticks` |
| 3b.b6 | done: the refusal-code enum (WT-S1), append-only and pinned | done | #32 5c054f6 | `test_refusals.py::test_the_codes_are_append_only` |
| 3b.b7 | done: identity keys contain no :, refused as bad_identity_key | done for spawns; NPC keys and stream names re-homed to "The agent line's PR", save v0's `body_key` to "Step 9, save v0" | #32 5c054f6 | `test_scene_v1.py::test_the_scene_reader_refuses_a_colon_in_every_identity_key_it_reads` |
| 3b.b8 | done: B29 (loaders.DataPath; lint_inputs routes through a value...) | done | #32 5c054f6 | `test_input_allowlist.py::test_a_path_holder_uses_only_path_arithmetic_and_what_it_names` |
| 3b.b9 | not built: loader types for body archetypes and items | re-homed to step 5b |  | `bodies.md` §1, §3, §5.1; checklist "Step 5b" (item loader, O176) |
| 3b.b10 | superseded: fuel-bed fields (φ, σ) on primitives | dropped |  | `fire_solid.md` §1, §5.2: fuel is an object; `bed:` dropped from tile §1.3 |

## Step 4, verify

| Item | First words | Disposition | PR and merge | Test, file or new home |
|---|---|---|---|---|
| 4.1 | The harness drives laws on a state with explicit | done as `verify_harness.md` §5 changed it (below) | #28 8ba049d | `test_heat.py::test_heat_is_second_order_in_space` |

4.1's harness was ported as `verify_harness.md` §5 specifies: `test_cross_tier.py` runs on `agrees` and
`same_class_under_refinement`, not `converges` and `band_gate`. `band_gate` has no physics caller yet; it waits on the
known gap `strikes-near-the-fracture-threshold-and-breaches-of-thin`, which names no step.

## Step 5a, the simulation core

| Item | First words | Disposition | PR and merge | Test, file or new home |
|---|---|---|---|---|
| 111 | Done (6b): boundaries.md §6.1's separate imagine record kind is | already marked | #112 0a92ba0 | `test_imagination.py::test_one_records_stage_2_and_its_loads_are_one_topology_batch` |
| 114 | The SEM fold rows 5a settles (… 5a's reviewers | done in part; kept in Step 5a | #165 7818bfa | fold rows' work in #165; statuses unset |
| 117 | Step 4's three items: scenario studies move to Simulation | done | #49 1fa7f9d, #45 bfb12f8 | `test_cross_tier.py::test_each_scenario_observable_is_time_converged_at_the_shipped_refine` |
| 119 | §2: World keeps cell state only; from_scene, publication and | done (+ already-marked parts hold) | #39 073abdc, #49 1fa7f9d | `test_checkpoint.py::test_re_ignites_then_a_checkpoint_replays_the_live_runs_rebuilds` |
| 124 | §3: closed form, a source on for k ticks | done | #45 bfb12f8 | `test_exposure.py::test_a_source_on_for_k_ticks_delivers_k_ticks_of_its_power` |
| 126 | the same closed form for a source doused inside | done | #45 bfb12f8, #110 2109aa1 | `test_exposure.py::test_a_fire_lit_and_doused_between_physics_ticks_delivers_the_ticks_it_stood` |
| 129 | from_scene publishes frame 0, the first step runs tick | done | #39 073abdc, #45 bfb12f8 | `test_simulation.py::test_tick_0_is_construction_it_publishes_frame_0_and_runs_no_physics` |
| 130 | frames carry tick: int, and seconds are derived | done | #49 1fa7f9d, #45 bfb12f8 | `test_frames.py::test_a_frame_is_stamped_with_the_tick_and_the_time_it_was_published_at` |
| 131 | §4: step validates the whole batch first | done | #39 073abdc, #49 1fa7f9d | `test_simulation.py::test_a_bad_batch_is_refused_whole_and_changes_nothing` |
| 135 | §5: laws receive views of their reads and handles | done | #44 c95e861 | `test_laws.py::test_a_law_reads_and_writes_only_what_it_declares` |
| 137 | prepare reruns after a topology change | done | #49 1fa7f9d | `test_heat.py::test_a_cell_destroyed_mid_turn_gets_no_more_source_power` |
| 139 | done (6c): the header records the law tuple in | already marked | #120 cf6f01b | `test_replay.py::test_a_log_recorded_under_the_reversed_law_tuple_is_refused` |
| 140 | cadence groups run in §5's order: two strikes on | done | #49 1fa7f9d, #44 c95e861 | `test_simulation.py::test_a_strike_on_a_region_destroyed_earlier_in_the_tick_applies_and_destroys_nothing` |
| 144 | stable_dt reads only its bound_reads | done | #49 1fa7f9d | `test_laws.py::test_a_bound_is_re_evaluated_when_a_field_it_reads_changes_and_not_otherwise` |
| 147 | §5.1: an import contract that no law module imports | done | #44 c95e861 | `test_tooling_config.py::test_the_laws_independent_contract_covers_every_law_in_the_tuple` |
| 148 | the write window refuses an undeclared writer | done | #44 c95e861 | `test_laws.py::test_a_law_named_like_a_registered_one_gets_no_token` |
| 149 | the applier writes no outcome field | done | #44 c95e861 | `test_ownership.py::test_the_applier_writes_no_outcome_field` |
| 150 | Topology is the only path to material, original_material and | done in part | #44 c95e861, #110 2109aa1 | `test_ownership.py::test_only_topology_edits_the_world` |
| 152 | a strike resolves as a Load in the apply | done | #49 1fa7f9d | `test_simulation.py::test_a_strike_resolves_on_its_tick_its_crater_in_that_frame_its_effect_in_that_report` |
| 155 | radiant_emitters rows are keyed (writer, …) and summed in | done in part; the sorted sum re-homed | #165 7818bfa | keying: `test_fields.py::test_the_sem_seams_are_reserved_and_every_reserved_field_is_named_here`; the sorted-sum test: checklist "The SEM stimulus laws" |
| 156 | every declared input kind names exactly one resolving law | done | #44 c95e861 | `test_fields.py::test_every_input_kind_has_one_resolver_and_it_is_a_law` |
| 157 | integrity's writers are damage.loads, damage.thermal and Topology | done | #44 c95e861 | `test_laws.py::test_a_law_tuple_the_registry_disagrees_with_is_refused` |
| 159 | contact_exchange is reset by the solid law at its | done in part → re-homed, not listed | #165 7818bfa | reserved and saved in #165; reset test and §7.1 table edit kept in Step 5a |
| 162 | keyed-table rows (fire_solid.md §1.4's pending, the id counter) go | kept in Step 5a | #114 27a36da | reserved: `test_fields.py::test_the_fuel_tables_are_reserved_owned_here_and_read_by_nothing_yet` |
| 163 | then cite these checks in CLAUDE.md's rule in place | done in part | #44 c95e861 | waits on 150, 159, 162 (kept in Step 5a) |
| 164 | §6: fields.py holds the registry; docs/generated/fields.md matches byte for | done (+ 6a part already marked, holds) | #44 c95e861, #110 2109aa1 | `test_fields.py::test_the_committed_artifact_is_the_registry_byte_for_byte` |
| 169 | §7: a re-ignite with a new radius under the | done | #45 bfb12f8 | `test_deposit.py::test_the_caches_hold_only_the_current_sources_at_the_current_topology` |
| 171 | the bounding-box overlap, padded one cell, equals the whole-grid | done | #45 bfb12f8 | `test_deposit.py::test_the_box_overlap_is_the_whole_grid_overlap_bit_for_bit` |
| 173 | three overlapping sources inserted out of key order | done | #45 bfb12f8 | `test_deposit.py::test_three_overlapping_sources_accumulate_in_sorted_key_order_whatever_the_insertion_order` |
| 175 | each cache equals its uncached path | done | #45 bfb12f8, #49 1fa7f9d | `test_deposit.py::test_one_or_two_sources_deposit_the_references_bits` |
| 176 | a region reduction reads the current temperature after a | kept in Step 5a: moot until `sim_core.md` §7's reduction cache exists |  | `test_frames.py::test_a_reading_taken_at_one_frame_is_unchanged_after_the_world_moves_on` |
| 177 | done (6a): caches hold only the current sources' entries | already marked | #110 2109aa1 | `test_checkpoint.py::test_re_ignites_then_a_checkpoint_replays_the_live_runs_rebuilds` |
| 179 | a quiet tick opens no cell window | done | #49 1fa7f9d | `test_simulation.py::test_a_quiet_tick_publishes_nothing_and_opens_no_window` |
| 180 | the bounding box builds its coordinates with sphere_overlap's expression | done | #45 bfb12f8 | `test_deposit.py::test_the_box_overlap_is_the_whole_grid_overlap_bit_for_bit` |
| 182 | §8: a constructed material table that tightens the bound | done | #28 8ba049d, #45 bfb12f8 | `test_heat.py::test_a_step_replans_at_the_shorter_step_when_a_change_tightens_stability` |
| 185 | §9, done (6a): the two-level digest and its byte | already marked | #110 2109aa1 | `test_tick_digest.py::test_the_digest_of_one_tick_is_its_golden_bytes` |
| 189 | §10: counters hold exact expected values | done | #49 1fa7f9d | `test_simulation.py::test_the_work_counters_hold_their_exact_values_and_repeat_on_a_rerun` |
| 191 | §11: bars 1 to 7 as stated | done in part | #45 bfb12f8, #120 cf6f01b | `test_laws.py::test_the_digest_break_is_exactly_the_floor_the_law_tuple_otherwise_matches_its_callback_reference` |
| 194 | §12: each break named in the commit; done (6c): | already marked | #120 cf6f01b, #45 bfb12f8 | `test_laws.py::test_the_digest_break_is_exactly_the_floor_the_law_tuple_otherwise_matches_its_callback_reference` |
| 196 | §13: the SEM bridge keeps its `TEMPORARY(phase1/agents)` synchronous path | done | #49 1fa7f9d | `test_sem_bridge.py::test_the_membrane_steps_only_through_its_port_one_tick_per_call_that_reaches_stage_2` |
| 199 | the Applier(/region_parts call sites move to Simulation | done | #49 1fa7f9d | on the shipped path `Applier(` is only in `simulation.py` (two tests build one directly) |
| 200 | test_ownership.py's writer scan names the new owners; the two | done | #112 0a92ba0, #45 bfb12f8 | `test_ownership.py::test_every_function_that_writes_the_world_is_in_the_core` |
| 202 | CLAUDE.md's "only World.advance moves time" … change in the | done | #49 1fa7f9d, #44 c95e861 | CLAUDE.md: "Only `Simulation.step` moves time" |
| 205 | boundaries.md §6.4's rows follow §6's writer roles | done | #49 1fa7f9d | `boundaries.md` §6.4's `Topology` row |
| 207 | §14, done (6c): the intent log's Format, its reader, | already marked | #120 cf6f01b | `test_refusals.py::test_the_codes_are_append_only` |
| 211 | 6.0a rides this line: the split material data, its | done | #114 27a36da, #120 cf6f01b | `test_fields.py::test_the_fuel_tables_are_reserved_owned_here_and_read_by_nothing_yet` |
| 215 | SEM half: row lanes keyed (name, derivation_version, producers)… format | done | #165 7818bfa | `test_sem_lanes.py::test_a_lanes_producers_are_every_law_upstream_of_its_reads` |
| 223 | intent log v1 (O191): the header's lanes as per-lane | done (reported side); refuse side re-homed, already listed | #165 7818bfa | `test_sem_lanes.py::test_a_bumped_derivation_version_is_reported_by_lane_and_an_unchanged_row_reports_nothing` |
| 228 | the v0 migration: read_log reads replay/v0/alley.log whole | done; one sub-item deferred by its own trigger | #165 7818bfa | `test_intent_log.py::test_a_v0_log_reads_each_line_in_its_own_form_and_migrates` |
| 235 | §7.1's seams: the per_tick law slot, contact_exchange, radiant_emitters reserved | done | #165 7818bfa | `test_fields.py::test_the_sem_seams_are_reserved_and_every_reserved_field_is_named_here` |
| 237 | every forbidden list from a recursive _core_modules() with as_packages | done | #165 7818bfa | `test_tooling_config.py`'s `_core_modules`; `pyproject.toml` `as_packages = false` |
| 239 | receipt_version named at sem_stimuli.md §6.2 (BF4), and BD3 at | done | #165 7818bfa | `test_intent_log.py::test_a_world_with_no_rows_fills_no_sem_slot` |
| 240 | not this step's: join, leave, body_points, lifecycle records; per-NPC | re-homed |  | checklist "Step 5b"; "The agent line's PR" (per-NPC lanes, the bound lane, BF3's port); step 7 (BF3's host recorder paths) |
| 243 | Digest plants 5a can build, on a toy row | done | #165 7818bfa | `test_sem_lanes.py::test_a_reduction_moved_one_quantum_makes_the_replay_inexact_naming_its_tick_and_lane` |
| 251 | Deferred: preallocated temporaries and the memory budget, to B5's | re-homed, already listed |  | `next_steps/9_save_v0.md` item 10 |
| 255 | PR 2: rewrite CLAUDE.md's "only World.advance moves time" | done | #49 1fa7f9d, #44 c95e861 | as 202 |
| 256 | PR 4a: a tick an exception interrupts leaves no | done | #49 1fa7f9d | `test_simulation.py::test_a_tick_whose_physics_raises_leaves_no_half_applied_state` |
| 258 | PR 4b, done (6c): (actor_id, seq) unique across ticks, | already marked | #120 cf6f01b | `test_intent_log.py::test_each_outcome_carries_its_records_id_as_its_receipt_id` |
| 261 | Done (6b, physics.Physics.resolve_loads): the per-record batch boundary | already marked; its open sub-question kept in Step 5a | #112 0a92ba0 | `test_imagination.py::test_one_records_stage_2_and_its_loads_are_one_topology_batch` |
| 267 | Done (6a): source_exposure as digest member 3 and in | already marked | #110 2109aa1 | `test_checkpoint.py::test_a_restore_matches_the_live_run_on_every_tick_after_it` |
| 269 | PR 4a: a physics step that raises loses its | done | #49 1fa7f9d | `test_simulation.py::test_a_tick_whose_physics_raises_leaves_no_half_applied_state` |
| 271 | PR 4a: the scenario tests move from World's 6 | done; conditional tail stays with its gates | #49 1fa7f9d, #45 bfb12f8 | conditional tail kept in Step 5a |
| 274 | PR 4a: frames carry their tick; bars 5–7; World.advance's | done | #49 1fa7f9d, #45 bfb12f8 | as 130 and 191 |
| 276 | PR 4a: heat's prepare and bound_reads … `TEMPORARY(phase1/sim-clock)` | done | #49 1fa7f9d, #112 0a92ba0 | `test_laws.py::test_a_bound_or_a_prepare_reading_an_undeclared_field_raises` |
| 278 | PR 4a, before the per-tick digest: the face-conductance and | done | #49 1fa7f9d | `test_laws.py::test_heats_cached_conductances_and_bound_give_the_uncached_bits` |
| 282 | Incremental cache rebuilds, triggered by B5's turn-time budget (D-S2) | re-homed, not listed |  | kept in Step 5a (B5's trigger) |
| 290 | rho_cp is recomputed every substep (Exec N2) | re-homed, not listed |  | kept in Step 5a (B5's trigger) |
| 292 | Done (6b): a place refused inside its own window | already marked | #112 0a92ba0 | `test_imagination.py::test_a_refused_imagine_leaves_the_next_physics_ticks_work_as_if_it_never_came` |
| 295 | PR 4b: a publication that raises leaves its tick | done | #120 cf6f01b, #49 1fa7f9d | `test_intent_log.py::test_a_publication_that_raises_logs_its_committed_tick_with_no_digest` |
| 298 | Done (6a, Simulation.restore): Simulation(world) took any built grid at | already marked | #110 2109aa1 | `test_checkpoint.py::test_a_loaded_state_publishes_its_first_frame_at_its_own_tick` |
