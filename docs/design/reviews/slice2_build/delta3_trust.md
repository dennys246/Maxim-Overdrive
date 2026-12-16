# Slice 2 build, delta round 3: Trust boundary

Reader: Trust boundary lens (`docs/code_review.md`, delta round). Diff: `git diff b0d95db ea40925` (the fold of delta
round 2), trust scope: both slices' new `logbook.py`, the slimmed `redact.py` and `metrics.py`, `intents.py`, `wire.py`,
`tests/test_playtest_logs.py` and the slices' redact, metrics and wire tests. Probes ran with the worktree's interpreter
(`PYTHONDONTWRITEBYTECODE=1`) against a `git archive` export of ea40925 under `<scratchpad>/d3trust`; the mutation runs
planted one check at a time in that export's `slice2_server/logbook.py` and restored it after each (checked with a
`diff` against the tree). Nothing in the worktree was edited apart from this file.

Counts: BLOCKER 0, SHOULD-FIX 3, NIT 3.

## What was checked and holds

- `logbook.read` is the one reader: `redact_log` iterates it and `metrics._records` is a one-line call to it; replay
  (`__main__.check_replay`, `ticks_of`) goes through `read_log`. The two slices' `logbook.py` differ only in imports,
  and so do their `redact.py`.
- A random mutation fuzz of every record in both slices' fixtures and committed playtest logs (40,000 mutants per
  slice: leaves replaced by text, `10**400`, `1e308`, `-1`, `None`, bools, nested lists, empty containers, a
  300-character string; keys added and deleted) through `logbook.check`, then `redact._redacted` on what was accepted:
  no exception other than `LogRefused`, and no accepted record whose redacted form still held `SECRET`. 1,482 mutants
  were accepted per slice. The only refusal messages naming the planted text are a record's own unknown top-level key,
  echoed through `shown()` (bounded), which is delta 2 NIT 1's fix as asked.
- Refusal messages: `check` echoes keys through `shown`; an intent's refusal carries only its code; `_decoded`'s
  digit-limit message holds no value; the intent parser's `_keys` now uses `shown`.
- Wire: `wire.decode` on a 5,000-digit integer and on 100,000 nested brackets gives `WireRefused("bad_json")` (run);
  `intents.parse` on a move with a 400-digit `dir` or `effort` gives `bad_intent`; a `type` nested 900 deep is refused
  as `unknown_type`, and an extra key nested 990 deep gives a 64-character `bad_intent` message (run).
- Delta 2's five untested rejection paths now each turn `test_slice2_redact.py` red when planted out (`work_j`, the
  end's tick, the end's keys, a line's `source`, a line's `type`), and so does the client's `why` type check (run).
  Further checks that go red when planted out: `_number`'s `isfinite`, the meta's `dx_m`, the engine's keys, a line's
  `latency_s`, the line's required keys, the crash shape, the meta's place, the repeated-key refusal, the version
  pattern, `parse_constant`, the intents-list check.
- The two slices' redact test files carry the same refusal cases (diffed; slice 2 adds only its replay helper).

## Findings

### SHOULD-FIX 1: `metrics.py::stat_numbers` (both slices): a stats record with `ticks` 0 crashes the metrics command

`logbook._is_stats` accepts any finite number for every stats value, `ticks` included. `stat_numbers` divides by the
sum of `ticks`. Run here on a short slice 2 log: a stats record with `"ticks": 0`, or two with `-1` and `1`, gives
`ZeroDivisionError` from `session_metrics`, which `__main__.main` doesn't catch (it catches only `LogRefused`), so the
`metrics` command prints a traceback. Slice 1's `stat_numbers` is the same code. The server never writes it (the
Meter reports every 50 ticks, so `ticks` is at least 1), so this is a hostile or damaged log only; but it is exactly
the class delta 1 and 2 named ("a log this slice can't read gets exit 2, never a crash"), and the reader's own
docstring says every value is "the type or closed word it must be", which for `ticks` and `overruns` is a whole count.

Fix (unverified): in `logbook._is_stats`, `ticks` a whole number of at least 1 and `overruns` a whole number of at
least 0 (both as `_tick` reads them); a refusal case each in both redact test files and one in each metrics damaged-log
list.

### SHOULD-FIX 2: `logbook.py::_is_meta` (both slices): the meta record's `data` is held by neither the shared reader nor the scan, so the redactor publishes what replay refuses, and replay can hang on it

`_is_meta` checks only that `data` is a dict; `redact_log` copies the meta line raw; `tests/test_playtest_logs.py`
skips everything under `meta/data`. Replay alone runs `config.parse` on it. Run here, each of these is written by
`redact_log` and refused by `read_log`, both slices' code path being the same: `data` with an extra key `"SECRET"`,
`body` a list, `body.body` the string `"SECRET"`, `mass_kg` `10**400`, `"nan"` or `true`, `substeps` `10**400`. So the
"one strict reader" still has two strictnesses for one part of the record, the root cause delta 2 SF3 named, and text
of any kind can ride into a public copy inside `data` with every gate green. The module docstrings record the choice
("authored text and not a player's"), but no known gap or backlog row does, and delta 2 asked for one or the other.

Second consequence, on the same path: `config.parse` accepts `substeps` `1e15` (any finite whole float), and replay
then loops `range(10**15)` per tick. Run here: `session_metrics` on a two-tick log with that meta was still replaying
when a 10-second alarm stopped it. `config.py` is not in this diff, but the diff's docstring hands `data` to
`config.parse` as its check.

Failure scenario: a later server writes a session note, a player name or a prompt transcript into the meta's data
(the voice's persona is already there, as authored text); the redactor copies it and the scan never reads it. A
hand-edited or corrupted log hangs the `metrics` command instead of exiting 2.

Fix (half verified): call `config.parse` on `data` inside `logbook._is_meta` (or `check`), refusing on `ValueError`,
so the redactor refuses what replay refuses; verified only in that `read_log` (which runs `config.parse`) refuses all
eight cases above. Bound `substeps` (and any loop count) in `config.parse` (unverified). Whether the scan compares
`data` with the committed data files at the log's rules version, or the residual "authored text is unchecked" is
recorded as a known gap, is the owner's call; today it is neither.

### SHOULD-FIX 3: `test_slice2_redact.py`, `test_slice2_metrics.py` (and slice 1's): eight reader checks survive their own deletion, against the commit's claim

The commit says "every reader check has a refusal case that fails without it". Each mutation below, made in the
export's `slice2_server/logbook.py`, leaves `test_slice2_redact.py`, `test_slice2_metrics.py`,
`test_slice2_room_readers.py` and `test_slice2_server.py` at 124 passed, 1 skipped:

| Planted out | What it then lets through |
|---|---|
| `_number(meta["tick_s"])` | a meta with a text `tick_s`, copied raw |
| `all(_tick(v) for v in engine.values())` | engine values as text (the key set still holds) |
| `isinstance(meta.get("data", {}), dict)` | `data` as a string or list, copied raw |
| `all(map(_number, stats.values()))` | a stats record with every key and a text value, copied raw |
| `_number(line["queued_s"])` | a line with a text `queued_s` |
| `why is None or isinstance(why, str)` | a non-text `why_canned` (the redactor then calls `len` on it; not run) |
| `client == ("left" if "why" in record else "joined")`, weakened to `client in ("left", "joined")` | a `joined` record with a `why` |
| `len(digest) == 64` | an end digest of any length of hex |

The existing stats case (`{"ticks": "SECRET"}`) has the wrong key set, so the key check refuses it before the value
check runs; the existing digest case (`"S" * 64`) has the right length. Slice 1's test file has the same cases, so the
same gaps. Separately, the tick's upper bound (`value <= MAX_TICK`) has one guard, the metrics damaged-log case with an
end tick of `1000000000`; with the bound planted out that case doesn't go red, it builds a billion-element list of new
lists in `_parts` (not run here, as the brief warns). A guard whose failure mode is exhausting the machine's memory is
not a usable red. With that case deselected, the four files stay green under the plant (run).

Fix (gaps verified, cases unverified): one refusal case per row, each with the right key set and `SECRET` in the
refused value; the tick bound's case at `MAX_TICK + 1` (864,001), in the redact list (the redactor never builds the
tick list) and in the metrics list.

### NIT 1: `wire.py::decode` (both slices): the new `except ValueError` relabels the NaN refusal

`_no_constants` raises `WireRefused`, a `ValueError`, from inside `json.loads`; it isn't a `JSONDecodeError`, so the
new `except ValueError` catches it and re-raises `bad_json: a number has too many digits`. Run: `{"a":NaN}` gives that
message. The code is still `bad_json`, so nothing is accepted that shouldn't be; the reply misleads a client author.
Fix (unverified): `except WireRefused: raise` before the `ValueError` clause, and assert the message in the wire test.

### NIT 2: `metrics.py::read_log` with `config.py::parse` (both slices): a data refusal echoes the data unbounded

`read_log` prints `{type(exc).__name__}: {exc}`, and `config.parse`'s top-level message is
`got {the whole data dict}`. Run: an extra key in `data` printed the entire data mapping (several kilobytes) to the
terminal. Not a player's text today (see SHOULD-FIX 2 for why that is a claim, not a check). Fix (unverified):
`shown()` in `config.parse`'s messages, or in `read_log`'s echo.

### NIT 3: `logbook.py::read` (both slices): record order isn't checked

Each record is checked alone. Two `intents` records for one tick (replay keeps the last silently: `_parts` assigns
`by_tick[tick]`), intents after the `end` record or past its tick (dropped silently), a second `end`, or ticks running
backwards are all accepted. The server writes none of these. No text leaks and nothing crashes, but the docstring's
"accepted only in a shape the server writes" holds per record, not per log. Fix (unverified): refuse a tick lower
than the last, a second `intents` record for one tick, and any record after `end` or `crashed`.

## Fold status of delta 2's trust findings (read from the tree at ea40925)

| Finding | Status | Evidence |
|---|---|---|
| SHOULD-FIX 1: keys and meta unread by redactor and scan | fixed | Closed key sets for records, lines, stats, meta and engine; meta values checked; meta on line 1 only; the scan reads keys and the meta outside `data`, with tests. The `data` remainder, which delta 2 asked to be checked or recorded, is neither: new SHOULD-FIX 2. |
| SHOULD-FIX 2: overflow crashes parser, redactor, replay, live server | fixed | `intents._number` converts under `OverflowError`; `wire.decode` catches `ValueError` and `RecursionError`; refusal cases in the wire and redact tests (run). Its side effect is NIT 1. |
| SHOULD-FIX 3: replay's reader looser than the redactor's | fixed | One reader (`logbook.read`); the named cases (`1e400` tick, text stats, text latency, end tick `1e9`) refused and tested. Residuals of the class: new SHOULD-FIX 1 (stats ticks 0) and SHOULD-FIX 2 (`data`). |
| SHOULD-FIX 4: five untested rejection paths | fixed | Each of the five, planted out, turns `test_slice2_redact.py` red (run). Eight other checks are untested: new SHOULD-FIX 3. |
| NIT 1: unbounded key echo | fixed | `shown()` in `intents._keys` and `logbook.check`; the old `_redacted` echo is gone. |
| NIT 2: NaN, Infinity, negative ticks pass | fixed | `parse_constant` refuses NaN, `_number` refuses `1e400`, `_tick` refuses negatives; each tested and red when planted out (run). |

## Commit-message claims checked

- "logbook.py is the one strict reader the redactor and the replay share": true for record shapes; not for the meta's
  `data`, which only replay parses (SHOULD-FIX 2).
- "every reader check has a refusal case that fails without it": false for eight checks, and the tick range's only
  case fails by memory exhaustion rather than red (SHOULD-FIX 3).
- "wire.decode refuses a number past the digit limit and nesting past the stack": reproduced.
- "The six committed playtest logs re-redact byte for byte through the new reader": not rerun this round.
