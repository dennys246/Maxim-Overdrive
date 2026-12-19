---
version: 1
id: O239
slug: the-missing-local-model-start-check-goes-to-part-6
title: "A missing local model's refusal at start goes to the agent line's part 6, whose first commit adds the start check and its error code to IG (owner, 2026-12-19)."
date: '2026-12-19'
who: owner
owner_section:
- log: inference_gateway
  path: docs/design/inference_gateway.md
  cell: §4
---
**A missing local model's refusal at start goes to the agent line's part 6, whose first commit adds the start check and
its error code to IG (owner, 2026-12-19).** Source: the inference fold's NWF-1
(`reviews/inference_placement/fold_status.md` §5). Part 6's brief says "a missing local model with guests present
refuses the session at start", but IG has no hook for it: a gateway's `ready` says nothing about whether its server
holds the declared model, and no `error` code names a missing model. Writing the rule needs a start step and a code, a
design change the fold did not make. The owner: "ready to sign, and let it go to part 6" (2026-12-19, relayed by the
coordinating session). This record is the ruling. **Trigger:** part 6 starts. Its first commit states the start check
and its `error` code in `inference_gateway.md` §3 (the `error` code, a closed vocabulary it extends) and §4 (the start
check), for review, before code that relies on them.
