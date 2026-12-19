# Slice 2, session 3

Part of slice 2's playtest record; the rules and the tuning log are in `playtests.md`.

## The change for session 3, measured before it is played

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
