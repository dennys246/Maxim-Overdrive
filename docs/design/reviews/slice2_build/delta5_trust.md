# Slice 2 build, delta round 5: Trust boundary

Reader: Trust boundary lens (`docs/code_review.md`, delta round). Diff: the staged fold on 6a66ca5
(`git diff --cached HEAD`), outside `room.py`: both slices' `logbook.py`, `config.py` (`BOUNDS`, `_bounded`,
`_section`), `sim.py::_fuels`, `server.py::Server.run`, `metrics.py::read_log`, `redact.py`, `__init__.py::SPACINGS_M`,
`__main__.py`, and their tests. Probes, plants and the fuzzer ran with the worktree's interpreter
(`PYTHONDONTWRITEBYTECODE=1`) in two copies of `git archive HEAD` with the staged diff applied, under `<scratchpad>`
(one for the fuzzer, one for plants, each plant restored before the next). Nothing in the worktree was edited apart
from this file.

This is the last round (O135): its BLOCKERs fold, and anything smaller becomes a backlog row or a known gap with its
trigger. Each finding below proposes one.

Counts: BLOCKER 0, SHOULD-FIX 2, NIT 2 (and delta 4's NIT 1, still open, with how to record it).

## What was checked and holds

- The two slices' `logbook.py` are still one file with their package names swapped (diffed after renaming).
- Baseline on the copy: `spikes/slice/tests`, `spikes/slice2/tests` and `tests/test_playtest_logs.py`, 826 passed,
  1 skipped. The six committed playtest logs re-redact byte for byte through slice 1's folded reader (run, compared);
  all six are at `dx_m` 0.2, so `SPACINGS_M = (0.2,)` refuses none of them.
- The reader's new cost: `logbook.read` of slice 2's fixture, with the `Sim` it now builds, takes 0.01 to 0.05 s.
- Plants, one at a time, against each slice's redact, metrics, config and server tests (19 per slice, 38 in all):
  every one red except one (SF2 below). Red in both slices: the nine checks delta 4 SF4 listed (`_number`'s and
  `_whole`'s bool checks, `_is_meta`, `_is_end`, `_is_stats` and `_check_line` taking a non-dict, the digest's `str`,
  the versions' `str`, `"crashed" in record`); the sticky end (`self.ended = "end" in …` back); the end-after-intents
  rule; the grid's `in SPACINGS_M`; the `Sim(cfg, dx_m=…)` build; the `_bounded` call in `_section` and its comparison;
  the `_fuels` material-name check; the server's `min(ticks, MAX_TICK)` (as `ticks` alone, the new server test fails
  in about 35 s on its 30 s join); and `radiant_fraction`'s bound widened to `1e9`.
- `Server.run` stops at `MAX_TICK`; `serve` then closes cleanly, so the end is logged at 72,000, which `_tick`
  accepts (`<= MAX_TICK`), and the stats a last tick logs carry 72,000 too. No record the server writes at the bound is
  refused.
- Material names: `_fuels` now refuses an unknown material by `shown(name)`, so delta 4's 100,002-character
  `KeyError` echo is gone; the reader wraps every data and world refusal in `shown(str(exc))`.

## Fuzzer: the commit's zero-crash claim

I rebuilt a fuzzer of single-value changes of `config.raw()`: every numeric leaf (69 in slice 2, 59 in slice 1, the
objects' shares included) set in turn to delta 4's six values (`1e308`, `1e-300`, `1e15`, `10**30`, `1e-9`, `1e9`)
and, where `BOUNDS` names the field, to its low and its high edge; plus each fuel material deleted, one added (a copy
of wood as `zzz`), each object deleted and one added. Each mutant became a log: the fixture's meta with the mutated
data, the fixture's intents (moves, two kindles, an Overdrive strike, by tick 92), and an end at tick 1,200. Each was
read by `logbook.read`, and each the reader took was run through `metrics.session_metrics` under a 120 s alarm.

| Slice | Mutants | Refused by the reader | Replayed clean | Crashed in replay | Timed out | Crashed in the reader |
|---|---|---|---|---|---|---|
| slice 2 | 551 | 418 | 132 | **1** | 0 | 0 |
| slice 1 | 472 | 360 | 111 | **1** | 0 | 0 |

On delta 4's six values with the structural mutants alone, the commit's claim reproduces: slice 2, 421 mutants, 401
refused, 20 replayed clean, no crash; slice 1, 360, 345 refused, 15 clean, no crash (the commit's 423 and 362 differ
from mine by a couple of structural mutants; its set wasn't listed). Refusals were by name: "data
this slice can't run on" (`config.parse` with its bounds) or "a world this slice won't build" (16 per slice: the
stall in a solid, the action limits, an unknown material).

The one crash in each slice is a value the bounds take: `fuel.fire.burnout_fraction` at its upper edge, `1.0` (SF1).

## Findings

### SHOULD-FIX 1: `config.py::BOUNDS` with `fire.py::Fire.step` (both slices): `burnout_fraction` 1.0 passes the reader and crashes replay and a live session at the first kindle

`burnout_fraction` is bounded by `_FRACTION`, `(1e-6, 1.0)`, inclusive. At 1.0, `Fire.step`'s burnout test
`fuel.fuel_kg - burned <= burnout_fraction * fuel.fuel0_kg` is true on a fuel's first burning tick (its fuel is
whole, so `fuel_kg <= fuel0_kg`), so the fire issues an `out` decision for a region it never sent an `Ignite` for;
`Sim._apply` submits an `Extinguish`, the applier refuses it ("nothing is burning on the crate"), and
`Sim._run_engine_tick` raises `RuntimeError`. Run (slice 2, fixture intents, 1,200 ticks, `observe` directly):
1.0 raises; 0.9999, 0.99, 0.9, 0.7 and 0.5 replay clean. Slice 1 the same (`sim.py:125`).

Failure scenarios: (a) a hostile or mistyped log's data with `burnout_fraction: 1.0` is accepted by `logbook.read`,
so `redact` writes it with exit 0, and `metrics` on the copy prints a traceback rather than exit 2 (`read_log` lost
its `try`, and `__main__` catches only `LogRefused`); (b) a tuning file set to 1.0 loads (`config.load` takes it) and
the server crashes at the first kindle, ending a playtest. This is the class delta 4 SF2 and O135 (1) were meant to
close, "the world's own checks refuse by name", reopened by an inclusive edge, and the commit's "zero crashes" holds
only for a fuzzer that never tried the bounds' own edges. No text leaks; the crash is loud.

Root cause: the bounds were chosen as plausible spans, and nothing runs the world at them. The one test that would
have caught this, a fuzz of the bounds' edges through replay (delta 4 SF2 asked for "a fuzz like the one above in
each slice's tests"), wasn't committed; `test_a_number_outside_its_bounds_is_refused` checks `config.parse` outside
the bounds, never the world inside them.

Fix (verified in part): `burnout_fraction`'s upper bound below 1 (the shipped value is 0.05, the tile spec's rule;
0.9999 replays clean, run as above). Unverified: a slow-marked test per slice that sets each `BOUNDS` field to its
low and high edge and replays the fixture's first ~1,200 ticks without an exception (about 140 replays a slice; my run
took a few minutes with eight processes).

Proposed record under O135: this is one line, and the commit message claims it fixed; I'd fold the bound and correct
the claim rather than defer it. If deferred: a known gap, `kind: trust-boundary`, "a data value inside the bounds
crashes replay", with these numbers; trigger: the next change to either slice's data, `BOUNDS` or `Fire.step`, or
before the next slice 2 playtest, whichever is first; it closes with the edge fuzz above.

### SHOULD-FIX 2: `logbook.py::MAX_TICK` (both slices): the owner's two-hour bound isn't held by any test

Plant: `MAX_TICK = 24 * 3600 * 10` (delta 4's value back). Both slices stay green: slice 2's four test files, 269
passed, 1 skipped; slice 1's, 240 passed. The redact case for the tick bound is still
`'{"tick": 864001, "intents": []}'`, "a day of play and one tick", which is refused under either bound, and the new
server test monkeypatches `server.MAX_TICK` to 5, so it holds the stop, not the value. O135 (2) ruled the value; the
commit message says "each new check was planted out and turned a test red", and "38 of 43 mutants red … 5 survivors,
each equivalent": this mutant survives and isn't equivalent (a log at tick 100,000 is then accepted and replays for
about 41 minutes, delta 4 SF3).

Fix (verified): the case at `72001` (and its comment, "two hours of play and one tick"). In the plant copy, slice 2's
redact tests with that case: 92 passed on the fold; with the day bound planted, 1 failed, 91 passed. Slice 1 needs the
same case.

Proposed record under O135: a test-only fold of two lines; if deferred, a backlog row under "Prove a guard by deleting
what it guards" naming `MAX_TICK`'s value as unheld; trigger: any change to `MAX_TICK` or the next fold on either
slice's `logbook.py`.

### NIT 1: `logbook.py::MAX_TICK`'s comment (both slices): "a replay of it runs about 3.4 minutes" holds for the shipped data only

The 3.4 minutes is delta 4's 2.84 ms a tick (shipped data, loaded machine) times 72,000. A hostile log picks its own
data inside `BOUNDS`. Measured on the copy (500 ticks of a moving Overdrive body, load average about 6):
shipped data 1.02 ms a tick (1.2 min at `MAX_TICK`); `substeps` 64, the bound's top, 3.57 ms (4.3 min); `substeps` 64
with `sense_radius_m` 5 m, 3.28 ms. So the worst single knob is about 3.5 times the shipped cost: about 12 minutes on
delta 4's loaded figure. Not a hang, and bounded, but O135's number isn't the reader's worst case. No crash or leak.

Proposed record: a line in the known gap delta 4 SF3 named (or a new one, `kind: performance`), "a session log holds
`metrics` and `replay` for up to about 4 to 12 minutes", with these numbers; trigger: a caller that reads a log it
didn't write unattended (a CI job over submitted logs, or the host loading a save at startup, step 7's read budget).

### NIT 2: `test_redact.py`, `test_slice2_redact.py`: the tick-bound case's comment is stale

Both say "a day of play and one tick" beside 864,001; the bound is now two hours. Folds with SF2's case; otherwise
no record needed.

## Delta 4's NIT 1: the data's strings, still unscanned and unrecorded

The fold's message withdraws the O140 citation (true: O140 rules on the vendor's lines and `say` text, not on the
meta's `data`) and leaves the exemption "to delta 5's ruling". The tree still holds it only in module docstrings
(`logbook.py`, `redact.py`: "authored text and not a player's … copied as it is"). Status: open.

How to record it: a known gap, not a backlog row (there is no standing rule it waits on a check for; it is a trust
boundary the redactor deliberately doesn't cross). `kind: trust-boundary`; title along the lines of "the redactor
copies a session log's data strings unscanned"; body: what the data holds (the four data files: the vendor's persona
and canned lines, the voice's model and host names, material and object names), that they are authored by the owner
and checked by `config.parse` only for shape and non-empty text, and that the committed logs therefore carry them
verbatim. Trigger: any data field a non-owner can write (creator content, O159 and O160's direction, or a tester's
tuning), a voice `host` that could name a private address (B45's class, the `host` field is copied into every log),
or a playtest log from a machine the owner doesn't control; whichever comes first. A reviewer reading this file
cannot set it `deferred` without that record; I set it `open` until the record lands.

## Fold status of delta 4's findings (read from the tree, staged fold on 6a66ca5)

| Finding | Status | Evidence |
|---|---|---|
| Trust SF1, executor DZ1, wire WZ1: one `left` reopens the log | fixed | `self.ended = self.ended or …`; cases end, left, intents and crashed, left, crashed in both slices; the old rule planted back is red in both (run) |
| Trust SF2: data replay crashes on | fixed in part | `BOUNDS` on every `_section` number, `max_words`, `timeout_s`; the reader builds `Sim` and refuses its `ValueError` by name; `_fuels` names an unknown material. Delta 4's 72 crashing mutants are refused (fuzzer above, both slices). An inclusive bound edge still crashes replay: new SF1 |
| Trust SF3: a day's tick bound | fixed in part | `MAX_TICK` 72,000 (O135); the server stops there and the stop is held (plant red, both). The value itself is held by no test: new SF2; the time it bounds is understated for hostile data: new NIT 1 |
| Trust SF4: nine checks survive deletion | fixed | each of the nine planted out is red in both slices (run) |
| Trust NIT1: unscanned data strings, citation wrong | open | citation withdrawn in the message; no known gap or row yet (section above) |
| Trust NIT2: intents at the end's tick | fixed | an end must be above the last intents tick; case in both; planted out red in both (run) |
| Wire WZ2: the redactor refuses other versions silently | fixed | both `redact.py` docstrings say so |

## Commit-message claims checked

- "A data fuzzer (single-value changes) gives zero crashes: slice 2 402 refused, 21 ok; slice 1 346 refused, 16 ok":
  reproduced in kind on delta 4's values (my counts differ by the mutants I added); false once the bounds' own edges
  are tried: one replay crash per slice (SF1).
- "Every reader check now has a case that turns red without it": true of every check I planted out; the 38-of-43
  mutation claim with "5 survivors, each equivalent" is not, for a value mutant of `MAX_TICK` (SF2). Their 43 weren't
  listed, so the set couldn't be rerun.
- "sim._fuels names a material the table lacks": reproduced (plant red; refusal bounded by `shown`).
- "MAX_TICK is two hours at 10 Hz (72000), and the server stops a session there": reproduced; the stop is held by a
  test, the value isn't (SF2).
- "Fold 2 offered a 0.1 m grid that the world's tunnelling check always refused. SPACINGS_M is now (0.2,)": reproduced;
  the 0.1 case is in both metrics lists, and the committed logs are all at 0.2.
- "1064 pass with MAXIM_OVERDRIVE_ALL_TIERS": not rerun at every tier; the slice suites and the playtest-log test
  passed on the copy (826, 1 skipped).
