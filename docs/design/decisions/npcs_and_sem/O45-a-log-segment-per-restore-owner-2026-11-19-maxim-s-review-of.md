---
version: 1
id: O45
slug: a-log-segment-per-restore-owner-2026-11-19-maxim-s-review-of
title: A log segment per restore (owner, 2026-11-19, Maxim's review of v6).
date: '2026-11-19'
legacy:
  rows:
  - log: npcs_and_sem
    position: 38
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §6.4, §6.6
---
**A log segment per restore (owner, 2026-11-19, Maxim's review of v6).** Each restore opens a new log segment, and the segment number is part of `session_id`, recorded in the log header so replay reproduces it; ids from different segments can't collide whatever the seq. O44's floor is no longer a requirement: it stays only as a host-side test that no new pid equals a logged one. Amends O43 and O44.
