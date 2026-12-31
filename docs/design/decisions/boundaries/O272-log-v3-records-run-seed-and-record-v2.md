---
version: 1
id: O272
slug: log-v3-records-run-seed-and-record-v2
title: 'Log v3 drops the host hash_seed, records run_seed, and carries record v2 (owner, 2026-12-30).'
date: '2026-12-30'
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §6.3
---
**Log v3 drops the host's `hash_seed`, records `run_seed`, and carries record v2 (owner, 2026-12-30).** Source: the
owner, relayed by the coordinating session: "agreed with your recommendations on all four" (ruling 1, items 2 and 3),
on agent line part 4's questions DD-N3 and record v2.
- **DD-N3.** The intent log's v3 header no longer records the host process's `hash_seed`, which says nothing about a
  run (the workers' `PYTHONHASHSEED` derives from the run seed, `boundaries.md` §6.3). It records `run_seed`, a whole
  number below 2⁵³, refused `out_of_range` otherwise. `host/environment.py` joins part 4's file list.
- **DR-D4 and TB-D2 are settled:** the `TypeError` `agent_channel.hash_seed` raises on an out-of-range seed stays as it
  is.
- **Record v2 is part 4's** and rides the v3 bump, with its migration; `core/intents.py` joins part 4's file list.
