---
version: 1
id: O26
slug: a-guest-s-purge-leaves-redaction-records-owner-2026-11-17-tb
title: A guest's purge leaves redaction records (owner, 2026-11-17; TB-B3).
date: '2026-11-17'
legacy:
  rows:
  - log: npcs_and_sem
    position: 25
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §5.2, §6.6
---
**A guest's purge leaves redaction records (owner, 2026-11-17; TB-B3).** O17's reach is the agent stores, continuation bodies, the response cache's requests, saves and the intent log. Each purged span becomes a record (actor, tick, length) in the log. Replay never re-runs a model on purged text: it replays the recorded model replies. A reply that quoted the purged words is redacted too, and replay is bit-identical only up to the first redacted reply, which the log marks as a replay boundary. The `purge(actor, session)` kind and a host-computed provenance lower bound are in the agent line's codec. The mechanism is designed in the agent PR.
