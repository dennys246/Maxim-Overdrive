---
version: 1
id: O39
slug: apply-merges-into-settle-owner-2026-11-19-maxim-s-plan
title: '`apply` merges into `settle` (owner, 2026-11-19, Maxim''s plan review).'
date: '2026-11-19'
legacy:
  rows:
  - log: npcs_and_sem
    position: 34
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §6
---
**`apply` merges into `settle` (owner, 2026-11-19, Maxim's plan review).** Maxim's cand. A6 applies proposed writes at settle under B2's digest, so `AgentPort` is three host calls: `step`, `think`, `settle`.
