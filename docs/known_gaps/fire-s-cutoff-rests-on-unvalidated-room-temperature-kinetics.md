---
version: 1
id: fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics
slug: fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics
title: Fire's cutoff rests on kinetics extrapolated to room temperature
date: '2026-12-16'
kind: physics
gate: 'none: no shipped component yet; `FuelCatalogue` bounds the truncation over 1,500 s only (fire_solid §4.2)'
closes_at: 'when each shipped reaction cites its validity floor T_valid (validity_floor.md §1, O197 R4, R5): a source for the lowest temperature its kinetics are claimed for'
---
fire_solid §4.2 (O179) zeroes each reaction below its cutoff, at or above the ambient cap plus its margin (20 °C and
5 K), and `FuelCatalogue` bounds what that drops over §4.6's 1,500 s window. Whether the truncated rate is real is
not validated: the Arrhenius fits come from gasification and TGA data far above room temperature, and no
room-temperature stability figure has been read for any component. For MaCFP's `PMMA1` (A 5.81×10⁵ s⁻¹, E 71.3
kJ/mol, NIST-StMU-FSRI inputs) the fit gives k = 1.15×10⁻⁷ s⁻¹ at 20 °C (1.7×10⁻⁴ of the component per 1,500 s,
0.99% a day) and 1.87×10⁻⁷ s⁻¹ at 25 °C (2.8×10⁻⁴ per 1,500 s, 1.6% a day). As 3.5% of the sample, it passes both
bounds at a 298.15 K cutoff (9.8×10⁻⁶ of the mass against 2.87×10⁻⁵; 0.008 K against 0.05 K). Over a game window
longer than 1,500 s the bound grows as k·t, and 6.2's sleep cap, which sets that window, is still open.
Run below the cutoff, the fit would take a stored `PMMA1` object down 0.99% of that component a day and 97% a year
at 20 °C, where real PMMA keeps for years. The owner ruled the cutoff a cited validity floor (O197 R4, R5;
`validity_floor.md`): below it the material is claimed stable, so each floor needs a source for where its kinetics stop.
