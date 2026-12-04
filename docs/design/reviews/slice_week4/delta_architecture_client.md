# Delta round: Architecture, and Client and rendering (`phase1/slice-week4`, `8576387..9ab36e4`)

**What I ran:**
- `git diff 8576387 9ab36e4`, and `git diff 6e105cc 9ab36e4 -- src spikes`, which is empty.
- The slice suite: `pytest -p no:cacheprovider spikes/slice/tests --no-cov --durations=8`. 195 passed in 5.63 s. Every server test took under 0.13 s; the slowest tests are voice tests at 0.5 s, which this branch didn't change.
- `scripts/lint_standards.py`: PASS.
- Godot 4.7.2 headless on a scratch copy of `spikes/slice/godot`, with HOME and XDG pointed into scratch. `--import`, then `--check-only` on `main.gd`, `net.gd` and `voxels.gd`: all clean.
  - To prove the check can fail, I made `var boiling` untyped. Godot failed with "has no static type (Warning treated as error)" plus a supertype error, and I restored the copy.
- Maxim citations, read with `git show 22195a68:`.
- I did not rerun coverage.

## Round-1 statuses (read from the tree)

| Finding | Status | Basis |
|---|---|---|
| Arch S1 (row 5b credits the owner) | fixed | The row now separates the owner's idea ("an idea, not a ruling", which matches `session4.md`) from the note's recommendations ("not ruled", with acquisition flagged as a Phase 3 question). |
| Arch S2 (the vendor changed, not stated) | fixed | The verdict's departures say the vendor changed after session 2 and that the verdict praises the answering one. See N-6 below on the §3.5 reference. |
| Arch S3 (third wall-clock test, B47) | fixed | `Server` takes a `clock` and `run(start_after_auth=)`. The hello deadline runs on `FakeClock`. `conftest.py::_no_real_pacing` refuses a real-paced `Server`. Measured: every server test under 0.13 s. B47's record, row 10 and the verdict agree. |
| Arch S4 (stale coverage claim) | fixed | The claim names `6e105cc`. `src` and `spikes` are unchanged from there to `9ab36e4` (empty diff). Not rerun by me. |
| Arch S5 (records missing) | fixed as process | Lesson 46, O112 and B47 were written before this round, and the generated indexes pass lint. **Lesson 46's content has a defect, though: see S-1.** |
| Arch S6 (findings had no owner) | fixed | The four findings are in row 5b, with its design session as owner and trigger. The fifth (log the client leaving) was folded by Wire S2. |
| Arch N7 (frozen-type cost) | fixed | Now says "appended with a default stays non-breaking and needs only review". Maxim `docs/agents/persistence-config.md:85` at `22195a68` says the same ("non-breaking but still review-gated"). The cited `sem.py:107-116` stops one line before the docstring's older "Do NOT add fields … without a breaking-change plan". Maxim's policy page supersedes that line, so I'm not filing it. |
| Arch N8 (inference shown as fact) | fixed | Now marked as "The author infers". |
| Arch N9 (missed nearest plan) | fixed | `sense_tool_registry.md:142` is cited, and its text matches at `22195a68`. |
| Arch N10 (behind main) | fixed | main merged at `8576387`. |
| Arch N11 (drag comment wrong) | fixed | The comment now says the orbit sets WASD's direction and reaches the server only as a move's `dir`. That is true. |
| Arch N12 (`MAX_SAY` copy) | deferred | Author's NIT call. Trigger: the slice's wire moves into `simcore.protocol` (`welcome` carries the limit). |
| Arch N13 (replay sha) | fixed | The verdict names `6e105cc`, and no slice or `src` change follows it. |
| Arch N14 (unbounded answer queue) | fixed | Owner ruling: one answer in flight (`Voice._answering`), and `said` is counted in metrics. |
| Arch N15 (stale facts) | fixed | `Server._answer` overrides `player_core_c` with `sim.heat.core_c`. |
| Client S1 (steam guesses physics) | fixed | `view.client_state` sends `heat_debt.boiling_w`, which shares `_evaporated_kg_s` with `step` at the same `dt=sim.tick_s`, so nothing is restated. Steam is `in_puddle and boiling`, and `STEAM_C_S` is gone. Overdrive held in the water now draws steam. |
| Client N1 (tick from a constant) | fixed | `_tick_s` comes from `welcome.tick_s`. The interpolation and the rate both use it. |
| Client N2 (optimistic echo, restated limits) | deferred | Same trigger as Arch N12. |
| Client N3 (stale cues after disconnect) | fixed, with a residual (N-3) | `_show_disconnected` resets the rate, stops the steam and marks the vitals stale. It runs once, on the status edge, so it adds no per-frame cost. |
| Client N4 (smoothing comment) | fixed | The time constant is −0.1/ln 0.7 = 0.28 s. "About 0.3 s" is right. |

## New findings

### S-1 SHOULD-FIX: `docs/lessons/46-an-npc-s-words-must-come-from-what-its-body-did-and-can-do.md` misstates what the vendor's prompt carried

**Defect.**
- The lesson says the 35 lines were all made "on a prompt that carried the state's name and the last event it saw, never its actions' results or its charges".
- The prompt words come from `voice.py::facts`, which at `b9dcd03` (the code session 4 ran on) said:
  - `"doused": "you just put out the fire on the {target}"`, an action's result;
  - `"warn": "the {target} is burning and you can't put it out"`, a statement of what the body can't do.
- In session 4 the vendor was in `warn` 11 times. Its invented lines ("Trying hoses but crate won't go out", "tried water, oil, nothing works") read as the model elaborating "you can't put it out" into failed attempts. That is not the same as being told nothing about its abilities.

**Why it matters.** The lesson is a record and the evidence base for a Phase 3 question to Maxim (CLAUDE.md, "Push back on Maxim"). As written:
- It diagnoses the failure as missing information.
- It prescribes "hand it the affordance list and each action's outcome".
- The evidence instead shows that an inability stated without its cause ("no charges left"), and without what the body actually did, invites invented effort.

**Failure scenario.** Step 5b, or a Maxim proposal, cites lesson 46. Someone builds the fix as "add affordances and outcomes to the prompt". The warn-state wording, which already gave the model "can't" and produced the narration, is never examined, and the same failure comes back.

**Scope.** `session4.md` ("The prompt carries the state's name and what the vendor last saw, not what its body did or can still do") predates the folds and makes the same claim. The lesson, which is new in this fold, repeats it.

**Fix (unverified).** State what the prompt did carry, quoting the `warn` and `doused` wording. Narrow the consequence to: narration built from executed events, and inabilities stated with their cause.

### N-1 NIT: `spikes/slice/slice_server/__main__.py::serve` changed play's behaviour beyond B47's fix, and no test exercises the new default

**Defect.**
- `start_after_auth=True` is now `serve`'s default, so a playtest's world waits for the hello. That is a gameplay and telemetry change.
- The fold table says only "can start after the hello". Plan §3.7 doesn't say it either.
- Every `serve` test passes `start_after_auth=False` (`test_metrics.py:125,245,254`; `test_server.py:267,275`). The shipped default is covered only through `Server.run(..., start_after_auth=True)` called directly.
- The defaults also disagree: `Server.run` defaults to False, `serve` to True.

**Failure scenario.** A later change breaks `serve`'s pass-through of `start_after_auth`, for example by dropping the keyword. The mini's playtest then starts the world before the player joins again, and no test goes red.

### N-2 NIT: `spikes/slice/slice_server/voice.py::Voice.merged` has no caller on the shipped path

**Defect.** It is counted, then read only by `test_voice.py:263,276`. Neither the server, the log nor `metrics` reads it. The `said` count in metrics already gives the same information from intents.

**Failure scenario.** A reader takes `merged` for telemetry that reaches the session log, and it never does.

**Fix.** Log it or drop it.

### N-3 NIT: `spikes/slice/godot/scripts/main.gd::_show_disconnected` leaves the puddle label and the trend text up

**Defect.** `_puddle_label.visible` isn't cleared. The vitals text keeps its last "v cooling 1.1 C/s" under the new "(no longer updating)" line, because `_core_rate = 0` is never redrawn. The stale marker is in words, so it isn't colour alone.

**Failure scenario.** The server drops the client while the player is hot outside the water. The 3-D "standing water cools you" label stays up indefinitely.

### N-4 NIT: the new steam path has never been seen in a drawn frame, and the step it waits for has no date

**Defect.** `6e105cc`'s message says "the next playtest checks it". The verdict is written, though, and no playtest is scheduled. Steam now also shows at a mild 45 C, at `boil_c`, well below `warn_c` 70 C.
- With Overdrive held in the water, the server's evaporation itself switches around 45 C. Using `body.yaml`: about +1,088 W net below `boil_c` and −268 W above it, so boiling is off about one tick in five.
- The steam is therefore paused for 100 ms at a time. That is faithful to the server, but nobody has looked at it.

**Failure scenario.** Slice 2 or step 10 inherits a cue whose look under the new condition no one has checked.

**Fix (unverified).** Name a trigger (slice 2's first playtest), or take a `--capture` frame with the body in the puddle.

### N-5 NIT: `main.gd::_show_vitals` now requires `heat["boiling_w"]`, with `WIRE_VERSION` still `slice-0`

**Defect.** A client at this commit, paired with a server from before `6e105cc`, passes the hello's version check. It then hits a missing-key error on every state. The spike ships both halves together, so the risk is low.

**Trigger.** Same as Arch N12: the wire moves to `simcore.protocol`, where the version rules apply.

### N-6 NIT: scope against the brief

**Defect.**
- The brief allows `vertical_slice.md` for "state only". The fold rewrote §3.5's "How it speaks" and "Talking to it" and §3.7's telemetry list, which are mechanism text, not state. This was done for Wire N4 and is dated, but it is not a state edit.
- The verdict still says "the plan (§3.5) had words reach only its next state line". §3.5 now says the opposite, so a reader must spot the "(from 2026-11-24, after session 2)" dating to reconcile the two.
- O112 and the row 5b edit are outside the brief's list too. Both are owner-ruled, so they are not findings.

### N-7 NIT: `action_bar_dive.md` cites `fire_model.md:230-231` for "kindle takes its power from the held item"

**Defect.** Line 230 is the `### 5.4 Acts` heading, and "applies a held item's flame" is on line 232. The citation is still one line off.

## Checked and clean

- **Restated contracts:**
  - `RULES_VERSION` has one owner (`slice_server/__init__.py`).
  - `boiling_w` reuses the step's own evaporation function at the step's `dt`.
  - `FAST_S` is test-local. One literal `0.001` remains at `test_server.py:175`, which is trivial.
  - `conftest.py`'s guard is a narrow test-side check, not a band-aid. B47 stays open for the general scan, and `SPIKE_HOST` does still exempt `spikes/specgen1b/serve.py`, as the record says.
- **Records:**
  - Lesson 46's Maxim citations (`executor.py:47-52`, the alias map; `sense_tool_registry.md:142`) match `22195a68`. I did not verify Rao et al.
  - O112's quote matches `playtests.md:88`, and its claims are true.
  - Roadmap rows 5b and 10 are true and attributed correctly.
  - The generated indexes pass `lint_standards`.
- **Budgets (`wc -w`):** verdict 1,000 of 1,000; plan 2,400 of 2,500; `review.md` 703; `playtests.md` 2,860; `action_bar_dive.md` 1,027. No existing design document grew.
- **Client:**
  - Fully typed, and warnings as errors pass, as shown above.
  - "vendor -> you" is text in the event log.
  - No per-frame allocation was added.
  - The engine-choice whys are intact (`_unhandled_input`; `CPUParticles3D` unchanged and still built once).
  - Nothing the client computes feeds back into the world.
