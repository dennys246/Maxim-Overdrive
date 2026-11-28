---
version: 1
id: RL17
slug: the-migration-s-hand-file-lives-at-scripts-records-hand-yaml
title: The migration's hand file lives at `scripts/records_hand.yaml`
date: '2026-11-28'
legacy:
  rows:
  - log: records_layout
    position: 17
who: owner
owner_section:
- log: records_layout
  path: docs/design/records_layout.md
  cell: '`records_layout.md` §8'
---
**The migration's hand file lives at `scripts/records_hand.yaml`** (step 4 round 1, A5 and W1), beside `scripts/records_hand.py`, the one reader of its format. Every `migrate-branch` run needs it, and it is deleted with `migrate-branch` once no branch older than the migration remains.
