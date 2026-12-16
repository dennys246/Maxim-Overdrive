# Slice 2 build, delta round 1: Trust boundary

Reader: Trust boundary lens (`docs/code_review.md`). Diff: `git diff fc818ac f576dac` (the fold of round 1 and
O133, O134). Scope: `spikes/slice/slice_server/redact.py` and `spikes/slice2/slice2_server/redact.py`, `_positive`
and `parse_room` in both configs, the replay path that reads them, and `tests/test_playtest_logs.py`. Experiments
ran in an export of f576dac under the session scratchpad with the worktree's interpreter
(`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`). Nothing in the worktree was edited apart from this file.

Counts: BLOCKER 0, SHOULD-FIX 3, NIT 2.

## What was checked and holds

- **The six committed logs still re-redact byte-identically**, through both slices' redactors (`redact_log` on each,
  then `filecmp`, all six identical; change counts 5, 0, 8, 3, 23, 35, because a line record is always rewritten
  and an already-blank `say` isn't). `SHA256SUMS` matches, and `tests/test_playtest_logs.py` passes (9).
- **Every round-1 hostile case is now refused, and nothing is written**: repeated keys (top level and nested), `line`
  as a string, `intents` as a dict, a `say` with an extra key, an unknown intent type, a non-dict intent, a line with
  an extra key, an unknown record, non-UTF-8, `[` nested 100,000 deep, a BOM, a raw U+2028 inside a text (it splits
  the line and each half is refused). `why_canned` and `client left`'s `why` are blanked; a non-string `why` is
  refused. Opening the target with `"x"` refuses an existing file and a dangling link. The two slices' `redact.py`
  differ only in the `LogRefused` import.
- **`_positive` in both slices** refuses `10**400` with a bounded echo (`<an integer of about 400 digits>`), through
  `room.yaml` (tested) and through a replayed log's `data.room` and `data.body` (exit 2, run here).
- **`parse_room`** refuses the dropped `intake` section and `envelope_w_k` as unknown keys, and a rack whose
  `start_c >= trip_c`. Spike tests: slice 2 redact and config 65 passed; slice 1 redact and config 53 passed.

## Findings

### SHOULD-FIX 1: `redact.py::_redacted`, `_intent`, `_line` (both slices) fail closed on key sets only; every value outside the two text sites, and everything inside `meta`, `end`, `crashed` and `stats`, is copied unchecked

The fold made the redactor check which keys a record, an intent and a line carry, which is what round 1 asked. It
doesn't check the values under those keys, nor any key below the top level of `meta`, `end`, `crashed` or `stats`.
Each of these one-line logs is written with its text intact (exit 0), in both slices:

- `{"tick":1,"intents":[{"type":"move","dir":["SECRET1",0],"effort":"SECRET1b","overdrive":"SECRET1c"}]}`
- a line with `"state":"SECRET2"`, `"source"`, `"type"`, `"latency_s"` or `"reply"` set to text, or `state` a dict
  holding text
- `{"crashed":"SECRET5"}`, `{"end":{"tick":1,"note":"SECRET6"}}`, `{"stats":{"x":"SECRET7"},"tick":1,"work_j":0}`,
  `{"meta":{"anything":"SECRET4"}}`, `{"client":"SECRET8","tick":1}`, `{"tick":"SECRET9","intents":[]}`

Failure scenario: the most likely future change is exactly this kind. A crash marker that gains the exception's
text (`{"crashed":{"tick":…,"error":str(exc)}}`, and an exception from a `say` handler can quote the player), or a
stats field that gains a string, passes the redactor and goes into `playtest_logs/`. The module docstring's "a record
is redacted only in a shape the server writes … any other shape … is refused" is true of key sets, not of shapes.

Fix (partly verified): hold values too. For intents, run each through the slice's own `intents.parse`, which is
exactly what the server accepted before logging it: all 10,726 intents in the six committed logs parse under
`slice_server.intents.parse`, and the `move` with a text `dir` above is a `WireRefused` (run here). For a line:
`type == "npc_line"`, `state` in the NPC's state set, `source` in `{llm, canned}`, finite numbers, `reply` a bool.
For `end`, `crashed`, `stats`, `client`: closed key sets with integers, finite numbers, a 64-hex digest, `client` in
`{joined, left}`. For `meta`: its data through `config.parse` (unverified for slice 1's older metas). Add one refusal
case per site above.

### SHOULD-FIX 2: `tests/test_playtest_logs.py::_texts` is the deny-list the redactor just stopped being: the gate's scan passes a committed log holding player text in five shapes

The gate check reads each record with plain `json.loads` (last key wins) and collects text only from `intents` when
it's a list, `line` when it's a dict, and `why`. In an export I appended five records to a committed log and
re-summed `SHA256SUMS`: a `say` with a repeated `text` key (`"SECRET_DUP"` then `"xxxxxxxxxx"`), `intents` as a
dict, `line` as a string, a line with a text `state`, and a `crashed` with an `error` text. All 9 tests passed,
and the file holds 5 `SECRET` strings. The commit's proof ("planted one letter in a committed log: both tests went
red") planted only in a site the scan reads.

Failure scenario: a log redacted by a hand edit or an older tool, or a later server change (SHOULD-FIX 1), is
committed with its hash, and every gate passes. This test is the only guard on the public repository's content that
runs on every gate, so it should not share the redactor's blind spots.

Fix (verified in the export): parse with a repeated-key refusal, and outside `meta` walk every string in every
record, accepting only the placeholder (`set(s) == {"x"}`), a digest, or a closed vocabulary (intent types,
`npc_line`, `llm`, `canned`, `joined`, `left`, and the NPC states `comment`, `douse`, `doused`, `flee`, `idle`,
`warn`). On the six committed logs: all OK. On the planted log: all five plants reported (line numbers 126 to 130).
`meta` needs its own rule (its data strings are committed data, such as persona and canned lines): compare them with
the slice's data files, or list them as a known gap. The walker is in the session scratchpad
(`delta1_trust/s/walker.py`), about 30 lines.

### SHOULD-FIX 3: `metrics.py::read_log` and `__main__.py::check_replay` (both slices): replay still dies with a traceback on a log's `dx_m` or on an integer over 4,300 digits, which is round 1's SHOULD-FIX 2 scenario through a sibling field

The fold fixed `_positive`, but `read_log` reads `float(meta["dx_m"])` with no number check, and `check_replay`
builds the simulation outside any `try`. Run here on the committed `session_slice2-log-4` (and slice 1's
`session_slice-log-2`) with one meta field changed, `python -m … replay`:

- `dx_m` `10**400`: `OverflowError`, a traceback (both slices)
- `dx_m` `"nan"`, `0`, `-0.2`, `true`: `Refused` or `ValueError` from `Sim`, raised in `check_replay` outside the
  `LogRefused` handler, so a traceback
- any integer of more than 4,300 digits anywhere (`data.room.room.capacity_j_k`, `dx_m`): `ValueError` from
  `json.loads` inside `metrics._records`, which catches only `JSONDecodeError`

None leaks text; all break "a log this slice can't read gets exit 2, never a crash", which is what round 1's
SHOULD-FIX 2 named. Fix (unverified): check `dx_m` as one of the spacings the slice runs (it is a grid spacing, not
just a positive number) inside `read_log`'s `try`, and catch `ValueError` beside `JSONDecodeError` in `_records`.
Add each case above to the replay refusal tests.

### NIT 1: `redact.py::_intent` crashes with `KeyError` on an empty intent; `_records` crashes on a 4,300-digit integer

`{"tick":1,"intents":[{}]}`: `set({}) == INTENTS.get("None", set())` is `set() == set()`, so the shape check passes
and `intent["type"]` raises `KeyError`, a traceback. A record with a 5,000-digit integer raises `ValueError` from
`json.loads`, which `_records` doesn't catch. Neither leaks or writes anything. Fix (unverified): look the key set
up with `intent.get("type")` only when it's a string in `INTENTS`, and catch `ValueError` with `JSONDecodeError`
(SHOULD-FIX 1's `intents.parse` would close the first too).

### NIT 2: `config.py::parse_room` still checks the two Celsius temperatures as positive numbers

The fold took round 1 NIT 4's cross-field half (a rack can't open tripped). `room.start_c` and `rack.start_c` still
go through `_positive`, so 0 °C or below is refused as "must be a finite positive number". Harmless at today's
values; the author may leave it. Fix (unverified): a finite check above absolute zero for temperatures.

## Fold status of round 1's trust findings (read from the tree at f576dac)

| Finding | Status | Evidence |
|---|---|---|
| SHOULD-FIX 1: redactor fails open | fixed | All 8 round-1 hostile cases and 5 more refused, tested in both slices; six logs re-redact identically. The value-level gap is new SHOULD-FIX 1. |
| SHOULD-FIX 2: `_positive` overflow, replay crash | open | `_positive` fixed and tested in both slices; the finding's replay scenario still reproduces through `dx_m` and long integers (SHOULD-FIX 3). |
| NIT 1: non-UTF-8, deep nesting crash | fixed | Both refused, tested. A long integer still crashes it (NIT 1 here). |
| NIT 2: write through a dangling link | fixed | `open("x")`, tested with a dangling link in both slices. |
| NIT 3: unbounded echo | fixed | `_positive` echoes with `shown()` in both slices. |
| NIT 4: Celsius as positive, no cross-field check | fixed in part | `start_c >= trip_c` refused and tested; the temperature half is left (NIT 2 here, author's call). |

## Commit-message claims checked

- "the redactor fails closed in both slices … Twelve hostile cases tested": the twelve cases are in both test files
  and pass. "Fails closed" holds for key sets and parsing, not for values (SHOULD-FIX 1).
- "tests/test_playtest_logs.py scans every … log for any unredacted text": it scans four text sites, not any text
  (SHOULD-FIX 2). The planted-letter proof was in a site it reads, so it proves those sites only.
- "_positive refuses an integer past a float's range and echoes with shown(), both slices": reproduced.
- "NIT 4: a rack that would open tripped is refused": reproduced.
