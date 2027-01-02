# 6.0b PR (3) occupancy: delta round 2, Architecture lens (also ruling on Bio-faithful)

Reviewer: Architecture lens, delta round 2. Tree: the private export `<export>` (x-architecture); the fold-only diff
`fold2.patch`; the whole change `full3.patch`. Statuses are read from the tree, not from the fold table (O25). I
mutated only the export. Every plant was restored and checked with `cmp`.

## Status of delta 1's findings on my lenses

| Id | Status | Reason, from the tree |
|---|---|---|
| A4 (costs half) | fixed | §3.1's three cost bullets are gone. §3.1 now links to the gap, and the gap says "This record owns the rule's costs (§3.1 links here)". A grep for the cost wording (`4.5 kW`, `never preheats`, `boxed in by solid`, `radiates nothing to an object`) over `docs`, `src` and `scripts`, excluding reviews and `spikes/`, finds only the gap and its generated index. One exception: `research/subcell_solids/survey.md` quotes "hot gas never preheats fuel" as research history, which is acceptable. |
| N1 | fixed | `fire_solid.md` has shrunk below its base. Method: I reconstructed the base by reverse-applying `full3.patch`'s `fire_solid.md` hunk to a copy of the export's file, and the pre-fold text by reverse-applying `fold2.patch`'s hunk. Both `wc -w` and `records.words` give base 5,901, pre-fold 5,897 and now 5,891. The author's "5,901 to 5,891" is therefore base to now, not pre-fold to now. Both numbers are correct. |
| S1 | fixed | The false docstring claim is gone from `check_fuel`. The comparison moved to `_adopt` and is now made against the **frame's own** region table (`first.cells.regions`), not `checkpoint.regions`. That also removes S1's failure: a frame from before an object's region existed restores cleanly (probe below). The checklist still says it is refused. See new finding N-1. |
| S2 | fixed | §2's lead and bridge row state that the builders and `to_maxim_entity` refuse. The lead marks `to_maxim_entity` as pending the owner. The checklist line "No entity for an object-only region" names both options and the trigger (`sem_stimuli.md` §6.1). |
| N2 | fixed (wording pending the owner) | §3.1 now reads "within a step, no term of heat puts power into air cells but conduction … and `Deposit`'s fallback for a source that is no object's". N2's scenario, an object's loss booked as a `HeatSource` that falls back to air, is a source that *is* an object's, so the guard now catches it. §3.1 marks this "wording pending the owner". A smaller residue is new finding N-4. |
| N3 | fixed | `Checkpoint.check`'s docstring names `check_fuel` (type) and `Simulation._adopt` (object-only, after the digests). |
| N4 | fixed | Each builder's refusal test now lives in the file its gate row names: `StructureModulator` is in `_VAL` (`test_validation.py`), `RegionInstrument` in `tests/test_frames.py`, and `to_maxim_entity` in `_ACT` (`test_act_validation.py`). I planted `_object_only` to `return False`, and all three moved tests plus `test_region_parts_gives_an_object_only_region_nothing` went red. |
| N5 | fixed | `bridge.py::_object_only` is the one `isinstance(region, str)` site. `_refuse_object_only` and `region_parts` both call it, and `to_maxim_entity` no longer repeats the guard. The split is sound: the predicate takes `object`, the raise is separate, and the constructors still run `_check_region` first, so a non-string is refused there with its own code. |
| DW-3 | fixed in the owner section; one stale echo remains | §2 now says where the code arises: stage 2, `Frame`, and the builders. `subcell_solids.md:447`'s refusal-registry row, which DW-3 also named, still reads "an act but `kindle`, or a reading" with no mention of the membrane. See new finding SF-1. |
| NIT-1 | fixed | "No shipped fuel before PR (3)" now requires the owner's kindle ruling first, and "Kindle's target" says the ruling comes "before fuel is first shipped (the line above)". The two lines agree. |
| Bio N3 | open (NIT) | It is tracked, but in the wrong place. The fold added "Evidence for OD-C19" to the checklist's "From 6.0b PR (3), for 6.1" section, which 6.1's builder reads. The upstream lane reads OD-C19's row in `docs/roadmap.md` and its own run notes, and OD-C19's row is unchanged (line 394; grep finds no `occupancy_biofaithful` in `roadmap.md`). So the next lane run still won't find it. **Fix (unverified):** add one clause to OD-C19's row, "evidence: `reviews/fuel_objects/occupancy_biofaithful.md` NIT 3", and drop the checklist line or point it there. |
| §2 lead's kindle wording | fixed | The false "(but 6.1b's `kindle`)" exemption is gone. The lead now says "`kindle`'s target is the row below's", and that row ("solid regions' boxes, objects' too") matches `kindle.target`. The row does not say the ruling is pending (new finding N-5). |

**DW-1's layer, the question put to me: is `Simulation._adopt` the right owner, or `Checkpoint`?** Yes, `_adopt` is
right.
- The invariant is "the first frame's derived, undigested `object_only` equals what the store derives over that
  frame's regions". Its inputs can be trusted only after the member digests hold the store, and that happens in
  `_adopt` (`_state_members() != members`). `Checkpoint` cannot run a check after the digests.
- The check sits after the digest comparison and before `physics.warm` and `grid.adopt()`, so a refusal leaves the
  cells free, as `_adopt`'s docstring promises.
- It runs on construction too. There it is a tautology, because frame 0 comes from `_frame` and costs one set build.
  I find that acceptable: it states the invariant for any first frame, as the fold claims.
- Comparing against `first.cells.regions` rather than `checkpoint.regions` is the right choice for restore's contract,
  which republishes the frame the run showed, possibly an older one. It mirrors `_frame`, the one builder.

## New findings on the fold's changed lines

No BLOCKER.

### SF-1 SHOULD-FIX: `docs/design/subcell_solids.md` §5.2 ("No law heats air cells" stays) and §447's registry row: stale copies of contracts this fold changed

- **Defect.**
  - The fold renamed `fire_solid.md` §6's row from "No law heats air cells" to "Only conduction and a non-object
    source's fallback heat air cells", and restated §3.1's guard so that conduction into air is allowed.
    `subcell_solids.md:202` still says **"No law heats air cells" stays:** zone gas is not air cells. It now quotes a
    row that no longer exists, and a rule the contract's owner no longer states. The rule was already literally false,
    since heat conducts into air, which is P1's whole point.
  - `subcell_solids.md:447` restates where `object_only_region` arises and omits the membrane builders that §2 now
    names.
  - `docs/plans/next_steps/6_0b_fuel_objects.md:36` has "(no law heats air cells)". That is a plan and point-in-time,
    so it is a NIT at most.
- **Failure scenario.** The zones session (Phase 2) reads §5.2 and writes its zone-exchange guard as "no law heats
  air cells". Heat's conduction into air trips it at once. The author loosens it, or goes looking for a row §6 no
  longer has.
- **Why it is in this change.** It comes from the same root cause as the fold's P1 rewording (the guard's wording) and
  the fold's DW-3 (where the code arises). "Filing is not fixing" puts it in this branch.
- **Fix (unverified), both word-neutral or shorter:** line 202, "**§3.1's guard** (`fire_solid.md`) **stays:** zone
  gas is not air cells."; line 447, "on an object-only region (O215; where it arises: `fire_solid.md` §2)". The second
  points to the owner instead of restating it.

### N-1 NIT: `docs/plans/checklists.md`, "Mid-tick fuel": the DW-2 sentence now asserts a refusal that no longer happens

- **The text.** "Then a tick whose publication raises leaves the last frame's `object_only` behind its store, which
  restore's check refuses (delta DW-2)."
- **Why it is false now.** After DW-1's move, the check derives the set over the frame's own regions. PR (4)'s
  `imagine` names a **new** region for the object (`grid.name_object`), and the older frame doesn't hold that region,
  so both sides exclude it.
- **Probe, verified.** I built a checkpoint whose frame has "rod" removed from `cells.regions` and an empty
  `object_only`, the shape of a frame that predates the object. `Simulation.restore` accepted it. Forging
  `object_only` alone is still refused.
- **What is left for PR (4).** W-4 (a builder built before its region gained a row), and a region that gains an object
  row while already named, which nothing does today.
- **Failure scenario.** PR (4)'s author spends a design decision on a conflict that doesn't exist, or "fixes" the check
  into comparing against `checkpoint.regions` again, which reintroduces S1.
- **Fix (unverified):** replace the sentence with "restore's check derives over the frame's own regions, so a frame
  published before the object's region existed restores (delta 2 N-1); an entity or instrument …".

### N-2 NIT: `src/simcore/core/simulation.py::Simulation._adopt`: the check is only as strong as the frame's region table, which nothing checks

- **Defect.** Against the fold's "derived, undigested (W-2, DW-1)" comment: a checkpoint whose frame drops or remaps
  a region in `cells.regions`, and adjusts `object_only` to match, restores (same probe as N-1). The pre-fold
  comparison against `checkpoint.regions` would have refused the drop.
- **Why it isn't a regression.** The frame's contents as a whole are outside the digests and outside `Checkpoint.check`,
  which checks only shape, dx and the clock. A forger who can edit `cells.regions` can equally edit the reading arrays.
  The fold's choice is the one restore's contract needs.
- **The scope is unstated.** Remapping "rod" to a cell region's id makes a fuel object read as that wall, which is
  W-2's harm arriving by another door.
- **Trigger:** step 9's save format, when the frame gains a file format and becomes untrusted input.
- **Fix (unverified):** say in `check_fuel`'s or `_adopt`'s comment that the check holds the set to the frame's own,
  unchecked, region table. Add a step-9 checklist clause: "the saved frame's region table is checked against the
  digested regions (up to the frame's tick)".

### N-3 NIT: `src/simcore/core/simulation.py` is at 497 of 500 lines

This is not a defect today: `check_sizes` is clean. The next fold that touches `_adopt` or restore will hit the module
limit and has to split along a responsibility, not trim lines. I'm flagging it so that split isn't done under
pressure.

### N-4 NIT: `docs/design/fire_solid.md` §3.1, "The guard": conduction's exemption is described, not checked

- **Defect.** "but conduction, which sums to zero over the grid" reads as a property of conduction, not as a clause
  the guard holds. Suppose 6.1 books an object-to-air exchange as a conduction term, for instance a contact skin whose
  face reaches an air cell. The words exempt it. Its grid sum is not zero, because the object is off-grid, but the
  text doesn't say the guard checks that.
- **What else says it.** The checklist ("prove it … through conduction") and §6's row ("by each term") imply a check.
  §3.1, the owner, does not.
- **Fix (unverified, word-neutral), part of the owner's pending wording ruling:** "but conduction, whose sum over the
  grid it holds to zero".

### N-5 NIT: `docs/design/fire_solid.md` §2: two statements of pending items, one of them unmarked

- The lead marks `to_maxim_entity` "pending the owner". The consumer table's bridge row states the same refusal
  without the mark.
- The `kindle`'s-target row gives "6.1b, `torch_pilot.md` §3" as the plan, while the owner's ruling, which may remove
  objects from the target now, is pending. Only the checklist says so.
- **Scenario.** A reader of the table alone takes both as settled.
- **Fix (unverified):** append "(pending the owner)" to both cells. That costs six words, well within the 10 now under
  base. The bridge row's consumer column also omits `RegionInstrument`, so "its builders" has no antecedent; naming
  it, or "the membrane's builders", fixes that.

### N-6 NIT: `tests/_fuel.py::ROD`: a mutable module-level dict now shared by four test modules

- **Defect.** `ROD` moved from `test_object_only.py` into the shared helper and is imported by `test_object_only`,
  `test_frames`, `test_validation` and `test_act_validation`. A test that mutates it, for instance
  `ROD["radius_m"] = …` when varying a case, changes every later test in the process, in file order.
- **Fix (unverified):** expose a function that returns a fresh dict, or have `fuelled_documents` copy its entries.
  This is low risk today: nothing mutates it.

**Bio-faithful (the fold's changes).** Nothing new. The builders gate on `Frame.object_only` and never pass it to an
agent. `to_maxim_entity` still refuses before `region_parts`, keeping D15's rationale: no named thing the NPC never
perceived. The pending choice is now tracked. Bio N3's routing is the only open item (above).

## What I ran

- **Import proof.** `simcore.__file__` resolves to `<export>/src/simcore/__init__.py`.
- **Targeted pytest**, with `PYTHONDONTWRITEBYTECODE=1`, no `-n`:
  - `test_object_only.py`, `test_checkpoint.py` and `test_frames.py`, plus the two moved tests by node id: 61 passed;
  - `test_inputs.py -k digests_do_not_hold`: 16 passed, the new "an object's region" case among them.
- **ruff** on the changed source and test files: clean.
- **mypy** on `simulation.py`, `checkpoint.py`, `bridge.py` and `tests/_fuel.py`: clean.
- **Project lints** over a files dict of the export, `spikes/` excluded before any read: `check_sizes`, `check_gates`,
  `check_contracts` and `check_ids` returned `[]`. `records.load_records` and `lint_records.generated` returned `[]`,
  so the generated indexes match their records.
- **Word counts** with `records.words`: O299 is 365 words (≤400), the gap record 277, and `fire_solid.md` as in the
  status table.
- **Plants**, each restored and checked with `cmp`:
  - `_adopt`'s comparison replaced by `if False:` turned `test_checkpoint[object-only]` red (1 failed, 33 passed);
  - `_object_only` replaced by `return False` turned 4 tests red: the three moved builder tests and
    `test_region_parts_gives_an_object_only_region_nothing`.
- **Probe for N-1 and N-2.** A checkpoint of a one-rod world after one tick, whose frame had "rod" removed from
  `cells.regions` and an empty `object_only`: restore accepted it. A frame with `object_only` emptied alone: refused,
  "the first frame names other object-only regions than its fuel store".
- **Greps** (excluding `spikes/`): the cost bullets, "No law heats air", "zero power into", `object_only_region` in
  the design docs, and `occupancy_biofaithful` in the roadmap and plans.

## Not checked

- The full gate, coverage and diff coverage, `lint-imports`, Godot, and the 0.05 m tier.
- The physics numbers in the gap (4.5 / 4.9 / 3.98 kW/m²), which are the Physics lens's.
- Whether `Deposit`'s fallback can be attributed to "an object's source" at all: `HeatSource` has no object link
  today. That is 6.1's definition and part of the owner's wording ruling.
- The real PR (4) raised-publication path, which can't be reached in 6.0b. N-1 and N-2 rest on the probe plus reading
  `grid.name_object`, not on an `imagine` run.
- Maxim's side: pymaxim was not probed.
- My files-dict walk listed paths under `spikes/` and filtered them out by name before any read. No file there was
  opened, read or printed.
