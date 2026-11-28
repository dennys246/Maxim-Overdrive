---
version: 1
id: RL8
slug: github-s-require-branches-to-be-up-to-date-before-merging
title: GitHub's "require branches to be up to date before merging" stays off
date: '2026-11-24'
legacy:
  rows:
  - log: records_layout
    position: 8
who: owner
owner_section:
- log: records_layout
  path: docs/design/records_layout.md
  cell: '`records_layout.md` §5'
---
**GitHub's "require branches to be up to date before merging" stays off** (round 1, C1 and W1, asked at step 1a). The records carry their own detector (RL9). An update merge made by GitHub would be a head with no `prepush: PASS` line and would serialize merges.
