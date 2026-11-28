---
version: 1
id: 6
slug: an-action-s-effect-may-arrive-after-the-call-returns
title: An action's effect may arrive after the call returns
date: '2026-11-16'
section: Perception and the body
amended: []
---
**Maxim's cerebellum judges an action by sensor values read in the same call; a world that changes only when time
advances teaches it that every action did nothing.** *Evidence:* `tool_bridge.py` reads sensors in the call; the world
changes cells only in `World.advance`. *Consequence:* Phase 3 proposal P3, credit for effects that arrive later.
