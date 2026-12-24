---
version: 1
id: O264
slug: 6-0b-runs-beside-5b-pr-3
title: "`fire_solid.md`: step 6.0b starts beside 5b's PR (3), before 5b's code has all merged (owner, 2026-12-21)."
date: '2026-12-21'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§0"
---
**`fire_solid.md`: step 6.0b starts beside 5b's PR (3), before 5b's code has all merged (owner, 2026-12-21).**
Source: the owner, "run 6.0b beside PR 3" (2026-12-21), relayed by the coordinating session in 6.0b's kickoff. This
record is the ruling. **What it overrules:** §0's "6.0b lands after step 5b" and the 6.0b plan's gate, which waits on all
four of 5b's PRs (O201). At the ruling, PRs (1) (#178) and (2) (#191, `2df838ae`) had merged and (3) (needs and body
physics) and (4) (the wire) had not; every other precondition the plan lists had merged, and every BLOCKER of the
fire_solid status pass and the amendment's delta rounds was reviewer-set `fixed` or `deferred` (P-B3 `deferred` to 6.1
item 4 by Physics and Executor in delta 2). **The terms:** 6.0b branches from `origin/main`, keeps out of the body files
PR (3) owns (`src/simcore/core/body/`, the tissue and irradiance modules, the registry's body rows), and splits
`grid.py` first, along a responsibility agreed with PR (3) through the coordinator. Where both touch one file
(`grid.py`, `fields.py`, the tick digest), whichever merges second merges `main`, adapts and names its digest break.
