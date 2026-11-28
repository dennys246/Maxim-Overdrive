---
version: 1
id: RL12
slug: the-base-of-every-comparison-is-a-freshly-fetched-origin
title: The base of every comparison is a freshly fetched `origin/main`, never local `main`
date: '2026-11-24'
legacy:
  rows:
  - log: records_layout
    position: 12
who: owner
owner_section:
- log: records_layout
  path: docs/design/records_layout.md
  cell: '`records_layout.md` §5'
---
**The base of every comparison is a freshly fetched `origin/main`, never local `main`** (delta round, Concurrency B1 and Executor S6), and `renumber` and the change check refuse to run during an uncommitted merge.
