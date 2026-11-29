# Slice 2 plan: Physics and resolution review (2026-11-25)

Lens: Physics and resolution, plus the owner's question. Document: `docs/plans/slice2.md` at `25fae2a`, with the
documents the brief lists; slice 1's `fire.py`, `heat_debt.py`, `sim.py`, `alley.py`, data files, heat-debt tests
and playtest notes (from `phase1/slice-week4`, by `git show`); and `deposit.py`, `applier.py::_ignite`,
`damage/thermal.py`, `intents.py`, `actions.yaml` and the material table (wood: 600 kg/m³, 1,700 J/kg·K,
0.15 W/m·K, degrades above 250 °C at 0.01 /s per 100 K).

Nothing was run. **[calc]** marks a hand calculation, with its inputs; **[memory]** marks a figure to check against a
source before it goes into data.

## Summary

4 BLOCKER, 6 SHOULD-FIX, 3 NIT. **As written, the wall's fire either refuses to start or heats the room for the
wrong reasons, and the stall can't be harmed.** Slice 1's fire takes its power from a box's whole area, lands its
heat at the centroid and radiates through walls: harmless for a crate, wrong for a wall between two spaces. A real
0.4 m wooden wall keeps a room cool for days. What honestly threatens a server room within minutes is ventilation:
hot gas at the fan's intake, the door, and the rack heating itself once cooling is lost.

## Calculations

**C1 [calc] Conduction through the wall.** α = k/(ρc) = 0.15/(600 × 1,700) = 1.47×10⁻⁷ m²/s. Diffusion time
through L = 0.4 m: L²/α = 1.09×10⁶ s, **12.6 days**. Penetration depth in a 15-minute session: √(α·900 s) =
**11.5 mm**. The room-face excess at 0.4 m behind a face held hot is erfc(0.4 / (2 × 0.0115)) = erfc(17.4), which is
zero to any precision. On the 0.2 m grid: the room-side cell's time constant is ρc·dx²/k = 1.02×10⁶ × 0.04 / 0.15 =
2.7×10⁵ s. With the alley-side cell held 580 K hot, the room-side cell rises about 900/2.7×10⁵ × 580 ≈ **2 K** in a
session. Heat then has to leave that face through conducting-only air (harmonic face conductance ≈ 0.043 W/m·K):
milliwatts. **Conduction never lets the room feel the fire within a session, honestly or on the grid.**

**C2 [memory] Real burn-through.** Softwood chars at about 0.65 mm/min (Eurocode 5's β₀ for solid timber). Charring
through 0.4 m takes about 10 hours. A real 19 mm board takes about 30 minutes, and a 12 mm board about 18.

**C3 [calc] The power ceiling.** `Sim._check_fits_the_limits` refuses any fuel whose `peak_power_w` = burn rate ×
exposed area × ΔH exceeds `actions.yaml`'s 500 kW. That caps a fuel object's exposed area at 5×10⁵ / (0.016 ×
1.24×10⁷) = **2.52 m²**. A wall 4 m long, 4 m high (floor to the slice's 4.4 m wall top) and 0.4 m thick, resting on
the floor: 2·16 + 2·1.6 + 1.6 = 36.8 m², so **7.3 MW**, refused at construction. The largest 0.4 m-thick box
under the cap is about 0.8 × 0.8 m (2.24 m², 444 kW). A dumpster-sized box (1.8 × 1.2 × 1.2 m, 9.4 m²) is 1.9 MW and
refused too. The largest cube that fits is 0.7 m (2.45 m², 486 kW).

**C4 [calc] Where the heat lands.** `applier._ignite` puts the source at the region's authored centroid.
`Deposit._normalised` spreads its power over the solid cells the 0.3 m sphere overlaps. For a 0.4 m wall, the
sphere at mid-thickness takes in both cells across the thickness equally. The solid volume inside it is
∫₋₀.₂⁰·² π(0.09 − y²) dy = 0.096 m³, so C = 0.096 × 1.02×10⁶ = 9.8×10⁴ J/K. At the cap, the convective share is
0.7 × 500 kW = 350 kW, which heats that volume at **3.6 K/s**. With t-squared growth over 90 s, the volume reaches
250 °C at about 124 s. Integrity then falls as ∫0.01·ΔT/100 dt, with ΔT = 3.6t′, so it reaches 0 at t′ ≈ 77 s. **The
wall's centre is destroyed through its full thickness about 3.3 minutes after it lights.** The remaining cells in the
sphere go faster, because there is less mass to heat. Then the deposit falls back to air cells: the known runaway
(`known_gaps.md`: 423,810 °C by 360 s on the crate scene at 500 kW). The wall's fuel (6.4 m³ × 600 × share 0.025 =
96 kg, 1.2 GJ) lasts far longer than the session at 500 kW, so nothing ends it.

**C5 [calc] The critical distance for ignition in slice 1's skin model.** At the 300 °C ignition point, the losses are
h·ΔT + εσ(T⁴ − T∞⁴) = 10 × 280 + 0.9 × 5.67×10⁻⁸ × (573⁴ − 293⁴) = 2.8 + 5.1 = 7.9 kW/m². Dividing by ε = 0.9, the
absorbed flux must exceed **q_crit ≈ 8.8 kW/m²**. From a 500 kW source radiating 30%: r_crit = √(1.5×10⁵ / (4π ×
8,800)) = **1.16 m** from the source's centroid. Nothing farther away ever lights, however long it burns.

**C6 [calc] A room heated honestly.** Room air is 3 × 4 × 3 m = 36 m³, so C_air = 4.3×10⁴ J/K. With a rack at
5 kW [memory: a 42U rack runs 5–20 kW] and no ventilation, the air rises **7 K/min** at first. Through envelope
losses UA ≈ 100 W/K [memory: U ≈ 1–2 W/m²K over about 60 m²], it heads for a steady +50 K with τ ≈ 7 minutes.
A 0.5 m³/s fan adds ṁc_p ≈ 600 W/K: about 7 K above the intake, τ ≈ 60 s. A threat on the scale of minutes.

**C7 [calc, constants from memory] The plume at an intake.** Heskestad's centreline excess is ΔT₀ = 9.1 ·
[T∞/(g c_p² ρ∞²)]^⅓ · Q_c^⅔ · (z − z₀)^−5/3. At Q_c = 350 kW and 2 m above the virtual origin, it comes to about
390 K. The half-width b ≈ 0.12·√(T₀/T∞)·z ≈ 0.37 m leaves under 0.1% of that 1 m off the axis: the intake's
position decides everything.

## Findings

**P1 BLOCKER (§3.2, "No new fire law"): the wall can't be one of slice 1's fuel objects.** Failure scenario: week
1 authors the wall box, and `Sim.__init__` raises "the wall would burn at 7,300,000 W, over the action limits"
(C3). Each way around it is a change of law the plan says it doesn't make:
- shrink the wood to an 0.8 m patch, which isn't a wall;
- raise `max_power_w`, a `TEMPORARY(phase1)` ceiling marking the range where fire has been measured at all;
- give the wall a burnable area apart from its box, which is a new law.

And `exposed_area` counts every face, so the room side burns from the instant the alley side lights. The
dumpster is over the cap at any real size: at most a 0.7 m cube, or the plan names its law.

**P2 BLOCKER (§3.2, §3.3, §4 week 1 exit): the room would "feel" the fire only through artefacts.** Failure
scenario: whatever wall fits the cap gets its heat at its centroid. Both cells across its thickness heat equally, so
the room face is as hot as the alley face (C4). The sphere then burns through its full thickness in about 3
minutes. The deposit falls to air and runs away to 10⁵ °C (`known_gaps.md`), conducting into ever more wall cells,
so the hole grows without limit. The week-1 exit, "the wall heats the room", passes on a face heated from inside and then
a gas at 10⁵ °C, and the playtest judges a dilemma built on two documented defects the plan doesn't name.

**P3 BLOCKER (§3.2, §3.3): the plan's cause and effect has no honest physical path in a session.** "The wall's
burning is what threatens the room": a 0.4 m wooden wall delays heat by about 12 days (C1) and chars through in
about 10 hours (C2). The 0.4 m comes from the thin-feature rule, which `world_model.md` §1.1 rightly keeps for
structure ("a plank wall stays cells"). So the grid forces a log-fortress wall, and a log fortress is exactly what
protects a room. Failure scenario: once P1 and P2 are fixed, the room never warms. Either the dilemma dies, or a
constant gets tuned until it lives, unmarked. The plan has to choose a path that acts in minutes (see R1, R3) and
say which constants are compressed in time, with their real values.

**P4 BLOCKER (§2 H2, §3.1, §3.2, §3.6): the stall can't be harmed.** Slice 1's stall is a point (`npc.yaml`
`stall_x`, `stall_y`), not a box, and §3.2's fuels are only the dumpster and the wall. Even as a fuel object 2 m
from a fire at the cap, it gets 0.3 × 5×10⁵ / (4π × 4) = 3.0 kW/m², well under the 8.8 kW/m² it needs (C5). Failure
scenario: the player lets the fire run to save the AI, and the stall loses nothing: the vendor flees, then comes
back. H2 needs "an action that served one stake at the other's cost", and one of the two stakes has no cost
physics. Ignition near the critical flux is also a binary outcome: world_model §3's band rule asks that the
authored distances clear r_crit by a stated margin, both ways (the stall in reach, or not, on purpose).

**P5 SHOULD-FIX (§3.3, §3.4): radiation passes through walls.** `Fire.flux_at` and `_flux_on` are point sources
with no line of sight. A burning wall's source sits at its centroid, inside the wall, so a player standing in the
room 1 m from the wall gets 0.3 × 5×10⁵ / 4π = 11.9 kW/m², the same as in the alley. The dumpster irradiates the
room through solid wood too. Failure scenario: the player's cyberware trips in the server room from a fire they can't
see, and the door changes no flux.

**P6 SHOULD-FIX (§3.3, room node): two airs and open books.** The room's air is cells in the grid and also a lumped
node, and the plan doesn't say which is the truth. A body in the room reads the cells (`air_mean_c`, 20 °C) while
the rack reads the node. Slice 1's coupling is one-way (nothing a node loses returns to the cells): say so, or
close the books. And a face read as a 0.2 m cell's mean under-reads the surface (11.5 mm of penetration, C1;
`world_model.md` §3 P1 measured a factor of 2). The lane keeps "reconstruct, decide at the point", so the face
needs a skin sized in metres, as ignition has.

**P7 SHOULD-FIX (§3.3, water): the sprinkler can't reach what it is aimed at, and dousing doesn't cool.** A head in
the room can't wet the dumpster in the alley, or the wall's burning face on the alley side. `Fire.douse` puts out a
whole object at once and resets only its skin. The cells keep their heat, and `damage.thermal` keeps destroying
every cell above 250 °C. The engine has no action that removes heat (`intents.py`: ignite, strike and douse, and
douse removes only the source). Failure scenario: the AI sprinkles, the HUD says the fire is out, and the hole keeps
growing for minutes with no fire. Water in a server room should also cost the rack something, or the dilemma's best
move is free.

**P8 SHOULD-FIX (§3.4, `use`): the dumpster can't be pulled.** The applier places a fire's source at the region's
authored centroid, and nothing moves cells (no move action; `place` only adds). Failure scenario: the dumpster is
pulled; its radiation moves, its heat in the cells stays, and one fire is in two places. A door is the same: opening
it can't remove cells, and a door that is never cells is walked through and blocks nothing. Cut these acts, or name
the lumped stand-in and what each changes.

**P9 SHOULD-FIX (§5): the tests named are not enough for the laws named.** Only "the room's node against its closed
form" is listed. Also needed:
- the coupled rack and room nodes against the two-node linear solution, with a books test: ΣCᵢTᵢ changes only by
  the external terms;
- the room node with the fan and door switched mid-run: the closed form holds piece by piece, at the explicit-Euler
  form slice 1 used;
- each ignition distance clearing r_crit by its margin (P4);
- occlusion, if R2 is taken;
- one rerun of the week-1 exit at 0.1 m: the lane drops cross-tier tests, but this is the cheapest catch for P2.

**P10 SHOULD-FIX (§3.3, the rack): reusing the heat-debt node brings coolant along.** A rack boils no coolant: say
the evaporative branch is off, that the rack's T_air is the room node (not `air_mean_c`), how the fan enters (ṁc_p
on the room, or hA on the rack), and each push's energy in joules, in data.

**P11 NIT (§3.1): the south wall is the grid's edge, and the puddle sits beside it.** `wall_south` spans y 0–0.4 m
at the grid's edge, so the room needs a larger extent. A dumpster "beside the wall, 2 m from the stall" (4.6, 3.0)
lands by the puddle (x 3.0–4.4, y 0.4–1.6). [calc] At 1 m from a 500 kW fire, 3.6 kW goes into the cyberware
against an evaporation cap of 1.36 kW, so the core reaches 85 °C in about 38 s, in the puddle. That breaks the
heat-debt ladder ("never in the puddle"): record it as a choice.

**P12 NIT (§3.3): the room node is lumped convection.** A fan and a door are vents. Shape the node as `world_v2.md`
§2.2's zone with vents, so the lesson carries over to Phase 2.

**P13 NIT (§8):** read "what physics the dilemma lacked" against a list written now (the R-items not built).

## Recommendation: which physics measures to add (owner's question)

Ranked by what the dilemma needs for the player and the AI to perceive the threat and act, against cost. "Feel
now" changes play in this slice; "research" belongs to Phase 2's verified fields.

**R1 (feel now, highest value): a ventilated room zone with a plume at the intake.** One lumped room node, as
`world_v2.md` §2.2 describes a zone, with two vents: the door, and a fan whose intake sits on the alley wall. The
intake air's temperature comes from a plume closed form (C7) evaluated at the intake point in metres, from each
fire's convective power. *Why:* the honest path by which an outside fire threatens a server room within minutes
(C6, C7), and a real dilemma for the fan: it cools the rack only while the intake is cooler than the room, so a
fire under the intake turns cooling into the threat. *Cost:* about 100 lines, two nodes, one formula, and data for
the intake's position and the fan's flow. *Tests:* the room's exponential closed form with ṁc_p, piece by piece across
switches; the plume formula against Heskestad's published correlation values (validation, cited); the books.

**R2 (feel now): line of sight for radiation.** One ray per source-target pair through `frame.solid`, with the door
state as cells or a flag. *Why:* without it the wall shields nothing, and the room and its door have no radiative
meaning (P5). *Cost:* about 30 lines; a few sources and bodies times about 50 cells along each ray per tick is
negligible. *Tests:* a target behind a wall gets 0; the same target with the door open gets the point-source value;
open-air values are unchanged.

**R3 (feel now, if the wooden wall stays, per S2-2): the wall's fire on its face, with burn-through in metres.** The
burnable area is the alley face only, which also solves P1 within the cap if the burning patch is about 1.5 m². The
heat lands at that face, not the centroid: the applier can't do that today, so it is a §8 core need or a split
region. Burn-through is decided by the char depth left, in metres (`world_model.md` §3); the char rate is declared
gamey, with its real value (C2) and the compression factor beside it. *Why:* it fixes P2 at its root, and the
player can watch the threat advance. *Cost:* a depth per face, one data value, and the core need. *Tests:* depth equals rate × time
exactly; breach at the stated depth, at a margin.

**R4 (feel now, data only): the stall as a fuel object, inside r_crit on purpose.** A box with a burnable share,
placed so a full fire at the dumpster or the wall reaches it with a stated margin (C5). *Why:* P4; without it H2
has one stake. *Cost:* data and a geometry check. *Test:* an ignition-distance band test.

**R5 (feel now): water with a cost.** The sprinkler douses only what is inside the room, or the plan makes it an
outside deluge head. Wetting the rack costs it (a trip, or lost capacity). *Why:* it turns the AI's one act into a
choice instead of a free win (P7). *Cost:* a flag and a constant. *Test:* a state-change test.

**R6 (research-adjacent; build only with R1, otherwise a verdict item): smoke as one mass in the room zone.**
Soot yield times burn rate, carried through the fan's intake, gives visibility S = 3 / (σ_s·ρ_soot) for reflecting
signs. [calc, memory constants: wood soot yield ≈ 0.015, σ_s ≈ 8.7 m²/g (FDS's default)] A 500 kW fire burns
0.04 kg/s. If 10% of its soot enters 36 m³, the room reaches 0.1 g/m³ in a minute and visibility drops to about
3.4 m. *Why:* a strong, cheap, honest signal the player perceives; it answers §10 question 3 for the room. *Cost:* one
number on R1's zone, plus client fog (purely visual, allowed). Without R1 it has nowhere to live.

**Not now:**
- **A convection field:** the real fix for "air only conducts", but a Phase 2 solver with its own verification; R1
  gives the slice the effect at a small fraction of the cost.
- **Sound:** an alarm is user interface. A sound field feeds Maxim's audio localisation, and a scripted AI has none.
- **Light as a field:** the client draws flames as visual effects, and NPCs perceive by oracle in this lane.
- **Structural collapse:** R3's breach by depth carries the stake; rubble is deferred (D22).
- **Oxygen:** no fire burns in the sealed room.

Later, R1's zone and R6's smoke become Phase 2's verified fields (D26); the slice's versions are evidence, never
their models.
