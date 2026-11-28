---
version: 1
id: O40
slug: one-randomness-derivation-owner-2026-11-19-maxim-s-plan
title: One randomness derivation (owner, 2026-11-19, Maxim's plan review)
date: '2026-11-19'
legacy:
  rows:
  - log: npcs_and_sem
    position: 35
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §3.4, §6.6
---
**One randomness derivation (owner, 2026-11-19, Maxim's plan review):** Maxim's `utils/seeding.py::make_agent_rng(base_seed, agent_id)`, keyed by the persisted NPC key and extended with a stream argument, proposed to Maxim as part of a new per-agent release-gate item (after 1.4.0, per Maxim's owner). Until it exists, `agent_id` may carry `"npc_key:stream"`. The `stable_hash_64_signed` formula is dropped.
