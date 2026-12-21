---
version: 1
id: O243
slug: replay-ids-carry-a-life-and-the-host-mints-the-seq
title: Replay ids carry a life, and the host mints the seq (author, 2026-12-19).
date: '2026-12-19'
who: author
owner_section:
- log: npcs_and_sem
  path: docs/design/boundaries.md
  cell: §6.2, §6.3
amends:
- O43
- O44
- O45
---
**Replay ids carry a life, and the host mints the seq (author, 2026-12-19).** Part 0's review found that under O43 and O45
a seq kept in the agent's home rolls back with the snapshot a restart loads, so ids could repeat, and that a restart
had no id of its own but a new segment, renaming every NPC (Determinism, Concurrency). `session_id`
is now a digest over `{root_id, segment, npc_key, life}`, where `life` counts the NPC's earlier `agent_ready` lines in
the segment: a restart is a new life for that NPC alone and opens no segment; a restore still opens one (O45). The
host, not the agent's home, keeps each NPC's seq: a per-actor counter never reused in the lineage, saved with the
host header and handed to the worker as `next_seq`, so O44's high-water floor holds by construction for the record seq (the pid's own `seq` is Maxim's `EventSequencer`, unique by `life`). `root_id` comes from the OS's random source and is logged; the run seed is an input of its own, never derived
from it (delta 1, DD-S1, N-B1). The fields' owner is `boundaries.md` §6.3; the record seq's, §6.2.
