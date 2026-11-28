---
version: 1
id: O2
slug: the-action-result-contract-a-now-b-later
title: The action result contract (a) now, (b) later
date: '2026-11-16'
legacy:
  rows:
  - log: boundaries
    position: 2
who: owner
owner_section: []
---
*Superseded by O6.* It was: the action result contract (a) now (a world-time wait in `execute`), (b) later (`neutral` plus late credit). The foundations review showed (a) deadlocks with dilation, races the tick, and credits only instant effects, and that "(a) → (b) is an adapter change" was overstated (foundations Arch B2).
