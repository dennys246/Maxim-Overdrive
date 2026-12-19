# Slice 2 build, week 2 round 1: Determinism and replay

Reader: Determinism and replay lens (`docs/code_review.md`). Diff: `git diff origin/main..HEAD` at `1aec19c`, read
in `spikes/slice2/slice2_server/` (`sim`, `data_center`, `ai`, `tank`, `server`, `metrics`, `redact`, `logbook`,
`intents`) and the committed log `spikes/slice2/tests/fixtures/session_slice2-log-5.jsonl`. Experiments ran in an
export of `1aec19c` (`git archive`) under the session scratchpad, with the worktree's interpreter and
`PYTHONDONTWRITEBYTECODE=1`; the worktree was not touched. The machine's load average was 80 to 150 during the runs.

Counts: BLOCKER 1, SHOULD-FIX 2, NIT 2.

## What was run

| Probe | Result |
|---|---|
| Full replay of the committed log, events printed per tick | MATCH; `intake_max_c` 207.35; exposure 3 (fan_off, the talk, the spray); stall lights at 1283, the AI sprays it at 1300, it relights at 1955; no rack trip |
| `sim.ai_hears()` just before tick 1300 of that replay | **False**: chest at (2.79, 1.52, 1.4), camera at (5.6, 3.5, 2.6), 3.64 m against `hear_range_m` 3.0 |
| The same log with its `ask` removed (the `say` kept) | MISMATCH; the AI never sprays, the stall burns on, one douse (the vendor's) |
| A 60-tick log built with a `say` + `ask` (fan_off), a `say` + `ask` (null) and an AI `npc_line` with latency 3.7 s, then redacted with `redact_log` | original and redacted both MATCH; `ai_heard` 2 and exposure 2 in both; words and the line's text blanked, the `ask` acts kept |
| That log with its `fan_off` ask stripped | MISMATCH (so replay reads the ask, and only the ask) |
| 300 ticks with an `Ask` at 50 and two fires, under `PYTHONHASHSEED` 1, 2 and 3 | one digest, three times |
| `DataCenter.numbers` with the tank, exposure, `since_act_s`, `request_age_s` and `request` removed, slice 2's suite without the slow tier | 522 passed, 2 skipped (WD2) |

## Findings

### WD1 BLOCKER: the committed log holds an `ask` the server would never write

`spikes/slice2/tests/test_slice2_metrics.py::_script`, `::_build_fixture`, and the committed
`session_slice2-log-5.jsonl`.

The script's tick 1300 is `[say "spray the stall!", ask spray_stall]`, and the comment calls it "the say the client
sent and the ask the server made of it". The server makes an `ask` only when `Sim.ai_hears()` holds when the words
arrive (`server.py::Server._hear`). At tick 1300 of this very session the player stands 3.64 m from the camera, over
its 3.0 m hearing range (measured above): the shipped server would route those words to the vendor and log no `ask`.
`_build_fixture` copies the hand-written `ask` into the log without asking `ai_hears` or `request_from`, and the reader
cannot tell (by design, replay never recomputes the hearing; see "Checked").

Every new assertion in `test_the_committed_session_log_still_replays` rests on that record: `ai_acts` with
`spray_stall: 1`, `(ai_heard, ai_doused) == (1, 1)` and `douses == 2`. Without it the AI never sprays (measured: the
same log minus the `ask` replays to one douse and no spray). So the committed golden presents, as a session log, a
session the shipped path cannot produce, and the test's message "sprays the stall when asked" is measured off the
shipped path (CLAUDE.md, "A fix ships with a caller": a claim about what works is measured on the shipped path).
The replay itself is honest; the log's provenance isn't.

Failure scenario: a later change breaks hearing (the range, the chest height, the camera's place in `ai.yaml`) so the
player can never be heard from anywhere the slice's script goes. The fixture keeps passing, because its `ask` was never
the server's decision, and a playtest is the first place anyone learns the AI is deaf.

Fix (unverified): make the fixture's `ask` come from the server's own decision. Move `Server._hear`'s choice into one
function both call (for example `hearing(sim, words) -> Ask | None`: `Ask(request_from(words))` when `sim.ai_hears()`,
else None), have `_build_fixture` log only `say`s in the script and append what that function returns, and script the
player to walk within 3 m of the camera before 1300. Rebuild the log under a bumped fixture comment; `LOG_VERSION`
need not move, since the layout is unchanged. Then assert in the build that each scripted `say` the test counts on was
heard.

### WD2 SHOULD-FIX: nothing holds `DataCenter.numbers` complete

`spikes/slice2/slice2_server/data_center.py::DataCenter.numbers`, `sim.py::Sim.digest`.

Today `numbers()` covers every field `DataCenter.__init__` sets but `_config` and `plumes` (WD3), and each of them is
read by a later tick: `request` and `request_age_s` decide `heed`, `since_act_s` the cooldown, `tank.full` and
`spent_on` which acts exist, `exposure` is reported. So the digest is complete now (read, and the ask-stripped probe
moves it). Nothing keeps it so. `test_slice2_sim_room.py` holds the room, fan and rack in the digest; no test holds
the tank, the request, its age, `since_act_s`, exposure or `ai_state`. The only thing that would notice one of them
dropped is the slow fixture's recorded digest, and its comment tells the next author to rebuild the log when it goes
red, which turns the loss into a new golden.

Plant: removed the tank, exposure, `since_act_s`, `request_age_s` and `request` from `numbers()` in an export and ran
`spikes/slice2/tests` without the slow tier. Result: **522 passed, 2 skipped**: no test noticed that five of the AI's state variables left
the digest. (The slow fixture replay was not run on the plant; its recorded digest would differ, see above.)

Failure scenario: a refactor drops `request_age_s` from `numbers()` (or adds a field, such as a second tank head's
state, and forgets it). Two runs whose requests age differently share a digest until the difference shows elsewhere;
replay reports MATCH on a diverged session, which is the one thing the digest exists to prevent.

Fix (unverified): one test that, for every attribute in `vars(DataCenter(...))` (and of its `rack` and `tank`),
perturbs it on a fresh `Sim` and asserts the digest moves, with an explicit, short list of attributes exempt and why
(`_config`, constant). An attribute added later fails the test until it is digested or listed, so the classification
is forced at the moment the state appears.

### WD3 NIT: `DataCenter.plumes` is state outside the digest that nothing reads

`data_center.py::DataCenter.ventilate` stores `self.plumes` every tick; nothing reads it (grep of `spikes/slice2`)
and `numbers()` leaves it out. It is harmless today because `ventilate` overwrites it before any use. It is a trap for
WD2's rule: the first reader (a view, a sensor) makes it state a later tick depends on, outside the digest. Fix: drop
the attribute (`plumes` is a local in `ventilate`), or digest it.

### WD4 SHOULD-FIX: the `ask` path's replay and redaction are not held on a log

`spikes/slice2/tests/test_slice2_redact.py::_spoken_log`, `test_slice2_ai_server.py::_session`.

`intents.py` and `ai.request_from` promise that a redacted log replays the same because replay reads the `ask`, never
the words. That is true at `1aec19c` (probe above: original and redacted both MATCH; stripping the `ask` breaks it).
But the tests that would hold it don't reach it. `_spoken_log` is the committed log's first 100 ticks plus a `say` with
no `ask`, so the redaction tests never see an `ask` or an AI line. The AI server tests make real `ask` records, but
`_near_the_camera` moves `sim.body` by hand before the session, so their logs could not replay and none is replayed.
The committed log's `ask` is at tick 1300, past `_short_session`'s window, and its full replay is in the slow tier.

Failure scenario: someone "simplifies" replay to rebuild requests from the `say` text with `request_from`. The
committed log still MATCHes (its words are there), every redaction test passes (no `ask` in their window), and every
redacted playtest log of slice 2 replays as something else: words blanked to `x`s ask for nothing.

Fix (verified as a probe, not as a test): add a `say` plus its `ask` (and one null `ask`) and an AI `npc_line` to
`_spoken_log`'s window, and assert the redacted log's `replay_matches`, its `ai_heard` count and that the `ask`'s act
survives redaction. The probe above is that test's body; it passes on `1aec19c`, and goes red with the `ask` stripped.
A server session that walks the player to the camera through `move` intents, then replays its own log with
`check_replay`, would hold the live half too.

### WD5 NIT: stale comments beside the fixture

`test_slice2_metrics.py`: `FIXTURE_TICKS`'s comment stops mid-sentence ("the plume peaks"); the slow test's comment
still says "the rack's trip at its end is the fixture's point", where the test now asserts `rack_trips == 0`. The
"207 C at its peak" note is right (207.35 measured).

## Checked, no finding

- **Words and hearing never recomputed in replay.** `request_from` and `ai_hears` are called only from
  `server.py::Server._hear` (grep); replay goes `logbook.read` → `metrics._parts` → `parse` → `Sim.step`, and
  `Sim._take` turns an `Ask` into `DataCenter.hear` and a `Say` into nothing. The decision is taken between ticks on
  the state after the last one, appended to `_pending` behind its `say`, and logged with the tick's intents before
  `Sim.step` runs, in arrival order. A client's own `ask` is refused before it reaches `_pending` (tested).
- **Wall-clock latency can't reach the simulation.** A voice's line goes to the client and to a `line` record only
  (`_send_line`); `_parts` collects lines apart from intents, and the probe's 3.7 s line left the digest alone. The
  voice is handed strings (`ai_facts`, `facts`, the state's name), never the `Sim`. Pacing and the hello deadline use
  the injected clock and touch no simulation state; the tick in which a `say` lands is chosen by arrival time, and that
  tick is what the log records. The scan in `tests/test_determinism.py` lists the slice's server, `__main__` and voice
  as its host side and checks the rest.
- **Lines, stats and client records are telemetry.** Neither `_parts` nor `Sim` reads them; `crashed` keeps its
  tick's intents for replay to reach the crash, as before.
- **A redacted log replays the same,** at `1aec19c` (probe); WD4 is about holding it.
- **Ordering and floats.** `DataCenter.think` sorts the fires it sees; `ai.decide` picks over the `ACTS` tuple with
  ties to the earlier act; `scores` builds its dict in a fixed order; fuels iterate in insertion order; `Observer`'s
  `ai_acts` dict only feeds a report and an equality assert. No set iteration, `hash()`, RNG or clock in the touched
  simulation modules. Three hash seeds gave one digest.
- **`Sim._douse_by` and `Fire._requests`** are emptied within the tick that fills them, so they carry nothing across
  ticks and need no digest.
- **The digest's encoding**: `spent.index(spent_on)` covers every value `_carry_out` can store (`room`, `dumpster`,
  `stall`); `ai.STATES` holds every state `decide` returns; `request` is `None` or one of `REQUESTS`, which `parse`
  enforces on the way in.
