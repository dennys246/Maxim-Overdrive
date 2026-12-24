---
version: 1
id: O254
slug: the-worker-learns-its-limits-from-argv
title: The NPC worker learns its rlimits from one more argv field, `--limits` (owner, 2026-12-21).
date: '2026-12-21'
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/agent_channel.md
  cell: §2
---
**The NPC worker learns its rlimits from one more argv field, `--limits` (owner, 2026-12-21).** Part 0's contract
has the worker set hard limits before it imports Maxim (`agent_channel.md` §3) and makes their values YAML tunables,
but gave it no channel for them before its first frame: §2's argv was `--fd <n>` alone and §3's environment is a
closed list. Part 2 found the gap and built the smallest fix, `--limits <nofile>,<fsize>,<as>`, which the worker
parses strictly (ASCII digits, positive, at most 18 characters each) and refuses with exit status ARGV otherwise; the
host fills it from `data/agents/worker.yaml`. The owner's ruling, relayed by the coordinating session: "accept
--limits as O254". `agent_channel.md` §2 carries it in place, at no growth, and joins part 2's file list.
