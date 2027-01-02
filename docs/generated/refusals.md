# Refusal codes and their classes (generated)

Generated from `src/simcore/core/refusals.py` by `simcore.core.refusals.render()`; `tests/test_refusals.py`
compares it byte for byte. Edit the code, never this file. Codes are append-only; a stage fixes the reply
and whether the refused input is logged. A producer is `built` (code in `src/` produces it), `retired` (its
check is gone and nothing produces it; the code stays reserved) or the step that brings its producer.

## 1. The codes

<!-- contract: refusal.codes: bad_json unknown_kind unknown_field busy not_int bad_shape out_of_range outside_extent rate_limited coalesced out_of_reach not_on_surface ambiguous_point region_gone no_igniter over_item_max pilot_live restrike_wait no_body no_path unreachable missing_field not_finite bad_version bad_identity_key bad_name no_region not_solid not_on_region not_burning wrong_target namesake name_taken unknown_material over_budget space_taken too_small duplicate_key bad_text bad_token token_in_use host_only hello_first dangling_reference name_in_two_namespaces duplicate_id variant_bounds range_exceeds_limits joint_loading not_a_pid content_mismatch cutoff_truncates retention_cap atom_balance heat_balance node_count hands_full no_item empty_handed act_not_offered item_spent no_regulation no_spawn agent_down bindings_invalid unknown_recipe kind_not_admitted bad_axis world_limit_objects world_limit_segments world_limit_nodes world_limit_area world_limit_contact object_ids_exhausted object_only_region -->
| Code | Stages, in check order | Producer |
|---|---|---|
| `bad_json` | decode | built |
| `unknown_kind` | decode, stage 1, shape, membrane, load | built |
| `unknown_field` | decode, stage 1, shape, load | built |
| `busy` | decode | built |
| `not_int` | stage 1, shape, load | built |
| `bad_shape` | stage 1, shape, handshake, load | built |
| `out_of_range` | stage 1, value, stage 2, load | built |
| `outside_extent` | stage 1, value, load | built |
| `rate_limited` | stage 1, value | the client protocol layer's flood guards (tile §3.4) |
| `coalesced` | stage 1, value | step 5b (`move`, `move_to`) |
| `out_of_reach` | stage 2 | built |
| `not_on_surface` | stage 2 | built |
| `ambiguous_point` | stage 2 | built |
| `region_gone` | stage 2 | built |
| `no_igniter` | stage 2 | built |
| `over_item_max` | stage 2 | built |
| `pilot_live` | stage 2 | built |
| `restrike_wait` | stage 2 | built |
| `no_body` | stage 2 | built |
| `no_path` | stage 2 | built |
| `unreachable` | stage 2 | built |
| `missing_field` | stage 1, shape, load | built |
| `not_finite` | stage 1, shape, load | built |
| `bad_version` | decode, load | built |
| `bad_identity_key` | stage 1, shape, load | built |
| `bad_name` | stage 1, shape, load | built |
| `no_region` | membrane, stage 2 | built |
| `not_solid` | membrane, stage 2 | built |
| `not_on_region` | stage 2 | built |
| `not_burning` | stage 2 | built |
| `wrong_target` | membrane | built |
| `namesake` | membrane | built |
| `name_taken` | stage 2, load | built |
| `unknown_material` | stage 2, load | built |
| `over_budget` | stage 1, shape, stage 2, load | built |
| `space_taken` | stage 2, load | built |
| `too_small` | stage 2, load | built |
| `duplicate_key` | load | built |
| `bad_text` | stage 1, shape, load | built |
| `bad_token` | handshake | built |
| `token_in_use` | handshake | built |
| `host_only` | time authority | built |
| `hello_first` | handshake | built |
| `dangling_reference` | load | built |
| `name_in_two_namespaces` | load | built |
| `duplicate_id` | stage 2, load | built |
| `variant_bounds` | load | built |
| `range_exceeds_limits` | load | built |
| `joint_loading` | load | built |
| `not_a_pid` | stage 1, shape, load | built |
| `content_mismatch` | load | built |
| `cutoff_truncates` | load | retired |
| `retention_cap` | load | built |
| `atom_balance` | load | built |
| `heat_balance` | load | built |
| `node_count` | load | built |
| `hands_full` | stage 2 | built |
| `no_item` | stage 2 | built |
| `empty_handed` | stage 2 | built |
| `act_not_offered` | stage 2 | built |
| `item_spent` | stage 2 | built |
| `no_regulation` | stage 2 | built |
| `no_spawn` | stage 2 | built |
| `agent_down` | stage 2 | built |
| `bindings_invalid` | stage 2 | built |
| `unknown_recipe` | load | built |
| `kind_not_admitted` | load | built |
| `bad_axis` | load | built |
| `world_limit_objects` | load | built |
| `world_limit_segments` | load | built |
| `world_limit_nodes` | load | built |
| `world_limit_area` | load | built |
| `world_limit_contact` | load | step 6.0b PR (6), contact (fire_solid §3.2) |
| `object_ids_exhausted` | load | built |
| `object_only_region` | membrane, stage 2 | built |

## 2. The stages

| Stage | Reply | Logged |
|---|---|---|
| decode | `error` | no |
| stage 1, shape | `error` | no |
| stage 1, value | `intent_result` | no |
| membrane | the modulator's result | no |
| stage 2 | `intent_result` | yes |
| time authority | `time_decision` | yes |
| handshake | `error`, then a close (`client_rendering.md` §4.3) | no |
| load | none: what was being loaded is refused | no |
