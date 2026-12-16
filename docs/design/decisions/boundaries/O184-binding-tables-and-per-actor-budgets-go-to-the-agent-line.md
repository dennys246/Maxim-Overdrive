---
version: 1
id: O184
slug: binding-tables-and-per-actor-budgets-go-to-the-agent-line
title: 'The invalid-binding-table refusal and per-actor imagination budgets go to the agent line, not 5b (owner, 2026-12-16).'
date: '2026-12-16'
who: owner
owner_section: []
---
**The invalid-binding-table refusal and per-actor imagination budgets go to the agent line, not 5b (owner,
2026-12-16).** Source: the owner accepted the author's recommendations on findings W1 and W7 of the 5b code brief's
review (`docs/design/reviews/5b_code_brief/`, round 1 Wire integrity), in conversation ("apply W1 and W7"). This
record, not the review, is the ruling.
- **W1.** `bodies.md` §6.2 had 5b's `join` refuse an invalid binding table, while `sem_stimuli.md` §3.2 and §11.1 put
  binding tables and their validation with `phase1/agents`, and 5b has no NPC to bind. 5b's joins carry a null
  table; the refusal (`agent_failed(build)`) and its tests move to checklist "The agent line's PR". `bodies.md` §6.2
  is corrected in place.
- **W7.** Per-actor imagination budget values (O23, `boundaries.md` §12 item 4) were deferred by the budget step until
  5b's archetypes exist and excluded by 5b's brief, so no step held them. They go to the agent line, the first host
  that passes an actor's budget, as an item in its checklist section. Until then every actor is judged against the
  single entry.
