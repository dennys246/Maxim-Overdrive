---
version: 1
id: structural-glow-reads-the-cell-mean-temperature-not-the-face
slug: structural-glow-reads-the-cell-mean-temperature-not-the-face
title: Structural glow reads the cell-mean temperature, not the face's
date: unknown
legacy:
  position: 3
  group: '**Known gaps (tracked, not gated yet):**'
kind: physics
gate: unknown
closes_at: 'unscheduled: face skins would fix it (`docs/design/client_objects.md` §5.1); no step is named'
---
Structural glow reads the cell-mean temperature, not the face's: a heated face glows late and dim, by up to
q·(dx/2)/k in steady state (29 K per kW/m² for concrete at 0.1 m). Face skins would fix it
(`docs/design/client_objects.md` §5.1; owner, 2026-11-22).
