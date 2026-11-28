---
version: 1
id: RL21
slug: concurrent-edits-of-one-family-conflict-on-its-seal-accepted
title: 'Concurrent edits of one family conflict on its seal, accepted'
date: '2026-11-28'
who: owner
owner_section:
- log: records_layout
  path: docs/design/records_layout.md
  cell: '`records_layout.md` §5'
---
**Concurrent edits of one family conflict on its seal, accepted** (step 4 R3, round 1 C3 and E11). RL19's seal changes with every record of a family, so any two branches that change one family conflict on the marker line, and with "require up to date" off (RL8) the second merges main locally and runs `index`. For ids this is RL9's detector; for gap and backlog edits it is friction, accepted for a seal that tells a stale file from a hand edit. Revisit if merges within a family queue noticeably.
