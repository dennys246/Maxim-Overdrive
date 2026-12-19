# Slice 2 session 1: the talk pipeline's code

One of the three parallel reviews of session 1 (2026-12-17) that `playtests.md` and O199 cite: a subagent's report,
kept as it was returned. Its proposals became O199's fix pass (`playtests.md`, "O199's fix pass").

### Talking-to-NPCs review, slice 2 (read-only, nothing edited)

The bug is real, and "nearer listener" is a symptom. The root cause is that the `say` intent has no addressee: the server guesses one listener from geometry, and this layout makes the vendor win nearly everywhere a player would talk to the AI.

Ran (marked [ran]): sweeps of `hearing.ai_hears` over the floor and a run of the fixture script to tick 1300, both from `spikes/slice2` with `PYTHONPATH=. ../../.venv/bin/python` (the worktree has no venv of its own in `spikes/slice2`). Everything else is read from the code (marked [read]) or inferred ([inferred]).

**A correction to the brief first:** the camera is 1.2 m above chest height, not 1.6 m. Its z of 2.6 is a world height; the chest is at 0.4 + 1.0 = 1.4. The conclusion doesn't change [read].

#### Q1. Root cause
**BLOCKER `server.py::Server._hear` with `hearing.py::ai_hears`.** Each `say` goes to exactly one listener, chosen by an if/else: the AI if the player is within the camera's range and nearer it than the vendor, otherwise the vendor, from anywhere. The vendor has no range at all [read]. Four layers sit under that:
1. **No addressee.** `Say` carries only text. This comes from slice 1, which had one listener. Slice 2 added a second listener onto that same intent, and round 1's fix (A1/EX1) swapped one geometric guess for another. Any guess based on distance fails wherever the two listeners stand together.
2. **The layout puts them together.** The window spans x 3.6–5.2, but the camera is at x 5.6, east of it. The vendor stands 1.1 m from the camera horizontally. [ran] Of 221 floor points in front of the window, the AI hears at 0. The AI hears at only 361 of 2,673 alley points, all at x ≥ 5.8 (east of the window). Directly under the camera at (5.6, 3.3), the player is 1.22 m from the camera and 1.04 m from the vendor, so the vendor wins.
3. **The heights are uneven.** The camera's distance can never drop below 1.2 m because of the height difference, while the vendor's can drop to about 0.6 m. So within about 1.2 m of the vendor, the vendor always wins.
4. **Hearing is a geometric oracle, not perception.** Neither listener hears words not meant for it, and nobody "overhears". This is a secondary cause: the scripted AI is allowed to use oracles, by design.

#### Q2. Why it escaped
- **SHOULD-FIX `tests/test_slice2_ai_server.py::UNDER_THE_CAMERA = (7.0, 2.2)`.** The name is wrong: this point is 1.4 m *east* of the camera, the only side where the AI can win. Every case that expects the AI to hear (including the range edges at (7.0, 1.2) and (7.0, 1.0)) sits there. `BESIDE_THE_VENDOR` only tests the vendor's side. Nothing stands at the window.
- **SHOULD-FIX `tests/test_slice2_metrics.py::_script` and `_heard`.** [ran] At tick 1300 the player is at (6.99, 2.27), and the vendor is at (3.55, 2.86) in state `flee`. The point passes twice over: it is east of the camera, and the vendor has already run off.
- **The week 2 delta round (D1)** reused (7.0, 2.2) and called it "under the camera". The fold table marked EX1/A1 fixed on one point, (4.6, 2.4), plus mutation M1 going red. A mutation test proves the test *can* fail. It does not prove the property holds across the floor. Nobody re-swept the probe tables from round 1 after the fold.
- **The plan, §3.4**, says "where both are in reach, the nearer hears", but no requirement says *where* the player must be able to reach the AI. So no test or review checked the window, where the player naturally talks to it. Client N3 (the camera wasn't drawn) was fixed by drawing it, but nobody noticed it sits off the window.

#### Q3. Other defects
- **SHOULD-FIX: the vendor's live position.** `ai_hears` reads `sim.vendor.x/y` every time. [ran] The number of floor points where the AI hears is 361 with the vendor at the stall, 19 at (5.4, 2.4), 0 at (5.6, 2.2), and 1,048 when it has fled to (0.8, 2.0). The AI's reachability depends on what the vendor is doing.
- **SHOULD-FIX `voice.py::facts`, the vendor persona in `npc.yaml`, and `Server._last_npc_event`.** The vendor's prompt never mentions the AI or the AI's events, so it can't tell the player to ask the AI [read]. Its LLM can also say it will act, but words never reach `npc.decide` [read].
  - [inferred] This probably explains the owner's "maybe only one use?". The vendor doused the fire by its own rule, which happened to follow the player's words. It has `charges: 1`, so later requests did nothing. The words to the AI never arrived at all.
- **SHOULD-FIX: the AI's replies (`hearing.hear`, `voice.ai_facts`).** The AI answers any words, even ones that ask for nothing, and each answer costs 6 kJ and one exposure [read]. Its prompt and its canned reply are not told whether it will act on the request, so it can agree and not act, or act after saying "Monitoring." (the canned line for `idle` is the reply to "spray the stall") [read].
- **SHOULD-FIX: feedback (`main.gd::_show_heard`).** The client marks only the AI hearing. A `say` the vendor got, or one nobody useful heard, looks no different. The say box's placeholder, "or to the AI near its camera", promises something the AI almost never delivers [read].
- **SHOULD-FIX: a vendor far away.** When the AI doesn't hear, the vendor answers from anywhere. A player at x 11 talks to a vendor that has fled to x 0.8 [read].
- **NIT: the log.** Only the AI's hearing is logged, as an `ask`. A vendor-routed `say` leaves only an optional `line` as telemetry. So a log can't answer "who heard this", which is the question that settled this bug [read].
- **Replay:** replay reads `ask`, never the hearing rule [read]. So a routing fix leaves old logs replaying as they are, including session 1's eight asks that never happened. It also means old logs can't be re-scored under a new rule. The metrics fixture must be rebuilt.

#### Q4. What a root fix must meet (requirements only, not a design)
1. **The intent names who it is for.** `say` carries `to: vendor|ai`, checked at stage 1, with refusal paths. The client sets it by an explicit player choice (what they face or select), never by distance.
2. **Each listener has its own range**, in data (a new `hear_range_m` for the vendor in `npc.yaml`). No `nearer` rule, and nothing depends on where the other listener stands.
3. **The camera's placement is checked against the window**, by a test that fails if they drift apart.
4. **Every `say` logs one record** of who it was addressed to, who heard it and whether it was answered. The log version goes up, with a migration from the current format.
5. **The client shows the result of every `say`:** heard by the vendor, heard by the AI, or out of earshot.
6. **The AI's reply is told its decision**, whether it will act or not.

Tests that would prove it:
- A sweep over the floor: every standable point in front of the window (x 3.6–5.2) within range, with `to: ai`, gives an ask. Repeat with the vendor at the stall, fleeing and dousing.
- `to: vendor` from beyond its range gives "nobody heard", logged and shown.
- A server session that *walks* to the window with `move` intents, says "spray the stall", gets the ask and the spray, and whose replay MATCHES.
- A client test that every `say` gets a who-heard display.
- Prove each test by planting the current nearer-listener rule back in and watching it go red.

Scratch scripts: `/private/tmp/claude-501/s/493356579761/scratchpad/sweep.py`, `/private/tmp/claude-501/s/493356579761/scratchpad/s2.py`, `/private/tmp/claude-501/s/493356579761/scratchpad/fix.py`.

**Not reviewed:** session 1's own log isn't in this worktree. The only log under `spikes/slice2/sessions/` is a different session, `20261217T143753.jsonl`, with no `say` in it. I worked from the replay findings in the brief.
