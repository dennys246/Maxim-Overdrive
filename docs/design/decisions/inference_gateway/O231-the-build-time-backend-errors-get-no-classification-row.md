---
version: 1
id: O231
slug: the-build-time-backend-errors-get-no-classification-row
title: "`LocalModelUnavailable` and `AutRouterUnavailable` get no classification row: the gateway's path never raises them (owner, 2026-12-19)."
date: '2026-12-19'
who: owner
owner_section:
- log: inference_gateway
  path: docs/design/inference_gateway.md
  cell: §5
---
**`LocalModelUnavailable` and `AutRouterUnavailable` get no classification row: the gateway's path never raises them
(owner, 2026-12-19).** Source: the inference fold's question 2, from pymaxim 1.3.5's nine `BackendError` subclasses
(`reviews/agents_audit/citations_135.md`, F7). The owner: "agreed overall with your recommendations" (2026-12-19,
relayed by the coordinating session), choosing (A). This record is the ruling. At v1.3.5 (36b4fd95) both are
build-time classes whose only raise sites are `cli.py:244`, `runtime/lane_backends.py:1981` and `:2617` (the router
builders) and `simulation/orchestrator.py:690` and `:693`; the gateway builds no router (IG §2). One that reaches the
call boundary falls to `failed(unclassified)`, a fault: a cooldown, then a probe, and failover under `spill`. With no
other eligible placement the request waits for the cooling one (IP §2.4) and ends `thought_failed(timeout)` at the
liveness ceiling; it doesn't refuse. Part 6 pins it with a test, and the drift job shows a Maxim that moves a raise
into a backend. Not chosen: (B) rows mapping both to `failed(model_missing)`, the same lane behaviour for code that
can't run; (C) a load outcome, under which the placement stays eligible with no cooldown. **Corrected in place
before merge (owner, 2026-12-19, NWF-1):** the question put to the owner said (A) ends `unavailable` and refuses,
"never degrading into timeouts", against (C). That was false: under IP §2.4 both end in a timeout. The owner kept (A)
on its real ground, that neither class is raised on the gateway's path.
