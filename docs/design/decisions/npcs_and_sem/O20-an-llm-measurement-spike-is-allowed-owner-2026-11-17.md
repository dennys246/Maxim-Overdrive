---
version: 1
id: O20
slug: an-llm-measurement-spike-is-allowed-owner-2026-11-17
title: An LLM measurement spike is allowed (owner, 2026-11-17).
date: '2026-11-17'
legacy:
  rows:
  - log: npcs_and_sem
    position: 23
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §4.5
---
**An LLM measurement spike is allowed (owner, 2026-11-17).** A throwaway script outside `src/` makes raw model calls, with no Maxim, to measure latency to the first token and to the full reply, tokens per reply, cost or local throughput, and how many NPCs one local model can serve. It makes no claim and never enters the replayable core. It doesn't amend O10, which is about real Maxim.
