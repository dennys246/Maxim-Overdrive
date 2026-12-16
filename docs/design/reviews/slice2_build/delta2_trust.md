# Slice 2 build, delta round 2: Trust boundary

Reader: Trust boundary lens (`docs/code_review.md`, delta round). Diff: `git diff f576dac b0d95db` (the fold of delta
round 1). Scope: both slices' `redact.py`, `metrics.py` (`_records`, `_spacing`, `read_log`) and `__main__.py`,
`tests/test_playtest_logs.py` and the redact and metrics tests. Probes ran with the worktree's interpreter
(`PYTHONDONTWRITEBYTECODE=1`), from scripts under `<scratchpad>/d2`; the mutation runs used a `git archive` export of
b0d95db there. Nothing in the worktree was edited apart from this file.

Counts: BLOCKER 0, SHOULD-FIX 4, NIT 2.

## What was checked and holds

- Every hostile case of delta 1's SHOULD-FIX 1 is now refused in both slices, nothing written: a `move` with a text
  `dir`, a text `state`, `latency_s` or `reply` in a line, a text `crashed`, an `end` with a note, a text stats value,
  a meta with an unknown key, a text `client`, a text `tick`, an empty intent, a 5,000-digit integer.
- Further hostile inputs refused here, both slices: `type` as a list or dict, a `say` of whitespace only, a `say`
  holding a nested 900-deep list, a non-string `why_canned`, an upper-case digest, a float crash tick, a `left` record
  with no `why`, a raw U+0085 or NUL inside a string (the line splits or the decoder refuses). A lone surrogate in a
  `say` or line text is blanked to its length, which is right.
- `_spacing` refuses `10**400`, `0.15`, `-0.2`, `true`, `0`, `"nan"` and JSON `NaN`; `_records` turns a 5,000-digit
  integer and a deep nest into `LogRefused`. Tested in both slices.
- The scan in `tests/test_playtest_logs.py` now catches all five shapes delta 1 planted, and a repeated key.
- The two `redact.py` files differ only in their imports; the two test files differ only in imports and slice 2's
  extra replay test.

## Findings

### SHOULD-FIX 1: `redact.py::_plain` (both slices) and `tests/test_playtest_logs.py::_strings`: text in a dict key, or anywhere in a meta record, passes both the redactor and the gate's scan

The redactor checks a stats record's values but not its keys, and checks a meta record's key set but none of its
values, nor that it is the first line or the only one. The scan walks values only, never keys, and skips any
top-level `meta` on any line. Run here, each of these is written by `redact_log` (exit 0) and `_unredacted` returns
`[]`, in both slices:

- `{"stats":{"SECRET_D":1},"tick":1,"work_j":0}`
- `{"meta":{"engine":"SECRET_A"}}`, `{"meta":{"log":{"x":["SECRET_B"]},"data":{"y":"SECRET_C"}}}`, `{"meta":{}}`,
  any of these on line 50 of a log

The scan alone also passes a key in a line or an intent (`{"line":{…,"SECRET3 the player said":null}}`), which the
redactor does refuse today; the scan is meant to be the independent guard and shouldn't lean on it.

Failure scenario: the module docstring and the commit say "every value the type or the closed word it must be". A
later Meter that keys a stat by something the player supplied, or a meta field that gains a session note, goes into
`playtest_logs/` with every gate green. Today's server writes neither, so this is a fail-closed hole, not a live
leak.

Fix (scan half verified): in the scan, require every key outside meta to be in a closed set. The six committed logs
hold exactly 24 keys outside meta (`digest`, `dir`, `effort`, `encode_cpu_ms_mean`, `end`, `intents`, `latency_s`,
`line`, `overdrive`, `overruns`, `queued_s`, `reply`, `source`, `state`, `state_kb_mean`, `stats`, `text`, `tick`,
`tick_cpu_ms_max`, `tick_cpu_ms_mean`, `ticks`, `type`, `why_canned`, `work_j`), and every meta is on line 1 with keys
`data, dx_m, engine, log, tick_s` (counted here); slice 2's `client`, `why`, `crashed` and the newer stats names join
the set. Accept `meta` only on line 1. Redactor half (unverified): stats keys from the Meter's own key set; meta only
as the first record; `log`, `engine`, `dx_m`, `tick_s`, `rules` checked as `read_log` checks them (`_check_meta`,
`_spacing`); `data` through `config.parse`. For the meta's `data`, decide whether the scan compares it with the data
files or the gap is recorded; the docstring's "authored text" is currently an unchecked claim.

### SHOULD-FIX 2: `intents.py::_number` and `wire.py::decode` (both slices): an integer too big for a float crashes the redactor, the replay and the live server

`math.isfinite(10**400)` raises `OverflowError`, which no caller catches. The fold made `intents.parse` the
redactor's validator, so this now reaches the redactor; the server half is older than the diff but on the same path.
Run here:

- `redact_log` on `{"tick":1,"intents":[{"type":"move","dir":[1<400 zeros>,0],"effort":0.5,"overdrive":false}]}`:
  `OverflowError`, a traceback (both slices; `effort` the same). Nothing is written.
- `read_log` on the committed `session_slice2-log-4` with that record inserted: `OverflowError`, past `read_log`'s
  `except (ValueError, KeyError, TypeError)`, so a traceback.
- The live server: a frame through `FrameReader.feed` then `parse` (the path `Server._read` and `_handle` take):
  the same move gives `OverflowError`; a pre-hello frame holding a 5,000-digit integer gives `ValueError` from
  `json.loads` in `wire.decode`, which catches only `UnicodeDecodeError` and `JSONDecodeError`. `_read` catches only
  `WireRefused`, so `serve`'s `except BaseException` closes the server as crashed. The second needs no token: any
  local process that connects can end a playtest session.

Fix (unverified): in `_number`, refuse a non-float that doesn't convert (`try: float(value) except OverflowError`) as
`bad_intent`; in `decode`, catch `ValueError` and `RecursionError` as `bad_json`. Add both cases to the intent and
wire refusal tests and one to each redact test file.

### SHOULD-FIX 3: `metrics.py::read_log`, `_parts`, `line_numbers` (both slices): replay and metrics still die on sibling values, because the log has two readers of different strictness

Delta 1's SHOULD-FIX 3 named `dx_m` and long integers; both are fixed and tested. The class it named ("a log this
slice can't read gets exit 2, never a crash") still reproduces through other fields. On the committed slice 2 log with
one record inserted (`read_log` run here; the metrics cases by reading the code path):

- `{"tick":1e400,"intents":[…]}`: `int(inf)` raises `OverflowError` in `_parts`, past the handler (run here).
- a line with `"latency_s":"a"`, a `"line":5`, a stats value `"a"`: `read_log` accepts them (run here), then
  `line_numbers` and `stat_numbers` raise `ValueError` or `TypeError` in `session_metrics`, which `main` doesn't catch.
- `{"end":{"tick":1000000000,…}}`: `_parts` builds `[… for t in range(last)]`, a billion-element list (code read;
  not run, to spare the machine).

Root cause: the redactor now holds a strict reader of the log format (record shapes, value types, intents through
the parser), and `read_log` keeps a loose one. Fix (unverified): one record checker, used by both `redact_log` and
`read_log`, with a tick bound (a tick past the end, or past a sane session length, refused). Each case above becomes
a replay refusal test.

### SHOULD-FIX 4: `test_slice2_redact.py`, `test_redact.py`: five rejection paths of the redactor have no test that can fail

Each mutation below, made in an export of b0d95db, leaves `test_slice2_redact.py` at 35 passed:

| Mutation in `redact.py` | Then passes unredacted |
|---|---|
| drop the `work_j` check | `{"stats":{},"tick":0,"work_j":"SECRET"}` |
| drop `not _whole(end["tick"])` in `_is_end` | an end with a text tick |
| drop `set(end) != {"tick","digest"}` in `_is_end` | `{"end":{"tick":1,"digest":<hex>,"note":"SECRET"}}` |
| drop `line["source"] in SOURCES` | a line with a text `source` |
| drop `line["type"] == "npc_line"` | a line with a text `type` |

(Dropping the client check or the meta check does turn a test red.) The two test files carry the same cases, so slice
1 has the same five gaps. The charter asks every rejection path of a trust boundary to be tested. Fix (verified as a
gap, the cases unverified): one refusal case per row, each with `SECRET` in the refused value.

### NIT 1: `redact.py::_redacted` and `intents.py::_keys`: a refusal echoes key names unbounded

`_redacted` echoes `sorted(record)[:8]` and `_keys` echoes every key of an intent, neither through `shown()`. A key of
300 characters came back whole (a 399-character message); a key of a megabyte would too. A key that holds a
player's words prints them to the terminal. Nothing is written. Fix (unverified): `shown()` each echo.

### NIT 2: `redact.py::_number`, `_plain`: NaN, Infinity and negative ticks pass

`{"stats":{"a":NaN},"tick":1,"work_j":Infinity}`, a line with `latency_s` `NaN`, and `{"tick":-5,"intents":[]}` are
copied (run here). No text leaks; the copy isn't strict JSON. Fix (unverified): finite numbers, ticks at least 0.

## Fold status of delta 1's trust findings (read from the tree at b0d95db)

| Finding | Status | Evidence |
|---|---|---|
| SHOULD-FIX 1: values copied unchecked | fixed | Every named shape refused and tested in both slices; intents go through `parse`. The keys-and-meta remainder is new SHOULD-FIX 1; untested paths are new SHOULD-FIX 4. |
| SHOULD-FIX 2: scan is a deny-list | fixed | Allowlist walker with repeated-key refusal; the five planted shapes and three more tested. Keys and meta remain (new SHOULD-FIX 1). |
| SHOULD-FIX 3: replay crash via `dx_m`, long integers | fixed | `_spacing` and the `ValueError`/`RecursionError` catch, tested in both slices. Siblings remain (new SHOULD-FIX 2, 3). |
| NIT 1: empty intent `KeyError`, long integer | fixed | Both refused, tested (`[{}]`, 5,000 digits). |
| NIT 2: Celsius checked as positive | open | Unchanged; the commit leaves it as the author's call, which a NIT allows. |

## Commit-message claims checked

- "the redactor checks values in both slices": true for intents, lines, ticks, ends, crashes, clients and stats
  values; not for stats keys or meta values (SHOULD-FIX 1).
- "every string outside meta must be the placeholder, a closed word at its place or the end's digest, and repeated
  keys fail; eight planted shapes tested": reproduced. Keys are strings the scan doesn't read (SHOULD-FIX 1).
- "replay refuses a grid spacing the slice doesn't run … and a line past [the digit limit]": reproduced, both slices.
- "The six committed logs re-redact byte for byte": not rerun this round; the diff doesn't change the copy path for a
  record with no text.
