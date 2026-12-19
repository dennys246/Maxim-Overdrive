---
version: 1
id: O229
slug: inference-acceptance-waits-on-a-fold-session
title: "O205's status pass leaves no BLOCKER open, but acceptance waits on one fold session; NF-2 and TB-1 are BLOCKER-class (owner, 2026-12-19)."
date: '2026-12-19'
who: owner
owner_section:
- log: inference_placement
  path: docs/design/inference_placement.md
  cell: "header"
amends:
- O205
- O206
---
**O205's status pass leaves no BLOCKER open, but acceptance waits on one fold session. NF-2 and TB-1 are
BLOCKER-class (owner, 2026-12-19).** Source: the pass (`reviews/inference_placement/status_pass.md` §5). The owner
answered its four questions with "Agreed with your recommendations" (2026-12-19, relayed by the coordinating
session). This record is the ruling, and it amends O205's outcome rule for this pass.
- **(1) Acceptance waits on a fold-only session.** That session folds NW1, NF-2 and TB-1 into
  `inference_placement.md` and `inference_gateway.md`. Then a reader, not the author, sets their statuses. With none
  of them open, both designs are accepted with O205's and O206's named open items, plus the rest of the pass's §3.
- **(2) NF-2 and TB-1 are BLOCKER-class.** This is the owner's rating, and it overrides the readers' SHOULD-FIX:
  NF-2 is B2's collision by a lane race, and TB-1 is N-B1's leak after a save and load.
- **(3) `openai` is not in the lock.** It is a known gap now
  (`the-locked-stack-cannot-build-the-local-model-transport`), and the lock change is a step of its own, before
  the agent line's parts 6 and 7.
- **(4) Records hygiene goes into the fold session:**
  - `inference_gateway.md` has no decision log of its own;
  - the record with no id holds three rulings and no owner section;
  - O50 cites an IG §6.3 that doesn't exist.
