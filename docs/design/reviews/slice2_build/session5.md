# Slice 2, session 5

Part of slice 2's playtest record; the rules and the tuning log are in `playtests.md`.

## The change for session 5, before it is played

The owner chose moving the puddle away from the fuels (over moving the "AI heard ..." note to the talk window, and
over going to the verdict). Sessions 2 and 4 found the puddle inside the fires' heat: 0.4 m from the stall and the
dumpster, so the player who walked in hot to cool down came out hotter (session 4: 89.0 °C to 103.2 °C in 38.8 s at a
mean 7.5 kW/m²). `alley.PUDDLE_XY` moves from (3.0, 0.4, 4.4, 1.6) to (10.4, 2.4, 11.6, 3.6), the corner of the north
wall and the end wall. Server only: the client draws the puddle from the state it is sent.

The bar, derived from the heat node (`heat_debt.py`), not chosen: in the puddle the coolant never runs out, so boiling
takes out its full 0.0006 kg/s × 2.26 MJ/kg = 1,356 W; the radiation the cyberware absorbs (0.3 m²) must stay under
that, 4.52 kW/m², anywhere in the puddle with every fuel at its peak at once (an envelope; no two fires need peak
together). `test_slice2_sim_fire.py::test_in_the_puddle_boiling_outruns_every_fire_at_once` holds it; it was red at the
old spot (19.8 kW/m² with every sight open; 19.2 shaded) before the move and passes at the new one (3.6 kW/m² as the
alley stands, where the pallet and the stall shade the crate and the dumpster; 4.28 kW/m² with every line of sight open,
which the test holds since strikes can break those fuels, a 5% margin). The far crate is the puddle's nearest fuel: 2.5
of the 3.6 kW/m².

Measured before play:
- **With Overdrive on, the puddle barely cools you.** With every fire at peak, cooling with Overdrive held needs under
  1.50 kW/m² at the trip (85 °C) and 1.27 kW/m² at the warning (70 °C). The coolest floor a body can stand on inside the
  walls, as the alley stands, is the puddle's own north-east corner, 1.43 kW/m² (the delta review's scan): held there,
  Overdrive settles the core near 80 °C, so the puddle cools you properly only once you stop. (The first version of this
  record said no floor passed; the delta review found that false.)
- **Session 4's visit, rerun through the heat node at the new spot's worst flux:** from 89.0 °C the core falls under
  the trip in 10.5 s, under the warning (70 °C) in 53 s, and settles at the boiling point, 45 °C; the same 38.8 s
  leaves it at 74.7 °C. At the session's measured 7.5 kW/m² the same calculation gives 103.2 °C, the session's
  recorded value, so the node, with the air at 20 °C, accounts for what the player felt (at the old spot's envelope,
  19.2 kW/m², it gives 189 °C).
- The move changes how old logs replay (sessions 2 to 4 no longer match on it), so the rules are `slice2-rules-7` and
  logs `slice2-log-7` (the delta review's blocker); the log-6 fixture is kept and refused by name, and the log-7
  fixture differs from it only in its header and end digest.

What it trades: the puddle is now at the alley's far end, so reaching it is a choice with a cost: 6 to 8 m from the
dumpster and the stall, less from the crate, the pallet and the far crate. Cooling is slow (53 s to clear the
warning). The client's "standing water" hint hangs over the puddle, so a hot player at the dumpster may not see it
(not checked in a running client).

Expected: a player who walks into the puddle hot comes out cooler. What it can't change: the vendor stuck fleeing at
the mouth (session 4), and the air reading 20 °C beside fires, which this bar assumes.
