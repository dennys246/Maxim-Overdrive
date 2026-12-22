# Fold: step 5b PR (2), the review round on f55bfbbc

Eight lenses (executor, architecture, wire integrity, trust boundary, determinism, physics, performance,
bio-faithful): 2 BLOCKER, 30 SHOULD-FIX, about 33 NIT. The owner ruled ten of them as O224 (R1–R10). **Every status
below is the author's**, read from the tree at the fold commit; the delta round sets each one (O25).

## Blockers

| Finding | Author's status | What the tree holds |
|---|---|---|
| Arch B1: motion writes `sources` and the pilots undeclared | fixed | `fields.InputSpec` names appenders and enders; `sources` is appended by the applier and `body.held`, ended by them and `kindle`; `pilots` likewise. `test_ownership.py::test_every_row_write_to_an_input_is_in_a_module_the_registry_declares` scans every row write; two plants (an emptied enders tuple, a pop in `motion.py`) went red. boundaries §6.4 drops the unbacked scan claim. |
| Physics F1: grid-dependent walking with no cross-grid test or gap | fixed (O224 R1) | `tests/test_walk_cross_grid.py`: gaps of 0.26, 0.3, 0.7 and 0.8 m at three offsets, every grid; a grid-dependent plant went red (2 cases). Probe: grids disagree only for gaps of 0.46–0.56 m. Known gap `walking-near-a-body-s-width-depends-on-the-grid`. |

## Should-fix

| Finding | Author's status | Note |
|---|---|---|
| Arch S1 / Physics F8: sphere band-aid unmarked where it lives | fixed | `TEMPORARY(phase1/torch-pilot)` at `held.py`'s source and `applier.py`'s `_ignite`; roadmap row lists both; `kindle.py` says what 6.1b removes and that the pilots table stays. |
| Arch S2 / Wire N2: v0 `ignite`'s ceiling removed | fixed (O224 R4) | `intents.V0_IGNITE_RADIUS_M = (0.3, 3.0)`, used by `Ignite.check` and both spikes. |
| Arch S3: douse ends a pilot, unstated | fixed (O224 R3) | tile §3.2: "expiry, leave or douse". **Open for 6.1b:** `torch_pilot.md` §2 says a pilot is cut short only on `leave`; whether a douse still ends one after 6.1b is that step's to rule. |
| Arch S4: opaque `bodies: object` in the core's surface | fixed as marked | `TEMPORARY(phase1/bodies)` on `checkpoint.py` and `frames.py`; PR (4) types them. |
| Arch S5: no checklist item closed | fixed | checklists.md step 5b: what PR (2) landed and what stays open. |
| Bio SF-1: douse's event names the kindle | fixed (O224 R5) | `pilot_ended` carries the douse's `(actor, seq)`; tested; two plants red. |
| Bio SF-2: a failed agent keeps driving its body | fixed (O224 R2) | `agent_failed` halts the body; its acts are refused `agent_down` (appended) until `agent_ready`; `Body.failed` is in member 7. |
| Bio SF-3 / Physics F4: reach through walls | deferred to a Known gap | `a-body-reaches-through-a-wall`; closes with line of sight (Phase 4/5). |
| Det S1: recorder logs a join its reader refuses | fixed | the recorder compares the reread record and its re-encoded line; test in `test_intent_log.py`; plant red. |
| Det S2: hash-seed guard runs no 5b state | fixed | `test_determinism.py` adds the scripted bodies session, seeds 0, 3 and 4. |
| Exec S1–S3, S5, S7, S9 | fixed | `tests/test_bodies_guards.py` (48 tests): replan once, move precedence, posture replans, inside depth and duration, lifecycle rows, a raising tick leaves bodies, items and pilots. 21 plants red (fork T; the recorder plant rerun by the author). |
| Exec S4: douse and pilot ends untested on a Mac | fixed | douse test (R5) and the duration test. |
| Exec S6: digest guards only on Linux | fixed | per-field digest-row tests for bodies, items, pilots and counters. |
| Exec S8: fuzzer reach counted in calls | fixed (O224 R8) | per-example bars; `_KEEP_VALID` 4 → 8; minimum over seeds 0–35 is 33.7%, bar 30%. The author's earlier 50/40/37% counted calls and was wrong. |
| Perf S1: walk-grid build | fixed | vectorised; 90.1 → 7.1 ms at 0.1 m; `tests/test_walk_perf.py`. |
| Perf S2: pruning cost | fixed (O224 R7) | look ahead 16 waypoints; 66.9 → 13.8 ms on the alley. |
| Perf S3: no planning meter | fixed | `WorkCounters.planning`, fed by `WalkTally`. |
| Physics F2: kindle judges a region by its box | deferred to a Known gap | `kindle-judges-a-region-by-its-bounding-box`; closes at 6.1b. |
| Physics F3: pilots stack past 500 kW | partly fixed (O224 R6) | one pilot per region (`pilot_live`). Measured after: a v0 `ignite` plus a kindle on one wall still stand at 1.0 MW. Known gap `fires-can-stand-past-the-measured-500-kw`, with the strict red gate `test_bodies.py::test_no_wall_holds_fires_past_the_measured_500_kw` (proven: raising its bound to 1.0 MW makes it XPASS), which 6.1b's checklist flips. |
| Physics F5: bodies walk on air | fixed (O224 R10) | bodies re-rest like items on topology change; a burnt pad drops the body; `busy` counts bodies; plants red. |
| Physics F6: ignite red gates' precondition | deferred | listed open in checklists.md step 5b; trigger: PR (3). |
| Trust S1: spawn clearance unchecked | fixed | `paths.check_placements` at construction; `space_taken`; plant red. |
| Trust S2: an item inside a solid is accepted | fixed | the same check, `walk.open_point`, also used by `drop`. |
| Wire S1: header v1 described | fixed | boundaries §6.3 and sim_core §14 say v2 (O201). |

## Nits

Fixed: Arch N1 (contract lists both log modules), N4 (`BodyMember`, `Row` from `tick_digest`), N5 (CLAUDE.md and
`gate_rows.py`), N6 (`FAILURE_REASONS` append-only); Det N2 (raw-2); Trust N1 (gate rows for `SceneItem`), N2 (O224
R9: `duplicate_id` on `body_key`), N4(a) (`field="bindings"`); Wire N3 (sim_core §9 states the bytes), N4
(`type_index` default from its version); Exec N1, N2, N4, N5 (guard tests); Physics F7 (in the kindle gap, with its
numbers); Physics F9 (roof two coarse cells thick; the clearance half can't hold on the 0.2 m grid, whose roof
underside snaps to 1.8 or 2.0 m, one cell from a head either way).

Deferred, each with its trigger:

- Arch N2 (`Applier.apply` public), N3 (two dispatches in `_body_act`): PR (3), which adds acts to the applier.
- Det N1 (golden reaches no replan, slide, expiry or re-rest): the golden's next re-record, PR (3).
- Det N3 (restore doesn't check body content): step 9's checkpoint file form.
- Trust N3 (header version/vocabulary pairing), N4(b) (`npc` unchecked), Wire N1 (`TickRule` admits by word): PR
  (4), which changes the log's and wire's readers.
- Perf N1–N4 (cache rebuild on rollback, `Solids` copies, no A\* expansion cap beyond the grid's nodes, per-body
  predicate cost): the B5 budget pass; "one plan per actor per tick" is listed open in the checklist.
- Exec N3 (three kindle-limit checks): two covered by guard tests; the third with PR (3)'s limits.
- Exec N6: the motion property test (bodies.md §11) and the host actor-id counter are listed open in the checklist;
  the other plants are boundaries or single-archetype scenes.
- Bio NIT 1 (gaze ANALOG tag): bodies.md §3.3's next edit. Bio NIT 2: said in the PR's hand-off.

## Goldens and formats this fold moves

- Refusal code `agent_down` appended (append-only list).
- Digest member 7 gains `failed` (sim_core §9 now also names member 9's `rested_version`, already hashed); NAVIGATION gains `prune_ahead`, so the header's
  navigation and registry digests move (the fold first said "refusals digest": the header has none, delta Wire D-N3): `tests/fixtures/formats/v2/intent_log_header.json` and
  `tests/fixtures/replay/v2/alley.log` re-recorded, the replay golden in ubuntu:26.04 (linux/amd64) on the locked
  stack, twice, byte-identical.

## Fold 2: the delta round on f4cb1514

Eight delta reports (`delta_*.md`): 1 BLOCKER, 17 SHOULD-FIX, about 25 NIT. The owner ruled four questions as O237
(R1–R4). **Every status below is the author's**; R4's narrow delta round (Physics, Executor, Architecture) sets them.

| Finding | Author's status | What the tree holds |
|---|---|---|
| Physics N1 / Exec S-D: a body re-rested at its centre sinks into a narrow pit, stuck | fixed (O237 R1) | `walk.support_z`: a body stands on the highest support under its disc, at rest and while walking. `tests/test_rest_cross_grid.py`: holes of 0.26 and 0.3 m never drop a walker, 0.84 and 0.94 m always do, three offsets, three grids; planting the centre rest or removing the walking settle turned 6 red each. Two crater tests replace the one that asserted the stuck state. Measured: grids disagree only for holes of 0.44–0.58 m, in the walking Known gap. |
| Physics N2 / Trust S2: scene items judged on cells | fixed (O237 R2) | `Scene._check_items_in_open_space` judges each item against the authored primitives in micrometres (`Box.holds`, `Cylinder.holds`; a later air primitive carves); six cases at every grid; the check planted out turned 7 red. `paths.check_placements` keeps spawns. An item at an authored point outside every solid can still rest inside a coarse cell's rounding; resting stays on cells (R2). |
| Bio SF-C: reach-through-walls gap names the wrong trigger | fixed (O237 R3) | strict red gate `test_a_body_cannot_kindle_a_wall_s_far_face_through_the_wall`; the gap closes at step 8 before its exit script; checklists step 8 carries "Line of reach". |
| Arch D1 / Exec S-C / Arch D6: the input-writer scan can't fail | fixed | `test_ownership.py::_input_writes` reads assignments, `pop`/`popitem`/`clear`, `update`/`setdefault` and the pilots table's `end`/`expired`, per module; `fields.ENDERS` names `body.stage2` and `body.motion`, and `kindle` is no writer. Four plants red (a `clear` and an `end` in `paths`, an `update` in `motion`, `motion` dropped from the enders). Aliases are not followed (stated in the scan). |
| Arch D2: two owners for pilot ending | fixed | `torch_pilot.md` §2 owns it (leave or douse, O224 R3); tile §3.2 links there. |
| Arch D3 / Wire D-S1: §6.4 and sim_core §6 stale | fixed | boundaries §6.4's applier row names lifecycle (`failed`, motion state) and a leaver's pilots and sources; sim_core §6 states appenders, enders and one resolver. |
| Exec S4 (rest): a pilot's end left its source | fixed | the duration and leave tests assert `sources` empties; planting out `Pilots.end`'s `sources.pop` turned both red. |
| Exec S-A: failing mid-path | fixed | `test_an_agent_that_fails_mid_path_stops_where_it_is_with_no_path`; plant red. |
| Exec S-B: the bodies half of the rest gate | fixed | the wide-crater test; dropping `or t.bodies.rows` turned it red. |
| Bio SF-A: a failed agent's strike and imagine apply | fixed | `applier.apply_record` asks `stage2.down` for every record; host acts unaffected; plant red. |
| Bio SF-B: douse-cause test with one actor | fixed | two actors; the owner-as-cause plant red. |
| Trust N4(b): `agent_ready` naming another body | fixed | refused `wrong_target` on `npc`; plant red. |
| Perf SF-1: the cache test can't fail | fixed | a second `move_to` asserts no grid build; a cache-miss plant red. |
| Perf SF-2 / Wire D-N2: sim_core §10 lacks `planning` | fixed | §10 lists the planning counters. |
| Det S-1: the hash-seed docstring's plant | fixed | it records a plant verified red (`hash(body_key)` as facing in `stage2.join`) and says event order isn't covered. |
| Wire D-N1 / Trust NIT 1: "a stop is never refused" | fixed | tile §3.4: refused only `no_body` or `agent_down`. |
| Trust NIT 2: R9 not in bodies §6.2 | fixed | stated there. |
| Trust NIT 3: a misspelled archetype skips the spawn check | fixed | `dangling_reference` on `spawns`; tested. |
| Trust NIT 4: the item refusal names no item | fixed | the message names the item, its point and the primitive. |
| Physics N3: band ignores node spacing | fixed as a gap | the walking Known gap: derived for the human's radius, re-derived per archetype. |
| Physics N4: 0.2 m walls in the cross-grid test | fixed | 0.4 m; 12 pass at every grid. |
| Exec N-A: douse margin and reach unguarded | fixed | `test_a_douse_takes_a_source_out_to_its_radius_plus_50_mm_and_needs_reach`; a zero margin and a dropped reach check each turned it red. |
| Exec N-B: `blocked_at`'s window untested | fixed | an explicit case; the `+ 1` window turned it red. |
| Exec N-C: R4's numbers unpinned | fixed | `test_act_validation.py` pins `(0.3, 3.0)`. |
| Perf N-1: pruning's 16 vs 17 | fixed | tile §2.3: "the farthest of the 16 waypoints after the next". |
| Perf N-2, N-3; Det N-1; Arch D4, D5 | deferred | checklists.md step 5b ("Deferred from PR (2)'s review rounds") and step 9 name each with its PR. |
| Bio NIT A: a halted body keeps its dead cause | fixed | `agent_failed` clears `cause`; asserted; plant red. |
| Bio NIT B: tile §3.1's cause sentence | fixed | rewritten: a pilot row, an actor row's path, an event. |
| Bio NIT C: no lesson for the cause reversal | fixed | lesson 84. |

Goldens: `fields.ENDERS` moves the header's registry digest, so `tests/fixtures/formats/v2/intent_log_header.json` and
`tests/fixtures/replay/v2/alley.log` are re-recorded again, the replay golden on the same Docker recipe (ubuntu:26.04,
linux/amd64, Python 3.14.4, numpy 2.5.5, scipy 1.18.1, glibc 2.43), twice, byte-identical. Only the header's
`registry` digest moved: every tick digest is unchanged, so footprint support changes nothing in the golden session.

## Fold 3: the last round (O237 R4) on 5939c8da

Three readers (`delta2_*.md`): 1 BLOCKER, 5 SHOULD-FIX, 9 NIT. The owner ruled two as O252 R1 and R2. The rounds stop
here; **every status below is the author's**, unread by a reviewer.

| Finding | Author's status | What the tree holds |
|---|---|---|
| Physics B1: `rest_z` skipped the cell holding the feet, sinking a body into it, stuck at 0.1 m only | fixed | `rest_z` starts at the point's own cell; a body rises at most to that cell's top. `test_a_body_and_an_item_on_a_floor_top_off_a_cell_face_stand_free_at_every_grid` (0.43, 0.47 m); the old start turned it red. |
| Physics S1: an item rested inside a solid cell | fixed | the same fix and test. |
| Physics S2: a plan crossed a hole and stranded the body | fixed (O252 R1) | `walk.walkable`: the walk grid (`supported_at`), pruning's samples and each path step need support within 50 mm; `test_a_planned_walk_past_a_crater_never_strands_the_body_in_it`. Planting out the planning half turns its fast grids red (no arrival); the step half, its 0.05 m case; the segment half, red too. The walk-grid test now has holes and 50 mm steps; dropping the support half or making it strict turns it red. Replay golden unchanged. |
| Physics N-1: no-drop cases didn't show a crossing | fixed | they assert the feet end past the hole. |
| Physics N-2: spawns on cells | deferred to a Known gap (O252 R2) | measured: refused at 0.2 m only, 0.11–0.14 m above a face. |
| Physics N2, N1 | as above | items fixed by R2; spawns by R6. |
| Arch A1 / Exec N-1: the scan missed table methods, a `pilots` parameter, `\|=` | fixed | any call on the pilots table but `due`, `draft`, `commit` ends; `\|=` appends; four plants red. |
| Arch D6: bare names, unstated skips | fixed | `live`/`ready` count only on the pilots table; the two unscanned inputs and why are stated. |
| Arch A2: pilot ending's owner was 6.1b's design | fixed | `torch_pilot.md` §2 restored; tile §3.2 states 5b's rule and defers to §2 from 6.1b; the 6.1b checklist question stands. |
| Arch A3: §10 listed walk-grid builds | fixed | removed. |
| Arch A4: O237 cited for a rule it lacks | fixed | citation removed. |
| Arch A5: two copies of `_params` | fixed | both call it. |
| Arch A6: two documents grew | rejected | the budget is against main, where none grew. |
| Arch A7, N6 | fixed | the checklist line is true again; `agent_failed`'s reasons are append-only in npcs §6.6. |
| Exec N-2: `support_z`'s strict disc unpinned | fixed | `test_support_under_a_disc_leaves_out_a_square_exactly_a_radius_away`; `<=` red. |
| Exec N-3: the no-archetype exemption untested | fixed | `test_a_world_with_no_body_documents_builds_its_spawns_and_refuses_every_join`; removing it red. |
| `fields.py` "every write" overclaim | fixed | narrowed to what the scan can read. |

New Known gap `a-step-down-or-a-spawn-near-a-cell-face-depends-on-the-grid`: planning down a step disagrees across grids for steps of 0.06–0.10 m; a body
following a plan past a crater stops on its rim at 0.05 m where coarser grids arrive.

## Status check on fold 3 (owner, 2026-12-21)

The owner ordered one fresh Physics reader to set fold 3's statuses from the tree at 29d28b28
(`delta3_physics_status.md`): B1, S1, S2 and N-1 fixed, N-2 deferred by O252 R2; nothing open. It raised two points.
The owner ruled on both, relayed by the coordinator ("agreed with your recommendations, fix in PR 3") and in the
author's session ("yes to both, correct the band and add the red gate"). **The statuses are the reader's**, from its
confirmation (`delta3_physics_status.md`, "Confirmation (delta 3b)"):

| Point | Reader's status | What the tree holds |
|---|---|---|
| The spawn band, stated as 0.11–0.14 m above a 0.2 m face, is narrow: by the predicate it runs from just over 0.10 to just under 0.15 m | fixed | the gap `a-step-down-or-a-spawn-near-a-cell-face-depends-on-the-grid` states the measured band; the reader's NIT (its parenthesis listed 0.53 m, not 0.549 m, as the last refused top) folded |
| A plan past the 200 MJ crater arrives at 0.2 and 0.1 m and stops on the rim at (1678, 2495, 400) at 0.05 m, with no gate | deferred to 5b PR (3) (owner's ruling, real trigger), with a strict red gate | `test_a_planned_walk_past_a_crater_arrives_at_0_05_m_as_at_the_coarser_grids` (`raises=AssertionError`; its precondition raises `RuntimeError`); forcing arrival turns it XPASS(strict), and a failed precondition fails it outright. The gap carries the numbers and the trigger, and checklists step 5b lists the gate under PR (3) |
