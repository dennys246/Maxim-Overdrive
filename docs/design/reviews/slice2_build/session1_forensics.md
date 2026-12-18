# Slice 2 session 1: forensics of the log

One of the three parallel reviews of session 1 (2026-12-17) that `playtests.md` and O199 cite: a subagent's report,
kept as it was returned, with only paths outside the repository rewritten. It replayed the original log on the Mac
mini at `994de1d` while that session's server was still running; the server was stopped afterwards, and its end
record's replay MATCHES (`playtests.md`). No script printed the player's words.

### Session 1 forensics (log 20261217T222148.jsonl, replayed on the mini at 994de1d)

**Correction to the owner's account:** the AI did not spray anything. The vendor put the fire out with its own extinguisher, and `npc.yaml` gives that extinguisher `charges: 1`. So "only one use" is right, but it was the vendor's one use, not the AI's. The vendor's line just after the douse (t943, "…AI, help!") is what made it sound as if the AI acted.

**What I could not confirm:** the log has no end digest (cut off), so I could not check the replay against a recorded end. Every replayed event lines up with the logged lines, though: the douse at t937–940 matches the vendor lines at t940/943, and the AI's fan_off at t1567 matches its line at t1571. The server is still running, now at tick 7100. The client left at t2821 ("client closed"), and since then the log gets only stats records. I did not stop it.

Scripts: three scripts in a forensics folder on the mini, outside any clone (`kinds.py`, `timeline.py`, `extra.py`). None of them print the player's words.

#### Timeline (tick = 0.1 s)

| tick | event |
|---|---|
| 165, 283, 408, 791 | Player speaks from 1.26–1.79 m from the camera; the vendor is 0.72–0.97 m away and idle at (4.6, 3.0), so the vendor hears |
| 936 | F lights the crate. Vendor goes to douse at t937 and puts it out at t940; charges go 1→0 |
| 941 | Vendor back to idle |
| 1056 | F lights the crate again. Vendor switches to warn (no charge left) |
| 1155, 1252, 1397 | Player speaks; the vendor (warn, at the stall) is 0.75–1.64 m away versus 1.26–2.01 m to the camera, so the vendor hears |
| 1462 | Dumpster lit. The kindles at 1468 and 1474 are ok=true on a dumpster already burning, so they change nothing |
| 1497, 1529 | Kindle refused: nothing in reach |
| 1554 | crate_far lit |
| 1567 | AI fan_off (score 0.202): the dumpster's plume pushed the intake to about 6 K above the room. Back to idle at t1568 |
| 1881–1912 | Vendor switches flee/warn 6 times; the flux sits at about 2,500 W/m² |
| ~1915–2821 | Vendor in flee, stuck at (3.547, 2.862); the flux on it rises from 3.3 to 10.1 kW/m² |
| 2313 | Pallet catches from the spread (12.3 kW/m²) |
| 2400 (4 min) | Burning: crate 217 kW, crate_far 271 kW, dumpster 409 kW, pallet 3 kW. Tank still full |
| 2459 | Player speaks 3.50 m from the camera (beyond its 3.0 m range), so the fleeing vendor hears |
| 2526 | Stall catches from the spread (16.6 kW/m²) |
| 2821 | Client leaves. All 5 fuels are still burning; none has burnt out |

#### Findings

1. **BLOCKER: the AI can never spray the stall, and can't spray the dumpster once the fan is off.** In `ai.scores`, spray_stall = 0.6 − 0.1 (exposure) − 0.4 (water) = **0.1**, every tick, which is under the 0.2 threshold. spray_dumpster with the fan off is at most 0.6·clamp(threat) − 0.5 = **0.1**. Replayed best scores: spray_dumpster 0.1 (first at t2058, with stall threat ≥ 1 from about t2100), spray_stall 0.1 (t2527). Only `heed` (+0.3) could lift either past 0.2, and the player can't reach it (finding 2). The AI's own fan_off at t1567 took away the rack term that would have put spray_dumpster at up to 1.1 with an intake at 207 °C. Failure scenario: every untuned session ends with a full tank while the stall burns.

2. **BLOCKER: the player's words never became a request, on two counts.** (a) Routing: all 8 lines went to the vendor (numbers in the table). The vendor never moved off the stall except at t937–941 and while fleeing; routing never changed in the AI's favour. (b) Vocabulary: I ran `ai.request_from` on each line without printing it, and **all 8 map to None**. So even with the AI hearing, nothing would have been asked. On top of that, the AI has **no act for the crate or crate_far**: they are not in `SPRAY_TARGETS` or `ACTS`. The fires the player asked about at t1155–1397 (the crate) could not be sprayed by the AI under any wording.

3. **BLOCKER: the fleeing vendor pins itself on the burning dumpster.** `npc._toward` runs in a straight line to the safe spot (0.8, 2.0). The dumpster's corner (box x 2.6–3.4, y 2.0–2.6, body radius 0.3) stops it at (3.547, 2.862) for about 90 s, under 3–10 kW/m² while in "flee". There is no pathing and no fallback. Failure scenario: the vendor "flees" into the fire every time the dumpster burns.

4. **SHOULD-FIX: the vendor's LLM lines contradict events.** Speaker and state as logged:
   - t943 (doused): calls on the "AI" and says the building is on fire. The facts it was given said it had put out the crate. The AI idea most likely came from the player's earlier questions about the building, which sit in the last-3-lines history.
   - t1157: says the fire is in the building. It was not.
   - t1885 (flee): "I put out the fire". That was a different fire, 95 s earlier.
   - t1887: "It's a dumpster, not a fire".
   - t413 and t794: echo the prompt's transcript format. t413 repeats the player's own question back.

   No vendor line promised that the AI would act or that the vendor would act again. There are 18 lines, all from the model (none canned), with latency 0.16–1.95 s.

5. **SHOULD-FIX: flee/warn oscillation.** The flux sits on the 2,500 W/m² threshold, which has no hysteresis. Result: 6 state changes in 31 ticks and 5 voice lines in 30 ticks (t1885–1914).

6. **The one AI line (Q3):** it came from the t1567 fan_off state change. `server._ask_for_lines` asks the AI's voice for a line on any change to a state other than idle. It was not a reply: there are no ask records in the log.

7. **NIT: the metrics overcount.** The 6 "lit by F" include 2 kindles on a dumpster already burning (t1468, t1474). Distinct ignitions: 4 (crate twice, dumpster, crate_far).

8. **NIT: a session never ends when the player leaves.** The server keeps simulating with no one connected; the log reached tick 7100 with 86 stats-only records after the player left. No crash and no refused intents in the log other than the 2 kindles; 0 overruns across 142 stats windows; tick CPU max 9.8 ms; no gaps in the stats ticks.

#### Is the owner's report explained?

Yes. "The vendor asked … it went out" was the vendor's own one-charge extinguisher; the t943 line mentioning the AI was invented by the model. "When I asked it didn't trigger" has three independent causes, each enough on its own:
- the vendor heard every line;
- none of the lines mapped to a request;
- the AI's scores can't reach 0.2 for the stall, nor for the dumpster with the fan off, and it has no crate act at all.

The vendor's extinguisher was already spent.

**Still open:**
- What the player meant by each line. I deliberately did not read them, so I can't say whether a wording fix or a vocabulary fix is the right one.
- Whether the client made it clear who put the fire out. The `doused`/`by` event shows only as raw JSON in a 4-line event log in `main.gd`, which is easy to miss.
