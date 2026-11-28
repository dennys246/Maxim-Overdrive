---
version: 1
id: O43
slug: replay-ids-owner-2026-11-19-maxim-s-review-of-v5
title: Replay ids (owner, 2026-11-19, Maxim's review of v5).
date: '2026-11-19'
legacy:
  rows:
  - log: npcs_and_sem
    position: 36
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §6.6
---
**Replay ids (owner, 2026-11-19, Maxim's review of v5).** `session_id` is derived from the intent log's header (the log's root id plus the NPC key), never the wall clock or a uuid; the sequencer's high-water seq is saved in the NPC's agent home, so a loaded save continues the sequence. Amended by O45.
