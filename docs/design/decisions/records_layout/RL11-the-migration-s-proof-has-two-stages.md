---
version: 1
id: RL11
slug: the-migration-s-proof-has-two-stages
title: The migration's proof has two stages
date: '2026-11-24'
legacy:
  rows:
  - log: records_layout
    position: 11
who: owner
owner_section:
- log: records_layout
  path: docs/design/records_layout.md
  cell: '`records_layout.md` §8'
---
**The migration's proof has two stages** (delta round, Executor X-B1 and Wire B1). R2 proves that nothing is lost: today's files become records, and regenerating in today's form reproduces them byte for byte, with each presentation fact no field holds kept in a `legacy` field. R3 then switches to §6's forms in a separate commit, reviewed as presentation only, which removes the `legacy` fields and lists each removal.
