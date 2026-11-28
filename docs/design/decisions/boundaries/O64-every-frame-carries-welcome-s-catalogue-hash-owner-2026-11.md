---
version: 1
id: O64
slug: every-frame-carries-welcome-s-catalogue-hash-owner-2026-11
title: Every frame carries welcome's catalogue hash (owner, 2026-11-22; step 7 review A4).
date: '2026-11-22'
legacy:
  rows:
  - log: boundaries
    position: 27
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: client_rendering §4.1
---
**Every frame carries welcome's catalogue hash (owner, 2026-11-22; step 7 review A4).** The hash covers the whole catalogue welcome announced, whichever channels a frame holds; the client compares it with welcome's, and welcome's with its own build's. Each channel a frame carries must equal its catalogue entry, and an optional one may be left out. client_rendering §4.1 owns the rule; world_v2 §8 links to it.
