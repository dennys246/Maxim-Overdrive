---
version: 1
id: O57
slug: imagined-geometry-is-written-on-the-world-s-side-owner-2026
title: Imagined geometry is written on the world's side (owner, 2026-11-22).
date: '2026-11-22'
legacy:
  rows:
  - log: boundaries
    position: 21
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §5.3
---
**Imagined geometry is written on the world's side (owner, 2026-11-22).** At Maxim `origin/main` 688c4b02, `ImaginationDesigner` emits SEM entities with no geometry, and Maxim's claim is learning without fine-tuning (`README.md:28`, `docs/experiments/README.md:7`; once a non-goal, `docs/plans/archive/substrate_plan.md:766`). So an imagined object's spec is written by a generator the game owns: an LLM caller now, perhaps later a model trained against the world's scorer (`research/specgen_spike/`). It is never the agent's imagination. Its model calls go through the inference gateway like any host model call (O47). Its output is untrusted, like any LLM text, and passes stage 1 and `place`. The `imagine` intent carries the typed spec and the log records it, as §2.2's layering and §6.2's log record already say, so replay never re-runs the generator; a Phase 6 design that changes the payload amends those sections. Once an imagined object exists, what happens to an NPC because of it is an ordinary world event. Whether Maxim should know that an entity was generated, and whether `ImaginationDesigner` should emit physical specs, are questions for Maxim when Phase 6's design starts, not asked now. §5.3's Source column cites this ruling.
