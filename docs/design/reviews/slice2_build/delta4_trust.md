# Slice 2 build, delta round 4: Trust boundary

Reader: Trust boundary lens (`docs/code_review.md`, delta round). Diff: `git diff ea40925 6a66ca5` outside `room.py`:
both slices' `logbook.py`, `metrics.py`, `config.py` (the substeps bound), `wire.py`, their tests, and
`tests/test_playtest_logs.py`. Probes and plants ran with the worktree's interpreter (`PYTHONDONTWRITEBYTECODE=1`) in
`git archive 6a66ca5` exports under `<scratchpad>/d4trust`, one plant at a time, each restored before the next.
Nothing in the worktree was edited apart from this file.

Counts: BLOCKER 0, SHOULD-FIX 4, NIT 2.

## What was checked and holds

- The two slices' `logbook.py` differ only in their package names (diffed after renaming).
- The reader now runs `config.parse` on the meta's `data` and refuses a log not at the slice's version; the eight
  data cases delta 3 ran (`SECRET` key, `body` a list, `10**400`, `"nan"`, `true`, `substeps` `10**400` and `1e15`)
  are refused by the reader, so by the redactor too. A stats record with `ticks` 0, `1.5` or `overruns` -1 is refused.
- Planted out one at a time and red: `wire.decode`'s `except WireRefused: raise` (both slices' wire tests: 1 failed,
  15 passed), and `config.parse_body`'s `> MAX_SUBSTEPS` (slice 2's redact and config tests: 1 failed).
- Every check delta 3 SF3 listed now has a case that turns `test_slice2_redact.py` red when planted out: `tick_s`,
  the engine's values, the data's shape (now through `config.parse`), the stats values, `queued_s`, `why_canned`'s
  type, `joined` with a `why`, the digest's length, and the tick's upper bound, which now fails in seconds at 864,001
  on the reader alone.
- The real servers' order: `Server.close` logs the end (or the crash) and then the client's leaving, and the server
  tests in both slices (which replay their own logs through `check_replay` and `session_metrics`) pass under the new
  order check (run: `test_slice2_server.py`, `test_slice2_metrics.py`, `test_slice2_redact.py`, 144 passed, 1
  skipped). From the code, `_tick` logs intents at the tick before its step, stats and lines at the current tick and
  `joined` at the hello's tick, so ticks never fall; a crash logs `crashed` at a tick no lower than the last intents.
- The six committed playtest logs re-redact byte for byte through slice 1's reader at 6a66ca5 (run, `cmp`).
- `tests/test_playtest_logs.py` now holds each key to the set at its place; a key at the wrong place is flagged.

## Findings

### SHOULD-FIX 1: `logbook.py::_Order.see` (both slices): one `client: left` record after the end reopens the log

`see` ends with `self.ended = "end" in record or "crashed" in record`, so the record after the end that the check
allows (the client's leaving) sets `ended` back to `False`, and anything may follow. Run on both slices, each log a
meta line and then these records, all accepted by `logbook.read`:

| Records after the meta | What `metrics.read_log` then makes of it |
|---|---|
| end at 2, left at 2, intents at 5 | 2 ticks; the intents at 5 dropped silently |
| end at 2 (digest `0…`), left at 2, end at 9 (digest `1…`) | 9 ticks, checked against the second digest |
| end at 2, left at 2, joined at 3, crashed at 4 | a digest and `crashed` both; `ended` reports "crashed" |
| crashed at 2, left at 2, end at 3 | 3 ticks, a digest and `crashed` both |

This is the exact case the class docstring names ("a log out of order would replay as some other session without
saying so"), and the commit's claim "nothing after the end but the client's leaving" holds only for the record
directly after the end. The one test of the rule (`test_after_the_end_only_the_clients_leaving_may_come`) stops at the
`left` record. No text leaks and nothing crashes; it is a check that the commit claims and that one record defeats.

Fix (verified): `self.ended = self.ended or "end" in record or "crashed" in record`. In the slice 2 export, all four
logs above are then refused ("a record after the session's end"), and `test_slice2_redact.py`,
`test_slice2_server.py` and `test_slice2_metrics.py` stay green (144 passed, 1 skipped). Each slice's redact list
needs the case "end, left, intents" to hold it.

### SHOULD-FIX 2: `config.py::parse` with `sim.Sim` (both slices): the redactor writes data that replay crashes on

Delta 3 SF2 asked that the redactor refuse what replay refuses. The reader now runs `config.parse`, but much of the
data's validity is checked only when `Sim` is built or steps, outside every `LogRefused` path: `metrics.observe`
builds the `Sim` after `read_log`'s `try`, and `__main__.main` catches only `LogRefused`. A fuzz set each of the
fixture's numeric data leaves (69 in slice 2, 59 in slice 1) to `1e308`, `1e-300`, `1e15`, `10**30`, `1e-9` and `1e9`,
and deleted or added fuel materials and objects, then ran `session_metrics` on a 120-tick log under a 15 s alarm.
Slice 2: 72 mutants accepted by `logbook.read` crash the replay with an uncaught exception (52 `ValueError`, 10
`RuntimeError`, 9 `OverflowError`, 1 `KeyError`); slice 1 the same 72. None timed out. Examples:

- At `Sim` construction: `strike.energy_j` over the action limits, `strike.sigma_m` or `fire.source_radius_m` out of
  them, the vendor's stall inside a solid, `heat.sense_radius_m` `1e-9` ("no air within"), a body height of `1e308`
  (`OverflowError`), a fuel material deleted ("the crate is wood, which has no fuel entry") or added (`KeyError`).
- Mid-replay: `fire.radiant_fraction` `3.0` (the applier refuses an ignite with negative power: `RuntimeError`),
  `fire.burnout_fraction` above 1 (a douse refused: `RuntimeError`), `skin_h_w_m2k` `1e9` or `growth_s` `1e-300`
  (`OverflowError: Result too large`).

End to end (run): a fixture log with `radiant_fraction` `3.0` goes through `main(["redact", …])` with exit 0, and
`main(["metrics", …])` on the redacted copy raises `RuntimeError`, a traceback rather than exit 2. With a material
named by a 100,000-character key, the `KeyError` carries all 100,002 characters to the terminal, an unbounded echo.

The same holes reach the live server through its own data: `config`'s docstring promises "a typo in a tuning file is
an error", but a `radiant_fraction` of 3 is accepted at load and crashes the session at the first kindle. So the root
cause is that `config.parse` is not the one validator of the data: fractions are held only positive, not at most 1,
and the action limits and the alley's geometry are checked later by `Sim`.

Fix (unverified): make one call the data's whole check, and have the reader use it: either `config.parse` holds
fractions at most 1 and the action limits, or the reader (and `read_log`, inside its `try`) builds `Sim(cfg, dx_m)` and
turns its `ValueError`/`RuntimeError` into `LogRefused` (construction takes well under a second here). Mid-run refusals
like the fractions still need the bounds in `config.parse`. A fuzz like the one above in each slice's tests holds it.

### SHOULD-FIX 3: `logbook.py::MAX_TICK` (both slices): a one-line log holds `metrics` and `replay` for about half an hour

`MAX_TICK` is 864,000, and `read_log` replays every tick up to the end's. A log of the meta line and
`{"end": {"tick": 864000, "digest": "0…0"}}` is accepted by the reader and the redactor; `metrics` and `replay` then
step 864,000 empty ticks. Measured: the 4,300-tick fixture replays in 12.2 s (2.84 ms a tick, machine loaded), so that
log takes about 41 minutes at dx 0.2, longer at 0.1 (extrapolated, not run, as the brief asks). Delta 3 SF2's substeps
hang is fixed per tick, but the same hang remains through the tick count, and the commit's new comment (WY2) names the
bound only as a limit on what a server may write, not as the reader's time. The redact test's case at 864,001 runs only
the reader, so nothing measures what a tick at the bound costs.

Fix (unverified): either a known gap under `docs/known_gaps/` with these numbers (as
`a-hostile-intent-log-holds-its-reader-for-minutes` does for the host's reader), or a reader bound tied to the logs the
slice has (the longest playtest is 20,310 ticks) with the server refusing to run past it.

### SHOULD-FIX 4: `test_slice2_redact.py`, `test_redact.py`: nine checks survive their own deletion, against the commit's claim

The commit says "every check has a case that fails without it, measured: 47 plants … every one red". My plant set
was built mechanically (every operand of each `and`/`or`, every `_require` condition, every `if` test, every checking
call and checked `return` in `slice2_server/logbook.py`), each run against `test_slice2_redact.py`. Of 94 plants, 12
stay green. Three don't count: `tick is not None` in `_Order` is an equivalent mutant (an intents record always has a
tick), `'pre-version'` changes only a message, and the crash record's shape, though green here, turns
`test_slice2_server.py::test_a_crash_mid_tick_leaves_a_log_that_replays_to_the_crash` red (run). These nine count:

| Planted out | What it then lets through or crashes on |
|---|---|
| `_number`'s `isinstance(value, bool)` | `true` as `dx_m`, `tick_s`, `work_j`, a stats value, a line's timing |
| `_whole`'s `not isinstance(value, bool)` | `true` as a tick, an engine value, a stats `ticks` |
| `_is_meta`'s `not isinstance(meta, dict)` | `{"meta": ["dx_m", "tick_s"]}`: `meta.get` raises `AttributeError`, a crash |
| `_is_end`'s `not isinstance(end, dict)` | `{"end": ["tick", "digest"]}`: `end["tick"]` raises `TypeError` |
| `_is_end`'s `isinstance(digest, str)` | a digest that is a list of 64 hex characters |
| `_is_stats`'s `not isinstance(stats, dict)` | a stats list of its six keys: `TypeError` |
| `_check_line`'s `isinstance(line, dict)` | a line list of its keys: `TypeError` |
| `_is_meta`'s `isinstance(v, str)` for the versions | a `log` or `rules` of `5`: `VERSION.fullmatch` raises `TypeError` |
| `_Order.see`'s `"crashed" in record` | any record after a crash (no case puts one there; compare SF1) |

Slice 1 (`slice_server/logbook.py` against `test_redact.py`): the same 94 plants, the same 12 green, so the same nine.

None of these is reachable on the shipped code, so it isn't a leak; it is the class SF3 named, a check that can go
with every test green, under a commit message that says otherwise. The commit's 47 plants were a hand-picked set; the
claim should name the set, or be true of every conjunct.

Fix (gaps verified, cases unverified): one case each in both redact lists: `true` for `dx_m` and for a tick; meta,
end, stats and line each as a list of their own keys; a digest as a list of 64 `"0"`s; a `log` of `5`; an intents
record after a crash.

### NIT 1: the meta's unscanned data strings rest on a citation that doesn't say it

The commit says "the data's strings stay unscanned: authored text, as O140's note has it". O140
(`docs/design/decisions/boundaries/O140-…`) rules on the vendor's lines and the scan of `say` and line text; it says
nothing about the meta's `data`. `docs/plans/playtest_data_note.md` §2 describes what the data holds, but doesn't rule
it may stay unscanned. Delta 3 SF2 asked for a check, or a known gap or backlog row; there is still neither, only
module docstrings. Fix (unverified): a backlog row or known gap naming the exemption and its trigger (a data field
that could hold a player's words), or an owner's ruling cited by id.

### NIT 2: `logbook.py::_Order` (both slices): intents at the end's own tick are accepted and dropped

The tick check is `>=`, so `{"tick": 5, "intents": [...]}` followed by an end at tick 5 is accepted, and replay's
`range(last)` never runs tick 5. The server never writes it (a tick's intents precede its step, so the end's tick is
one past them). No crash or leak; the reader takes a shape the server can't write. Fix (unverified): refuse an end
whose tick isn't above the last intents tick.

## Fold status of delta 3's trust findings (read from the tree at 6a66ca5)

| Finding | Status | Evidence |
|---|---|---|
| SHOULD-FIX 1: stats `ticks` 0 crashes metrics | fixed | `_is_stats` holds `ticks` whole at least 1, `overruns` whole at least 0; cases for 0, 1.5, -1; each plant red (run). The bool survivors are SF4 above. |
| SHOULD-FIX 2: `data` held by neither reader; `substeps` hang | fixed in part | `_check_meta` runs `config.parse`, so the redactor refuses what `config.parse` refuses, and `MAX_SUBSTEPS` bounds the per-tick work (plants red). The rest of the class, data `config.parse` takes and replay crashes on, is new SF2; the unscanned-strings residual, still unrecorded, is NIT 1. |
| SHOULD-FIX 3: eight checks survive deletion | fixed | Each of the eight now red when planted out, the tick bound on the reader alone at 864,001 (run). Nine other checks survive: new SF4. |
| NIT 1: NaN refusal relabelled | fixed | `except WireRefused: raise`; `{"x": NaN}` says NaN; planted out, both wire tests red (run). |
| NIT 2: data refusal echoes the whole data | fixed | `_check_meta` echoes `shown(str(exc))`; `read_log`'s unbounded echo is now unreachable for a data refusal (the reader refuses first). Uncaught `Sim` errors still echo unbounded: SF2. |
| NIT 3: record order unchecked | fixed in part | `_Order` refuses falling ticks, a second intents record a tick and a record straight after the end; one `left` record reopens the log: new SF1. |

## Commit-message claims checked

- "the reader … runs config.parse on its data, so the redactor no longer writes a log replay refuses": true for what
  `config.parse` refuses; false for 72 data mutants per slice that replay crashes on (SF2).
- "nothing after the end but the client's leaving": holds for one record only (SF1).
- "47 plants in slice2_server/logbook.py and 44 in slice_server/logbook.py … every one red": not reproduced as a
  claim about every check: a mechanical set of 94 plants leaves nine that count green in slice 2 (SF4). Their 47 and 44
  weren't listed, so their exact set couldn't be rerun.
- "the wire's re-raise, … the substeps bound … each red in both slices": the re-raise reproduced in both, the substeps
  bound in slice 2 (slice 1's not run).
- "The six committed playtest logs re-redact byte for byte": reproduced.
