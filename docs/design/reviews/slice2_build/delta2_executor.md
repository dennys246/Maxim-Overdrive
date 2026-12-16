# Slice 2 build, delta round 2: Executor (with Architecture's and Determinism's delta-1 statuses)

Reader: Executor lens (`docs/code_review.md`). Diff: the fold commit b0d95db only (`git diff f576dac b0d95db`),
against delta 1's `delta1_executor.md`, `delta1_architecture.md` and `delta1_determinism.md`.

Method: `.venv/bin/pytest spikes/slice spikes/slice2 tests/test_playtest_logs.py -q` in the worktree: **558 passed**
(41 s). Plants: an export of b0d95db (`git archive`) under `<scratchpad>`, one exact string replacement per fresh copy,
run with the worktree's `.venv`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`; the unplanted export also passed
558. Traces: the committed fixture replayed step by step, and the tests' `_run` helper. Nothing in the worktree was
edited except this file.

**Counts: 0 BLOCKER, 1 SHOULD-FIX, 5 NIT.**

## New findings

### DX1 SHOULD-FIX: `spikes/slice2/slice2_server/redact.py::_line`, `::_plain`, `::_is_end` (and slice 1's copy): four of the fold's new value checks have no refusal case; deleting each leaves both suites green

The commit says the redactor now checks "a line's type, state and source from their vocabularies, numbers as numbers
... end's digest as hex". Plants, each in its own copy, run against that slice's redact tests:

| Plant | slice 2 | slice 1 |
|---|---|---|
| drop `line["type"] == "npc_line" and` | 35 passed | (same code) |
| drop `and line["source"] in SOURCES` | 35 passed | 35 passed |
| drop the `work_j` `_require` | 35 passed | (same code) |
| drop `and set(digest) <= set("0123456789abcdef")` | 35 passed | 35 passed |
| for contrast: state, timing, reply, stats, meta keys, crash, client, `parse` | each red | |

The digest case in the test (`"SECRET"`) is six characters, so the length check catches it and the hex check is never
reached. Failure scenario: a later edit loosens one of these four (say, `SOURCES` gains a catch-all while adding a
third voice); a line whose `source` or a 64-character `digest` carries a player's words is copied unredacted, and the
redactor's own suite stays green. `tests/test_playtest_logs.py`'s allowlist would still catch the string fields in a
committed log, but not before the redactor has written the file, and these are trust-boundary rejection paths CLAUDE.md
asks to be tested one by one.

Fix (verified): add four cases to `test_a_record_it_cannot_read_is_refused_and_nothing_is_written` in both slices: an
`end` with `"S" * 64` as its digest (`"an end record"`), a line with `"type": "SECRET"` and one with `"source":
"SECRET"` (each `"a line"`), and `{"stats": {"ticks": 1}, "tick": 0, "work_j": "SECRET"}` (`"work"`). In the slice 2
export: unplanted 39 passed; with each of the four plants, 1 failed.

### DX2 NIT: `spikes/slice2/tests/test_slice2_metrics.py::test_the_committed_session_log_still_replays` still takes about 6 s, unmarked (DL2's residual)

DL2's duplication is gone: the two data-source tests now build a 100-tick log. But the golden now replays 4,300 ticks
(was 2,600): 5.9 s run alone, 8.0 s in the suite (`--durations`). The commit says "about 5 s". CLAUDE.md: "Mark
anything over a few seconds `slow`." Either mark it and keep a short unmarked golden, or record why the full golden
stays in every gate run (the trip at tick 4236 is the point of the fixture).

### DX3 NIT: the commit's "room 47 C at 2 min after lighting" doesn't reproduce

`test_slice2_sim_room.py::_run(kindle=True, ticks=1200)`: room 51.0 C, intake 210.9 C. On the committed fixture (lit
at tick 92), at tick 1292: 51.1 C. The other claims hold: the rack trips at tick 4236 (414.4 s after lighting); the
intake peaks at 215.5 C (the test's comment says 215); the fan's share, `1 - cells / Q_c`, is 0.475 at 136 kW, 0.345
at the 400 kW peak and 0.40 at 252 kW late in the decay, so "0.34 to 0.47 once established" is right (0.77 at 23 kW).
Probably a different scenario was measured; say which, or correct the figure.

### DX4 NIT: `spikes/slice2/slice2_server/sim.py::Sim.__init__`: `_intake_c`'s starting value is unpinned

Plant `self._intake_c = 0.0` in `__init__`: all 301 slice 2 tests pass. Before the first step `client_state` (and any
state sent before a tick) would show a 0 C intake. Cheap to pin: assert `Sim(config.load()).intake_c() ==
outdoor_c` in the readers test.

### DX5 NIT: `spikes/slice2/slice2_server/redact.py::_redacted` (and slice 1's): stray colon in a message

`_require(..., "intents that aren't a list:", where)` renders "line 3: intents that aren't a list: the server doesn't
log".

### DX6 NIT: round-number bands next to exact pins

`test_at_its_peak_the_fan_takes_its_share_of_the_plumes_mass_not_the_whole_fire` asserts `0.25 < share < 0.5` and
`test_the_plume_carries_heskestads...` asserts `1.0 < flow < 3.0`. Each sits beside an exact `rel=1e-12` pin, so
nothing is unguarded, but CLAUDE.md asks new bars to come from their source's error; label them as preconditions
(the scene is in the regime the plan assumes) or drop them.

## Planted faults

| Mechanism | Plant | Result |
|---|---|---|
| mass cap in `room.draws` | `min(f.convective_w, ...)` (no share) | red (3: two-plume, fan's share, peak share) |
| `room._share` | always 1.0 | red (3) |
| `room._share` | share × 1.1 | red (3) |
| below-flame rule in `plume_flow_kg_s` | branch removed | red (1, the closed-form test only) |
| eq. 3.17's tail | 2.9 → 3.0 | red (1) |
| eq. 3.19 | -1.02 → -1.0 | red (1) |
| debit in `sim._apply` | `- drawn_w` removed | red (2: books, peak share) |
| fan-off debit | `taken = drawn` always | red (books' fan-off half) |
| two intakes back | `intake_c()` returns `room.intake_c(...)` | red ("one intake") |
| intake with fan off | `sum(drawn) * self.fan_on` | red (`test_with_the_fan_off...` precondition) |
| `_intake_c` start | `0.0` | **green** (DX4) |
| fixture replay | `_share` 1.0; tail 2.9 → 2.9000001 | each red (`still_replays`, MISMATCH) |
| fixture replay | fan-off debit always taken | green: the fixture never switches the fan off; the books test holds it |
| observer intake | `intake_max_c = min(...)` | red in the readers file (DE4 folded) |
| `metrics._spacing` | vocabulary check removed | red (0.15 and -0.2 cases) |
| redactor values | four checks | **green** (DX1); the other eight red |
| `test_playtest_logs._strings` | lists not walked | red (2) |
| `test_playtest_logs` digest rule | hex and length check removed | red (1) |
| `test_playtest_logs` meta skip | at any depth, not only top level | green (no case has a nested `meta`; the redactor refuses one anyway) |

Other checks: the six committed slice 1 logs re-redact byte for byte with b0d95db's redactor, and so does the slice 2
fixture; `{}`, a say without `text`, a whitespace say, a move without `overdrive` and `"tick": true` are each refused
with a message through `python -m slice2_server redact`, no traceback (DE2).

## Fold status, delta 1 Executor (reviewer's, read from the tree at b0d95db)

| Finding | Status | Evidence |
|---|---|---|
| DE1 fan takes 97-100% | fixed | `room.draws` caps at `Q_c · min(1, ṁ / ṁ_plume)`; share 0.345-0.475 measured on the fixture; plan §3.3 and the commit state it; three plants red |
| DE2 `{}` intent crashes | fixed | `parse` in `_intent`; `{}` refusal case in both slices; CLI refuses with a message |
| DE3 scan by key | fixed | allowlist scan over every string outside `meta`; planted shapes red (the meta residual is Wire's WX3) |
| DE4 observer intake can't fail | fixed | dumpster burns in the test, `!= min(intakes)`; `min` plant red in the file |
| DE5 `start_c` comment | fixed | "its time constant about 7 min" |
| DE6 `strict=False` | fixed | `taken` is zeros with the fan off, `zip(..., strict=True)` |

## Fold status, delta 1 Architecture (reviewer's)

| Finding | Status | Evidence |
|---|---|---|
| DA1 two owners of the intake | fixed | `_ventilate` stores `_intake_c` once a tick; room, `view`, `Observer` read it; "one intake" assertion; plant red |
| DA2 scan fails open | fixed | `tests/test_playtest_logs.py` is an allowlist; eight shapes red; meta skipped (Wire WX3) |
| DN1 brief's exit script copy | open | `docs/plans/next_steps/slice2.md` unchanged; outside the branch's file list, no reason in the commit |
| DN2 duct not shown | open | plan open question 5 not extended; no reason given |
| DN3 convective share twice | rejected | commit: one formula, the books test holds them equal; plants of the debit go red |
| DN4 B63 trigger | fixed | B62 and B63 `lands_with` now "step 10, which deletes both spikes and closes this row" |
| DN5 bookkeeping | open (one of two) | count is `>= 6` with a step-10 comment (fixed); O134's "for good" wording unchanged |

## Fold status, delta 1 Determinism (reviewer's)

| Finding | Status | Evidence |
|---|---|---|
| DL1 no blocked ray in the golden | fixed (by the finding's alternative) | `FIXTURE`'s comment says line of sight is not reached and names the tests that hold it; no longer claims every engine change |
| DL2 three 8 s replays | fixed in part | one full replay left; it is about 6 s and unmarked (DX2) |
| DL3 reported intake outside the causal chain | fixed | the room is stepped with the stored `_intake_c`, so the reported value is the room's input; the `_share` and tail plants move the digest |
