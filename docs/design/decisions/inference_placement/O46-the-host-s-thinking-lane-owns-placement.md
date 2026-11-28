---
version: 1
id: O46
slug: the-host-s-thinking-lane-owns-placement
title: The host's thinking lane owns placement.
date: '2026-11-21'
legacy:
  rows:
  - log: inference_placement
    position: 1
who: owner
owner_section:
- log: inference_placement
  path: docs/design/inference_placement.md
  cell: §1, §2
---
**The host's thinking lane owns placement.** It decides which model serves each request, by function, consent, health, capacity and budget. Maxim's `LLMRouter` is not built on the NPC path, and Maxim's backends are the transports. This argues against Maxim's rule that placement "rides on `LLMRouter`" (§1.2); the pushback is OD-A24.
