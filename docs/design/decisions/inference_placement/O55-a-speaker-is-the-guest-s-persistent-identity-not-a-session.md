---
version: 1
id: O55
slug: a-speaker-is-the-guest-s-persistent-identity-not-a-session
title: A speaker is the guest's persistent identity, not a session
date: '2026-11-21'
legacy:
  rows:
  - log: inference_placement
    position: 10
who: owner
owner_section:
- log: inference_placement
  path: docs/design/inference_placement.md
  cell: IG §6
---
**A speaker is the guest's persistent identity, not a session:** a key the guest's client keeps, proven at the handshake, so consent, purge and release follow the person across sessions.
