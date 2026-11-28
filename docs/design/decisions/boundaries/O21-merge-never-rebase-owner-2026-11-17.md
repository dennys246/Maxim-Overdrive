---
version: 1
id: O21
slug: merge-never-rebase-owner-2026-11-17
title: Merge, never rebase (owner, 2026-11-17).
date: '2026-11-17'
legacy:
  rows:
  - log: boundaries
    position: 9
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: cites §11.3
---
**Merge, never rebase (owner, 2026-11-17).** Pushed branches are merged forward (`phase1/standards` into each, and the merge line in `docs/merge_notes.md` on `phase1/realtime-design`), never rebased, so no branch needs a force-push. PR #1 targets `main`. This replaces §11.3's rebase order.
