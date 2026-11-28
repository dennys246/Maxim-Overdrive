---
version: 1
id: O24
slug: three-or-four-layers-not-twelve-owner-2026-11-17-skeptic-s
title: Three or four layers, not twelve (owner, 2026-11-17; skeptic S-S4).
date: '2026-11-17'
legacy:
  rows:
  - log: boundaries
    position: 12
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: cites §11.1
amended_by_external:
- path: docs/design/reviews/docs_contracts/rulings.md
  ruling: '49'
---
**Three or four layers, not twelve (owner, 2026-11-17; skeptic S-S4).** `phase1/boundaries` builds the engine core, the adapters, the game and the client protocol as layers, with import contracts; a layer splits when a module passes the 500-line tripwire. This amends §11.1's twelve-layer list, which becomes the map of where splits are expected to fall.
