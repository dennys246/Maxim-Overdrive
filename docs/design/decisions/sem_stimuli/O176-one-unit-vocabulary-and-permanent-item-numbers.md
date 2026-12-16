---
version: 1
id: O176
slug: one-unit-vocabulary-and-permanent-item-numbers
title: 'One closed unit vocabulary with one owner, permanent item-type numbers, and lesson 62''s coupling example corrected (owner, 2026-12-14).'
date: '2026-12-14'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §2.1, §2.2
---
**Three questions the 5b status check left (owner, 2026-12-14).** Source: the owner accepted the author's three
recommendations, in conversation, on the questions `reviews/bodies/fold4.md` left open (fold3_status N3, D1-C-N2, N8
and BF-B1's lesson part). This record, not the review, is the ruling.
- **R1.** One closed unit vocabulary, owned by `sim_core.md` §6: the field registry's `fields.UNITS`, printed in
  `docs/generated/fields.md`, holds every unit any module carries, physical (`K`, `J`) and delivered (`celsius`,
  `mrad`), and each conversion is stated once, at its seam. Every other document links to it; `client_objects.md`'s
  own list and `sem_stimuli.md` §2.1's claim to share the registry's list are replaced by the link. Not one list per
  layer.
- **R2.** An item type's number is permanent: an append-only list of type names, a retired type keeping its line, so
  no number is reused (`bodies.md` §5.1). `held_type` and the items table's `item` column carry it, so content added
  later never renumbers what an NPC learned or what a save holds. Not name order with a version bump per new type.
- **R3.** Lesson 62's example "cold raising hunger" is not a coupling: cold raises hunger through the shivering the
  controller commands, which drains the energy store. A coupling is plant physics only. The lesson is amended on
  `phase3/vital-drift-upstream`, beside OD-C20's amendment of it, so two branches don't edit its lines.
