---
version: 1
id: fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics
slug: fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics
title: Fire's cutoff rests on kinetics extrapolated to room temperature
date: '2026-12-16'
kind: physics
gate: 'none: a floor tagged engineering loads, and no source yet shows any shipped material stable below its floor (validity_floor.md §1)'
closes_at: 'when every shipped reaction''s floor T_valid carries a primary or secondhand source for stability below it (validity_floor.md §1, O197 R4)'
---
Until the validity floor's build (`validity_floor.md`, O197), `fire_solid.md` §4.2's cutoff zeroes each reaction
below a temperature at or above the ambient cap plus its margin (20 °C and 5 K), and `FuelCatalogue` bounds what that
drops over §4.6's 1,500 s window; after it, each reaction cites a floor T_valid, below which the material is claimed
stable. Whether that is true is not validated: the Arrhenius fits come from gasification and TGA data far above room
temperature, and no stability figure has been read for any component. For MaCFP's `PMMA1` (A 5.81×10⁵ s⁻¹, E 71.3
kJ/mol, NIST-StMU-FSRI inputs) the fit gives k = 1.15×10⁻⁷ s⁻¹ at 20 °C and 1.87×10⁻⁷ s⁻¹ at 25 °C. Run below the
floor, it would take a stored `PMMA1` object down 0.99% of that component a day and 97% a year at 20 °C, where real
PMMA keeps for years; with the floor, the model claims none, and this gap asks for the source behind that claim.
