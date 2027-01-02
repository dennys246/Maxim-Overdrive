---
version: 1
id: per-npc-site-values-are-not-digested
slug: per-npc-site-values-are-not-digested
title: An NPC's per-site values are not digested.
date: '2026-12-30'
kind: trust boundary
gate: 'none: no real producer exists yet (only test stubs), so no shipped value can differ; the stimulus-laws step builds the lanes and their tests'
closes_at: 'checklists.md, "The SEM stimulus laws", the per-NPC lanes'' real producer'
---
**An NPC's per-site values are not digested.** A producer returns each bound row's per-site values and each binding's
pooled value (`npc_lanes.md` §4). The bound lane digests the pooled values, to half a quantum (O271), and nothing
digests the per-site values: no row lane over a joined NPC's site set exists yet. They are checked to be finite and
keyed by the bound rows, and nothing checks a tuple's length against its site set. So a replay passes any per-site
values whose pooling matches, and the rule that a row lane a logged NPC's table binds is bound (S5 delta D-2) names no
lane today. Its size: two rows can be bound today (`core_temperature`, `tissue_temperature`), each over one site set of
at most `MAX_POINTS` (256) points, so up to 512 undigested values per NPC per tick; under a max pooling a per-site
change that leaves the maximum equal is invisible. Shipped exposure is zero: with stub producers only
(`test_shipped_worlds_build_no_producer`), no shipped world can differ. Its kind is `trust boundary` because the
vocabulary has no replay-certification kind (S5 delta N8). Found by agent line part 4's code round (Bio-faithful BF-2,
Architecture A-4, `docs/design/reviews/agents_log/`).
