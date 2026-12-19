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

## Session 5 (owner, 2026-12-18, on `27a19b5`)

`metrics` on `20261218T200035.jsonl`: `replay MATCHES the recorded end`. 8.7 min played, by the owner, so no fresh
player (R7) has yet played slice 2. Overdrive 0.1 s per minute, no trips. Fires: 2 lit by F (6 refused), none spread,
1 burnt out, 1 doused by the vendor. The AI acted on nothing; it heard all 9 lines said to it. The vendor heard all 11
lines said to it and answered with 16 model lines. Voice latency p95: vendor 0.54 s, AI 0.38 s. Budget: no overruns,
tick CPU mean 1.0 ms, max 2.2 ms, state 1.9 KB.

The owner said things look much better: the perception between the NPC and the AI is clearer, though the NPC is
"still a little hamstrung with bugs on energy levels".

What the replay shows:
- **The change was not exercised.** The player never entered the puddle (0 s), came within 1.6 m of it, and never ran
  hot: the core peaked at 43.1 °C, under the boiling point (45 °C) and the warning (70 °C); the flux peaked at
  7.0 kW/m². Session 5 tested conversation, not the heat loop; the puddle's move stays measured, not played.
- **The vendor's voice invents a state it doesn't have.** Its 16 lines used "energy" 4 times (counted, never read);
  the vendor has no energy in its rules (`npc.py`, `npc.yaml`), only a persona that says it is tired. This is the
  carried finding that the vendor's lines aren't grounded in its state, seen by the owner as a bug.
- **A second grounding defect, in the code:** `voice.py::facts` tells the vendor's voice it is "running for the
  alley's mouth" whenever it flees, but since O199 `npc._refuge` sends it to the mouth or the far end, whichever is
  farther from the fires (found by the direction review's design reader, 2026-12-18; checked against the code).

## Session 6 (owner, 2026-12-18, on `27a19b5`): session 5's rules, played again

No change: session 5 never reached the puddle, so the owner played its rules again. `metrics` on
`20261218T202709.jsonl`: `replay MATCHES the recorded end`. 7.3 min played, by the owner. Overdrive 3.6 s per minute;
1 trip, 72 s tripped. Fires: 6 lit by F (16 refused, nothing within reach), 2 spread (the pallet and the stall caught
from the others' radiation), 2 burnt out, 1 doused by the vendor. The AI heard all 8 lines said to it and acted once,
on its own; the vendor heard all 6 and answered with 14 model lines. Voice latency p95: vendor 0.41 s, AI 0.45 s.
Budget: no overruns, tick CPU mean 1.3 ms, max 7.7 ms, state 2.4 KB.

What the replay shows:
- **The puddle was exercised, at the session's worst moment.** From 190 s to 285 s the player stood 1.4 m from the AI's
  camera, which put them 0.6 m from the burning crate's centre and 1.1 m from the pallet's, in 7.3–9.1 kW/m², while
  talking to the AI: no spot within the camera's 3 m hearing range is more than 2.2 m from a fuel's centre (measured on
  a 0.1 m grid). The core rose from 45 °C, tripped at 253 s (85 °C) with the coolant gone, and peaked at 114.5 °C; 97 s
  at or over the warning. Tripped, the player walked to the puddle: 18 s there took the core 114.3 → 96.0 °C, and a
  second visit of 76 s took it 93.9 → 44.8 °C; the trip cleared at 325 s. The flux in the puddle stayed at or under 1.41
  kW/m² (the bar is 4.52). Session 5's change does what it was measured to do.
- **The AI's one act was its own, and it was right.** At 45 s, with the dumpster's heat reaching the intake, it turned
  the fan off. The intake later reached 207 °C, while the room peaked at 26.0 °C and the rack at 43.1 °C, never tripped.
- **The AI did nothing the player asked because nothing was asked in its words.** Counted, never read: none of the 8
  lines held a fire word, a spray word, "put out" or a target; 5 were questions; one named the fan, after the AI had
  already turned it off. From 143 s the stall burned, and spraying it scored 0.1 against a threshold of 0.2. A request
  adds 0.3 (`ai.yaml`), so any line naming the fire would have tipped it. The decision was available and invisible: the
  carried finding that a refusal can't be told from a misunderstanding.
- **The vendor stuck in flee again.** It doused the pallet with its one charge at 12 s, fled at 86 s and again at 126 s,
  and stood at the alley's mouth in flee for about 210 s until two fires burnt out. This is session 4's carried finding
  again.
- **The vendor never said "energy" this time** (the word appears 0 times in its 14 lines; "water" and "fire" 5 times
  each; counted, never read). That doesn't clear the grounding defect: session 5's lines are its evidence, and the cause
  is in the prompt.
