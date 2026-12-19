# Slice 2 session 1: Maxim's side of who speech is for

One of the three parallel reviews of session 1 (2026-12-17) that `playtests.md` and O199 cite: a subagent's report,
kept as it was returned, with only paths outside the repository rewritten. It read Maxim's `origin/main` at
`fb34a4b0d` and the installed pymaxim 1.3.5; the search terms are listed in its finding 2. It did not read
`embodiment/percepts.py`; an ask to Maxim built on it checks that module first (fix pass review, BF2).

### Direct answer: no Maxim wiring bug, but it can't be tested yet, and Phase 4 would bring the same failure back

There is no bug in how Maxim is wired in, because nothing was wired in that session. `spikes/slice2/` imports nothing from `maxim`: a grep of `spikes/` finds only `maxim_overdrive` imports. The failure comes from Overdrive's own scripted rule in `spikes/slice2/slice2_server/hearing.py:22-27`. `ai_hears` returns true only when `to_camera <= hear_range_m and to_camera < to_vendor`, and otherwise the words go to the vendor. The AI side gives the player no sign that it heard nothing. The plan stated this rule on purpose (`docs/plans/slice2.md` §3.4: "where both are in reach, the nearer hears"). Standing under the camera means standing beside the stall, so the rule worked as written.

The deeper problem is real, though, and it is a design gap rather than a wiring bug. Neither Maxim nor Overdrive's design has anything that decides **who is being addressed** from perception. If Phase 4 is built from the current documents, the world will still pick the recipient with a rule, and the agent will take whatever arrives on a speech channel as meant for it.

### Findings

**1. Maxim's "addressed" means which channel the words came in on, not who they were meant for.**
- At fb34a4b0d, `src/maxim/runtime/loop_perception.py:630` has `ADDRESSED_SOURCES = {"cli","voice","speech","transcript"}`. At `:633-638`, `_addresses()` returns true when the observation's `source` is in that set or has no source at all. Its docstring says it is "read from the source".
- `src/maxim/agents/perception_agent.py:285-321` (`publish_arrival(..., addressed: bool)`, #1928) treats addressed words as typed input, which gets a salience boost, the wake word and memory. Other words are kept as observed narrative content.
- So whoever builds the percept decides whether the agent was addressed. Maxim never infers it.
- The installed pymaxim 1.3.5 already has `ADDRESSED_SOURCES` (`.venv/.../maxim/runtime/loop_perception.py:303`).
- What this means for Overdrive: if the bridge sends the player's words to an NPC with source `speech`, that NPC treats them as spoken to it, whatever it can see of the speaker.

**2. Maxim has no addressee, joint attention or turn-taking model in `src/`.**
- Searched at fb34a4b0d for: addressee, addressed, speaker, listener, utterance, speech, audition, auditory, hearing, sound, attention, salience, gaze, joint attention, turn-taking, conversation, dialogue.
- `addressee`, `audition`, `turn_taking` and `joint attention` have no hits in `src/`.
- Sound exists only as direction-of-arrival orienting for a robot head: `src/maxim/embodiment/audio_localization.py` (for example `:568-571`, "You hear a sound … to your left"), plus an escalation gate at `:626`.
- The SOUND/"speech" percept is listed as a stub: `src/maxim/agents/modality.py:36-38`, "(stub — future audio pipeline)".
- `AffordanceSchema.speech_param` (`src/maxim/embodiment/sem.py:133-137`, #1261) covers the agent's own speaking only.
- Plans:
  - Turn-taking is settled by push-to-talk in `docs/plans/reachy_dm_app.md:96` and `docs/plans/maxim_ui.md:60`.
  - "Joint attention" appears only as a framing that was dropped, in `docs/plans/archive/roy_5_encoder_alignment_disambiguator.md:173,284`.
  - `docs/plans/overdrive_refactor_candidates.md:349-381` (C5, floor-holding) covers when to reply, not who is being spoken to.
- What this means for Overdrive: Maxim offers nothing a game NPC could use today to decide from perception that the words were for the AI and not for it.

**3. Overdrive's design defers the listener side and never names who picks the recipient.**
- `docs/design/npcs_and_sem.md` §5.2 (`:517-535`): `speak` is a logged world input, and "replay must reproduce who heard what". Another NPC "hears it through a B-13 sound channel (Phase 4, with sound)".
- `docs/design/boundaries.md` §4.4 (`:229-242`), B-13: "a percept is a reduction of registered physical channels, evaluated at the perceiver's position and receptor". The perceiver half lands "with the first NPC body (Phase 4)".
- `docs/design/sem_stimuli.md:59` (`sound_event` per ear, a later row) and `:192`: `StimulusEvent` "v1 has no producer; a gate holds `events` empty until sound lands".
- `docs/roadmap.md:146`: Phase 2 sound is "a propagation field feeding Maxim's audio localization".
- B-13 is the right principle. Every NPC within physical range would hear the words, so no geometric rule picks a single recipient.
- But that only moves the problem. Each NPC still gets a speech percept, and per finding 1 Maxim would treat each one as addressed to it. Overdrive's design has no step that sorts "heard" from "addressed to me" (gaze, facing, name, distance). The design and its open questions never ask that question.
- I found no OD-C or OD-A item about addressee or audition. The roadmap's speech rows are guest-text gates (`docs/roadmap.md:433`) and "a dialogue screen and turn order" (`:445`).
- The roadmap's Phase 4 line "A dialogue screen and turn order" (`:445`) suggests a UI that picks the recipient, which is the slice's approach again with a menu instead of distance.

**4. The silent failure is Overdrive's to fix, in any phase.**
- Phase 4 as written does not stop speech being captured by the nearest listener with no feedback. The slice took the `say` without telling the player who heard it.
- Nothing in §5.2 requires the player to be shown who heard, or that no one did.
- Lesson 76 (`docs/lessons/76-...md`) covers logging what was heard as input, not showing the player.

**5. No Maxim agent has ever run for Overdrive, so there are no agent logs to read.**
- Only `src/simcore/adapters/sem/bridge.py:32,37` imports maxim in `src/`.
- The tests that import it (`tests/test_act_validation.py:461,764,852,926` and `tests/test_sem_compat.py:95,109`) build Entities and tool or registry objects. None starts an agent loop or an LLM.
- Maxim's run-log locations: `<data_home>/last_runs.json` (`src/maxim/utils/last_run.py:4,49-55`) and `sim_reports/` and `agents/` under the data home (`src/maxim/utils/paths.py:260-261`), with `<home>/.maxim` as the default.
- On this machine `<home>/.maxim` holds only Maxim's own runs: agents named `console_agent`, `npc_guard`, `scout`, `test_*` and others, with the latest `sim_reports` from 2026-12-01.
- `find -iname '*overdrive*'` and `grep -rli "overdrive|maxim prime"` over `agents/`, `sim_reports/` and `orchestrator/` found nothing.
- The only Overdrive gameplay logs are the scripted slice JSONL files (`spikes/slice/playtest_logs/`, `spikes/slice2/tests/fixtures/`).
- I ran nothing.

### Candidate items (not drafted)

**For Maxim** (searched; the terms are listed in finding 2):
- An addressee inference: "is this utterance for me?", from the speaker's gaze or facing, a vocative or name, proximity, and who holds the turn. It would replace the channel-only `_addresses` for embodied agents with several possible recipients. Ask it first as a question to #1928's `addressed=` owner and to C5's floor-holding plan, since both sit at that seam.
- The SOUND/"speech" percept producer, which is a stub today (`modality.py:36-38`), carrying the speaker and direction (`entity_source` and `spatial_source` are already in `SensoryTag`).

**For Overdrive:**
- A design rule that the world delivers speech physically to every NPC in range, and that recipients are never chosen geometrically or by menu.
- A rule that the player always sees who heard each line, or that no one did.
- A Phase 3 row that links the B-13 sound channel to Maxim's addressee gap.
- A slice 2 fix for week 3: show who heard each `say`, and make the AI reachable by moving the camera or the stall, or by a rule based on facing.

The installed pymaxim is 1.3.5. Every Maxim citation is at fb34a4b0d.
