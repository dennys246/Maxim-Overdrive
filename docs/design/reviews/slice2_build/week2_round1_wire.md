# Slice 2 build, week 2, round 1: Wire integrity

Reader: Wire integrity lens (`docs/code_review.md`). Diff: `git diff origin/main..HEAD` on `phase1/slice2` at 1aec19c
(the stall, the window and its panel, the AI, its tank, voice and exposure). I read every producer and consumer
outside the hunks of each contract the diff touches: both slices' `logbook.py`, `redact.py` and `config.py`
(`LINE_STATES`), slice 2's `server.py` (`_handle`, `_hear`, `_say`, `_send_line`, `_ask_for_lines`,
`_deliver_lines`, `_hello`, `_welcome`), `sim.py` (`_take`, `ai_hears`, `_ai_step`, `_after_fire`, `digest`),
`data_center.py`, `voice.py` (`answer`, `_queue`), `metrics.py` (`Observer`, `_parts`, `line_numbers`,
`session_metrics`, `report`), `view.py`, the Godot client (`main.gd`, `net.gd`, `room_panel.gd`, `voxels.gd`), the
README, `docs/plans/slice2.md` §3.4 to §3.7, `docs/plans/playtest_data_note.md` §3, and the tests that read these
records (`test_slice2_ai_server.py`, `test_slice2_redact.py`, `test_slice2_metrics.py`, `test_slice2_copies.py`,
`test_slice2_server.py`, `test_slice2_room_readers.py`). Probes ran in an export of HEAD under `<scratchpad>`, never
in the worktree; the four server, redact, copies and AI-server modules pass there (142 passed).

**Counts: 1 BLOCKER, 4 SHOULD-FIX, 4 NIT.**

## Contracts the diff changes

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets |
|---|---|---|---|
| Welcome `see_through` | none → `Server._welcome` (material ids from `view.SEE_THROUGH`, sorted) | none → `main.gd::_on_welcome` → `SliceVoxels.configure` | `[3]` (glass); every id read with `num_int`. Tested (`test_slice2_server.py:88`) |
| Welcome `room_box` | none → `_welcome` (`alley.DATA_CENTER_X/Y`, `FLOOR_TOP_M`, `WALL_TOP_M`) | none → `main.gd` → `SliceRoomPanel.build` (server metres, converted by `to_godot`) | `[[2,4,0.4],[6,7,4.4]]`; tested |
| Welcome `ai_camera` | none → `_welcome` (`ai.yaml` mind) | none → `main.gd` (`SliceNet.vec3`, label at camera −1 m + the label's own +1.35 m) | `[5.6,3.5,2.6]`; the line hangs 0.35 m above the camera, as the comment says. Tested (`test_slice2_ai_server.py:105`) |
| State `room.tank_full`, `ai_state`, `exposure` | none → `view.client_state` (from `sim.dc`) | none → `main.gd::_on_state` (HUD line) | bool, a state from `ai.STATES`, int; types tested (`test_slice2_room_readers.py:45`). Plan §3.5's "exposure shown on the HUD" holds |
| State `room.*` (existing keys) | `sim.room_c`, `sim.intake_c()`, `sim.fan_on`, `sim.rack` → `sim.dc.*` | `main.gd`, `room_panel.show_room` (new), `metrics.Observer` | Same values; `Sim.plumes`, `Sim.intake_c` and `Sim.room_c` are gone, and a grep finds no reader left |
| `npc_line.speaker` | none → `Server._send_line(line, speaker)` ("vendor" or "ai") | `main.gd` (`get("speaker","vendor")`, AI label), both slices' `logbook._check_line` (`OPTIONAL_LINE`, `LINE_STATES`), `redact._redacted`, `metrics.line_numbers` | Godot routes the label; the reader holds each speaker to its states (tested, `test_slice2_ai_server.py:119`); the redactor blanks every line's text whatever its speaker (probed, below); metrics ignore it (SF3) |
| `npc_line.state` vocabulary | `NPC_STATES` → `NPC_STATES` ∪ `ai.STATES` by speaker | the readers above | An AI line in the vendor's states is refused and the reverse; tested |
| Intent `ask` | none → `Server._hear` (server-made, logged after its `say` in the same intents record) | `intents.parse` (client and log), `Server._handle` (refuses it from a client), `Sim._take` → `DataCenter.hear`, `metrics.Observer` (`ai_heard` event), `redact` (copies it) | Refusal tested (`test_a_client_cannot_send_the_servers_ask`). Replay reads the act, never the words (probed). B1, SF1, SF2 below |
| Events `ai`, `ai_heard`, `doused.by == "ai"` | none → `Sim._ai_step`, `Sim._take`, `Sim._after_fire` | `Server._tick` (to the client), `_ask_for_lines`, `metrics.Observer`, `main.gd` (`event` logged as JSON) | Every field JSON-safe (scores finite); the client only logs them |
| `WIRE_VERSION` slice2-1 → slice2-2 | `__init__.py`, all five data files, `net.gd::VERSION` | `_hello` (refuses another version), `config._top` | A slice2-1 client gets `bad_hello`; the HTTP refusal now names the version from the constant |
| `LOG_VERSION` slice2-log-4 → 5, `RULES_VERSION` → 5 | `__init__.py`, `log_meta` | `logbook._check_meta`, metrics' `OLD_FIXTURES` (log-4 kept and refused by name), `_why_not`, README | Bumped; README updated. N3 on the in-branch reuse |
| `ai.yaml` (new data file) | `data/ai.yaml` at slice2-2 | `config.parse_ai` via `FILES`, the logged `meta.data` | Logged with the session, so a replay runs the AI's tuning as played |
| Slice 1 `LINE_STATES`, `OPTIONAL_LINE` | slice 1's reader gains a key no slice-1 writer writes | slice 1's `logbook`, `redact`, its committed playtest logs | Its logs still read (they carry no `speaker`); N4 |

The contracts' owner: the wire's fields and the log's records are owned by the code (`wire.py`, `logbook.py`,
`server.py`) and their version-history comments in `__init__.py`, as slice 1's are; plan §3.7 names telemetry's scope
only. No second statement of the new fields was added to a design document.

## Findings

### B1 BLOCKER: next to its stall the vendor can no longer be talked to; every word goes to the AI

`spikes/slice2/slice2_server/server.py::Server._hear`, `sim.py::Sim.ai_hears`. Before: every `say` reached the vendor's
voice. After: a `say` whose speaker's chest is within `hear_range_m` (3 m) of the camera at (5.6, 3.5, 2.6) goes to the
AI only, and the vendor's voice never hears it. The vendor stands at its stall, (4.6, 3.0), 1.1 m horizontally from the
camera. Probed in the export with the shipped data:

| Body at (x, y) | Distance to the vendor | `ai_hears()` |
|---|---|---|
| (3.6, 2.5) | 1.12 m | True |
| (4.6, 2.0) | 1.00 m | True |
| (4.1, 1.5) | 1.58 m | True |
| (3.0, 1.0) | 2.56 m | False |
| (1.5, 2.0) | 3.26 m | False |

Failure scenario: in a week-3 playtest the player walks to the noodle stall and says "what's cooking?"; the AI
answers ("Monitoring.") and the vendor says nothing, every time, anywhere within about 2.75 m of the camera's foot,
which covers the stall and the whole span of the window. Plan §3.4 says "`say` near its camera reaches it, as near
the vendor reaches the vendor", and §3.6 keeps a vendor that "answers what it is told". The rule the code implements is
"near the camera, else the vendor (from anywhere)", which inverts it at the one place a player talks to the vendor.
The only test of the vendor branch (`test_slice2_ai_server.py:72`) puts the player far from both. It matters to the
wire too: an `ask` is logged and charged (talk heat, exposure) for words meant for the vendor, so the AI's exposure
and its requests in a playtest log carry the player's chatter with the vendor.

Fix (unverified): route by a rule that names both listeners, for example the nearer of the two within each one's
range (the vendor's range would be a new tunable in `npc.yaml`), or move the camera so the ranges don't overlap; then
a test with the player beside the vendor at its stall. Which rule is a design choice for the author and, since it
changes who hears the player, the plan's §3.4 line.

### SF1 SHOULD-FIX: an `ask` charges the AI a talk it may never give; a tripped AI talks free

`server.py::Server._hear`, `data_center.py::DataCenter.hear`, `intents.py::Ask` (docstring). The server logs the `ask`
unconditionally; the simulation charges `talk_heat_j` and one exposure for it unless the rack is tripped; the reply is
made separately by `Voice.answer`, which returns no line and queues nothing while an answer is in flight (the
model-backed, shipped path: `voice.py:115`). Two mismatches follow:

1. With the model on, a second sentence inside one answer's generation (about 0.4 to 2.5 s) is charged a talk and an
   exposure, and no reply is ever spoken. `Ask`'s docstring says "It always gets a reply, which costs the AI a talk",
   which is false there; plan §3.5 counts talk as an act because it is heard.
2. While the rack is tripped the AI is not charged, but the server still answers. `DataCenter.hear` says "a rack that's
   down can't answer". Probed in the export: with the rack tripped, a `say` near the camera produced an AI reply on
   the wire (`speaker: "ai"`, canned) while `exposure` stayed 0. A tripped AI that keeps speaking also undercuts
   O136's conflict (the room head trips the AI's hand).

Failure scenario: the verdict's exposure count (metrics `ai_exposure`) disagrees with what the player heard, in both
directions, and the log can't say which asks were answered. Fix (unverified): make one place decide whether the AI
answers (the server knows both the voice's state and, through `sim.dc.rack.tripped`, the rack's), log that decision
in the `ask` (for example `"answered": bool`, which the log reader and `parse` then require), and charge only an
answered ask; a down AI either stays silent or is charged. That is a log format change: bump `LOG_VERSION` with it.

### SF2 SHOULD-FIX: the redaction of an `ask` is unstated and untested; the committed fixture's `ask` is one the server never makes

`redact.py` (module docstring), `tests/test_slice2_redact.py`, `tests/test_slice2_metrics.py::_build_fixture` and its
tick-1300 comment, `docs/plans/playtest_data_note.md` §3.

- What the redactor does is right for replay: it blanks the `say` and every line's text (an AI line's too) and keeps
  the `ask`'s act, so the digest is unchanged. Verified in the export: a 40-tick log with `say` + `ask` at tick 5 and an
  AI line (text naming the player) replays MATCHES before and after redaction, `session_metrics` agree except the file
  name, the name is gone from the copy, and `spray_dumpster` stays.
- But no committed test exercises it: `_spoken_log` takes the fixture's first 100 ticks, and the fixture's only `ask`
  is at tick 1300, so `test_a_redacted_log_replays_and_measures_as_its_original` never sees an `ask` or an AI line.
  Deleting the `ask` branch of `Sim._take` or blanking asks in the redactor would leave the redact tests green.
- The docstring still says "Two texts can hold a person's words: a `say` intent's text, and a vendor line's text" and
  "Neither text reaches the simulation's digest". Both stay literally true, but a value derived from the words (the
  request, one of six) now enters the digest and is kept in the public copy. O139/O140 made the player's words private;
  whether their mapped request counts is not stated anywhere. It cannot be blanked without breaking replay, so it is a
  ruling to record, not a code fix.
- The fixture's tick-1300 `ask` is commented "the say the client sent and the ask the server made of it", but replaying
  the fixture to tick 1300 puts the body at (2.79, 1.52), where `ai_hears()` is False: the server would have sent
  those words to the vendor and logged no `ask`. The golden holds a record the shipped path can't write.

Fix (unverified): extend the redact test's spoken log with an `ask` and an `ai` line inside its ticks (the probe above
is the pattern) and check the act survives; name the `ask` and AI lines in `redact.py`'s docstring with the ruling it
rests on; move the fixture's player into hearing before tick 1300 (or say the record is synthetic).

### SF3 SHOULD-FIX: the voice numbers now blend two voices

`metrics.py::line_numbers`, `session_metrics["voice"]`, `report`. Before: every line was the vendor's, so "LLM fallback
rate and p95 latency" (`vertical_slice.md` line 198, the bar slice 2 inherits) described the vendor's voice. After:
`parts.lines` holds both speakers' lines and `line_numbers` pools them. The two voices have separate queues and
separate in-flight answers (`Voice` per speaker), so their latencies differ in kind, and a canned AI line on a busy
model is counted beside the vendor's. Failure scenario: the week-3 verdict reports one p95 and one fallback rate that
describe neither the vendor nor the AI; a slow AI hides behind a fast vendor. `replies` also counts both, which is still
right against `said` only because each `say` gets at most one reply. Fix (unverified): split `line_numbers` by
`line.get("speaker", "vendor")` and report each; the metrics test reads a log with lines of both speakers.

### SF4 SHOULD-FIX (folded into SF2's fixture point if preferred): no committed log carries a line with a speaker

`tests/fixtures/session_slice2-log-5.jsonl`. "Wire and save formats: a round trip plus committed golden fixtures"
(CLAUDE.md). The log-5 fixture has no `line` record at all, so the new `speaker` field and the AI's states in a line
reach the reader only through synthetic tests. The server tests write real logs with AI lines
(`test_slice2_ai_server.py`) but don't commit one. Failure scenario: a later change to how `_send_line` writes the
speaker (say, omitting it for the vendor) passes every test while older logs and newer readers drift. Fix (unverified):
let `_build_fixture` write one vendor line and one AI line, as the server does, so the golden holds the format.

### N1 NIT: `redact.py`'s and `Ask`'s docstrings

Covered in SF1 and SF2; listed so the fold table tracks the text separately from the code. `DataCenter.hear`'s
"a rack that's down can't answer" is the same claim from the other side.

### N2 NIT: README's controls don't mention the AI

`spikes/slice2/README.md` step 4 says "Enter to talk to the vendor"; the client's placeholder now says "to the vendor,
or to the AI near its camera". After B1 is decided, say which listener hears where.

### N3 NIT: `slice2-log-5`, `slice2-rules-5` and `slice2-2` each named two layouts inside the branch

At 0736d42 (the stall) `LOG_VERSION` was already `slice2-log-5` with no `ai.yaml`; at 4beb0ee the same name requires
it. Likewise `slice2-2` arrived at a969b81 with `see_through`/`room_box` and gained `ai_camera`, the speaker and three
room keys at 4beb0ee. `git branch -r --contains a969b81` is empty, so none of those commits was published, and the
history comment's "none published between them" is true. A local session recorded at 0736d42 or a969b81 would be
refused by `config.parse` (no `ai` file) rather than by its version's name. Harmless unless such a log is kept; say so
in the hand-off if any capture run wrote one under `sessions/`.

### N4 NIT: slice 1's reader now accepts `speaker`, which slice 1 never writes

`spikes/slice/slice_server/logbook.py::OPTIONAL_LINE`, `config.py::LINE_STATES`. Required by B68's equality check
(the copies are held equal), and `LINE_STATES = {"vendor": NPC_STATES}` keeps it narrow: a slice-1 log with
`"speaker": "vendor"` would now pass, one with `"ai"` would not. No committed slice-1 log is affected. The redactor's
"fails closed: only what `logbook.read` accepts" widens by that one key in slice 1; acceptable, noted so it is a
decision rather than drift.

## Checks that came back clean

- Every new welcome and state field has a writer on the shipped path and a reader in the Godot client; no field is
  written and never read, and no client read lacks a writer.
- `Sim.room_c`, `Sim.fan_on`, `Sim.rack`, `Sim.intake_c()` and `Sim.plumes` were removed; no reader in `spikes/`,
  `tests/` or the client still names them.
- `Ask` from a client is refused with `bad_intent` and changes nothing (not appended to `_pending`); an `ask` in a log
  is parsed by the same `intents.parse`, so the log reader and the replay accept exactly the closed set and `null`.
- The log reader's speaker check fails closed: an unknown or non-string speaker is refused before `LINE_STATES` is
  indexed.
- The redactor blanks an AI line's `text` and `why_canned` exactly as a vendor line's (the path doesn't branch on
  speaker); a redacted log with an `ask` and an AI line replays MATCHES and measures identically (probe in SF2).
- Version bumps: the wire (new welcome and state keys), the log (new data file, new intent, new line key) and the
  rules (stall, glass, AI) are each bumped, the slice2-log-4 fixture is kept and refused by name, and the README names
  log-5.
- The `ai` events carry only finite numbers, so `encode` never meets a NaN or an infinity.
