---
version: 1
id: 29
slug: a-host-that-schedules-many-agents-must-own-placement-and
title: A host that schedules many agents must own placement, and that argues with a recorded Maxim rule
date: '2026-11-21'
section: Working with Maxim
amended: []
---
**Maxim's distributed infrastructure moves inference, not agents, and its router is a scheduler of its own.**
*Evidence:* at `origin/main` 043eab8f the networked mesh was deleted as dead code (`mesh/__init__.py`), and the peer
system sends a machine's model calls to a leader. Maxim already splits capability (a function's tier) from placement,
and records that placement "rides on `LLMRouter`'s existing … failover — NOT a new resolver" (`docs/agents/llm-routing.md`).
The router fails over inside one call: it records who served (`last_used_*`, `router.py:285-316`), but the caller didn't choose. It reads
process state (`router.py:77`, `:201`). Underneath, no backend streams to its caller, the cloud backends turn most
failures into an empty reply, retries run inside the call, and no timeout bounds a whole call. A host that books
deadlines, slots, consent and spend per placement, and must kill a stuck call, can't let a second scheduler run inside
its dispatch. *Consequence:* O46–O53 (`docs/design/inference_placement.md`): a request names a function, the lane
picks the placement, one gateway process per placement makes one backend call per dispatch, and the cache key never
names the model. The rule we argue against is OD-A24, with this evidence; the backend gaps are OD-I9, OD-I10 and
OD-A25. A first draft missed Maxim's placement rule because its search never used the word "placement": search for
the design's own nouns first. For any game hosting Maxim: let the agent ask for a kind of model, let the host decide
which one answers and record that it did, and take the disagreement to Maxim rather than around it.
