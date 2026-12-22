---
version: 1
id: O265
slug: 6-0b-ships-in-six-stacked-prs
title: "`fire_solid.md`: step 6.0b ships in six stacked PRs, the `grid.py` split first and on its own (owner, 2026-12-22)."
date: '2026-12-22'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§0"
---
**`fire_solid.md`: step 6.0b ships in six stacked PRs, the `grid.py` split first and on its own (owner, 2026-12-22).**
Source: the owner, "agreed on all of them" (2026-12-22, relayed by the coordinating session), answering 6.0b's cut
proposal and its question whether the split may go up as its own draft PR. This record is the ruling. **Why:** the plan,
counted item by item before code (`reviews/fuel_objects/measure.md`), is about 6,700 lines and 135 tests, four times its
1,500-line threshold. **The PRs,** stacked as O238 says, each with its own review round and one delta: (1) the
`grid.py` split; (2) the store: fuel objects from the scene, digested and replayed (plan items 1, 5, 7, the limit and
object codes), its digest half after 5b PR (3); (3) occupancy: `object_only_region` (O215), the ambient rule, strikes
beside a fuel box; (4) spec v1 and the log: fuel objects by `imagine` (items 3, 4, 8, the spec codes and
`region_ids_exhausted`); (5) the skin counted in its cells (O217), its cost and determinism measured before the rest is
built; (6) contact (O218), after (5). **The cost:** six review rounds instead of one, and a store PR still past the
threshold (about 2,400 lines), kept whole because a store whose rows go undigested breaks replay on every tick that
holds one.
