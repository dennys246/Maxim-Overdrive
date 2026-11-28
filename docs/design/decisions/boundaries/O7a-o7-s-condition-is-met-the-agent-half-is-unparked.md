---
version: 1
id: O7a
slug: o7-s-condition-is-met-the-agent-half-is-unparked
title: 'O7''s condition is met: the agent half is unparked'
date: '2026-11-16'
legacy:
  rows:
  - log: boundaries
    position: 8
  - log: npcs_and_sem
    position: 39
    ruling: '**O7''s condition is met:** Maxim answered (`reviews/maxim_response_1/`). The agent half is unparked for one revision, folding the response and its review, then one review round.'
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §4, §6
also_in:
- npcs_and_sem
---
O7's condition is met: Maxim answered (`reviews/maxim_response_1/`), so the agent half is unparked for one revision and one review round. Each real agent runs in its own worker process, the process boundary being the trust boundary (`npcs_and_sem.md` O13).
