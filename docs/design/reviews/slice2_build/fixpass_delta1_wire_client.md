# Slice 2 O199 fix pass, delta round 1: Wire integrity, Determinism and replay, Client

Reader: one independent reviewer, lenses Wire integrity, Determinism and replay, and Client and rendering
(`docs/code_review.md`). Diff: `302b0c1..25045a6`. Claims read from 25045a6's message and checked against the tree.

Method: the export of 25045a6 (`<export>`, sealed paths excluded); the worktree's `.venv`, `PYTHONDONTWRITEBYTECODE=1`,
`-p no:cacheprovider`, HOME in the scratch directory. `slice2_server.__file__` and `simcore.__file__` resolve inside
`<export>`. Mutations were made in a separate copy (`<scratchpad>/dw-mut`: `spikes/slice`, `spikes/slice2`, the export's
`src`), each restored from `<export>` and compared with `cmp` (all identical). Godot 4.7.2 headless on a copy of
`spikes/slice2/godot`, HOME and XDG in the scratch directory. Nothing in the worktree was written.

**Suite:** `MAXIM_OVERDRIVE_ALL_TIERS=1 pytest -n 4 spikes/slice2/tests tests/test_playtest_logs.py` in `<export>`:
**662 passed, 1 xfailed** (the xfail is AR1's strict gate), 55.6 s.

**Round: 0 BLOCKER, 0 SHOULD-FIX, 2 NIT (new); CL3 stays open.**

## Status of round 1's findings

| Finding | Status | Evidence read from the tree |
|---|---|---|
| DR1 SHOULD-FIX | **fixed** | Pins `test_slice2_nav::FIELDS_AND_WAYS` and `test_slice2_sim_vendor::TRACKS`, plus `test_slice2_npc`. Every mutation round 1 found surviving the replay is now red (below). |
| DR2 NIT | **fixed** (documented, one of the two fixes offered) | `server.py::Server.close` docstring names the dropped, already-told says. The behaviour stands; the README's log contract doesn't mention it, which is acceptable for a NIT. |
| WI1 SHOULD-FIX | **fixed** | `test_words_out_of_earshot_are_counted_said_and_not_heard`. Mutation `heard` counted as `s.heard is not None`: that test red (1 failed, 75 passed in metrics + server). |
| WI2 NIT | **fixed** | Both cases now carry `to` and `heard`. Called `parse` directly: case 1 is refused for its text ("text must be 1 to 200 characters"), case 2 for the extra key (`'say' takes keys [...] got [... 'note' ...]`), the paths they name. |
| WI3 NIT | **deferred** (ruled below) | |
| WI4 NIT | **fixed** | `intents.py::parse_client` docstring names the say without `heard`. |
| CL1 NIT | **fixed** | `main.gd`: `_input` has its own `##` block with its engine choice; the mouse-drag block sits directly above `_unhandled_input`. |
| CL2 NIT | **fixed** | `main.gd::_on_message` no longer logs the `ai_heard` event (it still reaches `metrics`); one say now fills two lines (`you -> AI: ...`, `AI heard: ...`). |
| CL3 NIT | **open** | See below. |
| PF1 NIT | **fixed** | `playtests.md` fix-pass section states the prediction (vendor 0.12 to 0.20 ms mean, 4.45 ms max; rebuild 14.4 ms; field 2.1 to 7.1 ms; worst tick +23 ms). |

### DR1: the mutations, rerun on the fold

Run: the two pin tests and `test_slice2_npc.py` (14 tests) per mutation.

| Mutation | Round 1 (fixture replay) | Now |
|---|---|---|
| danger cost +1 (`danger.steps * STRAIGHT + 1`) | MATCH | red: `FIELDS_AND_WAYS` |
| diagonal 14 → 15 | MATCH | red: `FIELDS_AND_WAYS` |
| shortcut ignores the band (`avoid = None`) | MATCH | red: `FIELDS_AND_WAYS`, the douse-route test |
| warn hold removed | MATCH | red: `test_a_watch_once_begun_holds_out_to_the_hold_range` |
| flee always to the far end | MATCH | red: the refuge test, `TRACKS[crate]` |
| flee always to the mouth | NOT MATCH | red: the refuge test, `TRACKS[stall]`, `[dumpster]` |
| `LOOKAHEAD` 6 → 5 | NOT MATCH | red: 6 tests, every pin |
| no flee hysteresis | NOT MATCH | red: 3 tests |

`danger_steps` is now data (`npc.yaml`), logged in the meta and replayed from it; the cost is the same 60 as the old
`DANGER_COST`, so behaviour is unchanged. The pins hold the code at the shipped numbers. A pin can still be repinned
without a rules bump; the comments say to bump, and that is review's to hold.

### WI3: ruling, deferred

Reason: the test exists to keep a player's words out of committed logs. A new word fails safe (a committed log holding
it goes red). The other direction, a removed word left allowed, lets through only a closed word in a place that
already allows closed words; it can't carry free text. `("intents", "act")` and `("line", "state")` were literals
before O199; this diff adds one more (`("intents", "to")`). The cheap fix (unverified): a test in
`spikes/slice2/tests` that loads `tests/test_playtest_logs.py` by path (it imports only stdlib and pytest) and asserts
`WORDS[("intents","to")] == set(intents.LISTENERS)`, and the same for `ai.REQUESTS` and `config.LINE_STATES`, keeping
the dependency pointing from the spike to the shared test. Trigger: the next change to `LISTENERS`, `REQUESTS` or
either slice's `LINE_STATES`, or slice 2's close-out, whichever comes first.

### CL3: open (NIT)

`main.gd::_input` now sets `_say_box.placeholder_text = _say_prompt()` on Tab. A `LineEdit` draws its placeholder only
while its text is empty. Round 1's failure scenario was mid-sentence: the player presses Tab with words already typed,
and the placeholder is hidden, so the only feedback is still the HUD line at the top-left. The fold covers the empty
box, not the scenario. Fix (unverified): a small label beside the box, or a prefix in the box's row, set from
`_talk_to` in `_input` (the finding's second option). Still a NIT: the `heard` line names the listener afterwards.

## The diff's wire and replay changes

- **The fixture still replays.** `session_metrics(FIXTURE)["replay_matches"]` is `True`, `said` is
  `{vendor: 0/0, ai: 1/1}`. The fixture diff changes line 1 only (meta gains `danger_steps: 6`); the end digest
  `bc81a740…` and every intent line are byte-identical. The rules didn't change, so no `RULES_VERSION` bump is needed.
- **`check_order` agrees with the server.** `Server._hear` returns `hearing.record`'s records as one list that
  `_handle` appends to `_pending` in one step, and `_tick` logs `_pending` whole, so a say to the AI that was heard is
  always followed directly by its ask, and an ask never appears anywhere else. `hearing.hear` returns an ask exactly
  when `to == "ai"` and the say was heard, which is the rule `check_order` holds. The fixture builder uses
  `hearing.record` too. Redaction blanks only `text`, and `check_order` reads only `to`, `heard` and the record
  types, so redacted logs pass (`test_a_redacted_log_replays_and_measures_as_its_original` and the ask variant pass).
  Mutation, the pairing check removed: 5 red (four damaged-log cases and the stripped-ask redaction test). Slice 1's
  `check_order` is a no-op, and its committed logs pass `tests/test_playtest_logs.py`.
- **Godot.** `--import`, then `--check-only --script` for `main.gd` and `net.gd`: no errors. The check is live:
  planting `var n = to` in `_listener_name` gave `Parse Error: Variable "n" has no static type. (Warning treated as
  error.)`; restored and `cmp`-identical. `_say_prompt` and `_listener_name` are typed; the HUD, echo and event log
  now all say `AI`.

## New findings

### N1 NIT `spikes/slice2/slice2_server/__init__.py::WIRE_VERSION`, `::LOG_VERSION` (comments): `danger_steps` changed both layouts under unchanged versions, and the history doesn't say so

`npc.yaml` gains a required `vendor.danger_steps`, and the log-6 meta gains it too, under `slice2-3` and `slice2-log-6`
as before. A `slice2-3` `npc.yaml` or a log-6 log written at 302b0c1 is now refused for a missing key, not by its
version. No harm today: neither 302b0c1 nor 25045a6 is on a remote (`git branch -r --contains` is empty for both),
session 2 hasn't been played, and the only log-6 log, the fixture, was rebuilt. This is the same case as week 2's
"no log was kept at those commits", which the `LOG_VERSION` comment records. Failure scenario: a reader of the
version history, comparing a stray log-6 log from 302b0c1 with head's, finds that "6" names two layouts and that the
comment's list of npc.yaml's new keys ("hearing range, far safe spot and hysteresis") leaves one out. Fix
(unverified): add `danger_steps` to both comments, with the "no log kept at 302b0c1" note.

### N2 NIT `spikes/slice2/tests/test_slice2_sim_vendor.py::TRACKS`: the first bit-exact pin of the vendor's physics, on every CI platform

`_track` hashes the vendor's `x, y, vx, vy` doubles over 300 ticks of the full `Sim.step` (fire growth, flux, body
integration), and these tests aren't marked `slow`, so the Linux and Windows CI jobs run them. The project promises
bit-identity on one machine only; across machines only the outcome class is promised. The committed fixture's replay
already assumes the same bit-identity across CI platforms and passed on #161's CI (memory, not rechecked here), so
the risk is probably the same, but this has not been run off this Mac. Failure scenario: a libm or numpy SIMD
difference on the Windows runner moves one ulp in the flux, and `TRACKS[dumpster]` goes red on CI with nothing wrong.
Fix: none needed if the push's CI is green on every job; if one isn't, the pin has to become a per-platform or
outcome-class check. Read every CI job before calling the PR ready.
