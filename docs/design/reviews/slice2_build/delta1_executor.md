# Slice 2 build, delta round 1: Executor (with round 1's Client findings)

Reader: Executor lens (`docs/code_review.md`), also covering round 1's Client and rendering findings on the HUD and
Godot. Diff: the fold commit f576dac only (`git diff fc818ac f576dac`), against round 1's
`round1_executor.md` and `round1_client.md` and the rulings O133 and O134.

Method: an export of f576dac (`git archive`) under the scratchpad, run with `<worktree>/.venv/bin/python`,
`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`. Each plant was one exact string replacement in its own fresh copy
of the export, then the named test file or the whole `spikes/slice2/tests` suite. Baseline: `spikes/slice2/tests`,
278 passed. Nothing in the worktree was edited except this file.

**Counts: 0 BLOCKER, 1 SHOULD-FIX, 5 NIT.**

## New findings

### DE1 SHOULD-FIX: `spikes/slice2/slice2_server/room.py::draws` (through `sim.py::_ventilate`, `_apply`): with the intake over the plume's centre, the fan takes 97 to 100% of the dumpster's convective power, and the commit doesn't say so

O134 moved the intake from the wall to over the plume's centreline, and PH5's debit now subtracts the fan's draw
(`ṁ c_p ΔT_centre`) from the fire's cell source. Measured on the export (lit dumpster, `NO_DOUSE`, fan on, the
tests' `SOUTH_OF_IT` body), per tick:

| t (s) | fire power (kW) | convective (kW) | fan's draw (kW) | cells get (W) | `sim.intake_c()` | intake the room is fed |
|---|---|---|---|---|---|---|
| 15 | 11.9 | 8.3 | 8.3 | 0 | 48.1 C | 36.6 C |
| 45 | 106.6 | 74.6 | 74.6 | 0 | 177.0 C | 168.5 C |
| 60 | 188.2 | 131.8 | 131.0 | 794 | 280.6 C | 280.6 C |
| 90 | 411.6 | 288.1 | 285.8 | 2,298 | 588.8 C | 588.8 C |
| 135 | 386.8 | 270.8 | 267.3 | 3,413 | 552.0 C | 552.0 C |

So for the fire's first minute the cap in `draws` binds and the sim submits `Ignite(0.0, ...)`: the dumpster's fire
puts no heat into the alley's cells at all, and from then on about 1%. Round 1's PH5 measured 38% at peak with the
wall intake; the fold turned it into essentially all of it. Two consequences nothing states (not the commit, not
plan §3.3, not O134):

1. Switching the fan (week 2's AI act) moves about 280 kW between the room and the alley's cells in one tick: with the
   fan off the cells get the whole convective share (`test_every_joule...`'s second half), with it on almost none.
   The heat view and the cells around the dumpster will read the fan's switch, not the fire.
2. While the cap binds, `sim.intake_c()` (the HUD's `intake_c`, `Observer.intake_max_c`, the committed fixture's
   `intake_max_c > 400` assertion) reads up to 14.7 K hotter than the air the room is actually fed
   (`outdoor_c + Σdraw / (ṁ c_p)`). The HUD shows one intake and the room heats from another.

Whether drawing the full 0.5 kg/s at the centreline's excess is credible is the Physics lens's question; a hand
estimate (unverified) from Heskestad's plume mass flow (`0.071 Q_c^(1/3) z^(5/3) + 0.0018 Q_c`, about 1.4 kg/s at
peak) says the fan takes about a third of the plume's mass, which would carry well under the whole of its enthalpy.
The intake also sits about 1.6 m over a fuel whose mean flame height at peak is about 1.8 m, so inside the flame.

Failure scenario: the playtest's alley reads cold around a 400 kW dumpster fire while the fan runs, or week 2's fan
switch makes the cells jump by 280 kW, and the verdict is read against a model nobody was told about.

Proposed fix (unverified): put the measured share in the commit message and plan §3.3 and ask the owner (with
Physics) whether the draw should be bounded by the fan's share of the plume's mass flow rather than the centreline.
And have `Sim.intake_c()` report the air the room is fed (one figure for the HUD, the observer and the room), or name
the two figures apart.

### DE2 NIT: `spikes/slice2/slice2_server/redact.py::_intent` (and slice 1's copy): an empty intent crashes with a `KeyError`, not a refusal

`INTENTS.get(str(intent.get("type")), set())` defaults to the empty set, so `{}` matches it and then
`intent["type"]` raises. Ran on the export: `{"tick":1,"intents":[{}]}` through `python -m slice2_server redact`
and `python -m slice_server redact` both end in a `KeyError: 'type'` traceback. Nothing is written, so it still fails
closed, but the CLI's `except LogRefused` doesn't catch it, and the fold's "unknown intent shapes are refused" isn't
true of this one. Proposed fix (unverified): look up `INTENTS[type]` only when the type is a known key, refusing
otherwise, and add `{}` to the hostile cases.

### DE3 NIT: `tests/test_playtest_logs.py::_texts` scans by key, so text under any other key passes it

The scan reads only `intents[].text`, `line.text`, `line.why_canned` and `why`. Plants in a committed log:
a `say` text changed `x` to `h`, red in both tests; a `why_canned` set to text, red in both; a new
key `"said":"hello there"` in a `say` intent, red **only** in the hash test. A log committed later comes with its
own `SHA256SUMS` line, so for new logs the text scan is the only guard, and it doesn't fail closed as the redactor
now does. Proposed fix (verified): assert that running each committed log through its slice's `redact_log` reproduces
it byte for byte. I ran slice 1's redactor on all six committed logs: each output is identical to its input
(`cmp`), and the stray-key log is refused (`line 314: an intent the server doesn't log`).

### DE4 NIT: `spikes/slice2/tests/test_slice2_room_readers.py::test_the_observer_keeps_the_rooms_extremes_the_fans_time_and_each_trip`: its intake assertion cannot fail

No fire burns in that run, so every intake is 20.0 C and `max == min`. Plant `intake_max_c = min(...)`: the readers
file stays 3 passed. The full suite does catch it (`test_the_committed_session_log_still_replays`, through
`intake_max_c > 400`), so nothing is unguarded, but this test's claim to pin the intake doesn't hold. Proposed fix
(unverified): set `sim.room_c` style peaks for the intake too, e.g. light the dumpster for a few ticks, and assert
`max(intakes) != min(intakes)` as the room's line does.

### DE5 NIT: `spikes/slice2/data/room.yaml` `start_c` comment: "it settles 6 K over, in about 7 min"

The 6 K is right (3000 / 502.5 W/K). Seven minutes is the time constant, not settling: the rack and room closed forms
chained from the start give 23.6 C at 7 min, 25.3 C at 20 min, 25.9 C at 40 min. Say "τ about 7 min" or "most of
the way in 20 min".

### DE6 NIT: `spikes/slice2/slice2_server/sim.py::_ventilate`: `zip(burning, drawn, strict=False)`

`strict=False` is there only because `drawn` is `()` with the fan off; it would also drop a length mismatch silently.
Proposed fix (unverified): `drawn = ... if self.fan_on else tuple(0.0 for _ in self._plumes)` and `strict=True`.

## Planted faults (the brief's list)

| Test | Plant | Result |
|---|---|---|
| room readers (state) | view `"intake_c": sim.room_c` | red (1) |
| room readers (HUD keys) | `main.gd` reads `room["rack_limit_c"]` | red (1) |
| room readers (observer) | `rack_trips += 0`; `fan_ticks += 1`; `room_max_c = min`; `rack_max_c = min` | each red (1) |
| room readers (observer) | `intake_max_c = min` | green in the file; red in the suite (DE4) |
| plume mapping | convective share `radiant_fraction` | red (5, incl. books) |
| plume mapping | base at the bottom face | red (4) |
| plume mapping | diameter doubled | red (4) |
| books | the debit `- drawn_w` removed | red (1) |
| books | the `min(convective_w, ...)` cap removed | red (17) |
| rack re-arm | no re-arm while down | red (rack test + 3 fixture replays) |
| glass | `PASSING = ("air", "glass")` | red (glass case) |
| committed-log scan | one letter in a `say`; a `why_canned` text | red in both tests |
| committed-log scan | a new key holding text | hash test only (DE3) |
| derandomized walk | axis choice inverted; crossings drift ×0.98; a 0.05 bias on z; a 0.02 start offset | each red (the visits test) |

Derandomized reach, measured with the tests' strategy and settings: of 300 examples, 121 cross six or more cells,
51 move on all three axes, and 96 stay in one cell. Round 1's E3 asked for the reach to be quoted; the commit
doesn't.

## Claims checked

- The committed log `slice2-log-4`: replaying its script, the crate is lit at tick 51, the dumpster at 92, and the
  rack first trips at step 2482, as the commit says.
- The spike's GDScript: `--import`, then `--check-only --script` on `net.gd`, `voxels.gd` and `main.gd` under Godot
  4.7.2 with HOME and XDG in the scratchpad: no `ERROR` or `Parse Error` line. The HUD now shows `fan on`/`off` and
  `TRIPPED`; nothing infers a cause from two flags.
- B62 records the spike's Godot project outside the gate, with `--check-only`'s exit status of 0 on a parse error
  and a trigger. B63 records mypy.
- "The sealed-room branch is now the shipped path (E7)": overstated. The branch is now the fan-off branch, reached
  through `Sim` in tests with `fan_on=False`, but nothing on the shipped path switches the fan off until week 2.

## Fold status (reviewer's, read from the tree at f576dac)

| Finding | Status | Evidence |
|---|---|---|
| E1 `_plume_fire` unpinned | fixed | `test_a_burning_box_becomes_its_plume...`; three plants red |
| E2 telemetry and HUD unasserted | fixed | `test_slice2_room_readers.py`; plants red (intake only through the suite, DE4) |
| E3 LOS property tests random | fixed | `derandomize=True` on both; four plants red; reach above, not quoted in the commit |
| E4 re-arm while down | fixed | `test_a_rack_held_hot_by_its_air_stays_down...`; plant red |
| E5 glass rule unpinned | fixed | the test builds `passing` from `los.PASSING`; plant red |
| E6 cap at any distance | fixed | `room.plume_excess_k` caps only over the disc; `test_below_the_virtual_origin_only_a_point_over_the_fire_reads_the_cap` |
| E7 sealed branch, no caller | fixed | the loader has no envelope; the branch is fan-off, reached through `Sim` in tests (claim overstated, above) |
| E8 rack `start_c` comment | fixed | comment now says the offset; the room's new comment has its own NIT (DE5) |
| Client SF1 room keys unpinned | fixed | `test_the_hud_reads_exactly_the_room_keys_the_server_sends`, `test_the_state_carries_the_room...`; plants red |
| Client SF2 spike Godot outside gate | deferred | B62, trigger: the first spike client that outlives its verdict, or slice 3's client |
| Client N1 HUD restates the fan rule | fixed | `fan_running` gone; the HUD prints the switch and `TRIPPED` |
| Client N2 room line stays on disconnect | open | `_show_disconnected` unchanged; "author's call" gives no reason |
| Client N3 blank HUD line before first state | open | unchanged; no reason given |
