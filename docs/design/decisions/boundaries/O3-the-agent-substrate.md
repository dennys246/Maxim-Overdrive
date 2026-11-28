---
version: 1
id: O3
slug: the-agent-substrate
title: The agent substrate
date: '2026-11-16'
legacy:
  rows:
  - log: boundaries
    position: 3
  - log: npcs_and_sem
    position: 1
    ruling: The substrate runs outside the sealed core behind `AgentPort` (as refined by O6 and O6a)
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §1, §6
also_in:
- npcs_and_sem
---
**The agent substrate** runs outside the sealed core, behind an engine-defined `AgentPort` in integer ticks: frozen frames in, logged intents out. Refined by O6: the host steps it.
