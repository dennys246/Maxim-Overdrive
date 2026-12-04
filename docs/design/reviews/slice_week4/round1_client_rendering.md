# Client and rendering lens: slice week 4 (`phase1/slice-week4` at 12d3159)

Scope: `git diff origin/main...HEAD -- spikes/slice/godot/` (only `scripts/main.gd` changed). To check the client's assumptions I also read the server side it draws from: `slice_server/view.py`, `heat_debt.py`, `data/body.yaml`, `intents.py` and `server.py::_welcome`.

## Findings

### SHOULD-FIX 1: `spikes/slice/godot/scripts/main.gd::_show_cooling`
**Defect.** The steam cue guesses at server physics the client is never told about. Steam shows when `in_puddle and _core_rate < STEAM_C_S` (-0.5 C/s). On the server (`heat_debt.step`), the puddle does not cool the core directly. It refills coolant (`puddle_refill_kg_s` 0.01). The coolant then evaporates at up to `evap_max_kg_s` 0.0006 × `latent_j_kg` 2.26e6 = 1356 W, which is about 0.9 C/s at 1500 J/K, and only while `core_c > boil_c` (45 C). So the "water is cooling you" event is evaporation, but the client infers it from the net core rate. These cases come apart:
- **Overdrive held in the water.** This branch makes Overdrive on while held, moving or not (`sim.py`, 0e0febb). At core 80 C with air at 20 C: +1200 W, −270 W convected, −1356 W evaporated. Net −426 W, about −0.28 C/s. The water is working at its maximum, yet steam never shows. The HUD reads "v cooling 0.3 C/s". A fire's radiant flux makes this worse.
- **Out of the water with coolant left.** Evaporation runs at the same ~0.9 C/s for up to 50 s (0.03 kg / 0.0006 kg/s), and there is no steam. The cue ties the effect to the puddle when the real cause is the coolant.
- **Near the threshold.** The smoothed rate crossing −0.5 makes `emitting` flicker on and off at 10 Hz, because there is no hysteresis.

**Failure scenario.** In a session-4-style run, the player trips, walks into the puddle and keeps Shift held, which is now allowed while standing. No steam appears. The one cue built to teach "the water works" stays dark exactly while the water is doing the most. `STEAM_C_S` also restates a server quantity (the evaporation regime) as a client guess. If `evap_max_kg_s`, `overdrive_w` or `capacity_j_k` is retuned in `body.yaml`, the cue silently drifts away from the physics.

**Fix (unverified).** Have `view.client_state` send the server's own fact, for example `heat.evaporating_w`, or a boolean for evaporation above zero. Drive steam from that. If steam should stay a puddle-only cue, gate it on `in_puddle` and that fact. Then the client compares a value the server sent, with no restated threshold.

### NIT 1: `spikes/slice/godot/scripts/main.gd::_track_core_rate`
**Defect.** The rate divides by `(tick delta) × TICK_S`, and `TICK_S` is a client constant. The server already sends `tick_s` in `welcome` (`server.py::_welcome`) and `time_s` in every state (`view.py`).

**Failure scenario.** If the slice's tick ever changes, every displayed C/s is wrong by the same factor and nothing notices. `Sim.__init__` refusing any tick but 100 000 µs keeps the risk small today. Differencing by tick, not by arrival time, is correct; see "Checked clean" below.

**Fix (unverified).** Divide by the difference in `time_s`, or by `welcome.tick_s`.

### NIT 2: `spikes/slice/godot/scripts/main.gd::_on_say`
**Defect 1: optimistic echo.** The echo runs on send, before the server accepts the line. A line the server refuses still shows over the body as "you: …" and is logged as said. The refusal does reach the event log as an `error` line.

**Defect 2: restated limits.** The literal `200` is commented "the server's MAX_SAY" (`intents.py::MAX_SAY`). The client also trims with Godot's `strip_edges`, which strips control and ASCII whitespace characters. The server checks Python's `str.strip()`, which also strips Unicode whitespace.

**Failure scenario.** A line made only of U+3000 (ideographic space) passes the client's check and is echoed. The server then refuses it as `bad_intent`. If the server's MAX_SAY ever drops below 200, every long line is shown as spoken but refused.

**Fix (unverified).** Echo on the server's acknowledgement, or label the echo as sent rather than said. Take the limit from `welcome`.

### NIT 3: `spikes/slice/godot/scripts/main.gd::_show_cooling` and `_trend`
**Defect.** Cues go stale after a disconnect. `_show_cooling` and `_trend` update only when a state arrives.

**Failure scenario.** The server drops the client, or crashes, while the player stands in the water cooling. Steam keeps emitting forever, and the vitals line keeps showing "v cooling 1.1 C/s". Only the status line says DISCONNECTED. That is the same "the HUD must not keep saying connected" defect that line 163 already fixed for the status text.

**Fix (unverified).** On the change to disconnected, set `_core_rate = 0`, stop the steam and mark the vitals as stale.

### NIT 4: `spikes/slice/godot/scripts/main.gd::RATE_SMOOTHING` (comment)
**Defect.** The comment says weight 0.3 is "about a second of memory at 10 Hz". The exponential smoothing's time constant is −0.1 / ln(0.7) ≈ 0.28 s. It reaches 95% in about 0.84 s.

**Failure scenario.** None at runtime. A later tuner reading "a second" as the time constant would set the weight about 3.5× too high.

## Checked and found clean

- **Typing and warnings.** I copied `spikes/slice/godot` to scratch and ran Godot 4.7.2 headless, with HOME and XDG pointed at scratch, using `--import` and then `--check-only` on `main.gd`, `net.gd` and `voxels.gd`. All three loaded with no errors under the project's every-warning-is-an-error `[debug]` table. To prove the check can fail, I changed `var rate: float =` to `var rate =` in the copy. It failed with "Variable "rate" has no static type. (Warning treated as error.)". I then restored the copy. The new code is fully typed: `event as InputEventMouseMotion` with a null check, and static helpers with typed parameters.
- **Trend differencing.** It uses server ticks, not arrival times or frames. Network jitter, client frame rate and the server's time dilation under load therefore do not distort the rate. Gaps of more than one tick are divided by the real tick gap. A repeated or older tick (`_server_tick <= _core_tick`) skips the update and re-bases the previous sample, so it never divides by zero or by a negative. The first sample only seeds the state, and the trend starts at "= steady". The client has no reconnect path (`SliceNet.open` runs once), so a server restart that resets the tick cannot be reached. If it were, the guard would skip one sample and re-base, with no spike. The weight is applied per sample, not per second, which is fine at 10 Hz.
- **Thresholds from server data.** `hot` uses the server's `warn_c` and `tripped`. `in_puddle` is the server's fact (`view.py`). The coolant bar and core bar use the server's `start_c` and `trip_c`. The only restated values are those in SHOULD-FIX 1 and NITs 1 and 2. `STEADY_C_S` is a pure display choice, not a restated server tunable.
- **Never colour alone.** The puddle label is text, and `no_depth_test` is justified by the wall-occlusion capture. The HUD hint is words. The trend is words plus an arrow glyph (`v`/`^`/`=`) plus a number. Steam is carried by shape and motion: rising billboard puffs that grow and fade, with no emission, so it does not depend on glow. The existing red vitals tint stays additive to the words.
- **Per-frame cost.** No new per-frame allocation or node churn. The puddle label and the steam emitter are built once, inside the `_puddle == null` branch of `_on_state`. `_show_cooling` runs per state (10 Hz) and only sets `visible` and `emitting`. Godot's `CPUParticles3D::set_emitting` returns early when the value is unchanged, so setting `emitting = true` each tick does not restart the emitter (from engine source as I recall it, not run). Steam is 40 particles on CPU, the same pattern as the flames, and its one-line why is in the code. `_style_line_label` cuts duplicated setup. The per-frame `_hud_text` string building predates this branch.
- **Input handling.**
  - The drag uses `_unhandled_input`, so a click on the visible `LineEdit` goes to the GUI first. A drag that starts in the box keeps GUI mouse focus. `Label` HUD nodes default to `MOUSE_FILTER_IGNORE`, so they don't swallow drags.
  - Drag and Q/E add to the same `_orbit_deg` and do not conflict.
  - Pitch is clamped to 10°–80°, so there is no gimbal flip at the pole and no view along the floor.
  - While typing, Q/E/WASD/Space/H/F are skipped by the `_typing` early return. A mouse drag can still orbit, which is harmless because the move sent is zero.
  - `_pressed_once` uses physical keys, so typing "q" in the box does not orbit.
- **Nothing feeds back to the world.** The echo is drawn locally and logged only on the client. Pitch is never sent. The orbit reaches the server only as the camera-relative `dir` of a `move` intent, through the intent path, exactly as Q/E did before. `_core_rate` and the steam and label states are read only by drawing code. The server-side changes in this diff (Overdrive while held, vendor answers) are outside this lens.
- **Engine-choice whys.** The commit or code gives a one-line why for `_unhandled_input`, `CPUParticles3D` for steam, `Label3D` billboards and `no_depth_test`. 

All statuses: open.
