---
version: 1
id: no-spread-between-objects-in-phase-1
slug: no-spread-between-objects-in-phase-1
title: No fire spreads between objects in Phase 1
date: '2027-01-01'
kind: physics
gate: 'none: a validation gap (reality spreads fire; the design scopes it out), not a verification miss'
closes_at: '`fire_model.md` 6.2 (§3.3, §4.4, hot-gas preheating; §10.2), in Phase 2; object-to-object contact at `subcell_solids.md` S2 (§5.1)'
---
**No fire spreads between objects in Phase 1** (owner, 2027-01-01). A kindled rod that burns beside a pallet (another
fuel object) and a wall ignites neither, and heats the pallet by no route:
- nothing but the torch pilots a part: "a flaming segment pilots nothing" (`torch_pilot.md` §5), and unpiloted
  ignition is refused (`fire_model.md` §3.2), so a hot neighbour never flashes;
- no radiation between objects or onto walls: `fire_solid.md` scopes it out, and tile 6a's wall "stays cold"
  (`tile_and_client.md` §5.4);
- no heat through the air: `fire_solid.md` §3.1's ambient rule and its guard
  (`fuel-objects-lose-heat-to-a-fixed-ambient-never-to-the-air.md` owns its costs);
- no contact between objects: `contact` joins a cell to an object only (`fire_solid.md` §1.1); a rod touching a wall
  warms the wall's skin (§3.2), and walls don't burn (§1.3);
- one object doesn't spread along itself: a torch lights a footprint-sized patch, which goes out (`torch_pilot.md` §7).

**What closing it costs** (`fire_model.md` §8.3, measured by L5): flame-to-receiver view factors about 40 ns per
(flame, quadrature point), 31 ms per physics step for 10 flames at 4 points; occlusion 243 ms uncoarsened (800,000
rays × 32 samples); clustering 10 ms; segment-to-segment radiation (§3.3) has no row. Flame count is the crux and is
unmeasured. The server already takes about 0.7 s per 0.5 s step on the 40×8×6 m tile, so a fire budget is written
before R2.5 (§8.3). Object-to-object contact has no stated cost (`subcell_solids.md` §5.1).
