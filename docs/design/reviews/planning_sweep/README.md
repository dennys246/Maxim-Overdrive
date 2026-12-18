# The planning sweep: review record

The step is `docs/plans/next_steps/planning_sweep.md`, on `phase1/planning-sweep`, from `main` at 9815992. It changes
documents only. Its review lenses are Executor, Architecture and Wire integrity.

## The stop rule (`rules.md`, "Review"), written before round 1

- Round 1 has three parallel readers, one per lens. Each reports defects only, as BLOCKER, SHOULD-FIX or NIT, with a
  `file::section` and a failure scenario. Reviewers, not the author, set each finding's status (O25).
- Every BLOCKER and SHOULD-FIX is folded. A NIT is the author's call, and each one is recorded here with its reviewer's
  trigger.
- If a fold changes text, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the delta
  round finds goes to the owner for a ruling.

## Files

- `place_allowed.txt`: each `place` the step keeps, as its line's own text (scope item 1).
- `checklist_sweep.md`: each item of the retired checklist sections, done, re-homed or dropped, with its evidence
  (scope item 5).
- `round1_architecture.md`, `round1_executor.md`, `round1_wire_integrity.md`: round 1, verbatim; `fold.md`: its fold.

## Open items this step found and doesn't own

| Item | Owner | Trigger |
|---|---|---|
| `spikes/specgen/geometry.py::spec_id`'s docstring cites `ip_and_licensing.md` §6 item 1 for a rule item 1 no longer states: item 1 now quantizes each coordinate in the spec's frame and translates the parts to the origin, which the spike's v0 function doesn't. Stage 1's ids are v0 and frozen (`generation_harness.md` §8), so the code stays; the docstring should say it is the frozen v0 rule. | stage 1c | stage 1c's next build step that touches `spikes/specgen/` |
| No decision accepts the designs whose status lines say DRAFT: `boundaries.md` (its line now says merged and partly built), `world_model.md`, `npcs_and_sem.md`, `inference_placement.md` and `npc_inspector.md`. CS-S6's fix is an owner acceptance line per document, with a decision id. `world_v2.md` and `realtime_lanes_coop.md` say DRAFT too, but carry Superseded banners. | the owner | a ruling on the sweep's PR |
| Four of the five lessons design v2 owed (ST-S11) were never written: `-I` ignores `PYTHONHASHSEED`; an unset `HOME` falls back to the real home; the pipe that unpickles; O15a. Their facts live only in design text (`inference_gateway.md`, `npcs_and_sem.md` §6.6, O15a's record). `docs/plans/reviews/fold.md` marks ST-S11 fixed, which overstates it. They may not be lessons about Maxim at all. | the owner | a ruling on the sweep's PR: write them (four lesson ids) or drop them |
| `tile_and_client.md`'s closing line cites `checklists.md` steps 1 and 3b, which this step deleted; their items are in `checklist_sweep.md`. The file is outside this step's list. | the tile design's owner | its next edit |
| `tile_and_client.md` §1.1 still gives the crate's cells φ and σ, stale against `fire_solid.md`, which makes fuel an object. | the tile design's owner | its next edit |
| The roadmap's 5a row still reads "open, the SEM half only", though #165 merged that half. The row is outside this step's list; "Step 5a" in `checklists.md` now holds only its open remainders. | the coordinator or the next roadmap edit | the next roadmap edit |
| Five code files cite "checklist step 3b" (or "checklist 3b"), now deleted: `src/simcore/core/digest.py:1`, `tests/test_formats.py:1` and `:371`, `tests/test_refusals.py:1`, `tests/test_scene_v1.py:53`. Their items are in `checklist_sweep.md`'s "Step 3b". This step changes no code. (`imagination_budget.md`'s citation is a merged brief's, history.) | the next branch that edits each file | that edit |
| Two stale `place` names the exit grep misses, inside one code span: `world_model.md` §8 (line 192) (`imagination.spec.place`) and the known gap `a-destroyed-region-still-claims-its-space` (`spec.place`). Neither name exists; the stage 2 is `imagination.judge`. Both files are outside this step's list. | each file's next edit | that edit |
| `boundaries.md` §8.2's new `materials/chemistry.yaml` row says engine, Apache-2.0: published kinetics as physics, like the material's physical columns, with combustion tuning left in the calibrations row (rights reserved). That split is the author's reading; no decision or fire_data finding sets it (round 1 A-S7, W-N3). | the owner | a ruling on the sweep's PR |
| `generation_harness.md` §2: a shipped prop enters through `judge` when its scene is built, but no scene build calls `judge` yet (round 1 A-S4, E-N5). Rule 1 (specs enter only as `imagine` records) and rule 2 then pull apart: either construction calls `judge`, or shipped props enter as `imagine` records at tick 0. That is a design choice, not this step's (delta 1 N-2). | the generation harness's owner, with `sim_core.md`'s | the first shipped prop |
| Scope item 6 (A15 in `world_v2.md` §10) is left: this step edits no other part of `world_v2.md`. | — | `world_v2.md`'s next edit |
