# Wire integrity lens: slice week 4 (`phase1/slice-week4` at 12d3159)

The most serious finding is SHOULD-FIX 1. A log made under the old Overdrive rule is still called `slice-log-2`, so the reader accepts it. When replayed on HEAD it gives a mismatch warning with a garbled message, and nothing in it says why the replay differs. I reproduced this; details below. I found no BLOCKERs.

**Ran:** `.venv/bin/pytest spikes/slice/tests -q -p no:cacheprovider`: 180 passed in 16.84 s. I also built a copy of the committed `session_slice-log-2.jsonl` with the digest it had before 0e0febb, which stands in for any log recorded under the old rule, and ran `python -m slice_server metrics` on it (scratch: `<scratchpad>/review-wire/old_rule.jsonl`).

## Findings

### SHOULD-FIX 1: `spikes/slice/slice_server/metrics.py::report` and `::_check_meta`: a log from before the rule change replays to a mismatch that doesn't say why, worded "the session cleanly"
**Status: open.**

**Defect.** 0e0febb changes what a logged `move` with `overdrive: true, effort: 0` does. Before, it was free. Now it adds heat and counts as Overdrive. The log stays `slice-log-2`. That follows the stated policy in `slice_server/__init__.py`: a changed rule shows up as a replay mismatch. The commit message documents the fixture rebuild and says session 1 replays only on `a147467` or earlier. So the rebuild was deliberate and recorded.

The problem is the log itself. Its meta records the layout, cadence and data, but no code revision and no rules version. A reader therefore cannot tell "recorded under an older rule" apart from "this run isn't deterministic".

Measured: with the old-rule digest, `metrics` prints
`WARNING: replay does NOT match (the session cleanly); the replayed numbers describe some other run`.
- The text is broken because `ended` is `"cleanly"` and is pasted into "the session {ended}".
- The numbers printed below it are computed under the new rule.

**Failure scenario.** Someone runs `metrics` on session 1 (`20261124T102756.jsonl`) at HEAD, for the verdict or for step 5b. Its 38 standing intents with Shift held now count as Overdrive seconds and add heat. The tool prints a mismatch that reads as nondeterminism, plus Overdrive-per-minute and trip numbers that session 1 never had. The only record of the right revision is in a commit message and in `playtests.md`.

**Proposed fix (unverified).**
- Record the code revision, or a slice rules version bumped with each rule change, in `log_meta`.
- Have `report` say "recorded on X, replaying on Y" when the two differ.
- Word the clean-end case properly.

### SHOULD-FIX 2: `spikes/slice/slice_server/server.py::_drop` / `::_accept`: connects and disconnects are not logged, so per-minute numbers include time after the client left
**Status: open.**

**Defect.** `_drop` only prints. The log has no record of a client connecting or disconnecting. `session_metrics` takes `play_minutes` from the last tick and counts puddle time, burnouts and per-minute rates over the whole log.

**Failure scenario.** Session 4: the client closed, and the server ran on for about 2.1 min. `session4.md` says the log "doesn't say where one ends", and that 125 s of puddle time and all 3 burnouts come after the last input. The verdict's "Session 4, to last input" column was therefore cut by hand, with no tool path that reproduces it. Two more problems follow:
- "Last input" is the wrong cut. A player standing still sends nothing new after `RESEND_S`; actually the client does resend every 0.25 s, so standing still would still log intents. That makes "last input" a stand-in for the disconnect, not proof of it.
- If the server had been stopped later still, or never cleanly stopped, the log would be "cut off" (no end record) and the replay would report no digest.

Replay itself is not misled: a late SIGTERM still writes `end` at a tick replay can reach, and session 4 MATCHES. Only the counts are.

**Proposed fix (unverified).**
- Log `{"client": "connected"|"dropped", "why", "tick"}` from `_accept`, `_hello` and `_drop`. Replay already ignores unknown keys in `_parts`.
- Have `session_metrics` report the play time between connect and drop.

### SHOULD-FIX 3: `spikes/slice/slice_server/voice.py::answer` / `server.py::_handle`: every `say` queues an LLM request without limit, ahead of the state barks
**Status: open.**

**Defect.** Each valid `say` calls `_answer` immediately. That submits a job to the single worker; the job is a 2.5 s timeout plus model time. `_pending` has no limit, and `ready()` hands lines back in order. `MAX_SAY` limits length (200 characters), but nothing limits the rate. `playtests.md` says this openly ("Not bounded").

**Failure scenario.** The player sends five quick messages, then kindles the crate. The vendor's `warn` or `flee` line, which is the behaviour most noticed in every session, waits behind five answers: up to about 12 s with the model timing out. It then arrives with a state that is no longer current.

A second problem: each answer's `state` is the state when the question was asked, and it is shown up to seconds later. With no model, every `say` produces a line, a log record and a frame at once. Output is bounded only by `MAX_OUTBOX`; the log isn't bounded at all.

**Proposed fix (unverified).** Either hold at most one answer in flight (merge or refuse later messages until it arrives), or put state barks ahead of answers. Count the merged or refused ones in `line_numbers`.

### NIT 4: `docs/plans/vertical_slice.md` §3.5 and §3.7 describe the old behaviour
**Status: open.**

§3.5 still says "the player's `say` text goes into the next prompt as words" and "each change of the tree's state requests a line". §3.7 lists a line's fields without `reply`. The new behaviour (a `say` gets an answer at once, and a line carries `reply`) is recorded only in `playtests.md` and the code.

**Failure scenario.** Step 5b, or a later reader, takes the plan as the slice's wire and log contract and misses the new reply path and field.

**Proposed fix (unverified).** Change the words in place, so the plan doesn't grow. Alternatively, have §3.5 point to `playtests.md`.

### NIT 5: `spikes/slice/godot/scripts/main.gd::_on_message`: the client ignores `reply`
**Status: open.**

Answers and barks show the same way ("vendor (llm): …"). Only `metrics` and the tests read `reply`, so on the shipped path it is telemetry only. That is acceptable, but the field has no client consumer.

**Failure scenario.** Under SHOULD-FIX 3's queue, the player can't tell a late answer from a reaction to the world.

**Proposed fix (unverified).** Either mark answers differently, for example "vendor → you:", or state in the plan that `reply` is telemetry only.

## What I checked and found clean

- **`reply` from end to end.**
  - `Line.reply` is set from `answer` through both paths: no model (`_fallback(..., reply=True)`) and model (`_speak` → `Line(..., reply=reply)`, plus both fallbacks).
  - `_send_line` puts it in both the wire frame and the `line` log record.
  - `line_numbers` counts it with `line.get("reply") is True`, so old logs without the key count zero. `test_voice_and_budget_numbers_from_the_log` mixes lines with and without the key. `report` prints it.
  - `test_the_vendor_answers_what_the_player_says_without_a_change_of_state` would fail if `reply` were left out of the frame (it reads `m["reply"]`).
- **Answers and replay.** An answer changes no simulation state. A `say` still goes through `_pending` into the logged intents, and replay ignores `line` records. The new server test replays the session and gets MATCH.
- **Log order.** A canned answer's `line` record comes before the same tick's `intents` record. `_parts` collects intents by tick, so the order is harmless.
- **Prompt.** `_prompt_head` is built before `heard(said)`, so the current words aren't repeated in the history. `facts(self._last_npc_event)` works with the default `{"state": "idle"}`, and every state key exists in `facts`.
- **The client feeds nothing back to the world.**
  - The core-rate trend, steam, puddle label, player echo and pitch are drawn only.
  - Drag yaw shares `_orbit_deg` with Q/E. It turns input into a move direction, which is an intent the server validates, not a computed value fed back.
  - Pitch never leaves the client.
  - `_on_say` cuts to 200 characters to match `MAX_SAY`. The server checks again, strips, refuses empty or over-long text, and sends an error reply.
- **Overdrive change.** `sim.overdrive_on` and the heat step now read the same held flag the strike reads, so the HUD's `overdrive`, the heat and the metrics agree. The new tests cover standing with Shift held and releasing it.
- **Old fixture.** `session_slice-log-1.jsonl` is still committed and refused by name.
- **Code without a caller.** All new code is reached on the shipped path:
  - `Voice.answer` from `Server._handle`
  - `_prompt_head` from `answer` and `_prompt`
  - `replies` from `report`
  - the client helpers from `_on_message`, `_show_vitals` and `_make_puddle`
