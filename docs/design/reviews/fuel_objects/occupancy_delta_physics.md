# Delta round, Physics and resolution lens: 6.0b PR (3), occupancy

Reader: Physics and resolution (delta). Export: `occd_physics`. Diff read: `occ_delta.patch` (the fold only), with
the tree for context. Probe: `occd_probe/holds_probe.py`.

## Status of round 1's findings (set by this reviewer, read from the tree)

| Id | Status | Reason from the tree |
|---|---|---|
| P1 | **open** | §3.1 now states the guard on the `temperature` write path, and "in its cells" became "sent to air cells". So a new 6.1 writer, or heat's power term, that puts an object's loss into air goes red. But §6's row (`fire_solid.md:432`) still reads "No law heats air cells \| the ambient rule \| an object's loss sent to cells", unchanged. That is the old wording, and it is red today, because heat conducts into air. Its plant, "sent to cells", is §3.2's intended contact path into solid cells, so the plant proves nothing. One contract is still stated two ways. Also see D-S1: the guard's two exemptions are unbounded. |
| P2 | **fixed** | O299 point (3) now says the target owns its whole footprint box first, corners of a round or many-primitive target included, not only the 1 mm overlap. That matches `applier._on_region` (`inside(region, 0.0) or not any(owns(r) ...)`). §2's row (`fire_solid.md:136`) only points to O299. Whether the design should change stays with the owner. |
| P3 | **fixed** | `fuel_geometry.holds_m` squares with `d * d` and `r * r`, one correctly rounded IEEE op each, with no `pow`. Python ≥3.12's compensated `sum` of two terms returns fl(a+b), so the result is the same. A huge coordinate gives `inf`, which compares False (the old `**` raised `OverflowError`). Checked: `(±1e200, 0, 0)` → False. |
| P4 | **fixed** (residual NIT D-N3) | The gap now gives h for the 4.5 figure, and tile 6a's h_c = 10 and ε = 0.9 for the 3.98. I recomputed 3.98 (1,800 + 2,181 W/m² at T_s = 200 °C, T∞ = 20 °C). |
| P5 | **fixed** | The gap's `gate:` line calls it a validation gap (the equations depart from reality), not a verification miss. `kind: physics` stays, as RL6 allows. |

## New findings on changed lines

### SHOULD-FIX D-S1: the new guard's two exemptions cover any route, so an object's loss can still reach air through either one
`docs/design/fire_solid.md` §3.1 ("The guard"), `docs/plans/checklists.md` ("The ambient guard").

**Is the wording right? Mostly.** It names the write path, which is what round 1 asked for. It catches the failure
P1 described. It also doesn't flag the intended paths:
- **§3.2's contact** writes solid cells only.
- **Deposit into solids:** `Deposit._normalised` weights `frac * grid.solid`, and `grid.solid` is the guard's own
  predicate, `material != AIR_ID` (`grid.py:420`). Power is re-prepared after any topology edit
  (`physics.py:275–288`), so a destroyed cell never keeps solid-branch power.
- **Damage** is not a writer of `temperature` (`fields.py:166`: `heat`, `CONSTRUCTION`, `LOADER`).
- **`grid.destroy`** changes `material` and books heat to debris. It never writes `temperature`.

**The defect is in the two exemptions.** Both are stated without bounds:

1. **"except `Deposit`'s fallback"** exempts the fallback for any source. Failure scenario: 6.1, before 6.1b removes
   sphere sources, models a burning object's surface loss (or its `pyrolysate_out` enthalpy) as a `HeatSource` at
   the object. An object standing in air has no solid in its overlap, so `_normalised` takes the fallback
   (`weights = frac`, or the cell it sits in), and the loss lands in air cells. Every writer but the two exemptions
   still puts zero into air, so the guard stays green.
2. **"but heat's conduction"** exempts whatever is inside conduction. Failure scenario: the object is coupled as an
   extra conductance or fixed-temperature neighbour in `heat.substep`'s `flux_sum`, the natural way to "let an object
   touch the air". The loss then enters air cells as conduction, and the guard stays green.

**Fix (unverified, a contract wording for the owner).** Bound each exemption by what makes it safe today:
- "heat's conduction, which moves energy only between cells: its sum over the grid is zero to rounding" (true of
  today's `substep`: every face adds `q` to one cell and subtracts it from the other);
- "`Deposit`'s fallback for a source that is not an object's".

Alternatively, add the object-side ledger clause round 1 proposed and the fold dropped: each object's loss equals
`open_air_loss + contact_to_cells + pyrolysate_out + removed_with_mass` (§5.4), and `contact_to_cells` lands on
solid cells only. That closes every route, whatever writer carries it. The checklist's plant ("send an object's loss
to air cells") should be run through both exempt routes as well as a new writer.

### NIT D-N1: "every writer of `temperature`" includes writers that set states, not powers
`fire_solid.md` §3.1. `CONSTRUCTION` and `LOADER` are declared writers of `temperature` (`fields.py:152,166`).
Restore writes every air cell's temperature, so a literal per-writer test has no meaning for them. Say "every law,
each physics step" or "every write inside a step's window". The old wording said "each law", which was right on this
point.

### NIT D-N2: "flat faces exactly" is exact against the rounded bound, not the µm bound
`fuel_geometry.holds_m` docstring, and O299 point (8) ("flat faces exact").

The face is `lo / UM_PER_M`, the float nearest `lo` µm, so a point at that float can fall on the wrong side of the
true bound. Example: `lo` = 100002 µm, point x = 0.100002. `holds_m` returns True, but the point's exact value is
below 100002 µm. In the probe, 33,484 of 200,000 points placed at a face's float or one ulp off it disagreed with an
exact `Fraction` test.

This is no physics defect: the error is sub-nanometre, the outcome is deterministic, and it matches footprints
exactly (`applier.inside` uses the same float form). So an object slab and its footprint box never disagree. Reword
to "against the float nearest each µm bound, as footprints are", or use exact integers (`overlap.py`'s way) if
"exact" is meant. The curved side's claim ("to the rounding of a squared distance") is loose: five roundings, not
one. It is honest in kind.

### NIT D-N3: the gap's inputs for the 4.5 kW/m² are still partly implicit
`docs/known_gaps/fuel-objects-lose-heat-to-a-fixed-ambient-never-to-the-air.md`.
- "2.3 convective at MaCFP's h = 13–15" holds at h = 13 only. At 15 the convective part is 2.7, and the total is 4.9
  kW/m². The cited source (`reviews/fire_solid/physics.md:279–282`) has the same looseness; the gap copies it.
- The radiative 2.2 needs ε ≈ 0.9, which the MaCFP clause doesn't state.
- Tile 6a's h_c = 10 and ε = 0.9 are marked *from memory* in `tile_and_client.md:290`. The gap cites them without
  that mark.

Fix: "4.5 at h = 13 (4.9 at 15), ε 0.9, T_s 200 °C, T∞ 20 °C", and "(tile 6a's values, from memory)". Arithmetic
verified: 2,340 + 2,181 = 4,521; 2,700 + 2,181 = 4,881; 1,800 + 2,181 = 3,981 W/m².

## Other changed lines checked, no defect
- **`applier._on_region`'s `owns`** (box first, then `object_holds(...) is not False`). It is equivalent to the old
  form except at the float edge where a cylinder could hold a point its footprint box doesn't. Grid-independent, and
  decided at the point.
- **`fuel.object_holds` moved to `holds_m`.** Same shapes, same axis handling. The dowel test pins the curved side
  exactly: with 1/64 m radius and centre, d = 0.015625 exactly by Sterbenz, so a `<` mutation would go red.
- **§2's `kindle` row** now says it picks objects by their boxes. It is outside physics; I checked only that it
  doesn't contradict §3.
- **The §3.1 guard and the checklist** now agree with each other. §6 does not agree with them (P1).

## What I ran
- `tests/test_object_only.py`, `tests/test_fuel_objects.py` and `tests/test_deposit.py` on the fuel-occupancy venv,
  `-n 4`, in my export: **102 passed**.
- `occd_probe/holds_probe.py`: 200,000 random cylinders with points within 1e-12 or 1e-9 of the curved side, and
  boxes with points at or within one ulp of a face, against an exact `Fraction` test.
  - 5,160 curved-side disagreements, all at sub-picometre distance: the rounding the docstring admits.
  - 33,484 flat-face disagreements: D-N2.
  - Overflow cases: False, no exception.
- Read: `fields.py` (the writers of `temperature`), `heat.substep`, `Deposit`, `grid.destroy`, `grid.solid`,
  `physics.run`'s re-prepare, `fire_solid.md` §2, §3.1, §3.2, §5.4 and §6, the checklist, the gap, O299 and the
  sources they cite.

## Not checked
- The generated indexes (`known_gaps.md`, `decisions_index.md`) against their records: not rerun.
- The full suite, and the gate.
- Whether `Footprint.bounds_m` is computed from the same µm as `solid_of`, beyond the float-edge remark.
- Lenses other than physics: `kindle`, the bridge, the checkpoint.
