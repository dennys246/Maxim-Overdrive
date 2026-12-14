---
version: 1
id: O165c
slug: t1-first-batch-is-calibration-moved-to-step-5
title: T1's first batch is calibration at engine-2, both T1 arms run at engine-3, and the batch moves to step 5 (owner, 2026-12-12).
date: '2026-12-12'
who: owner
owner_section: []
---
**T1's first batch is calibration at engine-2, both T1 arms run at engine-3, and the batch moves to step 5 (owner,
2026-12-12).** Step 2's review (Architecture A-3 and A-4,
`docs/design/reviews/specgen_stage1c/step2_round1_fold.md`) raised two questions about the plan.

(1) **Measuring the cap.** Brief §6 sets T1's cap from a first batch of thinking-on calls. Recording that cap as a
new engine entry would have split T1 across two engine configurations, against the brief's rule of one per step. The
owner rules the first batch calibration only. It runs at `engine-2` and is recorded and reported, but never judged.
The cap it measures (the 99th percentile, rounded up to 1,024) makes `engine-3`, and both T1 arms run there, so T1
is judged under one configuration. `engine-2`'s numbers are the author's: a 32,768-token context and a 20,480-token
output cap, sized as stage 1b's longest R prompt (10,082 tokens) plus the cap, rounded up. They stand as provisional.
The batch measures whether the mini holds that context with the 27B model; if it can't, the next entry is smaller.

(2) **Where the first batch runs.** Step 2's exit test named T1's first-batch check and the cap, but no code can run
a T1 batch before step 5's runner. Both move to step 5, before T1 is judged, which is all the brief requires. Step 2
closes on the replay check on the mini and S-3's tokenizer check.
