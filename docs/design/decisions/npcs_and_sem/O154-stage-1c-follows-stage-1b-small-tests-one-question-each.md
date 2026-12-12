---
version: 1
id: O154
slug: stage-1c-follows-stage-1b-small-tests-one-question-each
title: The spec generator's next stage is 1c, a sequence of small tests with one question each, ending in decomposition (owner, 2026-12-11).
date: '2026-12-11'
who: owner
owner_section: []
---
**The spec generator's next stage is 1c: a sequence of small tests with one question each, ending in decomposition
(owner, 2026-12-11).** Stage 1b's verdict (`docs/design/research/specgen_spike/stage1b_results.md`) leaves the next
step to the owner (brief §8). The owner chose decomposition, after a post-hoc diagnostic of 60 of R's weak objects
(`spikes/specgen1b_diag/`). That diagnostic found most misses semantic (35 of 48 noted: missing parts, or an object
that reads as another) and few placement (14). The owner and the session agreed on this order:

1. local thinking on against off;
2. a parts manifest, written in its own call before any geometry, listing only parts the prompt names or the
   object's use implies, and checked automatically against the result;
3. a look-and-revise loop, in which code turns the object into text the model reads (manifest coverage, the contact
   graph, gaps and overlaps, what survives voxelization, coarse views) and each round carries state, not history;
4. decomposition with local frames and an assembler, if placement still matters by then.

Each test runs on R with C2 as the reference. It is sized to the effect that matters, with a pre-registered stop.
Its judge is validated on the owner's yes or not-yes labels before it labels the bulk, and no model judges until
then. This is the owner's direction from 2026-12-11, after the 934-label final test.

Also ruled: all 934 test labels were done, with no cut. Left open: whether the shipped game may use a hosted caller.
That question decides whether stage 1c is mainly about cost or about making a local model good enough. Larger
objects assembled from several imagined objects are a world question for later, not part of stage 1c. Why: the
final test asked eleven cells at once and couldn't separate effects of about 0.07, and the diagnostic shows the
first call, not assembly, is where most objects fail. Stage 1c's brief holds the design and gets its design review
before code.
