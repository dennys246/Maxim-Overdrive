---
version: 1
id: O281
slug: one-provenance-vocabulary-owned-in-1-1
title: "One provenance vocabulary, owned by world_model §1.1; each format admits a subset (owner, 2026-12-24)."
date: '2026-12-24'
who: owner
owner_section:
- log: world_model
  path: docs/design/world_model.md
  cell: §1.1
---
**One provenance vocabulary, owned by world_model §1.1; each format admits a subset (owner, 2026-12-24).** Source: 5b
PR (3b)'s thermal fields needed a provenance record that admits `unsourced` (the owner, 2026-12-23: values with no
primary source go in marked unsourced, never presented as cited), and the tree already held two vocabularies,
`fuel_fields.PROVENANCE_TAGS` (four tags) and `agent_data.TAGS` (another axis). The 3b session proposed, and the
coordinating session recommended: one `provenance.tags` (`primary`, `secondhand`, `derived`, `engineering`,
`unsourced`) in a small core module, owned once in world_model §1.1 at no growth, registered in `contracts.md` and
checked by `lint_contracts`; each format names the subset it admits, fire the first four with no behaviour change and
no version bump, bodies all five; `agent_data.TAGS` stays apart as a different axis, tracked by B92. The owner:
"agreed with your recommendations on all four" (2026-12-24, relayed by the coordinating session). This record is the
ruling; what it rules is that recommendation, no more.
- **Built in 5b PR (3b):** `simcore.core.provenance` (`TAGS`, `Citation`, `admitting`); `fuel_fields.PROVENANCE`,
  `body.spec.BODY_PROVENANCE` and `body.reservoir` read through it; `fire_solid.md` §5 and `validity_floor.md` §1
  link to §1.1 instead of restating it.
- **Merge order:** 3b merges before 6.0b's PR (2), which resolves its `fuel_fields` import against this.
