---
version: 1
id: 54
slug: a-runtime-block-proves-no-path-free-of-the-agents
title: Blocking the agent library at run time doesn't prove a world path is free of it; the import graph does
date: '2026-12-07'
section: Working with Maxim
amended: []
---
**A test that replays the world with `maxim` blocked in `sys.modules` catches only a lazy import made during the
test. It misses Maxim classes a module bound before the block, imports made at collection, and the membrane's own
fallback to its `_compat` mirror. The claim "replay calls nothing live" is held by the import graph, with indirect
imports checked, and the run-time block is only its second witness.** *Evidence:* the step 6c review (Bio-faithful
BF2) imported `simcore.adapters.sem.bridge`, then blocked `maxim*` as bar 4's fixture does. `import maxim` raised,
but `bridge.SensorReading.__module__` was still `maxim.embodiment.sem`, so a replay that called the bridge would have
run Maxim's types with bar 4 green. The fold added the `host-reaches-no-maxim` contract (`pyproject.toml`): the intent
log, its writer and replay may not reach `maxim` or `simcore.adapters.sem`, even indirectly. A plant of
`import simcore.adapters.sem.bridge` in `simcore/protocol/strict_json.py`, which the writer imports, turned it red
through the chain; the existing `maxim-through-adapters` contract stayed green, because it fences direct importers
only.

*Consequence:* for any engine path that has to run without the agents (tier-1 replay, a headless server, a save's
loader), state the separation as a forbidden import contract on that path's modules, and keep the run-time block as a
second check. The membrane's silent fallback to `_compat` when Maxim is absent is right for running the server, and
wrong as evidence that a path doesn't need Maxim, so no test should read a green run without Maxim as that proof
(boundaries.md §6.2).
