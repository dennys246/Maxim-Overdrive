---
version: 1
id: O280
slug: 6-0b-builds-no-region-geometry-imagined-fuel-waits-for-s1
title: "`fire_solid.md`: 6.0b builds no `region_geometry`; a scene's fuel is judged on its own primitives, and imagined fuel waits for S1 (owner, 2026-12-24)."
date: '2026-12-24'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§1.3"
---
**`fire_solid.md`: 6.0b builds no `region_geometry`; a scene's fuel is judged on its own primitives, and imagined fuel
waits for S1 (owner, 2026-12-24).** Source: the owner, "agreed on O280 (iii)" (2026-12-24, relayed by the coordinating
session, whose recommendation it was). This record is the ruling. **The gap:** §1.3 judges a fuel object against "any
solid region's present geometry", which `subcell_solids.md` §4.1 defines as a region's `region_geometry` minus its
craters, but regions keep only footprint boxes, so a runtime insertion has no exact shape of the cells it must not
enter. **The rule:** a scene's `fuel:` entries are judged at scene read, exactly in µm, against the scene's own solid
primitives as authored, named or not, air carves ignored; fuel against fuel is the store's. Imagined fuel, step 6.0b's
PR (4) half that would need present geometry, waits for S1. Raw-4 carries no `region_geometry` member. **Reversed
first:** option (ii), building `region_geometry` in 6.0b's PR (2) on `subcell_solids.md` §3.1's definition, static
regions only, was ruled the same day ("agreed with your recommendations", on the coordinator's recommendation of (ii)).
Building it showed §3.1 under-specifies the table: its columns, air primitives that carve a named solid, unnamed solids
(region 0) and its writers (Topology's `Paint` carries a mask, not a primitive; imagination's cell parts) are unstated,
so (ii) meant designing S1's contract inside a build PR. The four are S1's open questions, in Known gap
`imagined-fuel-has-no-present-geometry-to-be-judged-against`. **Rejected:** (i), judging against footprint boxes, which
refuses fuel beside a round post or inside a carved doorway's box. **The scene route's half:** the same gap reaches PR
(2)'s scene fuel, which ignores air carves (a stick across a carved doorway is refused); the owner chose to keep it a
Known gap with a tripwire on every committed scene and leave the fix to S1 ("agreed with your recommendations on all
four", 2026-12-24, option (A)); an exact box-subtraction test, about 50 lines, was not built. **The cost:** no imagined
fuel object until S1.
