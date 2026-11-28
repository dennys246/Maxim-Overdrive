---
version: 1
id: RL9
slug: merge-conflicts-in-the-generated-indexes-are-the-duplicate
title: Merge conflicts in the generated indexes are the duplicate-id detector
date: '2026-11-24'
legacy:
  rows:
  - log: records_layout
    position: 9
who: owner
owner_section:
- log: records_layout
  path: docs/design/records_layout.md
  cell: '`records_layout.md` §5, §6'
---
**Merge conflicts in the generated indexes are the duplicate-id detector** (round 1, A-B1, C1 and W1). Each id-bearing family has one generated, committed, id-ordered index with one line per record (id, slug, title), so two branches adding to one family conflict and GitHub refuses the second merge; that session merges `main`, regenerates, and the lint catches a same-id pair. §1's claim that records stop conflicting is withdrawn: conflicts remain, and resolving one is a command.
