---
version: 1
id: O44
slug: crash-recovery-and-event-ids-owner-2026-11-19
title: Crash recovery and event ids (owner, 2026-11-19).
date: '2026-11-19'
legacy:
  rows:
  - log: npcs_and_sem
    position: 37
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §6.4, §6.6
---
**Crash recovery and event ids (owner, 2026-11-19).** On restore the sequencer's high-water is max(the saved one, the highest pid the host logged for the agent), so an older save never re-mints a logged id; a dead worker's in-flight pids each get a typed `agent_failed` refusal receipt, so each settles once (OD-EA16). Amended by O45.
