# Slice 2 build, delta round 3: Executor

Reader: Executor lens (`docs/code_review.md`). Diff: the fold commit ea40925 only (`git diff b0d95db ea40925`),
against delta 2's `delta2_executor.md`.

Method: `.venv/bin/pytest spikes/slice spikes/slice2 tests/test_playtest_logs.py -q` in the worktree: **612 passed, 1
skipped** (33 s); the skipped test is the fixture replay, which passes under `MAXIM_OVERDRIVE_ALL_TIERS=1` (39 passed
in `test_slice2_metrics.py`, the replay 8.2 s by `--durations`). Plants: an export of ea40925 (`git archive`) under
`<scratchpad>`, each plant one exact string replacement in a fresh slim copy (`pyproject.toml`, `src`, `data`, both
slices, `tests/test_playtest_logs.py`), run with the worktree's `.venv`, `PYTHONDONTWRITEBYTECODE=1`,
`-p no:cacheprovider`, against that slice's whole tests directory; an unplanted copy passed (with the tier variable,
so the fixture replay ran). Traces: the committed fixture replayed tick by tick through `metrics.read_log` and `Sim`.
`scripts/lint_standards.py --base origin/main`: PASS, 0 findings; ruff check and format over the gate's paths: clean.
Nothing in the worktree was edited except this file and `delta3_wire.md`.

**Counts: 0 BLOCKER, 1 SHOULD-FIX, 3 NIT.**

## The commit's claims, reproduced

| Claim | Result |
|---|---|
| the rack trips at tick 4223, 413 s after lighting | reproduced: first tripped tick 4223; the dumpster's kindle is at tick 92 (tick 51's lights the crate), so 413.1 s |
| the fan's air peaks at 207 C | reproduced: 207.35 C at tick 1014 |
| room 50.8 C two minutes after lighting | reproduced: 50.82 C at tick 1292 on the fixture (`_run(kindle=True, ticks=1200)`: 50.69 C) |
| shipped share 0.352 → 0.340 | 0.3405 in `_run(kindle=True, ticks=1200)` (395 kW); see DY4 for "at the peak" |
| the six committed logs re-redact byte for byte | reproduced through both slices' `redact_log` (changed counts 6, 0, 8, 6, 37, 46, output identical); the slice 2 fixture too |
| the full replay is slow under the tier variable, which the gate sets | yes: `@pytest.mark.slow` plus a skip without `MAXIM_OVERDRIVE_ALL_TIERS`; `scripts/prepush.sh` runs pytest with `MAXIM_OVERDRIVE_ALL_TIERS=1` and `testpaths` includes `spikes/slice2/tests` |
| each listed reader check, planted out, is red | all but one: see DY1 (the tick range) |
| room plants (old in-flame read, unsplit flow) red | reproduced (table below) |
| `test_playtest_logs` plants (old meta skip, open key set) red | reproduced |

## New findings

### DY1 SHOULD-FIX: `spikes/slice2/slice2_server/logbook.py::check` and its helpers (and slice 1's copy): six value checks have no refusal case, and the tick bound is held in slice 2 only by a test that hangs

Planted out one at a time, each leaves the slice's whole suite green, in both slices:

| Plant (in `logbook.py`) | slice 2 | slice 1 |
|---|---|---|
| `_is_stats`: drop `all(map(_number, stats.values()))` | green | green |
| `_is_meta`: drop `all(_tick(v) for v in engine.values())` | green | green |
| `_is_meta`: drop `_number(meta["tick_s"])` | green | green |
| `_is_meta`: drop `isinstance(meta.get("data", {}), dict)` | green | green |
| `_check_line`: `why is None or isinstance(why, str)` → `True` | green | green |
| `_is_end`: drop `len(digest) == 64` | green | green |
| `_tick`: `0 <= value <= MAX_TICK` → `0 <= value` | **hung**: killed after about 10 min at 1.8 GB | green |
| `_is_end`: drop `not _tick(end["tick"])` | redact case red, then the suite hangs as above | red |

The existing cases miss these because each hostile case also breaks a check earlier in the chain:
`{"stats": {"ticks": "SECRET"}}` has the wrong key set, `"SECRET"` as a digest isn't hex. The only case past
`MAX_TICK` is `test_a_damaged_log_is_refused_by_name`'s end tick of 10⁹ in slice 2, which with the bound gone builds
the billion-tick replay the bound exists to prevent, so the gate would hang rather than fail; slice 1 has no such
case. The commit's "planted out ... the tick range ... each red" doesn't reproduce as stated.

Failure scenarios: a later edit loosens `_is_stats` (stats are copied verbatim by the redactor, never blanked), and a
stats record with the right keys and a string value carrying a player's words is written to the public copy with the
redactor's suite green (the committed-log scan would catch it only after the file is written). A `why_canned` of `5`
passes the reader with the check gone and the redactor then crashes in `_blank` with a `TypeError`, the "refuse,
never crash" contract broken. Removing the tick bound hangs `scripts/prepush.sh` instead of turning it red.

Fix (verified in slice 2): add to `test_a_record_it_cannot_read_is_refused_and_nothing_is_written` eight cases that
go through `logbook.read` only, never a replay: stats with every key and `"ticks": "SECRET"` (`"a stats record"`);
`engine` `{"tick_us": "SECRET", "physics_every": 1}`, `"tick_s": "SECRET"`, `"data": "SECRET"` (each `"a meta
record"`); a line with `"why_canned": 5` (`"a line's text"`); a 63-character hex digest and an end tick of `864001`
(each `"an end record"`); `{"tick": 864001, "intents": []}` (`"a tick"`). Unplanted: 62 passed. With each of the
eight plants above, run against `test_slice2_redact.py` alone: each red, and the tick-bound plant finishes in
seconds. Slice 1 holds the same code; the same cases there are unverified.

### DY2 NIT: the commit reformats fifteen files outside the slice without saying so

`spikes/physics/solid/` (10 files) and `spikes/specgen/labelling/tools/` (5) change in ea40925. I parsed each file's
before and after with `ast`: every one is AST-identical (formatting only), and `origin/main` still holds the old
bytes. These paths are outside the gate's `ruff format --check` list, and the commit message doesn't mention them.
Failure scenario: a session later reopens either spike from `main` and edits one of these files; this branch's merge
then conflicts on whitespace in another spike's code, with nothing in the history to say why the slice touched it.
No remote branch touches them today. Fix (unverified): drop the fifteen files from the branch, or name the reformat in
the next fold's message.

### DY3 NIT: `spikes/slice2/slice2_server/intents.py::_keys` (and slice 1's): NIT1's `shown()` echo is untested

Planting `shown(raw.get('type'))` → `raw.get('type')` or `shown(sorted(raw))` → `sorted(raw)` leaves each slice's
suite green. A refusal can then echo an unbounded key list or type into the error reply and the server's stdout.
Fix (unverified): one parser case with a 10,000-character key that asserts the message stays under `shown`'s bound.

### DY4 NIT: "at the dumpster's peak ... the shipped share moves 0.352 → 0.340" names the wrong moment

0.340 is the share in `_run(kindle=True, ticks=1200)`, where the plume is 395 kW. On the fixture the fire peaks at
411.6 kW (tick 992), where the share is 0.327. Nothing depends on it; the test asserts the formula, not the number.
Say "at 120 s after lighting" or quote the peak's figure.

## Planted faults

| Mechanism | Plant | Result |
|---|---|---|
| `room._share` in the flame | read at `at.z_m`, not `max(at.z_m, tip)` | red (3: in-flame, two plumes, fixture replay) |
| `room.draws` flow split | `_share(f, at, flow_kg_s, ...)` | red (2: two plumes, counted once) |
| eq. 3.18 | `1.4` → `1.41` | red (closed form, fixture replay) |
| excess split | `capped` without `e / total` | red (off-axis draw) |
| `logbook` work_j, end keys, digest hex, line source, type, state, text, stats keys, engine keys, versions, meta keys, meta place, why, client word (slice 1; slice 2 red by an `F` the summary didn't name), crash, NaN, repeated key, tick < 0, overflow, record keys, intents list, intent dict, intent parse, timing, reply flag, UTF-8, not a dict, dx_m | each removed | red in both slices |
| `logbook` six value checks, tick bound | removed | **green or hung** (DY1) |
| `wire.decode` digit limit, recursion | handler removed | red in both slices |
| `intents._number` overflow | `try` removed | red in both slices |
| `intents._keys` `shown()` | removed | **green** (DY3) |
| `test_playtest_logs` meta skip, open keys, meta place, version regex, `_unique`, digest hex | each loosened | red |

## Fold status, delta 2 Executor (reviewer's, read from the tree at ea40925)

| Finding | Status | Evidence |
|---|---|---|
| DX1 four redactor checks untested | fixed | the checks moved to `logbook.py`; cases for `work_j`, a 64-`S` digest, `source` and `type` are in both slices; each plant red (cases 34, 35, 38, 39, 40). Other checks of the same kind are still untested (DY1) |
| DX2 6 s replay unmarked | fixed | `@pytest.mark.slow` and the tier skip; the gate sets the variable; 8.2 s under it |
| DX3 "47 C" doesn't reproduce | fixed | the commit leads with the correction; 50.8 C reproduces |
| DX4 `_intake_c` start unpinned | fixed | `test_before_its_first_tick_the_sim_reports_the_alleys_air_at_the_intake` asserts it equals `outdoor_c` |
| DX5 stray colon | fixed | `logbook._check_intents` says "intents that aren't a list" |
| DX6 round-number bands | fixed | `0.25 < share < 0.5` and `1.0 < flow < 3.0` are both gone |
