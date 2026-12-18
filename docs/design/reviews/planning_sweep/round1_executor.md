# Planning sweep, round 1: Executor

Reviewer: Executor lens. Tree: `<worktree>` at 041cdce (branch `phase1/planning-sweep`, merging origin/main b9028a9).
Read-only: nothing edited; `git status --porcelain` empty before and after.

Counts: 0 BLOCKER, 4 SHOULD-FIX, 6 NIT.

## What I ran

- Exit test (the brief's block, verbatim, run as a script from `<worktree>`): **exit 0**. The `place` grep's only
  hits are the two lines in `place_allowed.txt` (`fire_model.md:238`, the future NPC act; `roadmap.md:125`, the
  sweep's own row). Word counts against origin/main: boundaries 10644→10643, fire_model 5417→5417, fire_solid
  5906→5905, generation_harness 3985→3970, kinematics 4658→4658, subcell_solids 6000→5993. A separate
  `lint_standards.py --base origin/main` printed `lint_standards: PASS (0 finding(s)); rules enforced by a check: 25,
  held only by review (backlog): 26`.
- `pytest tests/test_imagination.py -k partly_outside`: `2 xfailed` (strict, `raises=AssertionError`): the crate at
  (1.2, 1.2, -0.3) is accepted by `validate`, as the known gap now says.
- Every `test_*.py::test_*` cited in `checklist_sweep.md` (61 distinct): all 61 defined in `tests/`.
- Every `#N sha` pair in `checklist_sweep.md`, the roadmap and `boundaries.md` (17 distinct): each sha is an ancestor
  of origin/main and its subject is "Merge pull request #N". Also `e703454`, `148fd1b` (on main; 148fd1b's message
  states main's versions were kept, as row 1.2 says), and `836fe91` (boundaries.md's first commit) first reached main
  through 8c36da5 (#4), as the new status line says.
- Row 1.9: `gh run list --commit` shows `prepush` push runs `success` on 5a03d7b, e70ffa3, 52557b9 and 8c36da5.
- Spot-checked against code: `imagination.py` (`parse`, `judge`, `requests`, `validate`), `applier.py`,
  `scene.py` (`Scene.build`, `constructing`), `topology.apply`, `fields.py` (reserved `contact_exchange`,
  `radiant_emitters`), `reductions.py` (no cache), `bridge.py` (no destroyed-volume effects), `lane_chains.py`.

## Item 1: the `place` rewrites

Each rewrite in `boundaries.md` §2/§4.1/§5.3/§5.x, `code_review.md`'s Call row, `fire_solid.md` §1.3/§5.2,
`kinematics.md` §2.3/§7, `subcell_solids.md` §2.1/§11.3, `generation_harness.md` §2/§3/§4/§6/§7, the roadmap's Phase 6
line, `long_term_features.md` and the two known gaps holds against the tree, with the exceptions below. In particular:
`judge` counts first (`_within_budget`), then holds one mask and the union (`_occupies`), as boundaries' budget line
now says; an entirely-outside object is refused only as `too_small` via the empty union, so fire_solid §1.3's "catches
only one entirely outside" is true; `validate` is `judge(parse(...))` and writes nothing. No rewrite I found changes a
promised contract, except the wording in S3.

### S3 (SHOULD-FIX) `docs/design/fire_model.md::§9.2` ("The imagined-object spec is versioned")
New text: "`imagination.judge` creates fuel objects for sub-cell geometry". `judge` writes nothing by its own
docstring ("It writes nothing, so it serves both stage 2 ... and `validate`"), and this branch's own
`generation_harness.md` §2 now says the harness uses `validate`, "which writes nothing". `place` both judged and wrote,
so a mechanical rename moved the writing onto the half that must not write. Failure: the 6.0b builder reads fire_model
§9.2 as the contract and puts `pending` insertion or id minting into `judge`; `validate`, which the scorer calls on
fresh grids, then mutates state, and the rule that `fire_solid.md` §1.4 gives the window (`pending`, the counter in
rollback) is split across two callers. Fix (unverified): say the `imagine` record's stage 2 accepts sub-cell geometry
as fuel objects (judged by `judge`, inserted by its requests/`pending`, `fire_solid.md` §1.4).

### S4 (SHOULD-FIX) stale `place` names outside the exit test's patterns, not recorded as open items
`docs/design/world_model.md:192` ("go back through `Scene.from_dict` and `imagination.spec.place`") and
`docs/known_gaps/a-destroyed-region-still-claims-its-space.md:11` ("`spec.place` refuses a new object inside a
burnt-out crate's old box"; also in the generated `docs/known_gaps.md:16`). Neither matches the exit test's
`imagination\.place|`place\(|`place`` patterns, so the exit test is green while the step's "one job" (every document
says what the tree does today) is not met. Both files are outside the brief's file list, so the brief's own rule is to
record them as open items with a trigger; README's open-items table has neither. Failure: the next reader of
world_model's save/replay text, or the destroyed-region gap, looks for `imagination.spec.place` and finds no such
module; the sweep's record claims the job done. Fix (unverified): add both to README's open items (owners: world_model's
and the gap's next edit), or the owner widens the file list.

### N5 (NIT) `docs/design/generation_harness.md::§2`
"A shipped prop enters through `judge` when its scene is built": no scene-build path calls `judge` today
(`Scene.build` does not import `imagination`). As a rule for a future prop path it is fine, but it now reads as
"as built". Same section: "Only an `imagine` record writes the world" drops the old subject (specs) and is literally
false for strikes and construction. Failure: a reader takes scene build's prop check as existing.

## Item 2: the known gap `place-accepts-an-object-that-loses-most-of-its-geometry-or`

Body true: `judge` refuses only an object whose union is empty (`too_small`), never checks placed bounds, and the
named gate is a strict red gate that fails as stated (2 xfailed). `closes_at` 6.0b for the bounds refusal matches
`docs/plans/next_steps/6_0b_fuel_objects.md` item 3 ("The bounds refusal ... lands here ... the gap's red gate
flips"); S1 for lost geometry matches `subcell_solids.md` §13 (S1 lands §2 and §11; §11.3: the cell-centre test
disappears with §2.4).

### N1 (NIT) the gap's `closes_at` and body cite `fire_solid.md` §5.2 for the bounds refusal
§5.2 says spec v1 refuses "geometry in range", meaning a recipe's ranges; the rule that a partly-outside object is
refused is `fire_solid.md` §1.3 ("An object partly outside the world is refused"), with `outside_extent` in §5.3 and
`subcell_solids.md` §11.3. The wording is the brief's own. Failure: a reader checks §5.2 for the out-of-world rule and
finds only recipe ranges, so may think a crate 0.3 m below the floor (in-range dimensions) stays accepted under v1.
Fix (unverified): cite §1.3 (and the 6.0b brief's item 3).

## Item 3: `checklist_sweep.md`

Spot-checked rows (each: sha on main with that PR number, test exists, test or file holds the item): 1.1, 1.2, 1.4,
1.7, 1.8 (realtime §7, architecture.md "Real time with pause"), 1.9, 3b.a2, 3b.b3, 3b.b7, 3b.b9, 3b.b10, 4.1 (verify_harness
§5; `band_gate` used only in `test_verify.py`; its gap names no step), 117, 159, 162, 176, 182 (no `FLOOR_AREA_M2`,
`TURN_SUBSTEPS` in src), 191, 196, 199, 200 (no `TEMPORARY(phase1/sim-clock)` left), 202, 223 (refuse side is the
agent line's bound-lane item), 228 (arm64 rerun on v1 recorded in the cross-environment gap), 240, 251 (save v0 item
10), 282, 290. Re-homed rows checked against their homes: 3b.b7 (agent line and Step 9 both gained the item), 3b.b9
(Step 5b, O176 items), 251, 240, 155, 162.

### S1 (SHOULD-FIX) `checklist_sweep.md::row 155` (`radiant_emitters`)
Disposition "done in part → re-homed", but no home is named and none exists: `radiant_emitters` appears nowhere in
`checklists.md` after this branch. #165 reserved the field keyed `(writer law, object_id, primitive id)`
(`fields.py`), so the keying half is done; the "summed in sorted key order" half (a test with an emitter) has no
writer and no test. The base item is deleted from Step 5a. Failure: the first emitter's step (contact/tissue) ships
an unordered sum with nothing in any checklist asking for the order test, and determinism across insertion order
(the reason the item existed) goes untested. Fix (unverified): re-home the order test to the step that adds the
first emitter, or keep it in Step 5a.

### S2 (SHOULD-FIX) `checklist_sweep.md::row 240` and `checklists.md::Step 7` (BF3)
The base item: "BF3 (step 7 on the host recorder's paths, the agent line on its port)". Row 240 says "re-homed,
already listed". Step 7's BF3 line existed, but this branch edited it ("the SEM 5a half's port, #165, records none"),
and the agent line's port half is listed nowhere: `issued_tick` and `observed_tick` appear only in Step 7.
Failure: the agent line's PR records live intents through its port with default ticks, and no checklist item tells
its builder to pass both. Fix (unverified): add the port half to "The agent line's PR", and correct row 240's
"already listed".

### N2 (NIT) `checklist_sweep.md::row 199`
Evidence "`Applier(` only in `simulation.py`" is false: `tests/test_act_validation.py:716` and
`tests/test_constructors.py:172` construct it directly (unit tests). The item (61 call sites move to `Simulation`) is
plausibly done; the cited evidence is wrong. Failure: a reviewer greps, finds three sites, and distrusts the table.

### N3 (NIT) `checklist_sweep.md::row 162`
"re-homed, already listed": the keyed-table item is listed only in Step 5a itself (`checklists.md:43`); neither the
6.0b section nor its brief carries "through `Topology`" for `pending`/the counter. It is kept, so nothing is lost;
the label overstates.

### N4 (NIT) `checklist_sweep.md::row 176`
Disposition left as "UNSURE", with no "kept in Step 5a" though Step 5a keeps it (§7, "moot until ... reduction
cache exists"; `reductions.py` has no cache, so that is true). The brief's three dispositions are done, re-homed or
dropped.

## Item 4: Step 5a in `checklists.md`

Compared base (9815992; its Step 5a is byte-identical to origin/main's) lines 104–301 with HEAD. Every kept item is
open in the tree: the SEM fold rows (statuses unset), `set_material` (no such code in `src/`), `contact_exchange`
reset test, keyed-table rows, CLAUDE.md citing B43 (it still cites B43), §7 reduction (no cache), bar 7 (no test or
gate names it), the x86 rerun, 6b's A3 question, bar 2b's tail, incremental rebuilds and `rho_cp`. Deleted items are
done with tests, except those in S1 (155's sum order) and S2 (240's agent-line half of BF3).

### N6 (NIT) `checklists.md::Step 5a` end
The fold leaves two blank lines before "## Step 5b" (an added empty line). Cosmetic.

## Item 5: exit test

Run as written: exit 0, with the outputs above. Note that green here does not cover S4: the patterns miss
`imagination.spec.place` and `spec.place`.
