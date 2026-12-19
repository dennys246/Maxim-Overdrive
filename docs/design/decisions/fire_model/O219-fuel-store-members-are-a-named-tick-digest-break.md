---
version: 1
id: O219
slug: fuel-store-members-are-a-named-tick-digest-break
title: "`fire_solid.md`: The `FuelStore` members change every tick's digest, empty or not: 6.0b names that break (owner, 2026-12-18)."
date: '2026-12-18'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§5.4"
---
**`fire_solid.md`: The `FuelStore` members change every tick's digest, empty or not: 6.0b names that break (owner, 2026-12-18).** Source: the fire_solid amendment's contract choices (C1–C6, sent to the owner through the coordinating session), after the status pass on `reviews/fire_solid/fold.md` (O208); the owner: "yes, accept all six, and check the fire note first" (2026-12-18, relayed). This record is the ruling. - **Why:** `tick_digest.combine` hashes each member's name, dtype and shape even with no rows, so `fire_solid.md` §5.4's "empty tables add no bytes" was false (Wire WT-N1); `subcell_solids.md` §11.4 already said the members change every digest. 6.0b re-records its replay goldens for its header bumps anyway. - **Option not taken:** a `sim_core.md` §9 rule omitting empty members, which would add an absent-versus-empty case to the digest's owner.
