---
version: 1
id: O50
slug: no-streaming-until-maxim-s-backends-can-stream-to-their
title: No streaming until Maxim's backends can stream to their caller.
date: '2026-11-21'
legacy:
  rows:
  - log: inference_placement
    position: 5
who: owner
owner_section:
- log: inference_placement
  path: docs/design/inference_placement.md
  cell: IG §3, §6.3
---
**No streaming until Maxim's backends can stream to their caller.** The gateway calls with `stream=False`, and the first word arrives with the whole reply (§6.3).
