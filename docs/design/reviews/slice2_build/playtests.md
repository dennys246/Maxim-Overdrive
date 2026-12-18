# Slice 2 playtests (week 3)

Slice 2's week 3 (`docs/plans/slice2.md` §4; brief `docs/plans/next_steps/slice2.md`): tuning, one change per play
session with its reason, then three playtests on the Mac mini, each in its own clone with its own venv and a Godot
import. A session counts only if its replay MATCHES (plan §3.7). Logs follow O139, O140 and O196: the originals go to
the owner's external drive and the mini's playtest-log folder, outside any clone; redacted copies are committed; raw
logs never are. Players: R7 rules that the first fresh player plays slice 2. Session 1 may be the owner's, and the
owner names the fresh players before session 2.

## Tuning log

One change per play session, chosen after the session, with its reason. Session 1 is played untuned, on the data at
week 2's close, as slice 1's was.

| Session | Player | Change | From → to | Why | Log |
|---|---|---|---|---|---|
| 1 | owner | none (baseline) | | | `20261217T222148.jsonl` |
| 2 | owner | none: the new baseline after O199's fix pass | | session 1 found bugs, not tuning (O199) | `20261218T124656.jsonl` |
| 3 | owner | "the fire" is a target, and a fire word alone asks for a spray (owner's choice) | the burning fuel the AI can spray nearest its camera; before, none | session 2: 0 of 11 lines to the AI understood; this rule, replayed on them, understands 2 | `20261218T132617.jsonl` |

## Predictions for session 1, written before it is played

Computed from `spikes/slice2/slice2_server/ai.py::scores` with `spikes/slice2/data/ai.yaml` as shipped. A score is
what an act saves, less `exposure` (0.1) and, for a spray, `water` (0.4), plus `heed` (0.3) when the player's fresh
request names an act that already saves something; an act needs 0.2 or more, and 5 s since the last act.

| Act | Best score unasked | Best score asked | Expected in play |
|---|---|---|---|
| fan off | (intake − room) / 20 K − 0.1 | + 0.3 | once the intake runs 6 K or more above the room |
| fan on | (room − intake) / 20 K − 0.1 | + 0.3 | once the intake runs 6 K or more below the room |
| spray room | 1 × (1 − 0.7) − 0.5 = −0.2 | 0.1 | never, asked or not |
| spray stall | 0.6 − 0.5 = 0.1 | 0.4 | only within 20 s of a request heard while the stall burns |
| spray dumpster | 0.6 × stall threat + hot intake − 0.5 | + 0.3 | unasked only while the fan is still on and the stall's threat is above 0.67 (with a hot intake); once the fan is off, at most 0.1 unasked |

So the predictions are:
1. The AI switches the fan off within a few seconds of the dumpster's plume reaching the intake, as in the committed
   session log.
2. It never sprays unasked, unless the stall is close to lighting before the intake heats.
3. The room head never fires.
4. Week 2's exit ("the AI fans, sprinkles and talks unscripted by the player") fails on "sprinkles": the AI sprays
   only when it is asked.
5. Answers to the player are at most one every 2 s (`reply_gap_s`), and each heard request shows over the player as
   "AI heard: ..." (O196).

A prediction that misses is a finding about the AI or about this table, and is written up with the session.

## Session 1 (owner, 2026-12-17, on `994de1d`)

`metrics` on `20261217T222148.jsonl`: `replay MATCHES the recorded end`. 4.7 min played (the player's ticks 0 to
2821; the server ran on to 7139 before it was stopped). Overdrive 0.2 s per minute, no trips; puddle 41 s, entered 7
times. Fires: 4 lit with F (the report counts 6, including 2 kindles on a dumpster already burning), 2 spread, 1
doused by the vendor. The AI acted once, `fan_off` at 156.7 s, and its tank stayed full. Vendor: 18 model lines, none
canned. Budget: no overruns, tick CPU max 8.4 ms, state 2.0 KB.

The owner said: the vendor asked for the spray and the fire went out, but when they asked the AI afterwards nothing
happened, "maybe only one use?". The log shows otherwise. The fire that went out was the vendor's single extinguisher
charge (the crate, at 94 s), and the vendor's next line, which called on the AI, was the model's invention. The AI
never heard the player. Three parallel reviews (session forensics, the talk pipeline's code, and Maxim at fb34a4b0d)
found three causes, each enough alone, and more besides:
- **The AI was unreachable.** All 8 of the player's lines went to the vendor, 7 of them from 1.3 to 2.0 m from the
  camera. The say intent names no listener, the server guesses by distance, and the vendor's stall is under the
  camera, so the AI hears at 0 of 221 floor points in front of its window. Nothing showed the player who heard.
- **None of the 8 lines mapped to a request**, and the AI has no act for the crate, the fire the player asked about.
- **Unasked, the AI cannot spray:** the stall scores 0.1 against the 0.2 threshold, and so does the dumpster once the
  fan is off.
- **The vendor fled into the fire.** It steered straight at its safe spot, past the burning dumpster, and stayed pinned
  at (3.55, 2.86) under 3 to 10 kW/m² for at least 105 s. It flickered between flee and warn 6 times in 3 s.
- **The vendor's lines contradicted events,** a known limit of a small model's voice.

Predictions: 1 to 3 held (the fan went off once the intake ran hot; nothing was sprayed unasked; the room head never
fired). 4 and 5 went untested, because the AI never heard the player. The owner ruled a fix pass before session 2
(O199); the tuning log restarts from session 2. Lesson 78 records why week 2's tests missed the first finding.


## O199's fix pass, before session 2

- **Hearing.** A `say` names its listener (`to`), which the player picks with Tab and the HUD shows. The server checks
  that listener's own range only (the AI's camera 3.0 m, the vendor's chest 5.0 m, `npc.yaml`), logs `heard` on the
  say, and sends the client a `heard` message. The line over the player then reads "the vendor heard", "AI heard:
  ...", or "no one heard". A sweep over every standable floor square, with the vendor at its stall, at session 1's
  pinned spot, at both refuges and at its douse spot, holds each listener to its own range; planting the
  nearer-listener rule back turns it red.
- **The vendor's movement.** Every move follows a flow field (`nav.py`): Dijkstra over the squares where collision
  lets its body stand, dearer within 1.0 m of a burning fire, steered straight as far ahead as collision allows. It
  flees to whichever refuge, the mouth or the far end, is farther from the fires. Flee ends under 1 kW/m² (it starts
  over 2.5), and a watch, once begun, holds while a fire burns anywhere in the alley. From a sweep of the floor it
  reaches the stall and both refuges, and from each grown fire it flees and then watches, never stalled while fleeing.
- **Versions:** wire `slice2-3`, log `slice2-log-6`, rules `slice2-rules-6`. Session 1's log replays on `994de1d`.
- **Cost, the prediction session 2 is read against** (the review's CPU times, `fixpass_round1_client_performance.md`):
  the vendor's share of a tick 0.12 to 0.20 ms on average, 4.45 ms at most; the floor's rebuild 14.4 ms and a new
  field 2.1 to 7.1 ms, both cached; the worst tick built adds about 23 ms to the 100 ms tick.
- **Who decides who is addressed** is still open, and not only in the slice (lesson 79). It has two halves, and the
  verdict carries both: the game's contract for who decides "addressed to me", a change to `npcs_and_sem.md` §5.2,
  its owner; and the listener's half in Maxim, a Phase 3 question.

**A finding the fix pass exposed, not fixed:** radiation reaches a target along one ray, from a point at the fuel's
centroid. The vendor fleeing a grown dumpster fire (428 kW) stops 1.4 m from it, at (4.82, 2.83), because the stall's
counter (its top at 1.2 m) cuts that single ray to its chest at 1.4 m: the flux it reads drops to 0. A flame of
that power stands about 2 m tall, over the counter; unshielded, the same point-source law gives 2.5 kW/m² there,
the flee threshold itself. A change to the fire's radiation is physics, with its own tests, so this goes to the
verdict note.

## Predictions for session 2, written before it is played

Session 2 is played untuned on `800555b`, in its own clone (O199). The AI's values are as at session 1, so session 1's
score table above still holds; what changed is who hears, and how the vendor moves. The predictions:
1. **The AI hears only when addressed and near:** a say to the AI (Tab) reaches it within 3.0 m of its camera, and
   shows "AI heard: ..." or "no one heard" over the player. A say to the vendor never reaches the AI.
2. **A heard request for the stall, while the stall burns, gets a spray** within 20 s (`request_s`), if 5 s have passed
   since the AI's last act. Unasked, it still never sprays, and the room head never fires, asked or not.
3. **A request for the crate maps to nothing,** and the AI has no act for it (carried to the verdict).
4. **The vendor never stands pinned in a fire:** it flees to the farther refuge, goes round a burning fire, and doesn't
   flicker between flee and warn.
5. **The vendor's lines may still contradict events** (carried to the verdict).
6. **Cost:** the tick stays inside its budget, with the vendor's share as predicted under O199's fix pass.

As at session 1, a prediction that misses is a finding about the build or about this list, and is written up with the
session.

## Session 2 (owner, 2026-12-18, on `800555b`)

`metrics` on `20261218T124656.jsonl`: `replay MATCHES the recorded end`. 5.0 min played. The owner played it again
(their choice), so it is a second owner baseline, and no fresh player (R7) has played slice 2 yet. No Overdrive used,
but one trip, 36 s tripped, from the burning stall's radiation alone. Fires: 5 lit by F (4 refused), 1 spread, 1
doused by the vendor (the crate, at 74 s). The AI acted once, `fan_off` at 231 s. Budget: no overruns, tick CPU mean
1.2 ms, max 4.9 ms, state 2.1 KB.

The owner said the talk now works, but asked for sound that anyone in range hears, travelling as far as the
surroundings let it. They also found that the puddle didn't cool them, and that cooling started once they left it.

What the replay shows:
- **Hearing worked; understanding didn't.** 13 lines, all heard by the listener chosen: 11 to the AI, 2 to the vendor.
  All 11 of the AI's lines mapped to no request (`ask` with no act), 4 of them while the stall burned. Counted
  without reading the words: 2 lines held a spray word but no target the map knows, 5 named "fire", and none named
  the stall, the dumpster or the fan. The vocabulary expects the player to name a fuel object; the player names the
  fire. That was carried to the verdict, and it is now the blocker.
- **The puddle sits in the fire's radiation; its water works as written.** The puddle refills coolant only; the core
  cools by boiling coolant (at most 1,356 W, `evap_max_kg_s` × `latent_j_kg`) and by convection. At 247 s the
  player entered at 82.8 °C with 3% coolant, boiling only 226 W; within 4 s the tank was full and boiling at the
  cap, so the puddle did its part. But the puddle (`alley.PUDDLE_XY`) is 0.4 m from the burning stall and dumpster.
  Its flux was 5.6 to 7.3 kW/m², about 1.7 to 2.2 kW into the cyberware's 0.3 m², more than boiling and
  convection take out, so the core rose to 87.2 °C and tripped. Leaving to x ≈ 5.5 m dropped the flux to about
  4.1 kW/m², and the core began to fall at once, on the coolant the puddle had filled. The model did what it says.
  The cue doesn't: water that refills a tank but doesn't cool, placed next to the fuels.
- **The air beside the fires read 20.0 °C throughout** (`sim.air_mean_c` at the player's chest), even 1 m from a
  burning stall. Not yet checked whether the alley's air is meant to stay at ambient; it goes to the verdict's
  questions either way.

Predictions:
1. Held: each line reached only the listener chosen.
2. Untested: no line mapped to a spray of the stall. Its other half held: nothing was sprayed unasked, and the room
   head never fired.
3. Untested as written (no line named the crate), and overtaken by the finding above.
4. Held: the vendor spent 0.3 s over 2.5 kW/m² all session, at worst 2.5 kW/m²; each flee ended within 1.3 s.
5. Not checked.
6. Held.

### The change for session 3, measured before it is played

The owner chose understanding (over the puddle, and over range hearing). Counted over both sessions' lines without
reading the words: of the 5 lines with a spray word (3 in session 1, 2 in session 2), 3 named the fire and none a fuel
the map knows; 4 of session 2's lines named the fire with no spray word. `ai.request_from` now takes the fire the server
decided "the fire" means (`hearing.fire_meant`: of the stall and the dumpster, the burning one nearest the AI's camera),
and a fire word alone asks for a spray. Replayed through session 2's 11 lines to the AI, each with the world as it
stood: the fire word as a target alone understands 1, and with fire words alone 2. 7 lines came while only the crate
burned, which the AI cannot spray (the carried crate-act finding), and 2 fit neither rule. A request still only adds
`heed` to an act the AI already has reason for (S2-3), so a wider reading can't make it act unbidden.
## Session 3 (owner, 2026-12-18, on `6856621`)

`metrics` on `20261218T132617.jsonl`: `replay MATCHES the recorded end`. 6.2 min played. The owner played it, so no
fresh player (R7) has yet played slice 2. Overdrive 0.3 s per minute, no trips; puddle 11 s, entered 4 times. Fires:
7 lit by F (1 refused), 1 spread, 2 doused (the crate by the vendor at 160 s, the stall by the AI at 197 s). Budget:
no overruns, tick CPU mean 2.8 ms, max 18.6 ms, state 2.2 KB. The log was first copied out while the server still
ran (no end record); the copy was a prefix of the full log, and was replaced with it and its checksum line rewritten.

The owner said the AI's label read "AI heard: no request" and then the AI answered the question anyway; and that the
puddle's cooling now worked as expected.

What the replay shows:
- **The AI acted on the player for the first time in slice 2.** At 197.0 s a line to the AI, with a fire word and no
  spray word or fuel name, while the stall and the pallet burned, became `spray_stall`; the AI sprayed that tick and
  the stall went out. The old rule made nothing of the line: the fire word alone did it.
- **The rest of the lines:** 12 to the AI. Two asked for the fan off, and both were understood, but the AI never
  switched it off: the intake was no hotter than the room (25.8 °C at most), so the act saved nothing and a request
  adds `heed` only to an act that does (S2-3), as designed. Three more lines held a fire word while nothing the AI can
  spray burned (one with nothing burning, two with only the crate and the pallet). Six held no request words.
- **The label is the owner's point, and a wording defect:** `main.gd::_show_heard` prints "no request" for an ask with
  no act, while the AI's voice answers the words regardless: two channels, and one label that reads as if the AI
  won't reply.
- **The puddle was not exercised, not fixed:** nothing about it changed. The core stayed between 30 and 53 °C (session
  2 entered at 83 °C, near the trip). Near the fires it behaved as in session 2: 8 s at a mean 4.7 kW/m² cooled the
  core only from 45.5 to 45.0 °C, and 1.1 s at 6.5 kW/m² warmed it from 52.5 to 52.8 °C.
- **The vendor:** 0.6 s over 2.5 kW/m² all session, at worst 2.5 kW/m².

No predictions were written for session 3 beyond the change's own measurement (2 of session 2's 11 lines). In play,
1 of 12 lines became a spray, and it was the kind the measurement predicted: a fire word alone, a fuel the AI can spray
burning.
