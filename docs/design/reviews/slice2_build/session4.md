# Slice 2, session 4

Part of slice 2's playtest record; the rules and the tuning log are in `playtests.md`.

## The change for session 4, before it is played

The owner chose the label's wording (over telling the AI's voice its decision, and over a crate act). In session 3 the
owner read "AI heard: no request" as "no reply", then heard the AI answer: the label reports whether the words named
an act, and the AI's voice answers every line it hears, whatever they named. `main.gd::_show_heard` now shows "AI
heard you: <act>" when the words named one, and "AI heard you (no action asked)" when they named none. Client only:
the wire, the log and replay are unchanged.

Checked before play: `main.gd` parses and type-checks in Godot 4.7.2 with warnings as errors (a scratch copy of the
client, imported fresh; two planted type errors were caught: `NO_ACT_ASKED` typed `int` with a String value, and
the local `shown` left untyped; the copy was restored), and the label's source tests
(`test_slice2_room_readers.py`) go red with the old label put back. The label was not seen in a running client before
play: `godot_check` doesn't cover the spike (B62).

Expected: no line to the AI reads as unanswered. What it can't change: lines that ask for an act still need a fire the
AI can spray, or a fan switch that helps.

## Session 4 (owner, 2026-12-18, on `e876583`)

`metrics` on `20261218T150330.jsonl`: `replay MATCHES the recorded end`. 6.0 min played, by the owner, so no fresh
player (R7) has yet played slice 2. No Overdrive used, but one trip, 85 s tripped, from the fires' radiation. Fires:
6 lit by F, 2 spread, 1 doused (the pallet, by the vendor, at 49 s); at the end the stall, dumpster, crate, far crate
and pallet all burned. The AI acted once, `fan_off` at 183 s. Budget: no overruns, tick CPU mean 1.2 ms, max 5.5 ms,
state 2.2 KB; the AI's voice latency p95 was 1.9 s (0.3 to 0.5 s in sessions 2 and 3).

The owner said it worked much better, but that the line over the player still carried the "AI heard ..." note, which
seemed off: over a character should be only what characters say, and notes like that belong in the talk window.

What the replay shows:
- **The label was seen in a running client for the first time** and showed as written; the owner's point is where it
  shows, not what it says.
- **The AI was asked for nothing it could do.** 8 lines to the AI, 6 heard (2 out of range); one held a fire word, at
  54 s, when only the pallet burned, which the AI can't spray. None named an act.
- **The puddle made the player hotter.** At 279 s the player entered at 89.0 °C with 3% coolant and stayed 38.8 s:
  the coolant refilled, but the flux there averaged 7.5 kW/m² (max 8.0) with five fires burning, and the core rose
  to 103.2 °C and tripped Overdrive. The same defect as session 2, harder: the water is inside the fires' heat.
- **The vendor stood in `flee` for the last 100 s.** It reached the mouth's refuge at 260 s, where the flux was 1.6
  to 1.8 kW/m²: under the 2.5 kW/m² that starts a flee, over the 1.0 kW/m² that ends one. With five fires, neither
  refuge is calm enough to end a flee, so it waits there fleeing. Not in danger, but in a state it can't leave; the
  fix pass's sweep grew one fire at a time. On its run from the far end to the mouth (192 to 198 s) it passed the
  fires at up to 4.6 kW/m², 5.2 s over 2.5 kW/m² all session.
