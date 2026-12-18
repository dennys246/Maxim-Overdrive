---
version: 1
id: O207
slug: generation-harness-not-yet-local-only-needs-a-ruling
title: "`generation_harness.md` is not yet accepted: it needs a ruling on local-only batch jobs (owner, 2026-12-18)."
date: '2026-12-18'
who: owner
owner_section:
- log: boundaries
  path: docs/design/generation_harness.md
  cell: "header"
---
**`generation_harness.md` is not yet accepted: it needs a ruling on local-only batch jobs (owner, 2026-12-18).** Source: the author's CS-S6 survey (`reviews/design_acceptance/survey.md`), item 6; the owner: "accept the proposals as written" (2026-12-18, relayed by the coordinating session). This record is the ruling. - **Why not yet.** §2 hard-codes "Batch jobs never use a hosted model". Stage 1b found no local caller: none reached the 0.8 bar on precision's exact lower bound (0.41–0.49; point precision 0.58–0.65; `research/specgen_spike/stage1b_results.md`), and the harness's first consumer is stage 2's data job. The document was not revisited after the spike's results. - **What moves it:** an owner ruling on local-only for that job, once stage 1c's results are in. That ruling is the trigger that replaces "after the spike's results". - **With it:** the header's preconditions brought current (all have merged); the 2026-11-22 rulings in `reviews/generation_harness/owner_rulings.md` and NS7 (`fold2.md`, the author's decision for the owner to confirm) filed as records.
