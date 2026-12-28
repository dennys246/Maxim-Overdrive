---
version: 1
id: O275
slug: member-8-is-f8-arrays-under-raw-3
title: 'Digest member 8 is one <f8 array per body_points field, under sha256/raw-3 (owner, 2026-12-23).'
date: '2026-12-23'
who: owner
owner_section:
- log: world_model
  path: docs/design/sim_core.md
  cell: §9
---
**Digest member 8 is one `<f8` array per `body_points` field, under `sha256/raw-3` (owner, 2026-12-23).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on Q1, Q2, Q3 and C1–C7", the coordinator's recommendations, found building 5b PR (3b).
Member 8 was a record per field (`digest_rows._points`). Measured per field per tick on this Mac, record against
array: 0.206 against 0.007 ms at 20 bodies of 58 points, 0.973 against 0.027 ms at 100, 2.764 against 0.067 ms at 100
bodies of 174 points (31–41×; PR (3a) Performance N4).
- Each digested `body_points` field is a member of dtype `<f8` and shape (N,): bodies by `actor_id`, each body's
  points in site-set order. Which rows belong to which body is member 7's.
- The scheme stays `sha256/raw-3`: the member's form changes before any golden records it (the `v2/` re-record is
  3b's), so no version bump.
