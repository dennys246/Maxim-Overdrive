---
version: 1
id: fuel-objects-lose-heat-to-a-fixed-ambient-never-to-the-air
slug: fuel-objects-lose-heat-to-a-fixed-ambient-never-to-the-air
title: Fuel objects lose heat to a fixed ambient, never to the air around them
date: '2027-01-01'
kind: physics
gate: 'none: a validation gap (the equations depart from reality), not a verification miss; 6.1 adds the guard that holds the rule (`fire_solid.md` §3.1)'
closes_at: 'none in Phase 1 (`fire_solid.md` §3.1, A-S1); preheating by hot gas is 6.2''s law'
---
**Fuel objects lose heat to a fixed ambient, never to the air around them** (`fire_solid.md` §3.1, the ambient rule,
review A-S1). Every exposed object surface loses h_c(T_s − T∞) + εσ(T_s⁴ − T∞⁴) to an ambient reservoir, booked as
`open_air_loss`, and nothing an object loses enters an air cell. Phase 1 air has no advection, so heat put into it
would pool by an amount set by the grid spacing. This record owns the rule's costs (§3.1 links here):
- hot gas never preheats fuel: an object at T_s = 200 °C inside 200 °C cells still loses to T∞ = 20 °C about
  4.5 kW/m² at MaCFP's h = 13 W/m²·K (2.3 convective) and ε ≈ 0.9 (2.2 radiative) (`reviews/fire_solid/physics.md`
  §4); 4.9 at h = 15, and ε ≈ 0.9 itself, are derived here from that total, not stated there; at tile 6a's h_c = 10 W/m²·K and ε = 0.9 (`tile_and_client.md`, values it
  marks as from memory), 3.98 kW/m²;
- a fire-heated wall radiates nothing to an object;
- an object boxed in by solid cells still loses to the outside.

For a cone sample the rule is literally true. In 6.0b no law moves an object's heat (the solid arrives in 6.1), so the
rule has nothing to hold yet; its guard, §3.1's, lands with 6.1's first object loss (`docs/plans/checklists.md`,
"Step 6").
