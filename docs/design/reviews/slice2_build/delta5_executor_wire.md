# Slice 2 build, delta round 5: Executor and Wire integrity

Reader: Executor and Wire integrity lenses (`docs/code_review.md`), one reader for both. Diff: the fold staged on
6a66ca5 (`git diff --cached HEAD`, not yet committed: signing waits on the owner), against `delta4_executor.md` and
`delta4_wire.md`, with its draft message. The owner ruled this the last round (O135): BLOCKERs fold, anything smaller
becomes a backlog row or a known gap with a trigger, so each finding below proposes one.

Method: the suites in the worktree; plants in an export of the staged tree (`pyproject.toml`, `src`, `data`, both
slices, `tests/test_playtest_logs.py`) under `<scratchpad>`, each plant one exact string replacement restored after its
run, with the worktree's `.venv`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, `-x` and a 300 s subprocess
limit, against the planted slice's whole test directory (plus the log scan for the reader's bound). Probes in a second
export. Nothing in the worktree was edited except this file.

**Counts: 0 BLOCKER, 2 SHOULD-FIX, 2 NIT.**

## The message's claims, reproduced

| Claim | Result |
|---|---|
| "1064 pass with MAXIM_OVERDRIVE_ALL_TIERS" | reproduced, but only for the set delta 3's message named (both slices, `tests/test_playtest_logs.py`, `test_determinism`, `test_isolation`, `test_tooling_config`): 1064 passed in 95 s. The set this round's brief names (both slices and the log scan) gives **827 passed** in 27 s, 157 more than delta 4's 670. The message doesn't say which set (NIT DA4) |
| the fixture replays as committed; the rack trips at tick 4223 | reproduced: `session_slice2-log-4.jsonl` is untouched by the diff; its replay matches the recorded digest; stepping it, `rack.tripped` is first true after the step that takes tick 4223 (the sim's clock reads 4224 then), inside `FIXTURE_TICKS = 4300` |
| each new check planted out turned a test red | reproduced for every check but the reader's tick bound (SHOULD-FIX DA1). Table below |
| SPACINGS_M is (0.2,), one per package, metrics keeps no copy | reproduced: both `__init__.py` carry it, `metrics.SPACINGS_M` and `_spacing` are gone, `__main__ --dx` takes its choices from the package, and the reader refuses 0.1, 0.15, −0.2 and 0 as "a grid"; putting 0.1 back is red in both slices |
| the end stays ended after the leaving; a clean end comes after the last intents' tick | reproduced (DZ1, WZ1 below) |
| a data fuzzer gives zero crashes (402/21, 346/16) and 38 of 43 reader mutants red | **not reproduced as stated**: the fuzzer and mutation tool aren't in the tree. In their place I swept every bounded field to each end of its range through the reader and, when the reader took it, a session of the slice's own fixture script (700 ticks, both kindles in slice 2, the kindle in slice 1). Slice 2: 17 refused, 112 ran, **1 crash**; slice 1: 15 refused, 96 ran, **1 crash**; both the same field (SHOULD-FIX DA2). The reader itself raised nothing but `LogRefused` |
| ruff | `ruff check spikes/slice spikes/slice2 tests`: clean; `ruff format --check` on the same: 170 files formatted. mypy's `files` are `src`, `tests` and `scripts`, so the gate doesn't type-check the spikes; nothing to run for this diff |
| the six committed playtest logs | slice 1's `redact_log` on each gives its own bytes back (changed counts 6, 0, 8, 6, 37, 46). Five replay to their recorded digest on this tree; `20261124T102756` doesn't, as its README says (it replays on `a147467`). All six pass the new bounds and the world build |

## Wire: the log's contract after the fold

| Contract | Producer | Consumers | Checked |
|---|---|---|---|
| The session's last tick | `Server.run` stops at `min(ticks, logbook.MAX_TICK)`; `close` logs end at `sim.tick` | `logbook._tick`, `_is_end` (`<= MAX_TICK`) | A real run of each slice's server to the bound, with a move injected at `MAX_TICK − 5`: see "A session at the bound" below. The edge is untested (DA1) |
| Order after the end | `close`: end or crashed, then `_drop`'s leaving | `_Order.see` (now sticky), `metrics._parts` | Real logs: a crash inside `sim.step` (intents at 184, crashed 184, left 184) and a crash after the step (intents 145, crashed 146, left 146), both with an authed client: each reads, redacts (1 record changed), and replays through the crash's tick (185 and 147 ticks). End, left is the stop test's real log. The three accepted cases of DZ1 are now refused |
| A clean end's tick | `_tick` logs intents at N, then steps; the stop is checked only between ticks, so end is at N+1 or later | `_Order`: end tick > last intents' tick | Every server path holds it: an exception in `_tick` after the intents line is a `BaseException`, so `__main__` writes crashed, never end. A crash may share the tick, and is allowed to |
| Meta: grid and world | `log_meta(dx_m)` with `dx_m` from `--dx`, whose choices are `SPACINGS_M` | `_check_meta`: grid in `SPACINGS_M`, then `Sim(cfg, dx_m)`; `read_log` now trusts both | `read_log` lost its `try` around `config.parse`, `_spacing` and `_parts`. Each thing it caught is now refused in the reader first, and `_parts` only reads ticks and intents the reader has parsed, so no `ValueError` reaches `__main__` that didn't before. The extra `Sim` costs about 7 ms a read |
| Data bounds | `config.raw()`, logged through JSON | `config.parse` (`_bounded` by field name) | Every shipped number sits inside its range (test, and the six logs' data pass). A field name shared by sections takes one range: six are (`reach_m`, `capacity_j_k`, `start_c`, `h_a_w_k`, `trip_c`, `trip_s`, across body, room and rack), each the same kind of quantity, so one range fits today |
| Redactor's reach | `redact_log` | the owner | Refuses a log at another version, now said in both docstrings (WZ2) |
| Wire messages | `wire.py`, `intents.py` | the client | Untouched by the diff (`--stat` lists neither); no message, code or text changes. A session that hits the bound ends as a stop does: the socket closes, no new message |

### A session at the bound

Each slice's real `Server`, no client, run at test pacing to `MAX_TICK − 5`, a move put in its queue, then `run()` with
no tick count, then `close()`: both stop at tick 72,000 on their own (slice 2 in 77 s, slice 1 in 130 s of wall time),
log the move at 71,995 and the end at 72,000, and the log reads, redacts (0 records changed) and replays to its
recorded digest (42 s and 59 s here, faster than O135's 3.4 minutes). So the shipped pair holds today; nothing tests
it (DA1). A first attempt ran on a copy taken while a plant was in place (`Server.run` without the bound) and ran on
past the bound, as that plant should; the crash probes above ran on the same copy, which the plant doesn't touch
(they pass a tick count).

## Fold status of delta 4's Executor and Wire findings (reviewer's, read from the staged tree)

| Finding | Status | Evidence |
|---|---|---|
| DZ1 SHOULD-FIX, the end forgotten after the leaving | fixed | `self.ended = self.ended or …`; end, left, intents and crashed, left, crashed are in both slices' refusal lists; the non-sticky plant is red in both. Residual, unchanged and already named: end, left, left is accepted; the server writes one leaving at most |
| DZ2 NIT, a jumpy draw at or below the fuel's top | fixed | `_share` returns 0 at or below the fuel's top. Re-run of delta 4's sweep (10 kW convective, 0.6 m disc, top at 1.0 m, 0.5 kg/s): 0 W at 0.5, 0.99 and 1.0 m, then 268, 2,680 and 10,000 W at 1.001, 1.01 and 1.05 m; for 288 kW, 0 then 153, 1,533, 7,667, 30,670 W rising to 94,143 W at 2.0 m. Continuous at the top and monotone. The new test covers four fires at and below the top; removing the guard is red |
| DZ3 NIT, the `whole <= 0` branch untested | fixed | Removing the branch is red (a division by zero in the new two-fire test). Changing its value (`return 0.0` to `7.0`) stays green, and can't fail: `draws` multiplies the share by `convective_w`, and `whole` is zero only when `convective_w` is (above the fuel the height over the virtual origin is positive, since the flame's tip lies above it; reasoned from Heskestad's coefficients, not swept), so the value is an equivalent mutant |
| WZ1 SHOULD-FIX, a line after the leaving replays as another session | fixed | same change as DZ1; a log of end, left, intents is refused by `logbook.read`, so `_parts` never sees it |
| WZ2 NIT, the redactor refuses an older version | fixed | both redactors' docstrings say a log at another version is refused and why; the playtest logs' README is unchanged, which the docstring half I offered didn't need |

## New findings

### DA1 SHOULD-FIX: `spikes/slice2/slice2_server/logbook.py::MAX_TICK` and `_tick` (and slice 1's): the bound the server stops at is never checked against the reader

The fold's guarantee is that "the server never writes a log its own replay refuses": the server stops at `MAX_TICK` and
logs its end there, and the reader takes a tick `<= MAX_TICK`. The only test is `test_a_session_ends_at_the_log_readers_bound`,
which monkeypatches the server's copy of `MAX_TICK` to 5, so the reader's side never meets the value. Two plants stay
green in both slices (slice 2: 466 passed; slice 1: 386 passed, each with the log scan):

- `value <= MAX_TICK` → `value < MAX_TICK` in `_tick`: the reader now refuses the end the server writes at its stop.
  Failure scenario: a playtest that runs the full two hours writes `{"end": {"tick": 72000, ...}}`, and both
  `replay` and `redact` refuse it ("an end record the server doesn't log"); the session's numbers are lost to the
  slice's own tools.
- `MAX_TICK = 2 * 3600 * 10` → `24 * 3600 * 10`: the owner's ruling (O135) is undone and nothing notices; the server
  runs a day again.

So the message's "each new check was planted out and turned a test red" is false for this one. Proposed fix
(verified in the export): a reader-only case that asserts `MAX_TICK == 72000`, that an end at `MAX_TICK` redacts, and
that one at `MAX_TICK + 1` is refused as "an end record". Unplanted it passes; each plant above turns it red.
Proposed trigger under O135: a backlog row, due at the next change to `logbook.MAX_TICK`, `_tick` or `Server.run`'s
stop, or when slice 3 copies the logbook, whichever comes first.

### DA2 SHOULD-FIX: `spikes/slice2/slice2_server/config.py::BOUNDS` (and slice 1's): `burnout_fraction` at its upper bound crashes a session at its first kindle

`burnout_fraction` takes `_FRACTION`, whose top, 1.0, is inclusive. At 1.0 a kindled fuel is out on its first
burning step (`fuel_kg − burned <= 1.0 · fuel0_kg` always holds), the fire asks the engine to put out a region that
never burned, the applier refuses, and `sim._run_engine_tick` raises `RuntimeError` ("the applier refused the douse on
the crate: nothing is burning on the crate"). The reader takes the data and builds the world, so the log reads, then
replay crashes at the kindle: slice 2 at tick 51 of its fixture's script, slice 1 at tick 32 of its own. A live
session crashes the same way, and the server writes "crashed". 0.9, 0.99, 0.999, 0.9999 and 0.99999 all run. This is
the class SF2 was folded to close (O135 cites "a tuning typo ... would have crashed a live playtest at its first
kindle"), and it is the only one of 129 range ends in slice 2 and 111 in slice 1 that does it. It isn't reachable with
the shipped data (0.05). Proposed fix (verified in part): give the field a range below 1, such as `(1e-6, 0.5)`;
both slices' config and redact tests pass with it (201 passed in slice 2), and 1.0 is then refused by the bound by
construction. A case in the refusal list would hold it (unverified as a test). Proposed trigger: a backlog row, due
at the next edit to a `fuel.yaml` fire section or slice 3's data reader, whichever comes first.

### DA3 NIT: `spikes/slice2/tests/test_slice2_redact.py::test_a_record_it_cannot_read_is_refused_and_nothing_is_written` (and slice 1's): the radiant fraction case is filed as one the world refuses

The comment over the three new data cases says they are "data the parser takes and the world refuses", but
`radiant_fraction=3` is refused by the parser's bounds (the case matches `fire.radiant_frac`), before any world is
built. A reader of the list takes it as a test of the world build; the `Sim build off` plant is held by the other two
cases. Proposed trigger: fold the comment with DA2's row.

### DA4 NIT: the draft message's test count names no set

"1064 pass with MAXIM_OVERDRIVE_ALL_TIERS" is the count for both slices, the log scan, `test_determinism`,
`test_isolation` and `test_tooling_config`; the brief's command gives 827. Failure scenario: a later reader reruns
the obvious command, gets 827 and reads it as lost tests. Proposed fix: name the set in the message before it is signed
(no code). The message also cites fuzzer and mutation numbers from a tool that isn't in the tree; saying so (or
where it lives) lets the next reader rerun them.

## Planted faults

| Mechanism | Plant | Slice 2 | Slice 1 |
|---|---|---|---|
| `Server.run`: the bound | `last` without `MAX_TICK` | red | red |
| `Server.run`: the bound | `MAX_TICK + 1` | red | red |
| `logbook._tick`: the edge | `<` for `<=` | **green** (DA1) | **green** (DA1) |
| `logbook.MAX_TICK`: the ruling | a day | **green** (DA1) | **green** (DA1) |
| `_Order`: sticky end | `self.ended = "end" in record or …` | red | red |
| `_Order`: clean end after the intents | removed | red | red |
| `_Order`: clean end after the intents | `>=` for `>` | red | red |
| `config._bounded` | never refuses | red | red |
| `BOUNDS`: one range | `radiant_fraction` to 10 | red | red |
| `BOUNDS`: substeps | top to 10¹⁶ | red | red |
| `_check_meta`: grid | removed | red | red |
| `SPACINGS_M` | 0.1 back | red | red |
| `_check_meta`: the world build | removed | red | red |
| `sim._fuels`: the named error | removed | red | red |
| `room._share`: DD1 guard | removed | red | n/a |
| `room._share`: `whole <= 0` | removed / value 7.0 | red / green (equivalent, DZ3) | n/a |
| DA1's proposed test | against the two green plants | red, red; green unplanted | not run |
| DA2's proposed range | `(1e-6, 0.5)` | config and redact tests green | not run |
