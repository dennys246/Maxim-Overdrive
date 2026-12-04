---
version: 1
id: O105
slug: stage-1b-names-its-step-2-codes-and-its-unestimable-c0
title: Stage 1b names its own step 2 outcomes, and reports C0 only where its draw supports it (owner, 2026-11-30).
date: '2026-11-30'
who: owner
owner_section: []
---
**Stage 1b names its own step 2 outcomes, and reports C0 only where its draw supports it (owner, 2026-11-30).** The build's delta review (Wire WD4, Architecture AD3) found three points where `research/specgen_spike/stage1b_brief.md` lagged the build, and the owner ruled them. (1) Step 2 refuses any value beyond the coordinate domain (100 m, `subcell_solids.md`'s proposed `coordinate_limit_um`) as `out_of_range` with cause `domain`, before anything converts it, so no reply can crash a check; `out_of_range` thus has one fixed sentence per cause (`reach`, `domain`), as `plan_ref` does under O103. (2) A malformed r1 plan (its `format`, `parts` list or a primitive's `part` out of form, reachable only without the grammar, as in C2) is `plan_form`, a code of this loop's own, not one of stage 1's; S2 counts it and every arm feeds it back with its fixed sentence. (3) The brief's §5 reports both composites for every arm; C0 is reported only where the label draw supports an estimate, and otherwise as not estimable with the reason: an iteration's B arms and C2 at the final test draw only C1 candidates (plan §5), so their C0 is not estimable. C2 is a diagnostic outside the rule (O58, O97), and drift is read on the A3 rerun, so no decision reads the missing values. `spikes/specgen1b/` applies all three: `reply.py`, `feedback.yaml`, `scorer.estimable`.
