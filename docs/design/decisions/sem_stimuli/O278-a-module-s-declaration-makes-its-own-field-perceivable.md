---
version: 1
id: O278
slug: a-module-s-declaration-makes-its-own-field-perceivable
title: 'A reviewed module declaration, like a reviewed data change, makes that module''s own field perceivable (owner, 2026-12-23).'
date: '2026-12-23'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §7.4
---
**A reviewed module declaration, like a reviewed data change, makes that module's own field perceivable (owner,
2026-12-23).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on Q1, Q2, Q3
and C1–C7", then, after 3b's paper round 1, "accept the amendments" (amendment 3). The author's C6 read
`sem_stimuli.md` §7.4's "a reviewed data change" as covering a code declaration; the owner amended §7.4 to say so
rather than leave the reading implicit. Warmth's module declares `warmth.core` perceivable (PR (3a) Bio-faithful N1);
tissue's own registration declares `tissue.skin`. Exchanges and effectors are never perceivable. Each declaration
ships with a planted test.
- Amended before merge: the first ruling had warmth's module declare `tissue.skin` too. The paper round (ARCH-7,
  BF-2) showed that splits one field's flag from its owner, so a registry without warmth changes tissue's rows.
- Amended before merge, after 3b's delta round (amendment 2): "at the prompt for 3b, 3b freezes core_temperature too"
  (owner, 2026-12-24, relayed, the coordinator's recommendation); the general rule below, for every perceivable row,
  then "agreed with your recommendations" (owner, 2026-12-24, relayed). The module that makes a field perceivable freezes
  its row's `valid` range and rounding in its own PR, derived from its solve's error at the step before measuring:
  tissue's for `tissue_temperature`, warmth's core node, its sole producer, for `core_temperature`.
