---
version: 1
id: O276
slug: the-blocked-predicate-tests-the-extent-s-top
title: 'The blocked predicate refuses a body whose head rises above the extent''s top (owner, 2026-12-23).'
date: '2026-12-23'
who: owner
owner_section:
- log: tile_and_client
  path: docs/design/tile_and_client.md
  cell: §2.3
---
**The blocked predicate refuses a body whose head rises above the extent's top (owner, 2026-12-23).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on Q1, Q2, Q3 and C1–C7", the coordinator's recommendations, found building 5b PR (3b).
`walk.blocked` tested the extent in x and y only, so a body standing on a roof could have its head outside the world,
and `body.stage2.room_for` skipped cells above the top rather than meet them (PR (3a)'s verifier test of an imagine
after a leave at the top). Recording it as a Known gap was the other option.
- `blocked` and `blocked_at` are true when the feet plus the posture's height rise above the extent's top.
- `room_for`'s top-face skip becomes a loud assertion, since no standing body can now reach it.
- The replay goldens don't move; the commit shows it.
