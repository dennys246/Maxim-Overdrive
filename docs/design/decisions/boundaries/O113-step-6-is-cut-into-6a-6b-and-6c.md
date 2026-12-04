---
version: 1
id: O113
slug: step-6-is-cut-into-6a-6b-and-6c
title: Step 6, step 5a's PR 4b, is cut into three steps, 6a, 6b and 6c, and the briefs from step 6 on share one rules file (owner, 2026-12-04).
date: '2026-12-04'
who: owner
owner_section: []
---
**Step 6, step 5a's PR 4b, is cut into three steps, 6a, 6b and 6c, and the briefs from step 6 on share one rules file (owner, 2026-12-04).** The second planning session's audit (`docs/design/reviews/planning_step6/audit.md`) measured PR 4b at about 2,000 to 2,500 lines and 80 tests, against the roadmap row's three items: the per-tick digest (`sim_core.md` §9) and `region_id` (§7) are unbuilt, and five items deferred from earlier reviews land on it. PR 4a alone took ten delta rounds. So, against O79's "one short session" per step: **6a** builds the per-tick digest, `region_id` and a loaded state's tick and frame 0, as an in-memory checkpoint with no file format, which step 9's save serializes; **6b** makes `imagine` an intent kind with the per-record batch boundary, and may run beside 6a; **6c** builds the intent log, its header, the host writer and replay reader, the identities, the publication-raise rule, bar 4 and the first replay golden, after 6a, 6b and 6.0a (O114). The SEM 5a half's lane chains, per-NPC lanes and toy-row digest plants go to a later step of their own, before `phase1/agents`; 6c carries only the header slots. The rules every step from 6a on follows have one owner, `docs/plans/next_steps/rules.md`; briefs 1a to 5 keep their copies.
