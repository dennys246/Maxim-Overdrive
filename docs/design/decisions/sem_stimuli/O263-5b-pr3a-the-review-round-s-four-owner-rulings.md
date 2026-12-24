---
version: 1
id: O263
slug: 5b-pr3a-the-review-round-s-four-owner-rulings
title: 'Step 5b PR (3a): four rulings on the review round''s findings (owner, 2026-12-23).'
date: '2026-12-23'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §4.1
amends:
- O261
---
**Step 5b PR (3a): four rulings on the review round's findings (owner, 2026-12-23).** Source: the owner, answering
the author's four questions in the session's window, each the recommended option. The round's reports are in
`docs/design/reviews/bodies_code/pr3_physics/`.
- **R1, a joiner's needs.** Four readers found that a body joining on a need's cadence tick crashed the tick: the law
  read the store as the tick found it, which does not hold the joiner. A joiner's own rows are read from the tick's
  draft, which its join set, and its first period is charged only for the ticks it lived: each need counts them per
  body in `<need>.period.ticks`, reset at its cadence. The rule is `sem_stimuli.md` §4.1's.
- **R2, the held-thing rows wait for PR (4).** `held_type` and `held_charged` had a registered writer, the applier
  (O261 R6), and no code that stored or wrote them. They leave the registry and land with their writer, their storage
  and their first reader in PR (4), the wire. The applier stays a declared writer of the body store, for a join's
  initial values and a leave's removal; that is all that is left of O261 R6. The option the owner chose kept
  `held_rows.pays` for `kindle`; the author instead restored main's `body/held.py`, whose inline spent check is the
  same rule, since nothing else called `pays`, and the owner accepted that (owner, 2026-12-23, relayed: "accept the
  held_rows removal").
- **R3, the plant and its stand-in split in 3b.** PR (1)'s two deferred Bio-faithful tests (no law or stand-in reads
  a band; no plant law reads `stand_in`) and the split of a need's step into plant and stand-in controller, each
  handed only its part of the file, land in 3b with warmth, the first real stand-in.
- **R4, burial near a cell face is a Known gap.** `body.stage2.room_for` judges burial by the cells an imagined
  solid paints, which are chosen by cell centre, so within about half a coarse cell of a face the outcome depends on
  the grid (Physics SF-2's four measured cases). Burial is a cell fact here, a binary outcome near a threshold: it is
  recorded as a Known gap with those numbers, and tests stay outside the band. Judging exact geometry instead was
  rejected: a box could then be accepted and still turn the item's cell solid on a coarse grid.
