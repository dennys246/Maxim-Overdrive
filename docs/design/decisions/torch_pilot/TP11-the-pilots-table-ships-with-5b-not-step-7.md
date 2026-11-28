---
version: 1
id: TP11
slug: the-pilots-table-ships-with-5b-not-step-7
title: The pilots table ships with 5b, not step 7
date: '2026-11-23'
legacy:
  rows:
  - log: torch_pilot
    position: 11
who: owner
owner_section:
- log: torch_pilot
  path: docs/design/tile_and_client.md
  cell: '`tile_and_client.md` §2.2'
---
**The pilots table ships with 5b, not step 7,** with an `i32` wire dtype for `centre_mm`, a protocol bump and the refusal of a tick past 2³² − 1. TP5's layout stands; step 7's shipped catalogue has no `i32` (merge round W-S2).
