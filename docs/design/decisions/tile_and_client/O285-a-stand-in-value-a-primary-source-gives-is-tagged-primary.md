---
version: 1
id: O285
slug: a-stand-in-value-a-primary-source-gives-is-tagged-primary
title: 'A stand-in value a primary source gives is tagged primary, superseding O279 amendment 4 for those values (owner, 2026-12-24).'
date: '2026-12-24'
who: owner
owner_section:
- log: tile_and_client
  path: docs/design/tile_and_client.md
  cell: §2.1
amends: [O279]
---
**A stand-in value a primary source gives is tagged primary, superseding O279 amendment 4 for those values (owner,
2026-12-24).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on all
five", answering "should a stand-in value that a primary source gives be tagged primary, recorded as O285 and
superseding amendment 4 for those eight values?" Found in 5b PR (3b)'s code round (Bio-faithful BF3c-5).
- **What it supersedes.** O279 amendment 4 put every stand-in parameter in marked unsourced (BF-5), when none had a
  source the author had read. Gagge, Fobelets and Berglund 1986 (ASHRAE Trans 92(2B), appendix B listing) was read
  afterwards, and gives eight of warmth's stand-in values: `core_set_point`, `skin_set_point`, `skin_weight`,
  `basal_blood_flow`, `dilation`, `sweating`, `sweat_skin_scale` and `shivering` (Stolwijk and Hardy, as the listing
  cites them). Each is tagged primary in `data/needs/warmth.yaml`, with its source. The tag says where the value came
  from; marking a sourced value unsourced would misstate it.
- **What it doesn't change.** A stand-in value no source gives stays unsourced (`resting_metabolism`, the human's
  basal from memory) and stays listed in `known_gaps/warmth-s-unsourced-body-values.md`. Where the stand-in departs
  from Gagge's model is unchanged (`known_gaps/warmth-s-stand-in-departs-from-gagge-1986.md`).
- **Amendment 1 (owner, 2026-12-24, relayed: "agreed overall with your recomendations").** The rule widens: each
  stand-in value is tagged by the kind of source that gives it, superseding O279 amendment 4 for every one a
  source gives. So `constriction` stays secondhand (ASHRAE 55-2020 addendum g and 55-2023 errata, read at source,
  correcting the 1986 scan, whose digit is unreadable).
