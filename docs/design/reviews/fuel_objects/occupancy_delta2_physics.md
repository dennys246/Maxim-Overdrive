# Delta round 2, Physics and resolution lens: 6.0b PR (3), occupancy

Reader: Physics and resolution (delta 2). Export: `x-physics`. Diff read: `fold2.patch` (the fold only), with the tree
and `full3.patch` for context. Probes: `occ_d2/p2/zerosum.py`, `occ_d2/p2/face.py`.

## Status of the findings (set by this reviewer, read from the tree)

| Id | Status | Reason from the tree |
|---|---|---|
| P1 | **open** | The §6 row now matches §3.1 (`fire_solid.md:430`), so the "one guard stated two ways" half is fixed. But the guard's scope moved from "every writer of `temperature`" to "no **term of heat**". §3.2 puts the object-to-cell coupling in a separate law: "the solid and contact run once per 0.5 s physics step, **as a law in 5a's list before heat**". The checklist says the guard "lands with the first law that moves an object's heat". That law is not heat, so it has no "term of heat". This is P1's original failure scenario, an object's loss written into air cells by the solid law's write, and it is again outside the guard. See D2-S1. |
| D-S1 | **fixed** (wording), with residual D2-S2 | Both exemptions are bounded as proposed. Conduction is bounded by "sums to zero over the grid": true of today's `heat.substep`, where each interior face adds `q` to one cell and subtracts it from the other, and the outer boundary is insulated, as `tile_and_client.md` §1.2 keeps it. Measured: the residual is at most 4×10⁻¹⁴ W, against a 542 W plank loss. The fallback is bounded by "for a source that is no object's". That predicate has no data behind it today: D2-S2. |
| D-N1 | **fixed** | "Within a step" drops construction and the loader, which set states rather than powers. It overcorrects into D2-S1: it drops every law but heat. |
| D-N2 | **fixed** | `holds_m` and O299 (8) now say "exact against the float nearest each µm bound", and that is true. Probe over 600,000 comparisons up to ±1 km: Python's float compare equals the exact rational compare against `lo / UM_PER_M`, and that float is at most 5.7×10⁻¹⁴ m from the µm bound, so "sub-nanometre" holds. The curved side still reads "to the rounding of a squared distance" (five roundings), which is honest in kind, as round 1 said. |
| D-N3 | **fixed**, residual NIT D2-N1 | The numbers are right (see below). The citation now covers two values its source doesn't state. |
| N2 (delta Architecture) | **fixed** (wording) | The guard is now stated per term of heat, not per writer, which answers "doesn't map onto the registry's writers". The `Deposit` exemption is bounded to non-object sources. Its enforceability is D2-S2, and its scope is D2-S1. |

## New findings on the fold's changed lines

### SHOULD-FIX D2-S1: the guard now covers only heat's terms, but §3.2 puts an object's coupling in another law
`docs/design/fire_solid.md` §3.1 ("The guard"), §6's row "Only conduction and a non-object source's fallback heat air
cells", and `docs/plans/checklists.md` ("The ambient guard").

**What's wrong.** The guard reads: "within a step, no term of heat puts power into `material == AIR_ID` cells but
conduction … and `Deposit`'s fallback …". It closes with "an object's loss sent to air cells by any term turns it red".
Read with the first clause, "any term" means any term of heat. The same document puts the object side elsewhere:
- §3.2 places the coupling in its own law, in 5a's list before heat.
- §3.2 names "every other writer of those cells' energy", and §5.4 books `contact_to_cells`.

In `fields.py` today, `temperature`'s one runtime writer is `heat`. But the registry takes a tuple of writers
(`integrity` has two), and 6.1 must choose how contact's cell side is written.

**Failure scenario.** 6.1 registers the solid/contact law as a second writer of `temperature`, the plain way to apply
contact's cell side. A `contact` row built against an air cell, or a misrouted `open_air_loss`, then writes that
law's share into air. Heat's terms are untouched, so the guard as worded stays green. The checklist's plant, "through
a new term, through conduction and as a source's fallback", never sends the loss through another law, so the proof
wouldn't catch it either.

This is P1's original scenario, "through the solid law's `temperature` write", reopened by the narrowing.

The opposite reading, in which 6.1 folds contact's cell side into heat's conduction term, fails the other way: contact
isn't zero-sum over the grid (the object is not a cell), so the intended path would turn the guard red. Either way,
the outcome depends on an implementation choice the design doesn't pin.

**Fix (unverified; a wording for the owner).** Keep term granularity and widen the scope to every law:
> Within a step, no law puts power into `material == AIR_ID` cells, except heat's conduction, which sums to zero over
> the grid, and `Deposit`'s fallback for a source an act made. The solid and contact law's cell side lands on solid
> cells only.

Round 1's object-side ledger is the alternative. Each object's loss equals `open_air_loss` + `contact_to_cells` +
`pyrolysate_out` + `removed_with_mass` (§5.4), with `contact_to_cells` landing on solid cells only. It closes every
route, whichever writer carries it. Add "through a second law" to the checklist's plants.

### SHOULD-FIX D2-S2: "a source that is no object's" names a property no source carries, so the exemption can't be tested as stated
`fire_solid.md` §3.1, `§6`'s row, the checklist's plant "as a source's fallback".

**What's wrong.** `world.HeatSource` is `(point_m, radius_m, power_w)`, with no producer and no object. `Deposit` sees
only those fields. So a 6.1 test can't ask of a source whether it is an object's.

**Failure scenario.** 6.1 books a burning object's loss (or its `pyrolysate_out` enthalpy) as a `HeatSource` at the
object. The object stands in open air, so `_normalised` falls back, and the power lands in air cells. The test has
nothing in the source to call it "an object's", so it passes by construction, and the checklist's plant ("as a
source's fallback") can't go red unless the test invents a provenance. There is also a real ambiguity:
`held.kindle` (`core/body/held.py:79`) places a body's source at a point that may be at an object. Is that "an
object's"?

**What is checkable today.** `grep 'HeatSource('` over `src/` finds exactly two producers, both acts:
`applier.py:227` (`fire:<region>`) and `body/held.py:79` (`source_key(actor_id)`). Stating the exemption as "a source
an act made (`ignite`, 5b's sphere `kindle`)" makes it a producer scan, which an ownership test can hold, in the style
of `tests/test_ownership.py`. Any law-made source is then red. Fix unverified (no test written).

### NIT D2-N1: the gap's citation covers two values its source doesn't state
`docs/known_gaps/fuel-objects-lose-heat-to-a-fixed-ambient-never-to-the-air.md` (and its generated copy in
`docs/known_gaps.md`).

The numbers are right. At T_s = 473.15 K, T∞ = 293.15 K and σ = 5.670374×10⁻⁸:

| Term | Value (W/m²) |
|---|---|
| σ(T_s⁴ − T∞⁴) | 2,423.1 |
| radiative at ε 0.9 | 2,180.8 |
| convective at h = 13 | 2,340 |
| convective at h = 15 | 2,700 |
| convective at h = 10 | 1,800 |

The totals are 4,520.8, 4,880.8 and 3,980.8 W/m², so 4.5, 4.9 and 3.98 are right. Tile 6a's
"ε, h_c 0.9, 10 W/m²·K, *from memory*" is at `tile_and_client.md:290`, as cited.

But the cited source (`reviews/fire_solid/physics.md` §4) says only "about 4.5 kW/m² (2.3 convective + 2.2 radiative)"
with "h = 13–15". It gives no ε and no 4.9. Both are this reviewer's and delta round 1's derivations, sitting under
that citation ("attribute per claim").

Fix: "(4.9 at h = 15, derived; ε ≈ 0.9 inferred from the 2.2)". Cosmetic; the outcome is the same.

## The brief's specific checks

- **Testable against today's `heat.substep` and `Deposit`?** Within heat, yes:
  - `substep` takes `power_w` as a separate field, so `Deposit.power` per source can be checked for air cells.
  - Conduction's zero sum can be checked by running `substep` with `power_w=None` and comparing `heat_energy_j`.
  - Its rounding floor is about 10⁻¹⁴ W at 0.2, 0.1 and 0.05 m on a room with an 800 °C block. That is 16 or more
    orders below one 0.6 × 0.1 m plank's loss (542 W at 4.52 kW/m², both faces), so the zero-sum clause is a sharp
    detector.
  - The exemption predicate is the one part that isn't testable (D2-S2).
- **Still admits an object's loss reaching air?** Yes, through another law (D2-S1), and through an unattributed source
  (D2-S2). Through conduction, no: an object coupled as an extra conductance or a fixed-temperature neighbour breaks the
  grid's zero sum.
- **Wrongly flags an intended path?** Each intended path:
  - §3.2 contact into solid cells: not flagged if contact is its own law. Outside the guard entirely under the current
    wording (D2-S1).
  - `Deposit` into solids: weights are `frac * grid.solid`, zero on air, so not flagged.
  - The world's edge: insulated (heat.py's docstring, `tile_and_client.md` §1.2, "The domain boundary stays insulated
    for conduction"), so conduction stays zero-sum and nothing is flagged.
  - Conduction inside the grid into air: exempt, as intended.
- **The checklist's proof plan:** three plants (a new term, conduction, a source's fallback). The fallback plant needs
  D2-S2's predicate to go red. It lacks a plant through a second law (D2-S1).
- **The gap's numbers:** recomputed, all correct (D2-N1 is attribution only).
- **`holds_m` and O299 (8):** correct as reworded (D-N2 above).
- **Word budget:** `wc -w docs/design/fire_solid.md` = 5,891, matching the fold table.

## What I ran

- Import proven: both probes print `simcore` from `x-physics/src`.
- `p2/zerosum.py`: today's conduction term, built from `heat._face_conductances`, on grids at 0.2, 0.1 and 0.05 m with
  concrete floor and wall, air, and an 800 °C block.
  - Residual of Σ conduction power: −4.4×10⁻¹⁵, −3.7×10⁻¹⁴ and 2.3×10⁻¹⁴ W.
  - Gross power: 5.1 to 19 kW. Net power into air cells: −286, −143 and −72 W. Conduction does move heat into and out
    of air, which is why the exemption has to exist.
- `p2/face.py`: 600,000 random µm bounds up to ±1 km, with points at the bound's float and one ulp either side.
  - The float compare equals the exact `Fraction` compare against that float in every case.
  - The largest distance from that float to the µm bound is 5.68×10⁻¹⁴ m.
- The gap's arithmetic, in Python (table in D2-N1).
- Read:
  - `heat.py` whole, `deposit.py` whole, `world.HeatSource`, and the `fields.FIELDS` writers.
  - Every `HeatSource(` producer under `src/`.
  - `fire_solid.md` §2, §3.1, §3.2 and §6.
  - `tile_and_client.md` §1.2 and §5.1, `torch_pilot.md`'s `HeatSource` retirement lines, and
    `reviews/fire_solid/physics.md` §4.
  - The checklist, the gap record, and O299's diff.

## Not checked

- `scripts/records.py index`: it needs a git repository, and the export isn't one. So the generated `known_gaps.md` and
  `fire_model.md` index hashes were not confirmed against their records. Their bodies match the records by eye in the
  diff.
- No tests were run this round; the fold's code changes outside `holds_m`'s docstring are other lenses'.
- The §2 and bridge refusal wording, `_adopt`'s comparison, and the moved builder tests: not physics.
- Whether MaCFP's inputs use ε ≈ 0.9: not read (the V files).
