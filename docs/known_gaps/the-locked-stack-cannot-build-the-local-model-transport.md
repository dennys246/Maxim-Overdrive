---
version: 1
id: the-locked-stack-cannot-build-the-local-model-transport
slug: the-locked-stack-cannot-build-the-local-model-transport
title: The locked environment cannot build the transport every local model uses.
date: '2026-12-19'
kind: performance
gate: 'none: no inference code exists yet for a strict red gate to target (added 2026-12-19, O229)'
closes_at: a lock step of its own, before the agent line's parts 6 and 7 (owner, 2026-12-19, O229)
---
**The locked environment cannot build the transport every local model uses.** `inference_placement.md` §2.2 sends
every local model through the `openai_compatible` transport, Maxim's `openai_backend.py`. That backend needs the
`openai` package. At e48e5176 neither `constraints/py3.12.txt` nor `constraints/py3.14.txt` holds it. In the locked
environment, with pymaxim 1.3.5, building the backend raises `OptionalDependencyError` (O205's status pass,
`docs/design/reviews/inference_placement/status_executor.md`). So no local model runs on the locked stack, and the
gate can't test the transport behind it. Adding the package is a lock regeneration (O32, O33). The owner made it a
step of its own, before the agent line's parts 6 and 7 (O229). It is filed as `performance` because no local
inference runs at all. The other two kinds don't fit.
