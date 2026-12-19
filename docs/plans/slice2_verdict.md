# Slice 2 verdict

Slice 2 asked, by playing, whether a shared threat with conflicting stakes makes the player spend heat and makes an NPC
and an AI worth dealing with (`slice2.md` §2). Seven sessions were played, all by the owner, from 2026-12-17 to
2026-12-18; **no fresh player has played slice 2**, so R7 (O112) is unmet and every reading below is one designer's.
Sessions 2 to 7 each followed a tuning change or a fix (`docs/design/reviews/slice2_build/playtests.md`), so they are
not repeats of one game. Every log replays on the commit `spikes/slice2/playtest_logs/README.md` names, among them:

- session 1, on `994de1d`: `replay MATCHES the recorded end`;
- session 3, on `6856621`: `replay MATCHES the recorded end`;
- session 6, on `27a19b5`: `replay MATCHES the recorded end`.

## The hypotheses

- **H1, heat gets spent: null.** Overdrive seconds per minute, sessions 1 to 7: 0.2, 0, 0.3, 0, 0.1, 3.6, 0. The bar
  was above slice 1's 0.2 in two of three sessions; the first three give one (session 3, 0.3), and all seven give two
  (3 and 6). The heat that mattered was the fire's, not the player's choice: trips from radiation alone in sessions 2
  (36 s), 4 (85 s) and 6 (72 s, the core at 114.5 °C beside the camera while talking to the AI). The fire costs heat;
  the objective still gives no reason to spend it.
- **H2, the dilemma is felt: null.** Asked "what were you trying to save, and why?", the owner: "I honeslty wasn't
  trying to save anything, more trying to explore how the different NPCs can interact with each other given the
  deteriorating environment to see how each can and test it to it's limits, I tried to start fired." The answer names no
  choice, and the log shows no action that served one stake at the other's cost: the player's levers were words, and
  only one ask became an act (session 3, the AI sprayed the stall).
- **H3, the minds matter: yes, on the owner's account; not measured by the log.** Session 1: "the vendor asked
  immediately for it to spray and it went out", and the owner then asked the AI. Session 5: "a lot clearer on the
  perception between the NPC and the AI". Session 6: the owner stood talking to the AI until tripped. The pre-registered
  log reading (a line, then a change of course within 10 s) was never automated, so it is not claimed.
- **H4, the budgets hold: yes.** No tick overrun in any session (tick CPU at most 18.6 ms against 100 ms); voice p95
  under the 2.5 s timeout in every session (at most 1.9 s, the AI in session 4; 1.85 s in session 7 is the model
  loading).

## Which stakes the player chose, and why

None: the owner explored the minds rather than choosing a stake (H2). What the log shows: the vendor put out a small
fire with its one charge in every session; the AI saved its own room every time (the fan off when the intake ran hot,
the room at most 26 °C under a 207 °C intake in session 6) and sprayed the alley once in seven sessions. Across sessions
2 to 6 the AI answered 46 lines (11, 12, 6, 9, 8). In session 1 the AI never heard the player: all 8 of the player's
lines went to the vendor, and "maybe only one use?" was the vendor's one extinguisher charge, not the AI keeping its
water. Where the AI did hear, its choice was real and invisible (session 6: one line naming the fire would have
tipped it), and a refusal the player can't see reads as broken.

*Amended 2026-12-19:* this paragraph read "maybe only one use?" as the owner taking the AI's keeping its water for a
bug; session 1's forensics (`docs/design/reviews/slice2_build/session1_forensics.md`, routing and the correction at its
top) show the AI never heard the player and the one use was the vendor's. Corrected on the owner's ruling; OD-C23
rests on the corrected reading.

## What the scripted AI could not do that a Maxim AI would have to

- **Know who is spoken to.** Speech reaches every listener in earshot; each must decide whether it was addressed
  (`npcs_and_sem.md` §5.2, lesson 79). Slice 2 made the player name the listener. The owner's direction: "focus more on
  sound as being a physical thing that can only travel so far dependent on the environment".
- **Say only what its body holds.** Lesson 46 broke three ways (session 5: "hamstrung with bugs on energy levels"); a
  typed snapshot fixed it here (`session7.md`), but Maxim has no check of speech against its state.
- **Model the player.** A test of the player, such as the AI choosing not to put out a fire, needs a model of another
  agent; Maxim has none at `b77524ec`.
- **Make a refusal legible.** Nothing in the scripted AI or in Maxim says "I heard you; I won't".

## What physics the dilemma lacked

The door (K1) and the stall's pull (K2) were cut. Radiation is one ray, so a fuel shields the vendor (a strict red
gate). The alley's air reads 20.0 °C beside the fires (N7). Burn-through and smoke wait. A session does not end when
the player leaves. The water was the conflict and worked once the puddle moved (session 6: 114.5 °C back to 44.8 °C).

## Carried findings

The vendor's flight can stick at a refuge while fires burn (sessions 4 and 6, about 210 s); the metrics overcount
kindles; the AI's reply isn't told why it acted; the "AI heard" note belongs in the talk window, not over the player
(the owner, session 4); `godot_check` doesn't cover the spike's client (B62); session 7's refuge and AI facts were
measured, not played.

## The owner's verdict

The owner, after session 7: "Overall session 7 NPC interactions felt like a great improvement but I think it proved to
me we need to prioritize moving forward towards fully integrating Maxim as I think it will solve some of the remaining
issues I see". After session 5 the owner proposed replacing the vendor with a crewmate and the alley with a
destroy-and-build world; that direction, and what the vendor taught every NPC, are the next records, not this note.
