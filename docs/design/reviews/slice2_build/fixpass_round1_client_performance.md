# Slice 2 build, O199 fix pass, round 1: Client and rendering, Performance

Reader: one independent reviewer, lenses Client and rendering and Performance (`docs/code_review.md`). Diff:
`git diff 5efc895 302b0c1 -- spikes/slice2 tests/test_playtest_logs.py docs/plans/slice2.md
docs/design/reviews/slice2_build/playtests.md`, with the commit messages of `git log 5efc895..302b0c1` read as claims.

Method: an export of `302b0c1` (`git archive`, the sealed paths excluded) under `<scratchpad>/review-client/export`;
the worktree's `.venv`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, HOME and XDG moved into
`<scratchpad>/review-client/home`. Godot 4.7.2 headless through Python `subprocess.run(..., timeout=120)`. Probes and
mutations were made in a copy (`<scratchpad>/review-client/plant`), never the worktree; nothing in the worktree was
written but this file. No server was started (the client probes drive `main.gd` directly), so no process was left.

**Caveat on timings:** this Mac ran at a load average of 41 to 98 on 8 cores throughout. Wall-clock numbers are
inflated several-fold and are not quoted as costs; every cost below is CPU time (`time.thread_time`, as the server's
own meter, or `time.process_time`, minimum of repeats), which contention moves far less.

**Round 1: 0 BLOCKER, 0 SHOULD-FIX, 4 NIT.**

## Findings

### CL1 NIT `spikes/slice2/godot/scripts/main.gd::_input`: it took `_unhandled_input`'s doc comment, engine choice included

The new `_input` was inserted between `_unhandled_input`'s `##` block and its function, and its own two lines were
appended to that block. Godot attaches a `##` block to the next declaration, so `_input` is now documented as "A held
mouse drag orbits and tilts the camera. Engine choice: _unhandled_input, not polling, ..." followed by the Tab text,
and `_unhandled_input` has no doc at all. Failure scenario: a reader (or the editor's doc view) learning why
`_unhandled_input` was chosen over polling finds the explanation on the wrong function, next to a function that
deliberately uses `_input` for the opposite reason; CLAUDE.md asks for a one-line why on engine choices "for a team
learning Godot", and this one now contradicts the function it sits on. Fix (unverified, a comment move): give `_input`
its own `##` block and put the mouse-drag block back directly above `_unhandled_input`.

### CL2 NIT `spikes/slice2/godot/scripts/main.gd::_show_heard`: one say fills three of the HUD's four event lines

`_events` keeps four lines (`_log_event`). A say to the AI now logs `you -> ai: <text>` (`_on_say`), then
`AI heard: <act>` (the new `_log_event(shown)` in `_show_heard`), then, on the tick the ask is applied, the raw
`{"type":"event","what":"ai_heard","act":...}` JSON: `sim.py::Sim._take` still returns that event for every `Ask`,
`server.py::Server._tick` forwards every event to the client, and the client's `"event"` branch logs it verbatim. The
`ai_heard` event and the new `heard` message say the same thing. Failure scenario: the player kindles the dumpster,
says "spray the dumpster" to the AI; the kindle result (`"what":"kindle","ok":...`) is pushed off the four-line log
within a tick by three lines about one sentence, two of them duplicates. Before this diff the say produced two lines
(the `ai_heard` JSON and, from the server's npc_line, the answer); the third is new. Fix (unverified): drop the
`ai_heard` event from the client's log now that `heard` covers it (it still counts in `metrics`), or drop the
`_log_event(shown)`, not both lines.

### CL3 NIT `spikes/slice2/godot/scripts/main.gd::_hud_text` and `::_on_say`: the listener shows only at the HUD's top-left, not where the player types

The current listener is line 6 of the HUD at the top-left (`_hud.position` (12, 8), font 15), while the say box is at
(12, 520) and its placeholder text names no listener ("say something, Enter to send (Tab: talk to the vendor or the
AI)"). Tab works while typing (probe below), but the only feedback is a line 500 px away from the caret. Failure
scenario: mid-sentence the player presses Tab once to check it is the AI, sees nothing change at the box, presses it
again, and sends to the vendor; they learn it from "the vendor heard" after the fact, the kind of misdirected say
session 1 was about (eight lines meant for the AI). Small, and caught afterwards by the heard line, hence a NIT. Also
cosmetic: the echo writes `you, to the ai:` while the HUD writes `AI`. Fix (unverified): set the box's
`placeholder_text` or a prefix label from `_talk_to` in `_input` when it toggles.

### PF1 NIT `docs/design/reviews/slice2_build/playtests.md` (fix pass section): the fix pass adds per-tick work and records no measurement of it

Session 1's "tick CPU max 8.4 ms" was measured before `nav.py` existed; the fix-pass section and the commit message
state no cost for the flow field, and the next number will come from session 2's own stats. CLAUDE.md: "Performance
has budgets, measured, not guessed". My measurements (next section) find no threat to the 0.1 s tick, so this is a
NIT: put the numbers in the fix-pass section, so session 2's `tick_cpu_ms_max` has a prediction to be read against.

## What I checked and found sound

### Client: Tab, the HUD and the heard line (Godot 4.7.2, headless)

- `--import`, then `--check-only --script res://scripts/main.gd` and `net.gd`: no `SCRIPT ERROR`. The check is live:
  planting `var act = message.get("act")` (untyped) in the copy gave `Parse Error: Variable "act" has no static type.
  (Warning treated as error.)`. `project.godot` sets every listed `gdscript/warnings/*` to 2 (error), with an empty
  `directory_rules`.
- A SceneTree probe (`<scratchpad>/review-client/plant/godot/probe_tab.gd`) instantiates `main.gd` (no server: it
  reports "no server"), adds a second focusable `LineEdit` beside the say box, focuses the say box and pushes a Tab
  through `root.push_input`. Typing: `_talk_to` vendor -> ai, focus stays on the say box, its text stays empty (no tab
  character). Walking (box hidden, focus released): Tab toggles back to vendor, focus owner null. `key.echo` is
  excluded, so a held Tab toggles once.
- Not proved: the comment's claim that `set_input_as_handled` is what keeps Tab from moving GUI focus. With
  `set_input_as_handled()` replaced by `pass`, focus still did not move; a control probe with two bare `LineEdit`s and
  no handler at all (`probe_focus.gd`) also did not move focus on a pushed Tab (via `push_input` and via
  `Input.parse_input_event` plus `flush_buffered_events`), although `ev.is_action_pressed("ui_focus_next")` is true
  and `find_next_valid_focus()` returns the second box. So headless Godot here never performs focus navigation, and I
  could neither confirm nor refute the guard. It is harmless either way (the say box is the only focusable control in
  the shipped scene, so a focus move would land on itself). Not a finding; a reviewer with a windowed run could settle
  it.
- `_show_heard` over every message the server can send (`server.py::Server._tell_heard` sends `to`, `heard`, and
  `act` only when there is an ask), driven through the probe:
  - vendor, heard: "the vendor heard"
  - vendor, not heard: "no one heard: the vendor is out of earshot"
  - ai, heard, `spray_stall`: "AI heard: spray the stall"
  - ai, heard, `act` null (words asking for nothing): "AI heard: no request"
  - ai, not heard: "no one heard: the AI's camera is out of earshot"

  An unanswered ask (rack down, voice busy, inside `reply_gap_s`) still sets the AI's request
  (`data_center.py::DataCenter.hear`), so "AI heard: ..." is true in that case too. `HEARD_AS`'s keys are
  `ai.REQUESTS`, as before.
- The HUD's new line: `_hud_text` carries "talk to (Tab): vendor" or "AI". Worst-case HUD height is 6 fixed lines,
  5 fire lines and 4 events, about 15 lines at font 15 from y = 8, well clear of the say box at y = 520 and the vitals
  at 560.
- No client value feeds back into the world: `to` is the player's choice, and the server checks the range
  (`hearing.in_range`); `heard` is the server's, and `parse_client` refuses a client's `heard`. `net.gd`'s VERSION and
  `wire.py` both read `slice2-3`.

### Performance: the vendor's new per-tick work

Profiled through the shipped `Sim.step` path, with `nav.Nav.update`, `waypoint`, `field_for`, `nav.standable`,
`nav.distances` and `Sim._vendor_step` wrapped by thread-CPU timers (`<scratchpad>/review-client/scripts/prof_cpu.py`):

| Scenario (ticks) | vendor states seen | tick CPU mean / max | `_vendor_step` mean / max | fields built |
|---|---|---|---|---|
| idle at the stall (200) | idle | 1.56 / 2.58 ms | 0.12 / 0.35 ms | 0 |
| walking back from the mouth (200) | idle | 1.63 / 4.81 ms | 0.18 / 3.00 ms | 1 (2.1 ms) |
| crate lit, walk to it, douse (150) | douse, doused, idle | 1.58 / 6.11 ms | 0.17 / 4.23 ms | 2 (2.2 ms each) |
| crate fully grown: flee (300) | flee, warn | 2.10 / 27.1 ms | 0.20 / 4.45 ms | 1 (2.2 ms) |
| the same run on, fires spreading (3000) | douse, doused, idle, warn | 1.86 / 5.28 ms | 0.16 / 3.38 ms | 2 |

The 27.1 ms flee-tick maximum is outside the vendor (its step peaked at 4.45 ms that run). `Nav.update` with no change
costs 0.02 ms (`_columns` plus `np.array_equal` on a 60 by 20 mask).

The pieces, CPU minimum of repeats (`micro.py`, `worst.py`):

- `nav.standable` (the floor, 1,200 calls of `body.blocked`): **14.4 ms**. It runs at every `Sim()` and when a solid at
  body height comes or goes. A replay of the committed 4,300-tick fixture under cProfile called it 4 times (2 at
  construction, 2 rebuilds) and spent 1.8 % of the replay in `Nav.update` and 1.1 % in `npc.decide`; the replay still
  matches.
- One new field (`distances` with its goal squares and danger band): 2.1 ms with no fires, **7.1 ms** with all five
  fuels burning, 6.6 ms for a douse goal (a rectangle) with four fires hot.
- `waypoint` on a cached field, swept over every standable square (centres offset 3 cm and -4 cm) for the stall, both
  refuges and a douse rectangle, with no fires and with all five: worst **1.11 ms**.
- The worst tick I could build: a solid at body height changes (floor rebuild, every cache cleared), so that tick also
  builds a new field with all five fires and walks a waypoint: 14.4 + 7.1 + 1.1, about **23 ms CPU** added to a tick
  that otherwise peaks under 10 ms. Within the 100 ms tick, with room. A goal "changing every tick" doesn't add to it:
  `decide` builds at most one field a tick, and the goals it can name are fixed points (stall, two refuges) or a fuel's
  fixed bounds, so alternating douse targets hit the cache after their first tick. A new field is built only when the
  set of burning fires changes or after a floor rebuild.
- Floor rebuilds are rare in play: 60 Overdrive strikes into the crate (0.096 m³ destroyed) caused none, because a
  column changes only when every cell of it between 0.05 m and 1.8 m is gone.

Cache growth over a two-hour session (`logbook.MAX_TICK` = 72,000 ticks): `Nav._fields` is keyed by (goal, burning
fires' footprints, `danger_m`) and `Nav._hot` by (fires, `danger_m`). Footprints are each fuel's fixed `bounds`, so the
fire set is a subset of the five fuels (32 sets), and the goals are three points plus five douse rectangles. Filling
every point goal for every fire set gave 96 fields and 32 danger masks, about **2.9 MB**; with the douse goals the
bound is at most 256 fields, under 10 MB. Both are cleared on every floor rebuild. Bounded, not growing with time.

Test and replay times: the sweep tests are `slow` and run under the tier variable; the three grown-fire flee tests
took 2.8 s CPU together. Sim construction rose by the 14.4 ms `standable` (34.5 ms CPU in all), about 1 s over the
slice's 71 `Sim`/`replay` sites. The fixture replay is dominated by the engine, not `nav`. (Wall-clock durations on
this loaded machine, 30 to 50 s for the full fixture replays, are not evidence of a regression; the nav share is.)
