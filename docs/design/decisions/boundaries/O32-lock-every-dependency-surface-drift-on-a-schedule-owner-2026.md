---
version: 1
id: O32
slug: lock-every-dependency-surface-drift-on-a-schedule-owner-2026
title: Lock every dependency; surface drift on a schedule (owner, 2026-11-18, after the flexibility review).
date: '2026-11-18'
legacy:
  rows:
  - log: boundaries
    position: 14
who: owner
owner_section: []
---
**Lock every dependency; surface drift on a schedule (owner, 2026-11-18, after the flexibility review).** A constraints lockfile per supported Python version pins the gate and CI, pymaxim included. A scheduled unpinned CI job runs the gate, the SEM drift test among it, against the newest releases, and its failure opens the mirror-update work. CLAUDE.md's "update the mirror rather than pinning it away" keeps its intent (drift is never hidden) and changes its mechanism.
