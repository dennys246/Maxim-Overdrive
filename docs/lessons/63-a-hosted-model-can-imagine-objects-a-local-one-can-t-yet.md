---
version: 1
id: 63
slug: a-hosted-model-can-imagine-objects-a-local-one-can-t-yet
title: "A hosted model met the bar for imagining objects that no local model or prompt arm came near"
date: '2026-12-11'
section: Acting, refusals and learning
amended: []
---
**On the same pack, prompts, checks and rubric, a hosted frontier model delivered an acceptable object on 89% of
prompts; the best local arm delivered 34%, and no prompting mechanism tested closed the gap.** *Evidence:* the spec
generator spike's stage 1b final test (`docs/design/research/specgen_spike/stage1b_results.md`, 178 sealed prompts,
934 blind owner labels). Claude Fable 5.2 under B2's pack passed every automatic check on 178 of 178 prompts at 1.08
attempts each, and the owner labelled 159 yes (precision lower bound 0.82 against the bar of 0.80), for about $0.13
and 20 s per object. Qwen3.5 27B's best arm (B3) reached 0.34 on C1 with precision 0.58 (lower bound 0.45); plan-first
and the step 5 retry loop each moved it about +0.07, inside their intervals; Qwen3.5 4B stayed under 0.07. On R the
arms removed step 5 faults (C1 candidates 0.27 to 0.60) without visibly raising the owner's judgement of the object
(C0 0.41 to 0.46, each about ±0.13; read post hoc). *Consequence:* the caller behind imagination (O57's
`ImaginationDesigner` question, Phase 6) is a cost and dependency decision, not a prompting problem: a local model is
free and offline but misses the bar; a hosted one meets it for money and a network call. Either way the world stays
authoritative: an imagined object is an `imagine` record in the intent log, validated by
`simcore.core.imagination`, so a replay reads the log and never calls a model again, and a nondeterministic hosted caller costs no determinism.
