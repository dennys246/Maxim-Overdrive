# Slice 2 build, delta round 4: Wire integrity

Reader: Wire integrity lens (`docs/code_review.md`). Diff: the fold commit 6a66ca5 only (`git diff ea40925 6a66ca5`),
against delta 3's `delta3_wire.md`. I read every producer and consumer outside the hunks of each contract the fold
touches: both slices' `server.py` (`_log_line` and every record it writes, `Meter.add` and `Meter.report`, `_tick`,
`_send_line`, `_report`, `_hello`, `_drop`, `close`), `__main__.py` (the meta line and the `close` calls on the clean
and crash paths), `metrics.py` (`log_meta`, `_check_meta`, `read_log`, `_parts`), `redact.py`, `config.parse` and the
data files, `tests/test_playtest_logs.py` with the six committed logs, both slices' fixtures and `OLD_FIXTURES`, and
the server tests that write real logs. Plants and traces ran in an export of 6a66ca5 under `<scratchpad>` (method in
`delta4_executor.md`). The suites: 670 passed under `MAXIM_OVERDRIVE_ALL_TIERS=1`.

**Counts: 0 BLOCKER, 1 SHOULD-FIX, 1 NIT.**

## Contracts the fold changes

| Contract | Producers | Consumers, before → after | What each gets |
|---|---|---|---|
| Record order | `Server`: `_hello` logs joined at the current tick; `_tick` logs one intents record at tick N before `step`, then lines and stats at N+1; `_deliver_lines` and `_answer` log lines at the current tick; `close` logs end or crashed, then `_drop` logs left | `logbook._Order` (new) → `redact`, `metrics._parts` | Every order the server writes is accepted: ticks never fall (each record carries `sim.tick` at the moment it is written, and `step` only raises it), one intents record a tick (`_pending` is emptied once a tick), a crash after the intents record has the same tick, end or crashed then left. `test_stop_ends_the_loop_between_ticks_so_the_last_digest_replays` writes a real end-then-left log and replays it. But the after-end rule forgets the end once the leaving is seen (WZ1) |
| Stats record | `Meter.report` (`ticks` an int counted by `add`, `overruns` an int; `_report` runs only after `add` in `_tick`, then resets the meter) | `_is_stats`: ticks ≥ 1, overruns ≥ 0, whole | Every report the server writes has `ticks` ≥ 1: `_report` follows `meter.add` in the same tick. An overrun counted after a reset lands in the next report, which also has ticks ≥ 1. JSON writes the ints as integers, so `_whole` reads them |
| Meta record | `log_meta`: `engine` `{tick_us: 100000, physics_every: 1}`, `data` = `config.raw()`, `log` = `LOG_VERSION` | `logbook._check_meta` (shape, then version, then `config.parse`) → `metrics._check_meta` (cadence), `read_log` (`config.parse` again, `_spacing`) | The version refusal moved from metrics to the reader with the same text, but `where` is now "`<file>` line 1" rather than the file name. Each `OLD_FIXTURES` log is still refused by its version (`match=f"is a {version} log"`, 4 cases), slice 1's `"pre-version log"` case too. The engine values pass `_whole(v, 1)`. `__main__` parses the data it logs through JSON first, so a log the server writes always passes `config.parse`. Data the slice can't run on is now refused before the redactor writes (WY2's and SF2's point) |
| The redactor's reach | `redact_log` | the owner, by hand, on raw playtest logs | Before: any log the shape checks took, at any version. After: only this slice's current `LOG_VERSION`. The six committed logs are all `slice-log-2`, slice 1's current version, and re-redact byte for byte. See WZ2 |
| Body data | `data/body.yaml` (`substeps: 8`) in both slices | `config.parse_body` (now ≤ 64), `__main__`, the reader | Shipped 8 passes; 64 and 64.0 pass, 65 is refused; 0 and −1 were already refused as not positive |
| Wire error text | `wire.decode` | the client's error frame, stdout | NaN: "NaN is not a finite number" again; the digit limit keeps its text. Codes unchanged |
| Intent refusal text | `intents._keys` | the client's error frame, stdout | Keys echoed through `shown`; unchanged shape |
| Committed-log scan | the six playtest logs | `tests/test_playtest_logs.py` (keys by place) | `KEYS` by parent path matches the server's writers: top level ten keys; meta's six; engine's two; intents' five (`_move`, `say`'s `text`); line's eight (`_send_line`); stats' six (`Meter.report`); end's two; crashed's one. Every committed log passes. The redactor leaves meta's `data` unscanned, as before |
| Room draw | `room._share` | `sim._ventilate`, the fixture | Unchanged at the shipped intake (the fixture's digest still matches); changed elsewhere (`delta4_executor.md` DZ2) |
| Log and rules versions | `slice2-log-4`, `slice2-rules-4`, unchanged | metrics, replay | The room's in-flame rule changed again; `origin/phase1/slice2` (23f0bd1) still names `slice2-rules-3` and no slice 2 playtest log exists, so rules 4 is still unpublished and keeping the name holds |

## Findings

### WZ1 SHOULD-FIX: `spikes/slice2/slice2_server/logbook.py::_Order` against `metrics._parts` (and slice 1's pair): a line after the leaving replays as another session

Seen from the consumer: `_parts` folds every record, keeping the last `end` (`end = r.get("end", end)`), the last
`crashed`, and every intents record into `by_tick`; `last` is the last end's tick. It trusts the reader to have
stopped the log at the first end. `_Order.see` does that only until the record right after the end: it sets
`self.ended` from that record alone, and the server's own leaving (`close` → `_drop`) is a record with no end in it,
so after it `ended` is `False` again. On the export, a log whose records after the meta are end(5), left(5),
`{"tick": 9, "intents": []}`, end(9, any hex digest) passes `logbook.read`; `read_log` turns it into a 9-tick session
checked against the appended digest, and `redact_log` writes it. Every log the server writes with an authed client
ends end, left, so this is the shape of every real log. The executor report (DZ1) has the same root, the verified
fix (`self.ended = self.ended or …`, 357 passed with it in slice 2) and the missing test case; two lenses finding it is
the signal. I add only that the consumer has no second line of defence: `_parts` would need nothing if the reader
holds, and should stay as it is.

### WZ2 NIT: `spikes/slice2/slice2_server/logbook.py::_check_meta` (and slice 1's): the redactor now refuses every log not at its slice's current version

Moving the version check into the one reader also moves it in front of `redact_log`, which used to redact any log
the shape checks took. Failure scenario: a raw playtest log recorded at an older version (a slice 1 session before
`slice-log-2`, or a slice 2 session recorded at `slice2-log-3` before the fold) can no longer be redacted by either
slice: each refuses it by name, so nothing leaks, but the owner's redact step has no tool for it, and the
playtest-data decision keeps originals to be redacted on demand. Today nothing is lost: the six committed logs are
`slice-log-2` and re-redact; no slice 2 playtest log exists. Fix (unverified): say in the redactor's docstring and
the playtest logs' README that a log redacts only on the slice and version that recorded it, or let `redact` read
the version without running `config.parse` on old data (that path reopens SF2's "the redactor writes a log replay
refuses", so the docstring is the smaller honest fix).

## Fold status of delta 3's Wire findings (read from the tree at 6a66ca5)

| Finding | Status | Evidence |
|---|---|---|
| WY1 SHOULD-FIX, NaN renamed as too many digits | fixed | `except WireRefused: raise` before `except ValueError` in both slices; `test_each_refusal_says_what_it_refused` asserts the text for NaN and the digit limit; removing the re-raise is red |
| WY2 NIT, `MAX_TICK` has no producer side and bounds the engine's values | fixed in part, the rest answered | the engine's values are now `_whole(v, 1)` with a `tick_us: 0` case (plant red), so a 1 Hz engine reaches the cadence refusal; the tick bound is named as a known limit in the comment beside `MAX_TICK` ("the playtests run under an hour"). The server still writes past it and the refusal still says "a tick the server doesn't log"; the author's call on a NIT |
| WY3 NIT, `"client": null` accepted | fixed | `"client" not in record or record["client"] == joined_or_left`; the `null` case is in both slices; the old rule planted back is red |
| WY4 NIT, one flat key set | fixed | `KEYS` by parent path, matching each writer (table above); two cases of a key at the wrong place; the flat-set plant and an extra meta key plant are red |
