---
version: 1
id: RL19
slug: each-generated-file-is-sealed-its-marker-line-carries-its
title: 'Each generated file is sealed: its marker line carries its body''s SHA-256'
date: '2026-11-27'
legacy:
  rows:
  - log: records_layout
    position: 19
who: owner
owner_section:
- log: records_layout
  path: docs/design/records_layout.md
  cell: '`records_layout.md` §6'
---
**Each generated file is sealed: its marker line carries its body's SHA-256** (step 4 delta round, D1). A body matching its seal is untouched since `index` wrote it and regenerates freely. Outside a merge any other body is a hand edit, refused by name; during a merge, only a line no side's generation produces is one.
