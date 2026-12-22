---
version: 1
id: a-destroyed-cell-fills-with-air-at-the-solid-s-temperature
slug: a-destroyed-cell-fills-with-air-at-the-solid-s-temperature
title: A destroyed cell fills with air at the solid's temperature
date: '2026-12-19'
kind: physics
gate: 'none: a model artifact (validation), metered exactly by the ledger''s `air_fill` line rather than gated'
closes_at: Phase 2's zones, whose gas fills the void at the zone's temperature; `air_fill` becomes the zone's transfer
---
**A destroyed cell fills with air at the solid's temperature.** `MaterialGrid.destroy` turns a solid cell to air
and keeps its temperature, and the grid's air conducts heat (ρc 1206 J/m³K) without being gas: no book counts its mass
(`world_model.md` §2, no gas in cells), and its heat comes from no source. The mass ledger books it as its own line,
`air_fill` (O249, O251), so the energy books still close, and the debris pool keeps each material's full sensible heat.
**Measured** (2026-12-19, eff62f1a, a 500 kW fire alone for 180 s on the determinism scene's crate): 36.6 kJ and
0.067 kg of air appear at 0.2 m (7 cells, as hot as 542 °C), 96.9 kJ and 0.163 kg at 0.1 m (136 cells, 660 °C), 104.9 kJ
and 0.160 kg at 0.05 m (1,064 cells, 1,065 °C; dfc76eea), about 0.12% of the destroyed solid heat (30.97, 81.94 and
88.74 MJ). The kg is nominal: it takes the table's air, 1.2 kg/m³, where air at 542–1,065 °C holds 0.43–0.26 kg/m³. That air then only conducts: it never convects or vents.
