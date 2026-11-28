---
version: 1
id: RL1
slug: ids-stay-short-and-sequential-and-collisions-are-detected
title: Ids stay short and sequential, and collisions are detected, not prevented
date: '2026-11-24'
legacy:
  rows:
  - log: records_layout
    position: 1
who: owner
owner_section:
- log: records_layout
  path: docs/design/records_layout.md
  cell: '`records_layout.md` §5'
---
**Ids stay short and sequential, and collisions are detected, not prevented** (records_layout §10 Q1). New records continue each family's numbering, steps keep taking reserved blocks (O79, O81), and a collision is fixed by `records.py renumber`, which rewrites only the lines the renumbering branch added. Citations carry no slug.
