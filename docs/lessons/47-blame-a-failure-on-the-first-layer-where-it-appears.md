---
version: 1
id: 47
slug: blame-a-failure-on-the-first-layer-where-it-appears
title: "Blame a failure on the first layer where it appears, not on the mechanism under study"
date: '2026-11-28'
section: Working with Maxim
amended: []
---
**A failure seen at the end of a pipeline was blamed on the Maxim mechanism under study, and most of it began before
Maxim's code.** *Evidence:* the person re-ID probe's encoding check
(`docs/design/research/person_reid_probe/results.md`, "The encoding check, joined", read 2026-11-28 UTC) asked of each
of 189 A-world row 3 cells whether its vector passes the offline rule on three layers: the normalized features,
Maxim's ungained embedding and the gained one. 141 fail at the features, before Maxim's encoder, because the probe
redraws every environment sensor per encounter. 26 fail only once Maxim's `world` gain applies, 6 already fail
ungained, and 16 pass on all three. The first write-up blamed all 173 failing cells on summing; three independent
reviewers found the same collapse (Executor B1, Bio-faithful B1, Architecture B1 in
`docs/design/reviews/person_reid_probe/`). *Consequence:* before a result names a mechanism as the cause, it evaluates
the same rule on each layer's output and reports the split. For a pushback to Maxim, only the cells that fail first at
Maxim's layer can count against it: here at most 26 and 6, not 173, and the rest describe our scenario. Even those ran
on the probe's route, a person summed into `world`, which Maxim doesn't ship, and the 15 E = 0 cells are consistent
with Maxim's own N = 6 record, so they support a question (#1810 Q3), not a pushback. A probe keeps every layer's
output, not just the last one, so the split can be computed afterwards.
