# Slice 2 build, week 2, round 1: Architecture

Reviewer: Architecture lens (`docs/code_review.md`), independent reader. Diff: `git diff origin/main..HEAD` on
`phase1/slice2` at `1aec19c` (six commits: the O136 plan fold, the stall as a fuel object, the window and cut-away,
the merge of #157, week 2's AI, and the AI's import check). Read: CLAUDE.md, the charter, `docs/plans/slice2.md`,
`docs/plans/next_steps/slice2.md`, B68's row, and every changed module under `spikes/slice2/slice2_server/` and the
two changed files under `spikes/slice/slice_server/`. Measurements were run in a `git archive HEAD` export with
`PYTHONDONTWRITEBYTECODE=1`; nothing in the worktree was touched except this file.

**Summary:** 1 BLOCKER, 4 SHOULD-FIX, 5 NIT. Nothing under `src/` changed (`git diff --stat origin/main..HEAD -- src/`
is empty). The Sim / DataCenter / ai.py split is the right shape and the "line never becomes an act" property holds
structurally. The blocker is the routing of the player's words: the AI's hearing sphere covers the vendor's stall, so
the vendor goes mute where the player talks to it. B68's scope change is sound for `server.py` and unsound for
`config.py`, and the row's text overstates what is held.

## What holds

- **Sim / DataCenter / ai.py.** `Sim` keeps the cells, bodies, fire and the engine tick; `DataCenter` holds the lumped
  nodes (air, rack, tank) and the AI's state; `ai.py` is a pure function of a frozen `Perception`, values and params,
  with no IO and no imports from the package. `DataCenter` is constructed from `SliceConfig` alone and is never handed
  `Sim`, the world or the engine, so it has no reference through which to write cells. The one act that changes cells
  (the alley head) returns a target to `Sim._ai_step`, which asks `Fire.douse`, whose commit becomes an `Extinguish`
  record through `Simulation.step` and the applier, like the vendor's. That is the right direction of flow.
- **A line never becomes an act.** The AI's lines come from `Voice`, which the server owns; `_send_line` writes them
  to the client and the log only, and nothing reads them back. The only words-to-act path is the *player's* words,
  mapped by a fixed keyword table (`ai.request_from`) into a closed set and logged as an `ask` record, and a request
  only adds `heed` to an already-offered act's score (`ai.scores`). `test_the_ais_line_never_becomes_an_act` drives a
  model reply that names acts and holds the tank and fan unchanged. The design holds the rule by construction, not by
  a filter.
- **Replay.** The `ask` is logged beside the words, so a redacted log replays the same; `DataCenter.numbers` feeds
  every later-tick-relevant number into `Sim.digest`; `LOG_VERSION` and `RULES_VERSION` both bump with reasons.
- **The welcome / snapshot.** `view.py` and `_welcome` only add display fields (`see_through`, `room_box`,
  `ai_camera`, `tank_full`, `ai_state`, `exposure`); the client draws the room panel from them and computes nothing
  that feeds back.
- **Size.** Size tripwires bind `src/` and `scripts/` only; the spike is outside them. For the record, `sim.py` is 388
  lines and shrank in this diff as room state moved to `DataCenter`; no function is near 40 code lines.

## BLOCKER

### A1. The AI's hearing covers the vendor's stall, so near the stall the vendor never answers

`spikes/slice2/slice2_server/server.py::Server._hear`, `spikes/slice2/slice2_server/sim.py::Sim.ai_hears`,
`spikes/slice2/data/ai.yaml::mind.hear_range_m`

`_hear` routes the player's words exclusively: if `sim.ai_hears()` the AI gets them (and an `ask`), else the vendor
answers. The camera is at (5.6, 3.5, 2.6) with a 3.0 m range; the vendor stands at (4.6, 3.0). Measured in the export
with the shipped data (chest at feet + 1.0 m):

| player at (x, y) | distance to camera, m | `ai_hears()` |
|---|---|---|
| (4.6, 2.4), in front of the vendor | 1.91 | True |
| (4.6, 2.0) | 2.17 | True |
| (4.0, 2.0) | 2.50 | True |
| (4.6, 1.2), the alley's far side | 2.78 | True |
| (5.6, 2.0) | 1.92 | True |
| (3.6, 1.6) | 3.01 | False |
| (2.6, 2.2) | 3.48 | False |

Failure scenario: the player walks up to the vendor (slice 1's highlight, the thing H2 asks about) and says "how's
business?". The AI answers, the AI's exposure rises by one and its rack takes `talk_heat_j`; the vendor says nothing.
Anywhere within about 2.8 m of the stall on the alley's width, this repeats. The plan says the opposite (§3.4: "`say`
near its camera reaches it, *as near the vendor reaches the vendor*"), so the shipped path breaks the plan's
contract, and the playtest would measure a vendor the player can't talk to. The tests miss it because
`test_words_away_from_the_camera_reach_the_vendor_and_not_the_ai` stands the player at the spawn (0.6, 2.0), far from
both.

The root cause is architectural, not a tuning number: who hears is a world rule (distances in metres) decided in the
server with an exclusive `if/else` that is stated nowhere in the plan. Shrinking `hear_range_m` would hide it for the
current layout and break again the next time the camera or stall moves. The rule needs an owner: the plan (§3.4) says
who hears what (both, each in its own range; or the nearer; or the one faced), and one function applies it. Proposed
direction (unverified): a test that puts the player beside the vendor and asserts the vendor answers, red now; then
the routing the plan states.

## SHOULD-FIX

### A2. B68's scope change: sound for `server.py`, not for `config.py`; the row overstates what is held

`docs/standards_backlog/B68-the-slices-copied-log-reader-has-no-equality-check.md`,
`spikes/slice2/tests/test_slice2_copies.py`

The row now says `server.py` and `config.py` are left out because "they write and configure each slice's own
session, and slice 1's are no longer run, so a fix to slice 2's can't leave a committed log unread", and that "the
readers stay one". For `server.py` that is true: it writes logs and slice 1's is not run. For `config.py` it is false.
`logbook.read` calls `config.parse(meta.get("data"))` (logbook.py line 140) on every log it reads, so slice 1's
`config.parse` *is* the reader of the committed playtest logs' `data` header, with the bounds delta 3 added there as a
guard against a hostile log. The same holds for `intents.parse`, which `logbook` imports to read every intent and
which the row never listed. Both pairs now differ legitimately (slice 2 adds `ai.yaml`, the tank, `ask`), and they
diverged in their shared helpers too: this branch factored `_lines` out of slice 2's `parse_npc` and left slice 1's
inline, and `config.py`'s rename-folded diff grew from 36 lines (the row, 2026-12-14) to 114 today.

Failure scenario: a reviewer finds a bound in `_bounded` or `_top` that lets a hostile `data` header through; the fix
lands in slice 2's `config.py`; `test_slice2_copies.py` stays green; slice 1's reader of the committed logs stays open,
which is exactly the failure B68 was filed for (D5-SF3). Moving `LINE_STATES` into `config.py` to keep `logbook.py`
byte-equal is a reasonable way to isolate the one legitimate difference, but it means the equality check now holds the
reader's outer shell while its two input parsers sit in unchecked files.

Fix (unverified): either hold the shared helpers of `config.py` and `intents.py` equal function by function (an AST
comparison over the names both define, which passes for the helpers that haven't diverged and names `_lines` as the
one to fold back), or record honestly in the row that the check covers `logbook.py` and `redact.py` only, that the
data and intent parsers are open, and give it a trigger. "The readers stay one" should go either way.

### A3. Whether the AI can answer has two owners, and they disagree

`spikes/slice2/slice2_server/data_center.py::DataCenter.hear`, `spikes/slice2/slice2_server/server.py::Server._hear`

`DataCenter.hear` says "a rack that's down can't answer" and charges no talk when tripped. `Server._hear` asks the AI's
voice to answer regardless, in state `down` (whose canned lines are "..." and "Rack offline. Restarting."), and sends
the line. So the sim models a silent AI and the client shows a talking one that costs nothing. Failure scenario: the
room head has just wetted the rack (`wet_trip_s`); the player says "spray the stall"; the AI's speaker replies, exposure
stays put, and the telemetry the verdict reads (lines vs exposure) disagrees with itself. The server also decides at
message arrival from `dc.ai_state`, a tick before `hear` runs. Fix (unverified): one owner, the sim, decides whether
the AI replies (e.g. the `ai_heard` event carries `answered`), and the server's voice speaks only when it did.

### A4. One douse, two accounting rules, with a silent fallback

`spikes/slice2/slice2_server/sim.py::Sim._after_fire`, `spikes/slice2/slice2_server/data_center.py::DataCenter._carry_out`

The vendor pays for a douse when the fire commits it (`charges -= 1` on the `doused` event); the AI pays when it
decides (`tank.spend` in `_carry_out`, before the fire's step). Attribution is `asked.get(region, "vendor")` with
`setdefault`, so the first asker wins and an unattributed douse is silently the vendor's. Failure scenario: in one
tick the vendor decides to douse the stall and the AI, heeding the player's fresh "spray the stall", picks
`spray_stall`. The fire commits one douse; the event says `by: vendor`; the vendor's charge is spent; the AI's tank is
spent too, on nothing, and no record says the AI sprayed. The verdict's telemetry then misreports the AI's one
irreversible act. The `"vendor"` default is the charter's "handler that quietly returns a fallback": an unattributed
`doused` is a bug and should raise. Fix (unverified): charge both at the same point (the fire's commit, which knows
whether the douse happened), carry every asker on the event, and refuse an unattributed one.

### A5. `parse` admits a server-only intent from the client; the refusal is a call-site check

`spikes/slice2/slice2_server/intents.py::parse`, `spikes/slice2/slice2_server/server.py::Server._handle`

`Ask` is in the `Intent` union and `parse` accepts `{"type": "ask", ...}` from any caller, because the log reader needs
it. The client is kept out only by `isinstance(intent, Ask)` in `_handle` after parsing. That is the "fix repeated at
each call site" shape CLAUDE.md calls a band-aid, on a trust boundary: any second client-input path that calls `parse`
(a test harness, a future transport) admits a client-made request the AI heeds, which the plan says only the server
makes (S2-3). Today the one path is guarded and tested (`test_a_client_cannot_send_the_servers_ask`). Fix
(unverified): push it into the signature, e.g. `parse(raw, *, logged: bool)` as a required keyword (or two entry
points), so the client path cannot produce an `Ask` at all.

## NIT

- **N1.** `spikes/slice2/slice2_server/data_center.py::DataCenter._cost` and `_carry_out` write `rack.core_c` and
  `rack.tripped_s` directly; the rack's rules (heat in, trip) live in `rack.py`, as `heat_debt.add_heat` does for the
  body. Add the two operations to `rack.py`. `tank.spend`'s `False` is also discarded in `_carry_out`; it can't occur on
  the shipped path because `scores` offers sprays only with a full tank, but an ignored result there should assert.
- **N2.** `spikes/slice2/slice2_server/data_center.py::DataCenter` holds two concerns: the room's plant (air, rack,
  intake, `ventilate`) and the AI's mind state (`ai_state`, `since_act_s`, `request`, `request_age_s`, `exposure`,
  `think`, `hear`). At 111 lines it is fine for a spike; if it grows, the mind's state is the seam.
- **N3.** `spikes/slice2/tests/test_slice2_ai.py::test_the_ai_and_its_room_cannot_reach_the_world_but_through_sim`
  checks direct imports only; `data_center.py` imports `alley`, which imports `simcore.core.scene`. The real guarantee
  is that `DataCenter` is never handed `Sim` or the world (A-holds above); the test's name and the commit's
  "acts only through the applier" claim more than an import scan shows. Also: the fan and the room head change the
  room node directly, not through the applier; that is right (the room is not cells), but the plan's §5 sentence
  "the AI's acts change the world only through the applier" should say "the cells", or the test should name the
  scope.
- **N4.** `spikes/slice2/slice2_server/ai.py` hard-codes fuel names (`"stall"`, `"dumpster"` in `scores`,
  `removeprefix("spray_")` in `DataCenter`) and `Sim._ai_step` reads `fuels.get("stall")`; nothing ties them to
  `fuel.yaml`'s object names. A rename makes the AI silently never offer those acts. A config check that the AI's
  targets are fuel objects would fail loudly. `request_from` (a keyword lexicon) also gives `ai.py`, documented as
  "decides, and nothing else", a second reason to change.
- **N5.** `spikes/slice2/slice2_server/voice.py` module docstring still says "The vendor's voice"; it now serves both
  speakers. `LINE_STATES` is a log-format vocabulary placed in `config.py` (the tunables reader), chosen so the
  equality check can skip it (see A2).
