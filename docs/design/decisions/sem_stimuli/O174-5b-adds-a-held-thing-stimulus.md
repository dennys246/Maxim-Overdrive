---
version: 1
id: O174
slug: 5b-adds-a-held-thing-stimulus
title: 'Step 5b adds a proprioceptive stimulus for the held thing, so self-state receipts confirm what the NPC senses (owner, 2026-12-14).'
date: '2026-12-14'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §4.1, §6.2
---
**Step 5b adds a held-thing stimulus (owner, 2026-12-14).** Source: the owner chose option (b) of three, in
conversation after the 5b delta round's Wire integrity reader found that O172 R3's self-state receipts form an oracle
while nothing senses a hold (`reviews/bodies/delta1_wire_integrity.md`, its B2): in 5b a `grab`'s target refusals reach
an NPC as `accepted`, so "grab at P, then `douse`" reads out what lay at P through `empty_handed`, `act_not_offered`,
`item_spent` and `accepted`. The options were (a) hold the self-state kinds back until a sense delivers holding, (b)
add that sense in 5b, (c) accept the probe as a Known gap. This record, not the review, is the ruling. Lines marked
*(author's reading)* are the author's, not the owner's.
- **R1.** Step 5b adds a proprioceptive stimulus: what the body holds and the held thing's state that the self-state
  refusals depend on, delivered to the NPC as a stimulus, so that O172 R3's receipts only confirm what the NPC already
  senses. O172 R3 stands.
- *(author's reading:)* "The held thing's state" is the held item's type and whether it has charge left for the acts
  it allows (enough to decide `empty_handed`, `act_not_offered` and `item_spent`), at the stimulus contract's cadence;
  its exact fields, units and leak rules are `sem_stimuli.md`'s, written in the fold that follows this ruling.
