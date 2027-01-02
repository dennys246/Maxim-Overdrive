# 6.0b PR (3) occupancy: delta round, Architecture lens (also ruling on Bio-faithful round 1)

Reviewer: Architecture lens, delta round. Tree: the private export `occd_architecture`; the fold-only diff
`occ_delta.patch`; the whole change against b0bea6ac `occ_full2.patch`. Statuses are read from the tree, not from the
fold table (O25). I mutated only the export, and restored every file I planted (checked with `cmp`).

## Status of round 1's findings

| Id | Status | Reason, from the tree |
|---|---|---|
| A1 | fixed (wording pending the owner) | §3.1's guard now reads "every writer of `temperature` but heat's conduction puts zero power into `material == AIR_ID` cells". A 6.1 solid law that writes an object's loss into air cells has to be a declared writer of `temperature`, so the failure A1 named now turns the guard red. The checklist says the wording is "pending the owner"; §3.1 itself doesn't say so. A residual hole is new finding N2. |
| A2 | fixed | The O299 record now names where each point lives (`holds_m`, `object_holds`, `_on_region`), and that matches the code. Point (7)'s "owns by its footprint box" happens in `applier._on_region::owns` (`is not False`), not in `object_holds`. The record puts it under `object_holds`, but its words ("no answer, so…") are accurate. |
| A3 | fixed | Point (7) now reads "no object row, no answer, so the region owns by its footprint box", which is what `owns` does. |
| A4 | open (NIT) | I reject the author's reason for not folding it. The guard half is fixed: the gap and the checklist now point to §3.1 and don't restate it. The costs half has got worse. The fold added numbers to the gap's first cost bullet (2.3 + 2.2 kW/m² at MaCFP's h; 3.98 kW/m² at tile 6a's h_c and ε) that §3.1's bullet doesn't carry, yet the gap still introduces them as "The costs, from §3.1:". The two copies diverged in this very fold, which is the failure A4 predicted. "A gap owns its numbers" is a good rule, but then §3.1 should link to the gap's costs rather than keep a second list. That would also fix new finding N1. |
| A5 | fixed | The shape test is `fuel_geometry.holds_m`: pure, next to `solid_of`, reading no store. `fuel.object_holds` is now a row lookup plus one delegation. |
| A6 | fixed | `CLASSES[OBJECT_ONLY_REGION] = _c(_M, _2)`, following `NO_REGION`'s precedent, and the generated `refusals.md` row says "membrane, stage 2". The builders now really do produce it at the membrane. `Frame.reading`'s raise is reached only by a direct lab call, because every builder refuses first. |
| A7 | fixed | `Checkpoint.check_fuel` refuses a frame whose `object_only` isn't its store's. The `object-only` case in `test_a_checkpoint_whose_parts_disagree_is_refused` holds it: I planted `if False:` over the comparison and the case went red. The invariant the check asserts is not always true (new finding S1). |
| A8 | fixed | There is one builder, `simulation._frame`, and both publication sites call it. `simulation.py` is 495 of 500 lines, and `check_sizes` is clean. |
| A9 | fixed | `RegionInstrument.__init__` and `StructureModulator.__init__` call `_refuse_object_only`. See Bio SF2. |
| A10 | fixed | `Frame.reading` refuses before `found.cells` builds the mask. |
| A11 | fixed | `holds_m` squares with `d * d` and `r * r`; no `**` is left in the shape test. |
| Bio SF1 | fixed (option (a), pending the owner) | `to_maxim_entity` refuses `object_only_region` before `region_parts` runs, and `test_the_membranes_builders_refuse_an_object_only_region` covers it. The pending choice is recorded only in a code comment, a test docstring and the fold table, with no checklist or design line (new finding S2). |
| Bio SF2 | fixed | Both constructors refuse, in the same order as `_check_region` (no region, then not solid, then object-only). I planted `pass` for the refusal in `StructureModulator.__init__` and the builders' test went red. The gate rows still name other test files (new finding N4). |
| Bio N1 | fixed | The checklist line "A blow felt as contact" was added under 6.1. |
| Bio N2 | fixed | `Observation`'s docstring now says `object_only` is for the membrane's builders and is never a perceivable. |
| Bio N3 | open (NIT) | The deferral to the upstream lane, as evidence on OD-C19, is reasonable, but nothing tracks it. OD-C19's row in `docs/roadmap.md` doesn't point at `occupancy_biofaithful.md` NIT 3, and neither does any lane note, so the next lane run won't find it. One line on OD-C19's row closes it. |

**Owner-pending items: are they stated honestly and tracked?**
- **§3.1's guard.** Yes in the checklist ("pending the owner"). §3.1 states the new wording as settled, with no
  "pending" note.
- **kindle.** Yes, and well. §2's row says "solid regions' boxes, objects' too", O299 point (4) names it, and the
  checklist has "Kindle's target" with both options and the test docstring. One wording slip: §2's lead sentence
  exempts "6.1b's `kindle`", but today's 5b kindle is neither 6.1b's nor refused. The row beneath it corrects this.
- **to_maxim_entity.** The code comment and test docstring say it is pending, but nothing durable tracks it (S2).
- **O299's points.** Yes. The record says "pending" and lists every point with where it lives.

## New findings on the fold's changed lines

### S1 SHOULD-FIX: `src/simcore/core/checkpoint.py::Checkpoint.check_fuel` asserts an invariant that the publication-raised path breaks

**Defect.** The docstring justifies the check with "Every tick that changes the fuel tables applies a record, so it
publishes: the last frame saw the tables as they stand." The simulation has an explicit, tested path where that is
false. `tests/test_checkpoint.py::test_a_restore_after_a_publication_that_raised_republishes_the_frame_the_run_showed`
commits a tick whose publication raises, and requires restore to republish the earlier frame as it was.
`check_fuel` compares that older frame's `object_only` with the store as of the checkpoint's tick. It compares it
against `checkpoint.regions` too, not the frame's region table.

**Failure scenario (trigger: PR (4), `imagine` inserting fuel; unreachable in 6.0b, where no tick changes the
tables).**
1. Tick 11 applies an `imagine` that adds a fuel object, and tick 11's `_publish` raises.
2. The live run keeps showing tick 10's frame, whose `object_only` doesn't include the new object.
3. `Simulation.restore(sim.checkpoint())` now raises `ValueError("… other object-only regions than its fuel store")`.

So a checkpoint of a real run is refused, which contradicts restore's contract that it "republishes the frame the run
showed". Whoever hits it in PR (4) will be tempted to loosen the check.

I verified this by reading the code, not by running it. Today's tables can't change mid-run without forging the
private store.

**Fix (unverified).** At least: correct the docstring's claim, and add it to the checklist's "Mid-tick fuel" item for
PR (4), so the check and the publication-raised contract are reconciled there. One way would be to derive the frame's
expected set from the frame's own region table plus a fuel version stamped on the frame. That is a design choice for
PR (4); I'm not proposing it here.

### S2 SHOULD-FIX: the pending choice for `to_maxim_entity` has no durable tracking and no design statement

The other three owner-pending items each have a checklist line, a record, or both. This one exists only in a
`bridge.py` comment, the docstring of `test_the_membranes_builders_refuse_an_object_only_region`, and the fold table,
which is a review report.

§2 is the one owner of the object-only contract. Its bridge row says only "no instruments or modulators". It doesn't
say that no entity is built, or that the builders refuse with `object_only_region`. Yet the agent line's entity
builder (sem_stimuli §6.1) will depend on exactly that.

**Scenario.** The owner rules (b), keeping the empty entity and widening the entity-name gap. The ruling has no
checklist line to land against. The session that applies it finds §2 silent, the refusal in the code, and the test
pinning (a), so it may leave (a) standing without noticing that the ruling changed it.

**Fix (unverified).** Add one checklist line under PR (3) naming the two options. Add the builders' and the entity's
refusal to §2's bridge row, word-neutral (see N1).

### N1 NIT: `docs/design/fire_solid.md` grows, against the rule that an existing design document doesn't (B24)

Measured by word count over the diffs: the whole change adds 118 words and removes 104 (net +14). The fold alone adds
93 and removes 77 (net +16), so it is the fold that takes the document past its base. Replacing §3.1's three cost
bullets with a link to the gap's costs (A4) recovers far more than 14 words.

### N2 NIT: `fire_solid.md` §3.1, "The guard": "writer … but heat's conduction" doesn't map onto the registry's writers, and the `Deposit` exemption still admits an object's loss

In `fields.py` the one runtime writer of `temperature` is `heat`. Conduction and `Deposit` are both terms inside that
writer, not separate writers. So the guard can't be a writer-level test, as its wording suggests. 6.1 has to
instrument heat's terms one by one.

The clause "except `Deposit`'s fallback" also exempts any source whose fallback lands in air.

**Scenario.** 6.1 books an object's ambient loss as a `HeatSource` placed at the object. It stands in open air with no
solid cell in reach, so `Deposit` falls back to air. Every clause of the guard as stated is satisfied, and the loss
pools in air.

This belongs to the owner's pending ruling on the wording. It is recorded so the ruling covers it. **Fix
(unverified):** state the guard in terms of what an object loses, as A1's proposal did: zero power from any fuel
object, by any path, into any cell.

### N3 NIT: `Checkpoint.check`'s docstring still claims the whole "parts disagree" role

`check()` says it refuses "a checkpoint whose parts disagree … before anything is built". The fuel check now lives in
`check_fuel`, which only `Simulation.restore` calls, and only after the documents check. The ordering is deliberate:
a forged store must be refused as `content_mismatch` first.

**Scenario (trigger: step 9's save loader).** A new caller that validates with `check()` alone skips the
`object_only` comparison. **Fix (unverified):** one sentence in `check()` naming `check_fuel` and the order, or a
note in the step 9 checklist.

### N4 NIT: `scripts/gate_rows.py` bridge rows: the new rejection paths aren't in the tests those rows name

`StructureModulator` names `_VAL`, `RegionInstrument` names `tests/test_frames.py`, and `to_maxim_entity` names
`_ACT`. The new `object_only_region` rejection at each of the three is tested only in `tests/test_object_only.py`.
`check_gates` passes, because it doesn't tie a path to a file. But a reader auditing a trust-boundary row against its
named test won't find the path. This is the Trust lens's call. **Fix (unverified):** point the rows at the file that
holds the path, or add it to the named files.

### N5 NIT: `bridge.py::to_maxim_entity` and `bridge.py::region_parts` repeat the same `isinstance(region, str)` guard

The guard protects `region in frame.object_only` from an unhashable name. It appears at two call sites, and
`region_parts` keeps a quiet `({}, {})` path while every builder beside it refuses.

**Scenario.** A builder that calls `region_parts` and constructs `Entity` itself gets the empty entity Bio SF1 warned
about, because only `to_maxim_entity` refuses. **Fix (unverified):** put the string check inside
`_refuse_object_only` so there is one site. Whether `region_parts` should refuse too is part of the owner's SF1
ruling.

## What I ran

- I confirmed that imports resolve to the export: `simcore.__file__` is under `occd_architecture/src`.
- `lint-imports`: 18 contracts kept, 0 broken.
- `ruff check` on the changed source files, tests and gate rows: clean.
- `mypy` on `bridge`, `checkpoint`, `simulation` and `fuel_geometry`: clean.
- Over the export, with `spikes/` excluded: `lint_sizes.check_sizes`, `lint_gates.check_gates` and
  `lint_contracts.check_contracts` all return `[]`.
- `pytest -n 4` on `test_object_only`, `test_checkpoint`, `test_frames`, `test_refusals`, `test_stimuli_rows`,
  `test_sem_bridge` and `test_sem_compat`: 198 passed.
- Plants, run with `PYTHONDONTWRITEBYTECODE=1` and restored (checked with `cmp`):
  - `check_fuel`'s comparison replaced by `if False:` turns `test_checkpoint[object-only]` red;
  - `StructureModulator`'s `_refuse_object_only` replaced by `pass` turns
    `test_the_membranes_builders_refuse_an_object_only_region` red.
- I checked that E2's reordering of `owns` (box first) gives the same results as before. An object region's footprint
  is `placement.footprint`, whose bounds are `lo / UM_PER_M`, the same floats `holds_m` uses, and a cylinder's
  integer centre ± radius lies inside its box.

## What I didn't check

- The full gate, coverage, diff coverage, Godot, and the 0.05 m tier.
- Plants for `RegionInstrument`'s and `to_maxim_entity`'s refusals on their own, or for `holds_m`'s products. I relied
  on the author's stated proofs; the reasoning in the code supports them.
- S1 by running it (the fuel tables can't change mid-run in 6.0b).
- The physics numbers in the ambient gap (the Physics lens's), and the trust rows' adequacy (the Trust lens's).
- Maxim's side; pymaxim wasn't probed in this round.
- `spikes/specgen1b`, which is sealed and absent from the export.
