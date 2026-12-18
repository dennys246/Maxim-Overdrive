---
version: 1
id: cutoff-heat-bound-is-per-kilogram-of-the-object
slug: cutoff-heat-bound-is-per-kilogram-of-the-object
title: The cutoffs' heat bound is per kilogram of the object, not of what a burnt-out node holds
date: '2026-12-17'
kind: physics
gate: 'until the floor''s build, FuelCatalogue''s per-object bound (O190 R5); after it, 6.1''s §4.6 runs with each set''s cited floor (validity_floor.md §2)'
closes_at: 'when 6.1''s §4.6 runs, with each set''s cited floor, keep every graded feature within tolerance: a burnt-out node, where FDS keeps reacting below the floor, is a verification distance they measure (validity_floor.md §3)'
---
fire_solid §4.2 holds the heat the cutoffs leave unreleased over 1,500 s to 0.05 K per kilogram of the object (its
bound, each reactant at its largest share, is stated there). In a node that has burnt out and cooled below its
cutoffs, that heat lands on the remainder alone, which may be one component (Review round 1, Physics P3). On the
synthetic fixture, a char reaction at k·t = 10⁻⁶ and |ΔH| = 6×10⁷ J/kg reads 0.024 K by the bound and 0.06 K on a
node of pure char (`tests/test_fuel_catalogue.py::test_the_temperature_bound_is_per_kilogram_of_the_object`).
For MaCFP's `PMMA1` (A 5.81×10⁵ s⁻¹, E 71.3 kJ/mol, ΔH 1.74 MJ/kg, c 2,130 J/(kg K)) at the lowest legal cutoff,
298.15 K, the bound reads 0.008 K as 3.5% of the sample, but 0.23 K on a remainder of pure `PMMA1`; per remainder it
would pass only at a cutoff at or below 283.1 K, below O179 R1's floor, so the per-remainder bound would refuse the
verification set itself. The owner kept the per-object bound (O190 R5).
