---
version: 1
id: 49
slug: read-a-small-generator-s-failures-before-judging-its
title: "Read a small generator's failures before judging its capacity: they may be its output format"
date: '2026-11-28'
section: Acting, refusals and learning
amended:
- date: '2026-11-29'
  why: its evidence moved to stage1/posthoc.md when the results were split
- date: '2026-12-11'
  why: stage 1b's final test tested the encoding it proposed
---
**Most of the small model's refused objects were malformed boxes, a pattern consistent with confusing a corner
and a size but not yet separated from a capacity limit.** *Evidence:* the spec generator spike, stage 1
(`docs/design/research/specgen_spike/stage1/posthoc.md`, dev split). Qwen3.5 4B under A3 (grammar, examples, up to 3
retries) ends `out_of_range` in 487 of 1,200 samples, each with a box fault: zero extent on an axis (219), `max_cm`
below `min_cm` (165) or both (103). 584 of its 638 inverted axes have a max at most half the min, which fits a size
written where a corner belongs; that rule is a heuristic, and one example was read by hand. Of 637 first-attempt
`out_of_range` replies, 150 end passing M1 after retries whose fed-back text names only the code (131 accepted, 19
`too_small`). The retries are still S's largest step (0.29 under A2 to 0.55 under A3), and no arm retries without
feedback, so steering and resampling aren't separated. The 27B reference model gives `out_of_range` 40 times.
*Consequence:* before concluding that a small model can't do a task, read its failures by kind. Untested candidates
for a new spike plan (the stage 1 files are frozen): an encoding that can't put max below min (corner plus size, or
a grammar), and feedback that names the primitive and the axis. If they work, the same question applies to the
world's refusals a Maxim agent reads: whether saying where an action failed, within the information rules, helps
it learn.
*Tested (stage 1b, `docs/design/research/specgen_spike/stage1b_results.md`):* the corner-plus-size encoding (H3)
cut S's `out_of_range` from 40 to 3 of 178 test samples and raised its M1 by 0.185 [0.084, 0.287], so S adopted H3;
the failure was the format. It did not make S's objects good: S's C1 stayed under 0.07 in every arm (lesson 63).
