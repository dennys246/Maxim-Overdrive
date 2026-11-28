---
version: 1
id: O15a
slug: maxim-s-answer-on-o15-second-response
title: Maxim's answer on O15 (second response)
date: '2026-11-16'
legacy:
  rows:
  - log: npcs_and_sem
    position: 18
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §6, roadmap Phase 4
---
**Maxim's answer on O15 (second response):** the clock seam and dispatch/settle enter as engineering refactors behind a bit-identical state-digest parity guard on recorded replays, with the robot path settling right after dispatch. The stepped `think` is engineering-gated too, but it is §A.1b's seam in `agent_loop.py`, so it lands **after the 1.4.0 cut**, sequenced with the agent-loop decomposition slices (M89, touch-it-shrink-it). So Phase 4's first real NPCs wait for 1.4.0 plus that slice; until then Overdrive builds against the scripted test double.
