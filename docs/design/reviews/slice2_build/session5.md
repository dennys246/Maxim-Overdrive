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
together). `test_slice2_sim_fire.py::test_in_the_puddle_boiling_outruns_every_fire_at_once` holds it; it was red at
the old spot (19.2 kW/m²) before the move and passes at the new one (3.6 kW/m²).

Measured before play:
- **No floor inside the walls passes the stronger bar,** cooling with Overdrive on (under 1.5 kW/m² with every fire at
  peak); only the open mouth comes near it, and that is the spawn. So the puddle cools you once you stop running
  Overdrive, not while you run it.
- **Session 4's visit, rerun through the heat node at the new spot's worst flux:** from 89.0 °C the core falls under
  the trip in 10.5 s, under the warning (70 °C) in 53 s, and settles at the boiling point, 45 °C; the same 38.8 s
  leaves it at 74.8 °C. The same calculation at the old spot gives 103.2 °C, the session's recorded value, so the
  node, with the air at 20 °C, accounts for what the player felt.
- The committed replay fixture (`session_slice2-log-6.jsonl`) was rebuilt: only its end digest moved, since its
  scripted walk crosses the old puddle.

What it trades: the puddle is now at the alley's far end, past every fuel and behind the far crate, so reaching it is a
choice with a cost, and a player in the fires has 6 to 8 m to cover. Cooling is slow (53 s to clear the warning).

Expected: a player who walks into the puddle hot comes out cooler. What it can't change: the vendor stuck fleeing at
the mouth (session 4), and the air reading 20 °C beside fires, which this bar assumes.
