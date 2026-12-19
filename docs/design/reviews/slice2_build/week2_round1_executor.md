# Slice 2 build, week 2 round 1: Executor

Reader: Executor lens (`docs/code_review.md`). Diff: `git diff origin/main..HEAD` at 1aec19c (the stall, the window,
the cut-away camera; week 2's AI, tank, data center, the server's `ask`, the AI's voice, `LINE_STATES`, the HUD).

Method: two exports of HEAD (`git archive HEAD`) under `<scratchpad>/review-executor/`, run with the worktree's
`.venv/bin/python -m pytest`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`. Baseline: `spikes/slice2/tests` and
`spikes/slice/tests`, 888 passed, 2 skipped; with `MAXIM_OVERDRIVE_ALL_TIERS=1`, `spikes/slice2/tests` 524 passed.
Probes were throwaway test files in the export, deleted after. Each mutation was one exact string replacement,
`spikes/slice2/tests` run under `MAXIM_OVERDRIVE_ALL_TIERS=1`, then restored (the export was diffed clean against the
second one afterwards). Branch coverage of `slice2_server` from the fast tier was read too. Nothing in the worktree was
edited except this file.

**Counts: 1 BLOCKER, 4 SHOULD-FIX, 6 NIT.**

## Findings

### EX1 BLOCKER: `spikes/slice2/slice2_server/server.py::_hear` with `sim.py::ai_hears`: a player at the vendor's stall talks to the AI, and the vendor never hears them

`_hear` sends words to the AI whenever the player's chest is within `hear_range_m` (3 m) of the camera at
(5.6, 3.5, 2.6), and to the vendor only otherwise. The vendor stands at (4.6, 3.0) and the stall's counter at x 3.8 to
4.4. Measured on the export, `Sim(config.load())` with the body moved:

| body (x, y) | `ai_hears()` |
|---|---|
| (4.6, 2.2), in front of the vendor | True |
| (4.0, 1.6), beside the stall | True |
| (6.0, 1.0), mid-alley | True |
| (3.0, 1.5), (2.8, 1.5), (4.6, 0.8) | False |

The camera sits 1.64 m from the vendor itself, so the 3 m sphere covers the whole stall front. On origin/main every
`say` reached the vendor; on this branch, a player who walks up to the vendor and asks it anything gets the AI's
answer, costs the AI a talk and an exposure, and the vendor gets nothing (no `answer`, nor `heard` for later prompts).
That is slice 1's working talk lost on the shipped path, silently; the plan's §3.4 says "near its camera reaches it,
as near the vendor reaches the vendor", which reads as both. No test can see it:
`test_words_away_from_the_camera_reach_the_vendor_and_not_the_ai` stands the player at spawn, far from both. Mutation
M8 (`<=` to `<` in `ai_hears`) also stays green, so the range's edge is untested.

Fix is a design choice for the author (a smaller range or a camera moved away from the stall, nearest-speaker routing,
or both speakers hearing), with a test that stands the player at the vendor. Unverified.

### EX2 SHOULD-FIX: `spikes/slice2/slice2_server/server.py::_hear`: an AI whose rack is down still answers, at no cost

`DataCenter.hear` says "a rack that's down can't answer" and charges nothing when tripped, but `_hear` asks the AI's
voice for an answer regardless. Probe: player near the camera, `sim.dc.rack.tripped_s = 100`, one `say`:
the client received `npc_line` `{"speaker": "ai", "text": "Monitoring.", "state": "idle", "reply": true}` with
`sim.dc.exposure == 0`. (It also answered in state `idle`, since `ai_state` only becomes `down` at the next tick's
`think`; with a model, the prompt says the room is quiet.) So the sim's claim and what the player sees disagree:
a down AI talks for free. The fix is for `_hear` to skip the AI's answer when `sim.dc.rack.tripped` (the request is
still logged and heard, as `hear` does). Unverified.

### EX3 SHOULD-FIX: `spikes/slice2/slice2_server/data_center.py::hear` and `intents.py::Ask`: every word is charged a reply, whether or not one is spoken; spam trips the rack

`Ask`'s docstring: "It always gets a reply, which costs the AI a talk". With a model, `Voice.answer` returns `None`
and generates nothing while an answer is in flight (`voice.py::answer`), but the sim charges `talk_heat_j` and one
exposure for every `ask`. So a player who says three things in two seconds costs the AI three replies and hears one.
Worse, nothing bounds `say`s per tick: probe `sim.step([Ask(None)] * 450)` took the rack from 40.0 C to 85.0 C and
tripped it (exposure 450) in one tick. A client (untrusted) can disable the AI by chatting in a burst, which also
sets the verdict's exposure figure. Either charge only replies the voice actually gives (which is server-side and
wall-clock dependent, so it would break replay: not that), or bound asks per tick or per cooldown in the sim and say
so in the docstring. Unverified.

### EX4 SHOULD-FIX: `spikes/slice2/slice2_server/sim.py::_ai_step` (`threat`), `fire.py::critical_flux_w_m2`, `flux_on`: the stall's threat is untested on the shipped path

Mutations, each green on the full slice 2 suite under `ALL_TIERS` (524 passed):
- M4: `threat = 0.0` in `_ai_step`;
- M6: `critical_flux_w_m2` returning `losses` without `/ p.emissivity`.

So the input that makes `spray_dumpster` worth anything (`ai.py` docstring: "the dumpster threatens the stall by its
radiation") can be deleted and every test passes, including the committed log's replay (its AI never sprays the
dumpster). `test_slice2_stall.py` computes `q_c` itself rather than calling `critical_flux_w_m2`, so the two copies of
the closed form can drift. A test that calls `fire.critical_flux_w_m2("stall")` against the stall test's `q_c`, and
one that `_ai_step` hands `decide` a non-zero threat with the dumpster burning (a `Perception` spy, or the score in
the `ai` event), would close both. Unverified.

### EX5 SHOULD-FIX: `spikes/slice2/slice2_server/server.py::_ask_for_lines` (the `"ai"` branch): the AI's state-change lines never run under a test

Fast-tier branch coverage of `server.py` misses lines 192 to 194, the whole `elif event["what"] == "ai"` branch; the
AI server tests run three ticks, inside the 5 s cooldown, so the AI never changes state. Mutations M18 (`!= "idle"`
to `True`, so every return to idle asks for a line) and M16 (`ai_facts` dropping its exposure clause) stay green.
M5 (removing `if d.state == before: return []` in `_ai_step`, so an `ai` event every tick) stays green too: with it,
a 120 s wet trip would request 1,200 "down" lines from the voice. Needed: one server test that drives the AI into an
act (as `test_the_ais_spray_goes_to_the_fire...` does on the sim) and asserts one `ai` line with `reply: false`, none
for `idle`, and the event count. Unverified.

### EX6 NIT: `spikes/slice2/slice2_server/ai.py::decide` (`if not scored`) and `test_nothing_to_score_is_idle`: a dead branch and a test that can't fail on it

`scores` always holds `fan_on` or `fan_off`, so `scored` is never empty and line 119 is uncovered.
`test_nothing_to_score_is_idle` takes the threshold path instead (`fan_off` scores -0.1), so deleting the branch
leaves it green. Delete the branch or rename the test to what it checks.

### EX7 NIT: `spikes/slice2/slice2_server/data_center.py::hear`: a second remark wipes the first request

`hear(None)` replaces a fresh request with none. Probe: `hear("spray_stall")` then `hear(None)` leaves
`request is None`. A player who shouts "spray the stall!" then "hurry!" within the cooldown cancels their own ask;
with the shipped values an unprompted `spray_stall` scores 0.1 (probe, under the 0.2 threshold), so the stall then
burns. If intended, say so in the docstring; otherwise keep the last non-None request while fresh.

### EX8 NIT: `spikes/slice2/slice2_server/data_center.py::think`: the cooldown is 5.2 s, not 5 s

`since_act_s` is read before this tick's `dt` is added, and accumulates `0.1` by float addition. Probe: 52 ticks from
one act to the next eligible one, and 52 ticks to the first act of a session (it starts at 0.0, so the AI is blind
for its first 5.2 s; that may be intended, but it isn't said). Count ticks as an integer, or say "at least".

### EX9 NIT: `spikes/slice2/slice2_server/ai.py::scores`: whether a bare request tips a zero-worth act sits on float rounding

A request on an act worth nothing scores `0.0 - 0.1 + 0.3 = 0.19999999999999998`, so `<= act_threshold` (0.2) holds
idle by one ulp. Change any value by its last bit and a bare request is obeyed. If "a request alone never moves it"
is intended, write it as a margin in the table, not an equality.

### EX10 NIT: `spikes/slice2/slice2_server/ai.py::request_from`: substring matches

Probes: "spray the dumpster, not the stall" gives `spray_stall` (stall checked first); "don't spray the stall" gives
`spray_stall`; any word containing "fan" ("fantastic", "infant") with " on" anywhere gives `fan_on`, ahead of any
spray. Gamey and logged, so not a defect of replay, but the playtest will read these as the AI's choices. Word
boundaries (`re.search(r"\bfan\b", ...)`) would cover the worst.

### EX11 NIT: `spikes/slice2/slice2_server/intents.py::parse` (`ask`) and `view.py::client_state`: an unrun refusal and a constant-able key

`intents.py` line 113 (an `ask` whose `act` is outside `REQUESTS`) never runs: the log reader is a trust boundary,
and every rejection path is to be tested; add a row to `test_every_malformed_intent_is_refused_with_a_code`. And M14
(`"exposure": 0` hard-coded in `client_state`) stays green, because the room-readers test only sees exposure 0.

## Same-tick ordering and the douse

- The AI thinks before the room steps (`Sim.step`: `_vendor_step`, `_ai_step`, then `fire.step`, `_ventilate`):
  moving `_ai_step` after `_after_fire` (M1) turns `test_the_committed_session_log_still_replays` and the room
  readers' "thinks before the room steps" check red. Held.
- `_douse_by`: the AI's douse charges no vendor charge (M3 red, the AI server test). If the vendor and the AI both
  douse one fuel in one tick, `setdefault` gives it to the vendor (which runs first), the AI's tank is still spent, and
  `ai_doused` stays 0 while `ai_acts` counts the spray. Rare and only telemetry; noted, not a finding.
- `spray_room` is out of reach with the shipped values (best 0.1 against 0.2), which
  `test_the_room_head_is_out_of_reach_with_the_shipped_values` states and dates for week 3. True on the export.

## Mutations

| # | Plant | Result |
|---|---|---|
| M1 | `_ai_step` after the fire and `_after_fire` | RED (fixture replay, room readers) |
| M2 | digest drops the request | RED (fixture replay only) |
| M3 | the AI's douse charges the vendor | RED (AI server test) |
| M4 | stall threat 0 | **GREEN** (EX4) |
| M5 | an `ai` event every tick | **GREEN** (EX5) |
| M6 | critical flux without `/ emissivity` | **GREEN** (EX4) |
| M7 | `hear` doesn't reset the request's age | RED (fixture replay) |
| M8 | `ai_hears` strict `<` | **GREEN** (EX1) |
| M9 | the AI sees nothing burning | RED |
| M10, M11 | metrics drop `ai_acts`, `ai_doused` | RED (fixture replay) |
| M12 | digest drops `since_act_s` | RED (fixture replay only) |
| M13 | the room head doesn't cool the room | RED |
| M14 | `exposure` hard-coded 0 in the state | **GREEN** (EX11) |
| M15 | the request never ages | RED (fixture replay) |
| M16 | `ai_facts` drops exposure | **GREEN** (EX5) |
| M17 | the AI never answers | RED |
| M18 | an AI line for `idle` too | **GREEN** (EX5) |

M2 and M12 go red only because the committed log's end digest moves, not because a test checks that `numbers()` is
complete: a field added to `DataCenter` and left out of `numbers()` would stay green until a playtest log diverged.
Checked and held: `Ask` from a client is refused before the queue (`test_a_client_cannot_send_the_servers_ask`), the
log reader holds each speaker to its states (six cases), the tank's closed form (Hypothesis, exact to 1e-9), the
stall's ignition band, the window's glass and ray, and B68's copy check.
