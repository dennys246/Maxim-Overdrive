---
version: 1
id: O115
slug: three-steps-run-beside-step-6
title: Slice 2 as a spike, step 5b's paper design and the records converter's deletion run beside step 6; `phase6/specgen-spike` never merges (owner, 2026-12-04).
date: '2026-12-04'
who: owner
owner_section: []
---
**Slice 2 as a spike, step 5b's paper design and the records converter's deletion run beside step 6; `phase6/specgen-spike` never merges (owner, 2026-12-04).** Each touches files step 6 doesn't. **Slice 2** (`docs/plans/next_steps/slice2.md`) is spike code, `src/` untouched, with the door cut until K1, which lands after step 5b (`kinematics.md` §7.1). **Step 5b's design** (`docs/plans/next_steps/5b_bodies_design.md`) is paper only; 5b's code waits for 6c. **The converter's deletion** (`docs/plans/next_steps/records_converter_cleanup.md`): RL17 keeps the converter until no branch older than the migration remains. The late branches merged as #88 and #89 on 2026-11-28, and the one unmerged older branch, `phase6/specgen-spike`, session -18's run checkout, never merges: the owner chose the deletion on that condition, and confirmed it directly when the review asked (round 1 E8, A11).
