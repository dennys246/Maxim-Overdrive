---
version: 1
id: O290
slug: world-hands-readers-a-fuel-snapshot
title: "`fire_solid.md`: the world hands readers a fuel snapshot, never its store; a required catalogue waits for the digest commit (owner, 2026-12-27)."
date: '2026-12-27'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§1.1"
---
**`fire_solid.md`: the world hands readers a fuel snapshot, never its store; a required catalogue waits for the digest
commit (owner, 2026-12-27).** Source: the owner, "agreed with your recommendations on all four" (2026-12-27, relayed by
the coordinating session, whose recommendations they were; 6.0b's own round on c5905641,
`reviews/fuel_objects/store_own_*.md`). This record is the ruling. Its limit was amended in place on 2026-12-27, before
it reached main, by the step's session: review Ad1 (`store_own_delta1_architecture.md`) showed it named the wrong path;
the ruling is unchanged. **The gap (Question W, Ao1, To1):** `World.fuel` returned the live `FuelStore`, whose `draft`
and `commit` are public, so code holding a world could replace its fuel tables between ticks, with no window and no
token; a plant did, and no scan saw it. **The rule:** `World.fuel` returns a `FuelSnapshot`, a value, as the grid hands
out read-only arrays at rest; the store stays private to `World`, and construction commits its draft before the world
receives it. **The limit:** ruff's SLF001 keeps other code off the private store, but code that builds a store, hands it
to a world and keeps it can still commit to it; no ownership scan sees `FuelStore.commit` until PR (4), when `imagine`
inserts fuel and the world-level window (§1.1) composes both stores, with a rollback across both. **Rejected:**
recording the gap alone, which leaves the path open until PR (4), and a guard on `commit` that PR (4) would replace.
**Deferred (Ao2):** a world built without a fuel catalogue (`Simulation.from_scene`'s, tests only) holds no store.
Making the catalogue required waits for the digest commit, the first point where two fuel-less worlds of different
shapes would digest differently. The O179 R1 ambient cap it skips predates this step and guards no physics there: a
world with no fuel has no reactions.
