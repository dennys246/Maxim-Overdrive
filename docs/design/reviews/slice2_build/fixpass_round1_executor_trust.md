# Slice 2, O199 fix pass, round 1: Executor and Trust boundary

Reader: one independent reviewer, lenses Executor and Trust boundary (`docs/code_review.md`). Diff: `git diff 5efc895
302b0c1 -- spikes/slice2 tests/test_playtest_logs.py docs/plans/slice2.md
docs/design/reviews/slice2_build/playtests.md docs/lessons docs/design/decisions`, read against the commit messages of
f08cbfc, 93ad3ff and 302b0c1. The merges of main in that range were not reviewed.

Method: an export of 302b0c1 (`git archive`, sealed set excluded at archive time) under `<scratchpad>/review-exec/export`
for mutations, and a second, untouched export under `<scratchpad>/review-exec/probe` for probes; the worktree's `.venv`,
`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, HOME and XDG moved into `<scratchpad>`. `spikes/slice2/tests`:
**615 passed** under `MAXIM_OVERDRIVE_ALL_TIERS=1`, **610 passed, 5 skipped** on the fast tier; root
`tests/test_playtest_logs.py`: **28 passed**. 24 mutations, each one exact replacement in the export, fast tier, then
restored (all seven touched modules compared with `cmp` against the probe export afterwards: identical). Nothing in the
worktree was written but this file.

**Counts: 0 BLOCKER, 3 SHOULD-FIX, 2 NIT.**

## Claims checked

- "Session 1's log replays on 994de1d": `src/` is identical between 994de1d and 302b0c1; an archive of 994de1d's
  `spikes/slice2` replays the committed redacted `20261217T222148.jsonl` to tick 7139, **MATCH**
  (`3db65508…`). At HEAD `replay` and `metrics` refuse it by name ("a slice2-log-5 log; this slice reads slice2-log-6
  only"). Holds.
- `session_slice2-log-6.jsonl` replays at HEAD: 4300 ticks, MATCH. Holds.
- The guards the commit says it proved by planting: I replanted a sample. Red, as claimed: no `_tell_heard` (M1), the
  nearer-listener rule's twin (vendor range halved, M12), `act` dropped from `heard` (M13), the vendor answering words
  it didn't hear (M24), no flee hysteresis (M21), no warn hold (M22), no danger cost (M23), the floor never recomputed
  (M19), the refuge tie flipped (M6), the state not passed to `decide` (M14), an unanswered say not reaching the AI's
  next prompt (M2, round 1's D8 now held).
- Performance of `nav` on the shipped path: `standable` costs 16 ms of CPU and runs only when a solid at body height
  changes (0 times in 600 ticks of a grown dumpster, or all three fuels, burning); one Dijkstra per (goal, fires) key,
  and the keys are bounded (fire bounds are static, `fire.py`). 600 ticks with all three fuels grown: 1.21 s CPU,
  worst tick 10.5 ms. No finding.

## Executor

### EX1 SHOULD-FIX `spikes/slice2/slice2_server/sim.py::Sim.__init__` (with `nav.py::Nav._goal_squares`, `::waypoint`): a spot the sim accepts can have no field, and the vendor silently steers straight again

`Sim.__init__` checks each vendor spot with `body.blocked` at the spot's own point. The flow field needs something
stronger: the goal is the square that holds the point (`_goal_squares` → `_square`), and `distances` seeds only goal
squares whose *centre* is standable. When the point is free but its square's centre is not, the field reaches nothing
and `waypoint` falls back to `_straight`, the steering session 1 was pinned by. Nothing says so.

Probe (probe export): on a 2 cm sweep of the shipped alley, **3077** points pass `blocked` but sit in a non-standable
square (for example along y 3.21 to 3.29 at x 1.21 and x 11.29). With `npc.yaml`'s `stall_y` moved from 3.0 to 3.25,
a 0.25 m tuning nudge within bounds, `Sim(cfg)` is accepted, `field_for(Goal(point=stall))` reaches **0** squares, and
the vendor started at the far refuge and left idle for 300 ticks ends at **(7.9, 3.25), 3.3 m from its stall**, pinned.
At the shipped 3.0 it ends 0.10 m from the stall. The same holds for `safe_x/y` and `safe_end_x/y`: a flee to such a
refuge is straight-line steering into whatever stands between.

The data files are "tuned by playing" (`npc.yaml`'s header) and session 2 starts the tuning log, so this is the
likeliest way the fix pass silently comes undone. Mutations confirm no test holds the refuge checks at all: removing
the mouth's check (M4) or the far end's (M16) stays green; only the pre-existing stall case goes red when the whole
loop goes (M17). Fix (unverified): refuse, in `Sim.__init__`, any spot whose goal square is not standable or whose
field does not reach the vendor's start square, using `Nav`'s own test, and add one refusal case per spot.

### EX2 SHOULD-FIX `spikes/slice2/slice2_server/metrics.py::said_to`: the "heard" count no test holds

O199's fourth item is "every say records and shows who heard it", and the session-2 verdict will read it from
`metrics report` ("said: to the vendor N (M heard)"). M11 replaces `s.to == to and bool(s.heard)` with `s.to == to`,
so every say counts as heard: **green** on the whole fast tier. Every metrics test has only heard says
(`session_slice2-log-6.jsonl`'s one say to the AI, `test_an_answer_is_logged_as_a_reply`'s one to the vendor), so the
"heard" number equals the "said" number in every case tested. Session 1's headline defect was exactly a mismatch here
(8 said, 0 reaching the AI). Fix (unverified): one metrics case with an out-of-earshot say to each listener
(`test_words_out_of_earshot_reach_no_one_and_the_player_is_told` already builds such logs), asserting heard 0 of 1.

### EX3 NIT `spikes/slice2/slice2_server/nav.py` and `npc.py::_douse`: six mechanisms whose deletion no test sees

Green on the whole fast tier (also checked: `test_slice2_nav.py` is in that tier):

| # | Plant | Result |
|---|---|---|
| M5 | `_douse` keeps the fire it walks to in the danger set | GREEN |
| M7 | `_goal_squares`'s rect reach without `- self.dx` | GREEN |
| M8 | `waypoint`'s shortcut always avoids the band, even from inside it | GREEN |
| M9 | no look-ahead: `waypoint` returns the next square's centre (a staircase walk) | GREEN |
| M10 | `_downhill` from an unreached square gives up instead of stepping to a reached neighbour | GREEN |
| M15 | the goal's own point never appended to the targets | GREEN |
| M3 | `_check_hysteresis` refuses `warn_hold_range_m == warn_range_m` | GREEN (equality is unspecified) |

Some are near-redundant on the shipped layout (M15: `_go` stops within 0.15 m of the point and `_straight` aims at it
from the goal square), but the docstrings claim each one ("it walks lines instead of a staircase", "the fire it walks
to is no danger to it", "a body standing off-centre ... starts from its cheapest reached neighbour"). The commit's
"straight steering" and "shortcuts checked by squares" plants were red; deleting the look-ahead outright is not. Either
a case each or cut the mechanism.

## Trust boundary

### TB1 SHOULD-FIX `spikes/slice2/slice2_server/logbook.py::_check_intents` (and `::read`): a log whose say and ask contradict each other is read, replays MATCH, and `metrics` reports both

`logbook`'s docstring: "A record is accepted only in a shape the server writes." The server writes an `ask` only
directly after a `say` with `to: "ai"` and `heard: true` (`hearing.record`). The reader checks each intent alone
(`parse`), so it accepts an `ask` after a say to the vendor, after an unheard say, or with no say at all, and a say to
the AI heard with no ask. Replay ignores `heard` (the simulation never reads a `Say`) and acts on the `ask`, and the
end digest doesn't cover `heard`, so such a log is indistinguishable from a real one.

Probe: `session_slice2-log-6.jsonl` with its one say rewritten to `{"heard": false, "to": "vendor", ...}` and the
ask left as `{"act": "spray_stall", "answered": true}`. `replay`: **MATCH**. `metrics`: "said: to the vendor 1 (0
heard), to the ai 0 (0 heard)" alongside "AI: acts {'fan_off': 1, 'spray_stall': 1} ... heard the player 1 times".
`to` and `heard` are new in this diff and are exactly what O199's telemetry reports, and the earlier delta rounds held
this reader to the server's shapes (delta 2 trust SF1, delta 3 NIT3). Fix (unverified): in the reader, hold each tick's
intents to the server's grammar: an `ask` stands immediately after a say with `to == "ai"` and `heard` true, and such a
say is always followed by one; one refusal case per broken pairing.

### TB2 NIT `spikes/slice2/slice2_server/hearing.py::record` with `server.py::_hear`: the logged say is the raw client message, not the parsed one

`record` logs `{**message, "heard": ...}`, the client's own mapping, while the voices and `Say` hold `text.strip()`.
So `"  spray it  "` is logged with its spaces and the log's `parse` strips them again. This is no
hole (`parse_client` has already held the message to exactly `{type, text, to}` and the text to 200 characters, and the
logged copy is re-parsed on read), but the say is now the one intent whose record carries a key that the server added
to a client's mapping. One writer of the log's form, built from the parsed `Say`, would close the gap between what was
decided and what is logged. Behaviour unchanged from before the diff apart from `heard`.

### What else was checked, and held

- `intents.py::_say`, `parse_client`: a client's say with `heard` (either value), a missing `to`, `to` as `None`, a
  list, a dict, an unknown word or a 10 kB string, text blank, over 200 characters or not a string: all `bad_intent`,
  and the error echo is `shown(...)`, bounded (probed: a 10 kB `to` echoes in 80 characters). A client `type: "heard"` is `unknown_type`; `type: "ask"` is refused
  before parsing. The log's `parse` requires `heard` as a bool (`1`, `None` refused); a log say without `to` is
  refused. Each rejection path has a parametrized case (`test_slice2_intents.py`).
- `hearing.in_range`'s `ValueError` for an unknown listener is unreachable from the wire (`to` is parsed first) and is
  tested directly.
- `server.py::_handle`/`_hear`/`_tell_heard`: a refused say changes nothing and gets an error; a say is never
  appended to `_pending` before `_hear` decides (the old double-append path is gone); `_tell_heard` sends only to an
  authed client, and a send that overflows the outbox drops the client, after which `_send` and `_send_line` are
  no-ops and `_read` stops. No partial state.
- `config.py`: the five new vendor keys are bounded (`hear_range_m` shares the AI's `_ALLEY_M` entry), unknown or
  missing keys are refused by `_section`, both hysteresis refusals have a case (red when the check is removed, per
  the commit; M3's equality aside). `npc.yaml` is at `slice2-3` with the wire.
- `tests/test_playtest_logs.py`: the allowlist gains closed words only (`to`, `act`, `speaker`, the AI's line
  states), keys `act`, `answered`, `to`, `heard` (the last three are bools or closed words); a say whose `to` is free
  text is caught (the new parametrized case). Note for the fold, not a finding: the word lists are copies of
  `ai.REQUESTS` and `config.LINE_STATES`; a new act fails closed (the scan goes red on a committed log), which is the
  safe direction.
- `redact.py` is unchanged; `test_slice2_redact.py` now redacts a log with a say to the vendor and one to the AI.

## Mutations

All in the export, fast tier, each restored; M1 to M15 in one batch, M16 to M24 in a second.

| # | Plant | Result |
|---|---|---|
| M1 | no `_tell_heard` | RED |
| M2 | an unanswered say to the AI not passed to its voice | RED |
| M3 | warn hold `>=` to `>` | GREEN (EX3) |
| M4 | the mouth refuge unchecked in `Sim.__init__` | **GREEN** (EX1) |
| M5 | douse keeps its own fire hot | **GREEN** (EX3) |
| M6 | refuge tie to the far end | RED |
| M7 | rect reach without `- dx` | **GREEN** (EX3) |
| M8 | shortcut always avoids the band | **GREEN** (EX3) |
| M9 | no look-ahead | **GREEN** (EX3) |
| M10 | no step from an unreached square | **GREEN** (EX3) |
| M11 | every say counted as heard | **GREEN** (EX2) |
| M12 | the vendor's range halved, strict | RED |
| M13 | `heard` message's `act` always null | RED |
| M14 | `decide` always told "idle" | RED |
| M15 | goal point never appended | **GREEN** (EX3) |
| M16 | the far refuge unchecked | **GREEN** (EX1) |
| M17 | no spot check at all | RED (the stall's old case only) |
| M19 | floor never recomputed | RED |
| M21 | no flee hysteresis | RED |
| M22 | no warn hold | RED |
| M23 | `DANGER_COST = 0` | RED |
| M24 | the vendor answers words it didn't hear | RED |
