---
version: 1
id: O38
slug: staleness-is-maxim-s-hybrid-a-1b-5-owner-2026-11-19-maxim-s
title: Staleness is Maxim's hybrid §A.1b.5 (owner, 2026-11-19, Maxim's plan review).
date: '2026-11-19'
legacy:
  rows:
  - log: npcs_and_sem
    position: 33
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §6.6
---
**Staleness is Maxim's hybrid §A.1b.5 (owner, 2026-11-19, Maxim's plan review).** A reply is stale only when a non-self-caused event on a tracked right arrives after its `basis_seq`, with the efference-copy exclusion (Maxim `docs/plans/hybrid_arbitration.md` §A.1b.5). Our `superseded` verdict and the step-sequence/frame-id basis are dropped. Staleness goes through Maxim's typed pre-emption handler, never `_drop_stale_proposal` (§A.1b.4).
