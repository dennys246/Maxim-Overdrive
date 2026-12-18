---
version: 1
id: cutoff-heat-bound-is-per-kilogram-of-the-object
slug: cutoff-heat-bound-is-per-kilogram-of-the-object
title: Below its validity floor a burnt-out node stops reacting, where FDS keeps reacting
date: '2026-12-17'
kind: physics
gate: '6.1''s §4.6 runs with each set''s cited floor (validity_floor.md §2); nothing checks it at load since the floor''s build retired the truncation bounds (O197 R6)'
closes_at: 'when 6.1''s §4.6 runs, with each set''s cited floor, keep every graded feature within tolerance: a burnt-out node, where FDS keeps reacting below the floor, is a verification distance they measure (validity_floor.md §3)'
---
The id predates the validity floor: it named the per-kilogram heat bound the catalogue held at load (O190 R5), which
the floor's build removed with the rest of the truncation bounds (O197 R6). What is left is a verification distance.
Below a reaction's `t_valid_k` its rate is exactly 0 (`validity_floor.md` §1); FDS 6.11.1 runs the fitted law at
every temperature. So in a node that has burnt out and cooled below its floors, the heat FDS still releases or absorbs
lands on the remainder alone, which may be one component (Review round 1, Physics P3). For MaCFP's `PMMA1`
(A 5.81×10⁵ s⁻¹, E 71.3 kJ/mol, ΔH 1.74 MJ/kg, c 2,130 J/(kg K)) at the lowest legal floor, 298.15 K, that heat over
1,500 s is 0.23 K on a remainder of pure `PMMA1`, an estimate from the rate at the floor held for the whole window,
not a run. The physics reviewer's estimate of what a 400 K floor moves in a cone run is 4.6×10⁻⁵ of the mass and about
0.03 s of timing (`validity_floor.md` §2). Neither is measured; 6.1's runs measure it against §4.6's tolerances.
