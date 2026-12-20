---
version: 1
id: 85
slug: an-embedder-must-name-where-a-heard-line-is-bound
title: An embedder must name where a heard line gets its origin, because Maxim's default binding trusts game chat as the operator
date: '2026-12-19'
section: Working with Maxim
amended: []
---
**Whoever embeds Maxim must name the one place each heard line gets its `InputSource`, because the obvious path,
Maxim's own `bind_observation_input`, binds a line as `OPERATOR` outside a sim, and an `OPERATOR` line confirms any
act.** *Evidence:* agent line part 0's delta review (BIO-D1, `docs/design/reviews/agents_design/delta1_bio.md`), read
at Maxim `v1.3.6` (`git show`, not run): `runtime/loop_perception.py:334-361` returns `OPERATOR` outside a sim, `SIM`
in a clean sim and `UNKNOWN` otherwise, and `HUMAN_APPROVERS` is `{OPERATOR, SIM}` (`utils/input_source.py:36`),
which confirms tools (`agents/autonomy.py:431-462`). The design said "every speaker enters as `UNKNOWN`" and named no
site; a worker built the obvious way would have let a player's chat approve acts, the escalation round 1 had just
closed (TR-B2). 1.3.6's `publish_arrival` already takes a required `origin=` and `addressed=` (`agents/maxim_agent.py:334-341`), so the site exists. *Consequence:* for the world, `npcs_and_sem.md` §5.2 binds every arrival through
`publish_arrival(origin=InputSource.UNKNOWN)`, with a test that plants the other call and goes red. For Maxim, it
sharpens OD-C25: an embedded world has speakers who are neither the operator nor a microphone, and a fail-closed
`UNKNOWN` refuses every act a heard line prompts.
