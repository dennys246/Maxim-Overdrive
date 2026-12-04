# Slice week 4: session 4

Continues `playtests.md`. Session 4 is the third playtest on the current rules, after sessions 2 and 3.

## Session 4 (owner, 2026-12-03, on `b9dcd03`, free play)

The one change since session 3 is cooling made readable (`8302d03`). The client was closed without stopping the
server, so the log first had no end and `metrics` reported "replay does NOT match (the session cut off)". I stopped
the server with SIGTERM about two minutes later, which wrote the end. Then:

`metrics` on `20261203T163328.jsonl`: `replay MATCHES the recorded end`.

The log's last input is at tick 5,302 (8.8 min). Ticks 5,302 to 6,552 (2.1 min) have no input: part of that is play
with the player standing still, part is after the client closed, and the log doesn't say where one ends (it records
no disconnect). Over the whole log: 10.9 min; Overdrive 0.0 s per minute; 1 trip, 21 s tripped; puddle 209 s in 3
entries (coolant on entry 100%, 78%, 3%), of which 125 s fall after the last input; 7 fires lit with F (3 refused),
1 doused, 3 burnt out (all after the last input); no strikes. Vendor: douse 2, doused 1, warn 11, flee 9, idle 1.
35 model lines, none canned, 11 answering the player; voice p95 0.74 s, queueing p95 0.31 s. Budget: 131 windows,
no overrun, tick CPU max 2.4 ms.

**The owner (2026-12-03, verbatim):** "absolutely loved it, the NPC was uniquely responsive to my questions, said
some funny things and things related to the sitations, appeared to be trying to engage with the environment but
appeared to be strugglign with it which I'm presuming is an issue down the line since I'm also coming into similar
issues like putting out the fire etc."

**Why the vendor struggled (from the log and `npc.py`, recorded as findings, not fixed):**
- **One charge.** `npc.yaml` gives the extinguisher `charges: 1`. It put out the first fire (tick 2,986) and could
  only warn or flee after that, through six more kindles.
- **Flee and warn chatter.** From tick 3,217 to 3,953 it switched flee, warn, flee about every 8 s, nine times.
  `decide` flees while the flux on it is over 2,500 W/m², and warn stands still. So it runs until the flux drops just
  under the bar, stops, and the growing fire pushes the flux over it again. There's no hysteresis band, and each
  switch is a state change that triggers a line.
- **The voice describes efforts the body never made.** After its one charge was gone: "Throw water from a bucket",
  "Trying hoses but crate won't go out", "Used a mop, then some water", "tried water, oil, nothing works". The prompt
  said, in `warn`, "the {target} is burning and you can't put it out", with no cause (no charges left) and nothing
  the body had done, so the model made up the attempts (corrected 2026-12-03, delta round S-1: an earlier wording
  here said the prompt carried no inability at all).
- **The player can't put fires out either.** The player's intents are move, kindle, strike and say (`intents.py`).
  Only the vendor can douse, and only once.

**Cooling (owner, 2026-12-03, verbatim):** "I did see the cooling read above the water when I was hot and when I
went in it see the steam." The steam was first seen in this session.

**The verdict's words (owner, 2026-12-03, verbatim, to be used as the fun verdict):** "the NPC was uniquely
responsive to me and the environment in a way I'd never experienced with an NPC and I loved that lack of rigidity I
typically see with game NPCs."

**An idea raised after the session (owner, 2026-12-03), not a decision:** an inventory and an action bar (keys 1 to
0) holding items picked up and core actions (pick up, sense), where items and actions are joined SEM bundles with a
joined series of modulators; sensing opens a second bar of the components the player can act on nearby. Meant to
fix the player's trouble acting on the world, and as the foundation for NPCs to act on it the same way.

## The three playtest logs (for the verdict's replays)

The logs stay on the Mac mini, uncommitted (`spikes/slice/sessions/` is gitignored). Their SHA-256, so a later copy can
be checked against what the verdict replayed (review round 1, Executor N5). Each replays "replay MATCHES the recorded
end" on `6e105cc`.

| Session | Log | SHA-256 |
|---|---|---|
| 2 | `20261124T211433.jsonl` | `930d372361877d362f585c887bf4fdd0ab07a11f6d73538233bce3484fa83653` |
| 3 | `20261124T231031.jsonl` | `0c558b7e750efbc5dbbb2792cf62d83250ee4fc4acffaaf00734e604e5515a8f` |
| 4 | `20261203T163328.jsonl` | `c6fadbfb8957a9526b8693efc7bef9e29cae7e386e41e2713f9aa331cab7b5e4` |
