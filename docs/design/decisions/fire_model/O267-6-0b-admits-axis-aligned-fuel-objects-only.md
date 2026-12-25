---
version: 1
id: O267
slug: 6-0b-admits-axis-aligned-fuel-objects-only
title: "`fire_solid.md`: 6.0b admits only axis-aligned fuel objects; anything tilted is refused `bad_axis` (owner, 2026-12-23)."
date: '2026-12-23'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§1.1"
---
**`fire_solid.md`: 6.0b admits only axis-aligned fuel objects; anything tilted is refused `bad_axis` (owner,
2026-12-23).** Source: the owner, "accept axis-aligned only as O267" (2026-12-23, relayed by the coordinating session),
answering 6.0b's store PR's question, option A of three. This record is the ruling. **The gap it closes:** §1.1 gives a
rod a free unit axis and a slab two free edge axes, while §1.3 judges overlap exactly in integer µm with a 1 mm tolerance
by `subcell_solids.md` §4.2's tests, which cover axis-aligned pairs only. Rod against rod has an exact form (the squared
distance between two segments with µm endpoints is rational); a tilted slab, and a rod against a box, have none.
**The rule:** a rod's axis is ±x, ±y or ±z, and a slab's edges lie along the axes; anything else is `bad_axis`. The
format keeps its axis fields, so tilted objects need no format break. **Rejected:** B, a general test for any
orientation (separating axes for slab pairs, a GJK/EPA-style depth with a rod), about 400 to 600 more lines and a stated
numerical error for the 1 mm rule; C, judging on each object's box, which delta 1's Wire and Trust review showed makes
the 1 mm rule unreachable for a diagonal rod. **The cost:** no leaning rod or tilted plank until the first content
needs one or `subcell_solids.md`'s `pose` leaves identity (D32), whichever is first; a Known gap holds it.
