---
version: 1
id: B42
slug: visuals-come-from-snapshot-channels-one-owner-per-contract
title: Visuals come from snapshot channels; one owner per contract
date: unknown
rule: Visuals come from snapshot channels; one owner per contract
lands_with: step 7, when its decoder fills `CellSnapshot` and the provisional reads are deleted
status: open
---
The renderer's glow and flames (`emission.gdshaderinc`, the never-colour-alone glow check, the fire fixture, `CellSnapshot`'s required channels) read the provisional `surface_glow` and `burning` cell channels, which `docs/design/client_objects.md` (D-B2) retires: structural glow moves to masked `temperature_c`, fuel to the fuel tables (its §3). Owner, 2026-11-21: #31 merged with this recorded rather than waiting.
