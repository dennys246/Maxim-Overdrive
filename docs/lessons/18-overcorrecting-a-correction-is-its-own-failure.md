---
version: 1
id: 18
slug: overcorrecting-a-correction-is-its-own-failure
title: Overcorrecting a correction is its own failure
date: '2026-11-19'
section: Working with Maxim
amended: []
---
**A correction states exactly what the code does, no narrower and no wider than the original error.** *Evidence:*
the agent draft framed OD-A20 as a similarity of about 0.70 after a 12 h pause; our fold review found that
normalisation cancels the similarity for a lone node, and the erratum (npcs §12.2, lesson 17, the roadmap) then said
the calendar moves *only* how credit is shared between live-trace and anchor-only nodes. Maxim's delta review (`docs/design/reviews/agent_draft_v3/
maxim_delta_review.md`) found that too narrow: the 0.01 threshold lets the calendar drop a node outright (a receipt
whose only node drops books nothing), anchors set at different host times split differently, and
`TemporalSignature.from_timestamp` reads local time, so the replay machine's timezone moves credit. The fold review saw
the threshold but checked it only at activation 1 (0.3 × 0.70 = 0.21 clears it), not at the small activations an
encoder's match similarity gives. *Consequence:* the
draft v5, npcs §12.2 and the roadmap row restate it, and the red gate is respecified on the threshold, so that it
will fail today once the agent PR writes it. For any correction: re-read the whole function, every branch and constant, before writing "only".
