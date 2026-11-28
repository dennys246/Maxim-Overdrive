---
version: 1
id: 17
slug: a-partner-s-no-on-a-determinism-leak-becomes-a-red-gate-not
title: A partner's "no" on a determinism leak becomes a red gate, not a workaround
date: '2026-11-19'
section: Working with Maxim
amended: []
---
**When the partner declines a fix the game needs, record the divergence with numbers and a strict red gate, so the
evidence builds until it can be argued again.** *Evidence:* Maxim's owner kept NAc's anchor similarity on the host
calendar (OD-A20, 2026-11-19). A receipt settled after its trace expires is credited through `0.3 × similarity ×
activation`, counted only above 0.01; a crossed local midnight lowers the similarity by about 0.018, so replay and
learning follow the host's calendar and timezone (lesson 18 has the full reach). *Consequence:* a known divergence
(`npcs_and_sem.md` §12.2), recorded from Maxim's code and our arithmetic, not a run, and two red gates that will
carry the evidence once the agent PR lands them (`checklists.md`; lesson 20); no faked time or pinned `TZ` in the worker, which
CLAUDE.md's push-back rule forbids. The same holds for the second divergence Maxim keeps with #1361 Q5:
`Hippocampus.sleep` forgets on `time.time()`, so a memory accessed once is gone after 3.36 wall days; its red gate
lands with the same PR. Three first
designs of the OD-A20 gate could not fail (an hour shift moves both timestamps; a lone node takes the full share; a
pause tests a different fix): a red gate against a partner's system needs the same can-it-fail proof as any test.
