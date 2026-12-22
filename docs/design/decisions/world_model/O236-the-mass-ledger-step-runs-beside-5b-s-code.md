---
version: 1
id: O236
slug: the-mass-ledger-step-runs-beside-5b-s-code
title: "The mass ledger step runs beside 5b's code, not after it (owner, 2026-12-19)."
date: '2026-12-19'
who: owner
owner_section:
- log: world_model
  path: docs/roadmap.md
  cell: '`docs/roadmap.md`, the "Mass ledger" row'
---
**The mass ledger step runs beside 5b's code, not after it (owner, 2026-12-19).** Source: Wire D1 of the destroyed-mass
delta round (`docs/design/reviews/destroy_mass/delta1_wire_integrity.md`): the "Mass ledger" row didn't say where the
step falls against 5b's code (`phase1/bodies-state`), and both change the tick digest scheme (`sim_core.md` §9). The
owner: "let's run alongside" (2026-12-19, relayed by the coordinating session). - **The order:** the mass ledger step
(`phase1/mass-ledger`, O226) is built in parallel with 5b's code. - **The digest:** whichever of the two merges second
takes the next scheme version after the one the first merged, re-records the newest replay golden and names its digest
break in its PR, as O226 already reads for either order. This record is the ruling; it rules the order, no more.
