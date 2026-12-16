# Slice 2 build, delta round 3: Wire integrity

Reader: Wire integrity lens (`docs/code_review.md`). Diff: the fold commit ea40925 only (`git diff b0d95db ea40925`),
against delta 2's `delta2_wire.md`. I read every producer and consumer outside the hunks of each contract the fold
touches: both slices' `server.py` (`_log_line` and every record it writes, `Meter.report`, `_send_line`, `_drop`,
`close`), `__main__.py` (where the meta line is written), `metrics.py` (`log_meta`, `_check_meta`, `_parts`),
`voice.py` (`Line`, `_fallback`), `config.NPC_STATES`, `tests/test_playtest_logs.py`, the committed playtest logs, the
fixtures and `OLD_FIXTURES`, and the version constants. Plants and traces ran in an export of ea40925 under
`<scratchpad>` (method in `delta3_executor.md`). The slice suites: 612 passed, 1 skipped (the slow replay, which
passes under the tier variable).

**Counts: 0 BLOCKER, 1 SHOULD-FIX, 3 NIT.**

## Contracts the fold changes

| Contract | Producers | Consumers, before → after | What each gets |
|---|---|---|---|
| Session log records | `server._log_line` (tick + intents, line, stats + work_j, end, crashed, client joined, client left + why), `__main__` writes `log_meta` first | redactor and `metrics._records`: two readers at two strictnesses → one, `logbook.read` | `RECORDS` matches the eight shapes the server writes, in both slices; `LINE ∪ {reply}` matches `_send_line`'s eight keys; `STATS` matches `Meter.report`'s six; `SOURCES` matches `voice.Line`'s two; line states come from the vendor's states, which are `NPC_STATES`; `META ∪ OPTIONAL_META` matches `log_meta`'s six. The server writes compact JSON with `ensure_ascii`, so `splitlines` can't split a record on U+2028. Every log the server can write is accepted, except past `MAX_TICK` (WY2) |
| Meta record | `log_meta` | `logbook._is_meta`, then `metrics._check_meta` (version, engine), `_spacing`, `config.parse` | Logs without `log` or `engine` pass the reader and reach the version refusal by name (slice 1's `"pre-version log"` case; `OLD_FIXTURES` each refused by version, `match=f"is a {version} log"`). `engine`'s values are held to the tick bound (WY2) |
| Error replies from `wire.decode` | `decode` | the client's error frame, the server's stdout | Digit limit and nesting now refused as `bad_json` instead of crashing the session; but NaN and Infinity now carry the digit-limit text (WY1) |
| `intents._number` | `parse` | the wire, the reader, replay | An integer past a float's range is `bad_intent`, not an `OverflowError` (plant red in both slices) |
| `room.draws`, `virtual_origin_m(…, ambient_k=)` | `room.py` | `sim._ventilate` (the one caller), tests | Signature change: `ambient_k` is keyword-required; every caller passes it (`git grep`). `room.intake_c` is deleted with no caller left |
| Log and rules versions | `slice2-log-4`, `slice2-rules-4` unchanged | metrics, replay | The rules changed again (DQ1, DQ2, DQ4); `origin/phase1/slice2` (23f0bd1) is still at `slice2-rules-3` and no slice 2 playtest log exists, so rules 4 was never published and keeping the name is sound; the comment now says so |
| Committed fixture `session_slice2-log-4.jsonl` | rebuilt (end line only) | `test_the_committed_session_log_still_replays` | Replays MATCH; trip at 4223, intake peak 207.35 C (`> 150` holds) |
| `tests/test_playtest_logs.py` scan | committed logs | gate | Meta's strings now read (log, rules against the version pattern; engine and everything else outside `data` must be the placeholder or a closed word); meta on line 1 only. Six plants red. Keys are one flat set (WY4) |
| Wire and data versions, client | unchanged | `net.gd`, `main.gd` | No wire shape changed |

## Findings

### WY1 SHOULD-FIX: `spikes/slice2/slice2_server/wire.py::decode` (and slice 1's): NaN and Infinity are now refused as "a number has too many digits"

`WireRefused` subclasses `ValueError`. `_no_constants` raises `WireRefused("bad_json", "NaN is not a finite number")`
from inside `json.loads`; the earlier clause catches only `(UnicodeDecodeError, json.JSONDecodeError)`, so the new
`except ValueError` clause catches it and replaces it. Run on the export:

```
decode(b'{"x": NaN}')        -> bad_json: a number has too many digits
decode(b'{"x": 1' + 0*5000)  -> bad_json: a number has too many digits
```

The tests assert only the code (`bad_json`), which both give, so nothing caught it. Failure scenario: a client bug
sends `NaN` for an intent's effort; the player's client and the
server's stdout both say the frame had a number with too many digits, and whoever debugs it looks for a long integer
that isn't there. The trust boundary's refusal is right; its reason is false, and every NaN and Infinity reaches it.
`logbook._decoded` has the same shape but catches `LogRefused` first, so it's correct.

Fix (verified): in both slices, add `except WireRefused: raise` before `except ValueError:` in `decode`. In a copy
of slice 2: NaN gives "NaN is not a finite number", the digit limit "a number has too many digits", the nesting
"nested too deep", and `{` and `\xff` their old messages. Also assert the message, not only the code, in the NaN
case of `test_a_body_that_is_not_a_finite_json_object_is_refused`, so the fix has a test that fails without it
(unverified).

### WY2 NIT: `spikes/slice2/slice2_server/logbook.py::MAX_TICK`: the reader's bound has no producer side, and it bounds the engine's microseconds too

The server ticks until stopped, with or without a client: `run` waits only before tick 0. A server left running a
day at 10 Hz writes ticks past 864,000, and its own reader then refuses the whole log with "a tick the server doesn't
log", which is false: the server did log it. Redaction and replay are both lost for that session (the raw file
stays). Separately, `_is_meta` checks `engine`'s `tick_us` and `physics_every` with `_tick`, so `tick_us = 100000`
passes only because it is under 864,000; an engine at 1 Hz (`tick_us = 1000000`) would be refused as "a meta record
the server doesn't log" before `_check_meta` can give its cadence refusal. Fix (unverified): stop the server (or end
the log with `end`) at `MAX_TICK`, or name the bound in the refusal ("past a day of play"); check `engine`'s values
as positive whole numbers of their own.

### WY3 NIT: `spikes/slice2/slice2_server/logbook.py::check` (and slice 1's) accepts a client record with `"client": null`

`client = record.get("client")` reads a present `null` as absent, and `client is None` passes. Run on the export:
`check({"client": None, "tick": 3}, ...)` and `check({"client": None, "why": "x", "tick": 3}, ...)` are both
accepted. The server writes only `"joined"` and `"left"`, and the module says every value is "the type or closed word
it must be". No leak: the redactor blanks `why` and `_parts` ignores the record. Fix (unverified): `record["client"] == ("left" if "why" in record else "joined")` when `"client" in record`.

### WY4 NIT: `tests/test_playtest_logs.py::KEYS` is one set for every place

`_allowed` accepts any key in `KEYS` at any path, so `{"meta": {"text": 1, "digest": 2}}` and `{"stats": {"digest":
1}, "tick": 1, "work_j": 0}` both pass the scan (run on the export). Delta 2's WX3 proposed meta's exact six keys;
the fold took a flat allowlist instead. A string value at a wrong key still has to be the placeholder, and
`logbook.read` refuses these shapes before writing, so a committed log would have to bypass the redactor. That is
the case the scan exists for. Fix (unverified): key the allowlist by parent path (`("meta",)`: the six; `("stats",)`:
`STATS`; `("end",)`: tick and digest; and so on).

## Fold status of delta 2's Wire findings (read from the tree at ea40925)

| Finding | Status | Evidence |
|---|---|---|
| WX1 NIT, `alley.INTAKE_M`'s comment and `room.intake_c` without a caller | fixed | `room.intake_c` and its test are deleted; the comment says the fan draws "a mixed sample of the plume, not its centreline (``room.draws``)"; `room.py`'s docstring has a "What the fan draws" section; `git grep room.intake_c` over `spikes/slice2` finds nothing |
| WX2 NIT, rules 4 changed without a word | fixed | `RULES_VERSION`'s comment names the mass cap and says 4 was never published before it; the pushed branch is still at rules 3 |
| WX3 NIT, the scan skipped meta whole | fixed | only `meta.data` is exempt; `log` and `rules` are held to the version pattern; other meta strings must be the placeholder; three meta cases and the meta-place assertions in the test; the old-skip plant is red. Residual: keys are a flat set (WY4) |
