---
version: 1
id: O287
slug: unsourced-parts-abstract-reads-and-path-keyed-citations
title: 'An unsourced part makes a value unsourced, an abstract read is primary, and a list cites an item field once by its path (owner, 2026-12-24).'
date: '2026-12-24'
who: owner
owner_section:
- log: world_model
  path: docs/design/world_model.md
  cell: §1.1
amends: [O279, O281]
---
**An unsourced part makes a value unsourced, an abstract read is primary, and a list cites an item field once by its
path (owner, 2026-12-24).** Source: 5b PR (3b)'s provenance audit, after O285; the owner, relayed by the coordinating
session: "agreed overall with your recomendations", then, on the layer depths, "agreed on the path-keyed citation if
it's feasible". The rules are world_model §1.1's, their one owner; this record is the ruling and what it applied.
- **Item 1, the layer depths.** Every skin point's `depths_m` had no tag. Body archetype v3 is amended in place, with
  no bump: `sites` carries one record, `skin[*].depths_m`, tagged unsourced (`schema.Field.cites`). sem_stimuli §3.1's
  per-point contract is unchanged; the areas stay uncited. `provenance.uncited` drops the record from the replay
  identity (O286), and the citation scan refuses a path key read outside the provenance modules.
- **Item 2.** `skin_rho_c_j_m3_k` was tagged derived, from a secondhand table weighted by the unsourced depths: it is
  unsourced, its source naming both.
- **Item 3.** Skin blood flow's range [0, 8] L/min held one secondhand tag for an unsourced floor and a secondhand
  ceiling: it is unsourced, its source naming both ends. Items 2 and 3 are one rule: a value with an unsourced part
  is unsourced. Other tags are not ordered by this ruling.
- **Item 5.** A value read only at its abstract is primary, its source saying "(abstract)" (`specific_heat_j_kg_k`;
  tissue's `h_c_w_m2_k`).
- Item 4, `constriction`, is O285's amendment 1.
- No replay identity moves: every edit is a tag or a source (O286), and the `v2/` golden replays unchanged.
