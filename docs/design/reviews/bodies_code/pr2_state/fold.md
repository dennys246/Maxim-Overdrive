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
  navigation, registry and refusals digests move: `tests/fixtures/formats/v2/intent_log_header.json` and
  `tests/fixtures/replay/v2/alley.log` re-recorded, the replay golden in ubuntu:26.04 (linux/amd64) on the locked
  stack, twice, byte-identical.
