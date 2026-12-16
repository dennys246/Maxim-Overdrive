# Slice 2 build, round 1: Executor

Reader: Executor lens (`docs/code_review.md`). Tree: `phase1/slice2` at 23f0bd1 (origin/main f6b2e62). Scope as the
brief gives it: 712c013 and 9a9197b (redaction and the redacted logs), 29e004f's wiring outside `spikes/slice2`, the
build since the copy (`git diff 29e004f 23f0bd1 -- spikes/slice2`), da5d852, and every commit message as claims.

Method: an export of 23f0bd1 (`git archive`) under the scratchpad, run with `<worktree>/.venv/bin/python`,
`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`. Each plant was one exact string replacement in a fresh export,
then the whole `spikes/slice2/tests` suite (251 tests) or the named test file. Nothing in the worktree was edited
except this file.

**Counts: 0 BLOCKER, 3 SHOULD-FIX, 5 NIT.**

## Findings

### E1 SHOULD-FIX: `spikes/slice2/slice2_server/sim.py::_plume_fire` is pinned by no test

The mapping from a burning box to the plume source (convective share `1 - radiant_fraction`, base at the box's top
face, diameter from the footprint's area) decides the intake's temperature, which is the dilemma's whole magnitude.
The only sim-level bound is `lit.intake_c() > outdoor_c + 50` (`test_slice2_sim_room.py`), and the chained test
compares the room with `sim.intake_c()` itself, so it is blind to the mapping. Three plants, each one line, all
left 251 of 251 green:

| Plant in `_plume_fire` | Intake at 395 kW (shipped: 223.1 C) | Suite |
|---|---|---|
| convective share `radiant_fraction` (0.3) instead of 0.7 | 96.5 C | 251 passed |
| base at the box's bottom face (0.4 m) instead of its top | 174.4 C | 251 passed |
| diameter doubled | 162.5 C | 251 passed |

Failure scenario: a refactor of `_plume_fire` (or of `Fuel.bounds`' order) halves the intake temperature; the room
no longer heats past the rack's limit in a playtest, and nothing in the gate notices. The commit's "intake 223 C at
2 min" is a measurement no test holds.

Proposed fix (unverified): a test that grows the dumpster to a known power and asserts `sim.intake_c()` equals
`room.intake_c([room.Fire(0.7 * P, 3.0, 3.3, 1.0, sqrt(4 * 0.48 / pi))], room.Intake(*alley.INTAKE_M), ...)`
exactly, built by hand from the scene's numbers rather than through `_plume_fire`.

### E2 SHOULD-FIX: the room's telemetry and HUD fields are run but never asserted

`spikes/slice2/slice2_server/metrics.py::Observer.watch` (`room_max_c`, `intake_max_c`, `fan_ticks`, `rack_max_c`,
`rack_trips`) and `spikes/slice2/slice2_server/view.py::client_state`'s `"room"` dict. Coverage reports them 100%
because the fixture replay and the server tests execute them, but no test reads a value. Plants, each 251 passed:

- `self.rack_trips += 0`
- `self.fan_ticks += 0`
- `self.room_max_c = min(...)` (the coldest, reported as the hottest)
- view `"intake_c": sim.room_c`
- view `"fan_running": sim.fan_on` (HUD says the fan runs while the rack is tripped)

Failure scenario: a playtest's `metrics` reports "rack tripped 0 times, fan on 0 s" for a session where the rack
tripped and the fan ran; plan §3.7 makes these the verdict's numbers. The HUD (`main.gd`) would show "fan on" while
the room is unventilated.

Proposed fix (unverified): an Observer test on a short scripted `Sim` run with a forced trip (as
`test_a_tripped_rack_stops_the_fan_and_the_room_steps_unventilated` forces one) asserting `rack_trips == 1`,
`fan_ticks` equal to the ticks the rack was up, `room_max_c == max(sim.room_c over the run)`; and a view test
asserting the `"room"` dict equals the sim's accessors, including `fan_running` False after a trip.

### E3 SHOULD-FIX: `spikes/slice2/tests/test_slice2_los.py`'s property tests are not derandomized

Both `@settings(max_examples=300, deadline=None)` draw fresh examples on every run, and Hypothesis's example
database (it wrote `.hypothesis/` in the export's root on my run) replays past failures on the next. Every other
property test in the repo (`tests/test_act_validation.py`, `tests/test_extremes.py`, the specgen fuzzers) sets
`derandomize=True`. Failure scenario: the walk has a remaining rounding edge (the one 8a34f1c fixed was found this
way); the gate goes red on one run and green on the rerun of the same commit, against "tests are deterministic"
(CLAUDE.md, Testing). The commit's reach figures ("of 300 examples, 119 cross six or more cells and 70 move on all
three axes") can't be reproduced, so "measure fuzz reach" is unchecked.

Proposed fix (unverified): `derandomize=True` on both, then re-measure and quote the reach.

The tests themselves do guard: planting the walk's axis choice inverted (`key=lambda i: -t_next[i]`) turned
`test_the_walk_visits_every_cell_the_segment_passes_through` red (the face-neighbour test stays green, as expected).

### E4 NIT: `spikes/slice2/slice2_server/rack.py::step`'s re-arm while down is not pinned

Planting `r.tripped_s = p.trip_s if (r.core_c >= p.trip_c and not r.tripped) else ...` (no re-arm while down):
251 passed. Behaviour change: a rack held above `trip_c` by a hot room restarts for one tick every `trip_s` and
re-trips, so the fan runs one tick in 300. 8a34f1c's message claims "the rack stays above its limit and down".
Proposed fix (unverified): extend the trip test with a down rack in air above `trip_c` for longer than `trip_s`,
asserting it stays tripped and sheds no dissipation.

### E5 NIT: `spikes/slice2/slice2_server/los.py::PASSING`'s "glass does not, for now" is not pinned

`test_a_wall_stops_the_ray_unless_it_passes_and_glass_does_not_for_now` passes its own `passing={AIR}`, so the
GLASS case shows only that any non-passing material blocks. Planting `PASSING = ("air", "glass")`: 251 passed. No
glass stands in the alley yet, so nothing ships wrong today; when the window lands (plan §3.1) R5's rule has no
test. Proposed fix (unverified): assert on `los.PASSING` (or build `passing` from it in the test).

### E6 NIT: `spikes/slice2/slice2_server/room.py::plume_excess_k` returns the cap at any horizontal distance

`if height <= 0.0: return max_excess_k` comes before the Gaussian, so a fire whose virtual origin is above the
intake reads 800 K at the intake from anywhere in the alley. Unreachable in this scene: under the 500 kW limit the
largest virtual origin is about 0.3 m (the crate), while the intake is 1.6 m over the dumpster's top. Becomes live
if a taller fuel or a lower intake is authored. Proposed fix (unverified): apply the cap only within the fire's
footprint radius, or treat the point as outside the plume beyond it.

### E7 NIT: `spikes/slice2/slice2_server/room.py::step`'s sealed branch has no caller on the shipped path

`conductance <= 0` needs `envelope_w_k == 0`, which `config._section` refuses (`_positive`); the only caller is
`test_a_sealed_unventilated_room_only_accumulates_the_racks_heat`, with params the loader would refuse. Either drop
the branch or let the loader accept 0 and test it through `parse_room`.

### E8 NIT: `spikes/slice2/data/room.yaml` rack `start_c` comment overstates

"at that offset over the room's start, so a session opens without a transient": with the fan on (all session today)
the room's own steady state is 20 + 3000 / (0.5 * 1005 + 50) = 25.4 C, so room and rack both drift about 5.4 K over
tau = 200000 / 552.5 = 362 s in every unlit session (dc9f7a4's own "21.5 C unlit at 2 min" is that drift). Gamey and
harmless; the comment should say the rack starts at its offset over the room, not that the session has no transient.

## Claims checked and held

Commit messages, run on the export:

- **8a34f1c, measured numbers.** Lit dumpster, fan on, vendor's charge 0 (the test's `NO_DOUSE`): room 49.2 C and
  intake 223.1 C at 120 s; room 105.3 C at 420 s; rack trips at 436.5 s; at 900 s the room is 93.1 C and the rack
  92.0 C, tripped. All match the message. Dumpster peak 411.6 kW reached at 90 s; `peak_power_w` 428.5 kW, under
  500 kW, as alley.py says ("near 430 kW").
- **8a34f1c, guard proofs**, re-planted: a tripped rack still dissipating (1 red,
  `test_a_rack_over_its_limit_trips_stops_dissipating_and_restarts_once_cool`); the fan ignoring the trip (1 red);
  the sight ignoring the target's own region (4 red, including the committed fixture's replay and the redacted
  replay). All match.
- **d44ed7a**: `HESKESTAD = 9.5` turns 4 room tests red, as claimed. I re-derived the leading factor by hand: 24.93
  for Q_c in kW at 293 K, the handbook's 25 rounded. With Q = 395 kW, z0 = 0.108 m, height 1.49 m, the centreline
  is 543 K, b = 0.302 m, and 0.3 m off axis gives 202 K: the 223 C intake follows.
- **712c013**: planting the `say` text unblanked, and separately the line text unblanked, each turns
  `test_every_say_and_vendor_line_is_blanked_to_its_own_length` red (plus the matching refusal case). The server
  logs only parsed intents (`server._handle` appends after `parse`), and `say` takes exactly `{type, text}`
  (`intents._keys`), so no other key can carry the player's words past the redactor. `server._log_line` writes
  compact separators, so re-serialised records keep the original's form. `spikes/slice2`'s copy of `redact.py`
  differs only in its import.
- **9a9197b**: `SHA256SUMS` verifies all six logs. A scan of every string in them: 29 `say` intents and 74
  vendor lines (103, as claimed), every `text` value only `x`; the other strings are digests, intent types, vendor
  states, the slice's committed canned lines, persona and model name, and a loopback model host. No path, hostname
  or address. Each redacted log replayed at its named commit (export of a147467 for session 1, 6e105cc for the
  rest, `PYTHONPATH` at that export's `src`): all six print MATCH.
- **29e004f wiring**: pyproject `testpaths` and per-file ignores, prepush's ruff lines, `SPIKE_HOST` and
  `MUST_SCAN_SPIKES`. Planting `time.time()` at import in `slice2_server/rack.py` turns
  `test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism` red, so the scan covers the new modules.
- **dc9f7a4 / da5d852**: the plan now says north wall and "copy, ruled 2026-12-13" (§3.1, §6, §10), as the
  messages say. Plan is 2,017 words, under the plan budget.
- **HUD**: `main.gd` imports and passes `--check-only` under Godot 4.7.2 in the export (HOME moved into the
  scratchpad). Nothing in the gate loads the spike's GDScript, as dc9f7a4 says.
- **Suite and lint**: `spikes/slice2/tests` plus `spikes/slice/tests/test_redact.py`, 260 passed. ruff check and
  format clean on both spikes. Branch coverage over the run: `room.py`, `rack.py`, `los.py`, `view.py`, `alley.py`
  and slice 1's `redact.py` 100%; the new lines in `sim.py`, `metrics.py`, `config.py` and `fire.py` all covered
  (the misses listed are pre-existing lines). E1 and E2 are why coverage here overstates protection.

Not checked: the reach figures of the LOS property tests (E3: not reproducible without a seed), and the originals'
replays (they are off the repository by design).
