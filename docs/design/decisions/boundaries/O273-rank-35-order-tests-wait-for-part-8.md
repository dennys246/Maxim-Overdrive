---
version: 1
id: O273
slug: rank-35-order-tests-wait-for-part-8
title: 'The rank-35 within-tick order tests wait for agent line part 8 (owner, 2026-12-30).'
date: '2026-12-30'
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §6.2
---
**The rank-35 within-tick order tests wait for agent line part 8 (owner, 2026-12-30).** Source: the owner, relayed by
the coordinating session: "agreed with your recommendations on all four" (ruling 1, item 4), on O245's deferral to
part 4. Rank 35 is host-only, and no line type of that rank exists yet, so both tests (the order key's uniqueness and
`seq` as the actor's rank-35 index within a tick) have nothing to order. They move to part 8, where the first rank-35
line lands; that is their trigger. Part 4 adds no line types for them.
