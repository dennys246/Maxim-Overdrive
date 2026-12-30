---
version: 1
id: O269
slug: a-store-law-declares-its-store-reads
title: 'A law declares the body_points rows it reads, store_reads, and is held to them (owner, 2026-12-28).'
date: '2026-12-28'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sim_core.md
  cell: §5
---
**A law declares the `body_points` rows it reads, `store_reads`, and is held to them (owner, 2026-12-28).** Source:
the owner, relayed by the coordinating session: "agreed with your recommendations on all six", item 3 (A2 is part
1's), and "agreed on all ten, no other session on agents-stimuli", item 6, option (i), the author's recommendation.
**The defect (Architecture A2, the agents audit).** A lane's key closes over every law upstream of its row's reads
(`sem_stimuli.md` §5), following each law's `reads` and `writes`. A store law declared `reads == ()`, since it reads no
cell, so the closure stopped at it. `core_temperature` reads `warmth.core`; warmth's need law writes it from the skin
row tissue writes, and tissue lands the exchange warmth writes. A tissue version bump would have left `core_temperature`'s
key unchanged, so a replay could not name the lanes the change reached (D13).
**The rule.** The `Law` protocol gains `store_reads`: the `body_points` fields its step reads, from the store's window
or as held, its own writes included where it reads a row before writing it, as `reads` is for cells. Only a law
writing some `body_points` field declares any, and only `body_points` fields; the tuple check refuses others. While
the store is narrowed to a law it refuses a read, or a writable row, outside them (`UndeclaredRead`); the orchestrator
hands each store law the held store through `HeldFor`, which refuses the same. `lanes.lane_key` closes over `reads`
and `store_reads` alike. Tissue declares its writes; a need law its writes, its module's reads and its plant inputs; a
coupling its module's reads and writes.
