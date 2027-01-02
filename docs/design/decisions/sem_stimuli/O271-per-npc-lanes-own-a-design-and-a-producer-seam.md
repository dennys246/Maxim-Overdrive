---
version: 1
id: O271
slug: per-npc-lanes-own-a-design-and-a-producer-seam
title: 'Per-NPC lanes: a producer seam tested with stubs, npc_lanes.md their one owner, logged receipts only, half a quantum (owner, 2026-12-30).'
date: '2026-12-30'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/npc_lanes.md
  cell: §1, §3, §4
---
**Per-NPC lanes: a producer seam, their own design, logged receipts only, half a quantum (owner, 2026-12-30).**
Source: the owner, relayed by the coordinating session, on agent line part 4's recommendations: "agreed with your
recommendations on all four" (ruling 1, item 1) and "agreed with your recommendations on all three" (ruling 2).
- **Option B, a producer seam.** Part 4 builds each joined body's bound and events lanes against a producer the
  `Simulation` is built with, tested with stub producers; the stimulus-laws step's modules become the real producer
  (`checklists.md`, "The SEM stimulus laws"). The seam was reviewed on paper, Architecture and Bio-faithful, before
  code (`reviews/agents_log/`). `simulation.py` and `core/body/stage2.py` join part 4's file list.
- **One owner.** `docs/design/npc_lanes.md` (at most 6,000 words) owns the per-NPC lanes; `sem_stimuli.md` §5 keeps row
  lanes and the replay rules and links to it. The first draft's cuts outside §5 were reverted and its four dropped
  rules restored.
- **Logged receipts only.** A bound lane digests the receipts of logged records, each in the lane of the first tick
  whose step 4 follows the merge that produced it. Stage-1 and unlogged `agent_down` receipts are a Known gap with
  numbers (`stage-1-receipts-are-outside-replay`).
- **Half a quantum.** A bound lane certifies stimuli to half a quantum per value; the producer's identity and versions
  in the header's world part cover the algorithm. The NPC keeps getting float64.
