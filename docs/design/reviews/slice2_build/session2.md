# Slice 2, O199's fix pass and session 2

Part of slice 2's playtest record; the rules and the tuning log are in `playtests.md`.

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
