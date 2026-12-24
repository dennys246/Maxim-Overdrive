---
version: 1
id: O253
slug: part-2-builds-the-worker-where-the-contract-puts-it
title: Agent line part 2 builds the worker where the contract puts it, in the host (owner, 2026-12-21).
date: '2026-12-21'
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/agent_channel.md
  cell: §1
---
**Agent line part 2 builds the worker where the contract puts it, in the host (owner, 2026-12-21).** Part 2's brief
(`agents_2_worker.md`, written from the agents audit before part 0) placed the worker in `simcore.adapters.agents`
and made that package the second engine importer of `maxim`. Part 0's merged contract places it otherwise
(`agent_channel.md` §1, `boundaries.md` §3, O242): the spawn in `simcore.host.agent_channel`, the worker's entry in
`simcore.host.agent_worker`, which joins `maxim-through-adapters` by name, and `simcore.adapters.agents` a second
sealed set that can hold neither a spawn nor a clock. The owner's ruling, relayed by the coordinating session:
"agreed, part 2 builds in host per the contract". The tree wins over the brief. Part 2's file list grows to
`src/simcore/host/`, `CLAUDE.md`'s `maxim`-importer line and `boundaries.md` §3, §7.1 and §8.1 (Executor N5's save
row and A-N1's `engine.*` names, in place). `simcore.adapters.agents` holds the injected host clock and the per-NPC
streams.
