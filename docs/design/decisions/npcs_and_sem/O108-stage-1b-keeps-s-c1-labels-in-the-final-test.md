---
version: 1
id: O108
slug: stage-1b-keeps-s-c1-labels-in-the-final-test
title: Stage 1b's final test keeps S's C1 labels; the pre-registered cut is not taken (owner, 2026-12-02).
date: '2026-12-02'
who: owner
owner_section: []
---
**Stage 1b's final test keeps S's C1 labels; the pre-registered cut is not taken (owner, 2026-12-02).** `docs/design/research/specgen_spike/stage1b_plan.md` §5 allows one cut to the test's labels, S's C1 labels, and §9 leaves it to the owner before the first test label is drawn; no test label has been drawn. With no cut, every C1 candidate of B0 to B3 is labelled on both models, and rule 1 and rule 2 run on R and S. Why: §5's ceiling of about 430 S labels assumes 60% of S's 712 B samples are C1 candidates, and the tuning iterations ran far below that (S's C1 candidates were 12 of 80 at iteration 3 and 10 of 80 at iteration 4, O107), so keeping S costs on the order of a hundred C1 labels plus its share of the 25% sample, not 430. That estimate is from the iteration slice and the frozen pack's own rate is measured only by the test.
