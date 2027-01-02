---
version: 1
id: O299
slug: a-fuel-object-owns-strike-points-by-its-actual-shape
title: "`fire_solid.md`: A fuel object owns strike points by its actual shape, not its footprint's box (owner, 2027-01-01; its points ruled the same day)."
date: '2027-01-01'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§2"
---
**`fire_solid.md`: A fuel object owns strike points by its actual shape, not its footprint's box (owner, 2027-01-01;
its points ruled the same day).** Source: the owner, "let's use the obejcts actually geometry
own points" (2027-01-01, relayed by the coordinating session), answering review W2-1 (6.0b's plan, item 2). The session
had recommended cell regions only. The points below went to the owner, who ruled them (2027-01-01, relayed): "agreed
with your recommendations overall", the ten as built here, and floats for point 8; and, on a kindle aimed into an
object, "agreed, refuse for now and find out what 6.1 does".
- **What it changes.** A fuel object's region was already solid (`grid.name_object`), so it owned points by its box.
  Now it owns them by its shape: a slab's box (the same), a rod's cylinder. A strike into the corner of a rod's box,
  in front of the wall behind it, is the wall's; one inside the cylinder is refused `not_on_region`.
- **The points, as built, with where each lives.** In `fuel_geometry.holds_m`: (1) the placed, axis-aligned shape
  (O267), in metres, no cell read; (8) the point is never rounded, flat faces exact against each µm bound's nearest
  float, a rod's curved side to the rounding of a squared distance, squares as products; a kindle's whole-millimetre
  point is judged exactly, in whole micrometres (`holds_um`, delta 4). In `fuel.object_holds`: (6) the placed shape in
  every state, burnt-out included, until 6.1 changes shapes; (7) no object row, no answer, so the region owns by its
  footprint box. In `applier._on_region`: (2) the surface belongs to the object with no margin, and the strike's width
  widens only the target's reach; (3) the target owns every point of its footprint box first, whatever its shape, so a
  round post owns its box's corners, where it has no material, and so does a many-primitive target, even where an object
  sits there (review P2; scope recorded on the owner's ruling, 2027-01-01); (5) cell regions own by their boxes; (9) the
  applier reads the world's fuel snapshot. (4) No v0 act reaches an object (`object_only_region`, O215); until 6.1b
  `kindle.target` never names one, and a kindle point an object's shape holds is refused `object_only_region`. (10) §2's
  row states the rule.
