---
version: 1
id: O137
slug: content-identity-is-derived-and-its-store-is-a-core-step
title: Content identity's four rulings (owner, 2026-12-07); 6c's header gains no slot, the store is its own core step,
  the creator is a body_key, and SpecId hashes whole micrometres.
date: '2026-12-07'
who: owner
owner_section: []
---
**Content identity's four rulings (owner, 2026-12-07): 6c's header gains no slot, the store is its own core step,
the creator is a `body_key`, and `SpecId` hashes whole micrometres.** Asked on the content-identity review's round 1
(`docs/design/reviews/content_identity/README.md`):
- The spec store stays out of 6c (asked before the round's reports, kept after them).
- 6c's log header gains no content-identity slot. No spec `Format` or version exists until spec v1's step, which adds
  the spec format's version to the header with an `intent_log` bump that reads an absent value as v0 (review E1,
  W1, A7, D7).
- The store, region references and provenance are built by a core step of their own before step 7, which the third
  planning session schedules; step 7 only sends the ids (review A8, E8).
- Provenance's creator is the acting body's `body_key`, never the session-scoped `actor_id` (review T2, W4).
- `SpecId` hashes lengths and positions in whole micrometres, translated so the parts' joint lower corner is the
  origin (review T3, D8, D9).
`ip_and_licensing.md` §6 states the result in place.
