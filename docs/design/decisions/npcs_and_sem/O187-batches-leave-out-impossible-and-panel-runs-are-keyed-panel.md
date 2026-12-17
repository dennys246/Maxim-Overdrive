---
version: 1
id: O187
slug: batches-leave-out-impossible-and-panel-runs-are-keyed-panel
title: Stage 1c's R&D batches leave out the impossible stratum and are disjoint within a step, and panel runs are keyed as step `panel` (owner, 2026-12-16).
date: '2026-12-16'
who: owner
owner_section: []
amends: [O164, O186]
---
**Stage 1c's R&D batches leave out the impossible stratum and are disjoint within a step, and panel runs are keyed as
step `panel` (owner, 2026-12-16).** Two rulings step 5a's review left open (round 1 AW-3, AW-5; delta N4), and one its
O187 review found, each as the author recommended. (1) Batches draw from the dev pool's four possible strata less the
panel's prompts, not all 150: the 23 `impossible` prompts make no object to label, the final test holds none (stage
1b's strata, whose test set has no impossible stratum), and about 15% of each batch would add noise to a yes rate
already too coarse to resolve 0.10. Stage 1b's slices did the same. Refusing an impossible request is not measured in
R&D; a mechanism that needs it guarded gets its own check. (2) A panel sample's key names step `panel` (brief §9). The
run records the first step that shows the pipeline as `for_step`, the panel page's stage order, outside the key: a
pipeline's 30 panel samples are one set, run once and reused at later steps. The runner refuses a second panel run of
the same pipeline into the same directory; across directories, step 5b's scorer refuses it. This approves plan §3
(16)'s `panel` step, which the author had added without a ruling after O164 accepted §3 as written. (3) Batches drawn
independently at one seed overlapped (10 of a step's batches held 102 distinct prompts in 200 samples, every repeat
the same sample, to run and label again). A step's batches are now disjoint slices of one shuffle of the 117 prompts,
five batches a pass; the next pass reshuffles and samples at the next base seed, so every key is new (brief §7; the
instrument is v2). Batches are numbered within their step, so stage 1b's k no longer carries over. Step 5b's scorer
refuses a key two run files hold.
