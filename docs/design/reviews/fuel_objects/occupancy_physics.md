# Physics and resolution lens: step 6.0b PR (3), occupancy (uncommitted, base b0bea6ac)

Reader: Physics and resolution. Export: `occ_export_physics`. Probes: `occ_export_physics/_probe_physics.py` and
`occ_export_physics/_probe_post.py` (both run on the fuel-occupancy venv, PYTHONPATH=src:.).
`tests/test_object_only.py`: 9 passed.

## Findings

### SHOULD-FIX P1: the reworded ambient guard cannot see the failure it names
`docs/design/fire_solid.md` §3.1 ("The guard"), `docs/plans/checklists.md` ("The ambient guard"),
`docs/known_gaps/fuel-objects-lose-heat-to-a-fixed-ambient-never-to-the-air.md`.

**What's wrong.** The old wording, "each law's power into air cells is zero except Deposit's fallback", is red today, as
the author says: air conducts (`data/materials/core.yaml`, air k = 0.026 W/m·K), so `heat` puts power into air cells
by design. The rewording to "each **source's** power" fixes that by narrowing the sum to heat sources, the things
`Deposit` lands (`world.sources`, whose fallback is the one exception named). But an object's ambient loss is not a
source. In 6.1 it will be written by the solid's own law (or its coupling into `temperature`, whose declared writers are
in `fields.py`), not by a `HeatSource`. **Failure scenario:** the 6.1 author routes an object's
h_c(T_s − T∞) + εσ(T_s⁴ − T∞⁴) into the surrounding air cells through the solid law's `temperature` write. Every
source's power into air cells is still zero except Deposit's fallback, so the guard as worded stays green. That
misroute is the exact failure §3.1's guard exists to catch.

Two more wording defects:
- "An object's loss **in its cells** turns it red": an object has no cells (`grid.name_object`). Read as "the solid
  cells it touches", this describes §3.2's contact conduction, `contact_to_cells` in §5.4, which is intended. It should
  say "in air cells".
- §6's test row still reads "No law heats air cells | the ambient rule". That is the old literal wording, which is red
  today, so one document now states one guard two different ways (one owner per contract).

The checklist's "prove it by sending an object's loss to its cells" would probably expose this when 6.1 runs it, but
6.1 builds from the design's words.

**Fix (unverified, a contract choice for the author and owner).** State the guard on the path the loss takes, not on
sources. For example: "every writer of `temperature` except `heat`'s conduction and `Deposit`'s fallback puts zero power
into `material == AIR_ID` cells, and each object's heat loss equals its `open_air_loss` plus its `contact_to_cells`,
the latter into solid cells only". Change §6's row to match, or make it point to §3.1.

### SHOULD-FIX P2: O299 point (3) understates what "the target's footprint wins" covers, and the owner is being asked to rule on it
`docs/design/decisions/fire_model/O299-...md` (point 3), `applier.Applier._on_region`.

**What's wrong.** Point (3) reads "the target's own footprint wins over an object overlapping it within 1 mm". But the
target's test is still `inside(region, 0.0)`, its footprint **box**, and it short-circuits before any object is asked.
A cell region whose authored shape isn't its box (a scene cylinder, or a region of several primitives) wins every point
in its box's corners, including points deep inside a fuel object that O280 deliberately admits there ("fuel beside a
round post").

**Verified scenario** (`_probe_post.py`, dx 0.2 and 0.1 m, same result at both): a concrete post, a `cylinder` of
radius 0.3 m at (4.0, 2.0). A stick (radius 20 mm) stands at (4.27, 2.27), 382 mm from the post's axis, so about 60 mm
clear of the post's surface, in air, inside the post's footprint box. The scene admits it.
- `strike post @ (4.27, 2.27, 0.6)`, the stick's centre: **accepted** as a strike on the post.
- `strike floor @` the same point: refused `not_on_region`, because the stick owns it.

So one point, inside a stick, belongs to the post for a strike aimed at the post, and to the stick for every other
target. This is grid-independent, so it is no verification defect, and it comes from point (5) (cell regions keep their
boxes, which predates this change). But the record sent to the owner describes a 1 mm sliver, and the real reach is
the whole of any non-box region's box.

**What the owner should weigh.**
- Cell regions could own by their authored primitives too: `scene.Box.holds` and `scene.Cylinder.holds` already exist,
  in whole µm, with no cell read.
- Or an object's shape could exclude a point from the target as well, with the 1 mm overlap lens as the one exception.
- Either way, point (3) should state its real scope.

The first option meets O280's open question about air carves: a doorway carved through a wall sits inside the wall's
box. That could argue for leaving it to S1, with a Known-gap line.

**Fix:** reword point (3) in the record (and in §2's row if it restates it). "The target's footprint **box** wins over
any object inside it: a 1 mm overlap for a box region, the box's corners for a round or multi-primitive one." Verified
as accurate by the probe; the wording itself is unverified.

### NIT P3: `fuel.object_holds` squares with `**`
`fuel.object_holds` uses `(p - c / UM_PER_M) ** 2` and `(shape.radius / UM_PER_M) ** 2`. CPython's `float ** 2` goes
through libm `pow`, and this repo records that macOS `pow` and `r*r` differ at a knife edge (the comment on
`scene.Cylinder.mask`, B28).

Within one machine this is deterministic, so replay holds. Across machines only the outcome class is promised, and the
edge is sub-nanometre, far inside sigma (≥ 0.2 m). So the physical effect is nil. Still, the test's own comment ("may
fall either way") shows the author knows about the edge.

**Fix (unverified):** `d * d`, one correctly rounded multiply, as the B28 note prescribes. Or exact: compare
`(Fraction(p) * UM_PER_M - c) ** 2` sums with `radius ** 2` in integers, as `overlap.py` does. The exact form would also
make the test's "surface included" claim exact on the curved side.

### NIT P4: the gap's 4.5 kW/m² has no stated inputs, and the tile's own coefficients give 4.0
`docs/known_gaps/fuel-objects-lose-heat-...md` copies §3.1's "about 4.5 kW/m²". That figure comes from review
`reviews/fire_solid/physics.md` (2.3 convective plus 2.2 radiative), which implies h ≈ 13 W/m²·K (MaCFP's 13–15),
ε ≈ 0.9 and T∞ = 20 °C. §3.1's rule, though, is "tile 6a", whose table lists h_c = 10 and ε = 0.9 (from memory).

Computed with σ = 5.670374×10⁻⁸ and T_s = 200 °C:

| Inputs | Result |
|---|---|
| h = 10, ε = 0.9, T∞ = 20 °C | 3.98 kW/m² |
| h = 13, ε = 0.9 | 4.52 kW/m² |
| h = 13, ε = 0.95 | 4.64 kW/m² |

The alley's ambient is 15 °C, which adds a little. A gap is required to carry its numbers; it should carry their inputs,
so a later reader can recompute them. **Fix:** add "(h_c ≈ 13 W/m²·K, ε 0.9, T∞ 20 °C; tile 6a's h_c = 10 gives
4.0)". Verified arithmetic only.

### NIT P5: the gap's classification should name its kind
`gate: 'none: a modelling rule for Phase 1, not a verification miss'` is right that it is no verification miss: the
code will solve the equations §3.1 writes. Under AGENTS.md's three kinds, what the gap records (hot gas that never
preheats, a wall that radiates nothing to an object) is the equations departing from reality. That is **validation**,
which "ships as a Known gap with its numbers", with no red gate required.

Saying "validation gap" explicitly makes "gate: none" visibly lawful. Calling it "a modelling rule" leaves a reader to
wonder whether it dodges the three-kinds rule. The 6.1 guard is verification (the code implements the rule). It is not
this gap's gate, and the text already keeps the two apart correctly.

## Questions put to me

- **Decided at the point, grid-independent?** Yes.
  - `object_holds` reads only the object's row, as whole-µm integers turned into metres. It reads no cell.
  - `object_only` reads only region ids and the object table's `region_id`.
  - `_check_region` puts `object_only_region` before the `cells.any()` test, so an object never falls through to
    `region_gone` at some spacing.
  - Probe: six strikes, the ones around a rod overlapping `wall_south` by 0.9 mm, gave identical outcomes at 0.2, 0.1
    and 0.05 m.
- **Rod cylinder and slab box for every axis sign?** Correct.
  - `solid_of` sorts the box, so centre = origin and radius = r exactly for ±x, ±y and ±z.
  - `object_holds` drops the axis coordinate in the same order `Cylinder.centre` uses.
  - Probe: 20,000 random points per rod on all six signed axes, against an independent truth computed from origin,
    sign, length and radius. 0 mismatches (points within 1 nm of a surface were skipped).
  - A slab is its sorted box, the same floats as its footprint, so slab ownership is unchanged from before.
- **The 1 mm tolerance: who owns the overlap, and is that sensible?**
  - A penetration of 0.9 mm is admitted and 1.1 mm is refused `space_taken` (probe; `overlap._shrunk` halves the
    tolerance on each side).
  - In the lens, a strike aimed at the wall is the wall's. Aimed at the floor it is refused, because the wall's
    footprint owns it.
  - A point in the rod just outside the wall: refused for the wall. A point in the rod's box corner outside the
    cylinder: accepted for the floor.
  - Sensible: the lens is inside the wall's authored geometry, and the tolerance only exists to forgive authoring
    rounding. The larger-scale version of "target wins" is P2.
- **Thin objects (r = 2 mm) against the strike's sigma (≥ 0.2 m).**
  - `damage.strike.loss` lands a Gaussian in every solid cell whatever the target, and an object has no cells and
    takes no damage (§2's table). So O299 changes only whether a strike is *accepted* (point 4), never where its energy
    lands.
  - A strike aimed at a wall through a 4 mm stick is refused only when its point falls inside the stick, while a point
    2 mm off, or 150 mm out in the air, is accepted and lands an almost identical field.
  - That is grid-independent and consistent with "a point in another solid belongs to it". But to an NPC learning the
    `strike` affordance it is a millimetre-scale discontinuity inside a 200 mm blur. The owner may want to weigh it
    when ruling on points 2 and 4; I raise no defect.
- **The Known gap against §3.1.**
  - Its three costs and the statement "nothing an object loses enters an air cell" match §3.1 word for word.
  - "No law moves an object's heat in 6.0b" is true: no law in `physics.py`, `heat.py`, `deposit.py` or `law.py`
    reads fuel.
  - Numbers: P4. Classification: P5.
- **Moving the guard to 6.1.** Sound: in 6.0b nothing produces an object loss, so a guard now could not go red, which
  the "prove a guard by deleting what it guards" rule forbids. The rewording is not faithful enough: P1.
- **The curved-surface float tolerance.** Physically acceptable: the error is below a nanometre against a ≥ 0.2 m
  strike width and the 1 mm overlap tolerance. The `**` spelling is P3.

## Checked and found sound
- The `object_only` derivation: burnt-out rows stay object-only (point 6). A gone cell region has no row and stays
  `region_gone`.
- The ordering in `Frame.reading`: an unknown region still raises from `_region` first.
- `region_parts` returns nothing for object regions.
- The instrument pin (QUANTITIES unchanged).

## Not checked
- The burnt-out and receding-shape semantics beyond their deferral: BURNT_OUT can't be reached in 6.0b.
- The cost of `object_holds` scanning the object table once per solid region per strike (Performance lens).
- Wire, refusal numbering and digest (other lenses).
- O299's attribution and the "owner agreeing" line in the checklist.
- Tilted objects: refused by O267.
