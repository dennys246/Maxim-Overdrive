---
version: 1
id: O6
slug: mode-a-is-dropped-agents-follow-a-host-driven-embeddable
title: Mode (a) is dropped; agents follow a host-driven embeddable contract.
date: '2026-11-16'
legacy:
  rows:
  - log: boundaries
    position: 6
    status: amended by O6a; also in `decisions/npcs_and_sem.md`
  - log: npcs_and_sem
    position: 4
    status: amended by O6a; also in `decisions/boundaries.md`
    ruling: '**Mode (a) is dropped.** Replaced by a host-driven embeddable agent contract: the host calls `agent.step(world_dt, frame)`, and the agent returns intents, memory writes and thought requests as values, never applying anything or running on its own. A host-supplied LLM gateway with streaming and cancellation; a closed NPC tool roster checked at build; a per-agent home under the save, never `~/.maxim`, with no pickle on the load path; no host time in prompts or observations; the cerebellum observes at settle; `outcome_valence` set per D53. Phase 1 has no NPCs; Phase 4''s NPCs wait on Maxim shipping this. This supersedes O2''s "(a) then (b)": the end state is reached directly. *Its mechanism is corrected by O6a.*'
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: cites `npcs_and_sem.md` §6, §7.1
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §6
supersedes:
- O2
also_in:
- npcs_and_sem
---
**Mode (a) is dropped; agents follow a host-driven embeddable contract.** The host calls `agent.step(world_dt, frame)`; the agent returns intents, memory writes and thought requests as values and never applies anything or runs on its own. Maxim must offer a host-supplied LLM gateway with streaming and cancellation, a closed NPC tool roster checked at build, a per-agent home under the save (never `~/.maxim`) with no pickle on the load path, no host time in prompts or observations, the cerebellum observing at settle, and `outcome_valence` per D53. Phase 1 has no NPCs; Phase 4's NPCs wait on Maxim shipping it. Detail: `npcs_and_sem.md` §6. *Its mechanism is corrected by `npcs_and_sem.md` O6a: no inner tool loop in Maxim, so `think` is host-called and resumable, returns model requests as values, and cancel is a `cancelled(prefix)` reply; the host service protocol is gone (§7.1).*
