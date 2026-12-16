---
version: 1
id: O175
slug: 5b-fold-3-readings-and-held-thing-units
title: 'Step 5b''s design: its paper rounds stop, fold 3''s readings are confirmed, and the held-thing rows take `index` and `flag` units (owner, 2026-12-14).'
date: '2026-12-14'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §2.1, §2.2, §6.2
- log: client_rendering
  path: docs/design/client_rendering.md
  cell: §4.1
also_in:
- client_rendering
---
**Step 5b's fold 3 readings (owner, 2026-12-14).** Source: the owner accepted all the author's recommendations, in
conversation, after fold 3 (`reviews/bodies/fold3.md`, "Readings for the owner") folded the delta round's contract
findings. This record, not the review, is the ruling.
- **R1.** The 5b design's paper rounds stop (`docs/code_review.md`'s stop rule): the delta round's mechanism findings
  are tests in the checklist's "Step 5b", and one reader sets fold 3's statuses, a status check, not a round.
- **R2.** O172 R4's "per-tick" is one `bodies` message per `tick` delivery, sent right after it, carrying the state at
  that tick, latest wins (`client_rendering.md` §4.1); not one per simulation tick.
- **R3.** The held-thing rows get units in the closed unit vocabulary, which gains `index` (a 1-based position in a
  named, ordered list, 0 for none) and `flag` (0 or 1): `held_type` is `index`, `held_charged` is `flag`. They are
  sensed states, not verdicts, so they are no exception to `sem_stimuli.md` §2.1.
- **R4.** Step 5b builds the held-thing rows' world-side state and its tests; the stimulus model that delivers them
  lands no later than the self-state receipts (`phase1/agents`), so no receipt ships before the sense it confirms
  (O174 R1).
- **R5.** Fold 3's calls stand: `over_item_max` reaches an NPC as `limit` (§6.2); on restore the id counter is seeded
  from the checkpoint, so ids are unique within a lineage, not across a branch abandoned at the restore (`boundaries.md`
  §6.2); a withheld `charge` is −2³¹ (`bodies.md` §7.1); `contracts.md`'s `receipt.kinds` restates-at stays 5; O172's
  and O173's metadata are not edited.
