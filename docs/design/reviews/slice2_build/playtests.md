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
| 2 | | none: the new baseline after O199's fix pass | | session 1 found bugs, not tuning (O199) | |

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
