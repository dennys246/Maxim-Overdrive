# Slice 2 build, round 1: Trust boundary

Reader: Trust boundary lens (`docs/code_review.md`). Tree: `phase1/slice2` at 23f0bd1 (origin/main f6b2e62).
Scope: `slice_server redact` (712c013) and its copy `slice2_server/redact.py`; the six redacted logs (9a9197b);
`slice2_server/config.py::parse_room` and `data/room.yaml` (dc9f7a4); the commit messages' claims about these.
Experiments ran in an export of 23f0bd1 under the session scratchpad with the worktree's interpreter
(`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`). Nothing in the worktree was edited apart from this file.

Counts: BLOCKER 0, SHOULD-FIX 2, NIT 4.

## What was checked and holds

- **The committed logs are free of player text.** `SHA256SUMS` verifies all six files. A walk of every string in
  every record, with duplicate-key detection on: no repeated keys; top-level record shapes are only `meta`,
  `{tick, intents}`, `{line, tick}`, `{stats, tick, work_j}` and `end`; every `say` text (29) and every `line.text`
  (74) is all `x`, matching the commit message's 103. The other strings are digests, intent types, `npc_line`, the
  source `llm` and the vendor's state names. Every `why_canned` is null. The meta lines hold only the committed
  `body`/`fuel`/`npc` data (canned lines, persona, model `qwen2.5:3b`, voice host `http://127.0.0.1:11434`,
  loopback only). A grep for `/Users`, `/home`, private ranges, `.local`, `tailscale` and `@` found nothing outside
  the loopback host. A scan of every tracked `*.jsonl` file for a `say` or `npc_line` text that isn't all `x`: zero.
- **Re-redacting the committed copies is the identity.** `redact_log` over each of the six committed files writes a
  byte-identical file (`cmp`). The six change counts sum to 103 (6, 0, 8, 6, 37, 46). That is consistent with the
  copies being the tool's output. It doesn't prove the originals matched: the originals aren't here, so the
  replay-equality claim (replay and `metrics` on each original against its copy, run on the mini) is the author's
  and was not rerun by this reader.
- **Which player text reaches the log.** `server._handle` logs only intents that `intents.parse` accepted, and
  `parse` holds a `say` to exactly `{type, text}`. A refused intent's text goes only into the error reply, never
  the log. `client left`'s `why` carries `str(WireRefused)`. Its details are a JSON decode position, one
  undecodable byte, a frame length or a fixed string, never payload text. The hello refusal happens before
  `authed`, so it isn't logged at all. `why_canned` carries `VoiceFailed` text from urllib/JSON errors, not the
  prompt. So for logs this server writes, `say.text` and `line.text` are the only player-derived texts, and the
  redactor blanks both. The slice2 `server.py` differs from slice 1's only in imports, so slice 2 adds no new
  logged free text.
- **Raw logs can't be committed by accident.** Sessions go to `<slice>/sessions/`, which both `spikes/slice/.gitignore`
  and `spikes/slice2/.gitignore` ignore.
- **The guard was proved by deletion, as claimed.** With `_blank` returning the text unchanged in the export,
  `test_slice2_redact.py::test_every_say_and_vendor_line_is_blanked_to_its_own_length` fails and the other 8 pass.
  Restored, `test_redact.py`, `test_slice2_redact.py` and `test_slice2_config.py` give 57 passed.
- **Lengths are kept on purpose.** The intent parser needs 1 to 200 characters, and `docs/plans/playtest_data_note.md`
  §2 and §3 and boundaries §6.2 choose same-length placeholders. That is not a finding.
- **`parse_room`'s refusals.** Missing key, unknown key, zero or negative values, non-finite values, a section that
  isn't a mapping, a wrong `version`, a missing `room` file and a non-string key are all refused by name. A
  capacity of 1e-300 or a huge one is accepted, and `room.step` and `rack.step` stay finite: both are exact
  exponentials. Replaying a slice 1 log (its meta has no `room`) is refused with exit code 2, not a crash.

## Findings

### SHOULD-FIX 1: `slice_server/redact.py::_redacted` (and its copy `slice2_server/redact.py`) fails open: a deny-list over the parsed record, while the raw bytes are what gets written

The redactor parses each line, looks for the two known text sites, and if it finds neither it writes the **raw
line**, not the parsed record. Anything outside those two exact shapes passes through untouched. Two failures
follow, both run on the export (`exp_redact.py`, hostile one-line logs):

- **Parser differential through repeated keys.** `{"line":{"type":"npc_line","text":"SECRET1"},"line":5,"tick":3}`:
  `json.loads` keeps the last `line` (5), which isn't a dict, so nothing is "changed" and the raw line, with
  `SECRET1`, is written. The same happens with `"intents":[{"type":"say","text":"SECRET2"}],"intents":null`. Exit
  code 0, "redacted 0 records".
- **Unknown or malformed shapes are copied, not refused.** Each of these is written with its text intact:
  `"line":"SECRET4"` (a string, not a dict); `"intents":{"type":"say","text":...}` (a dict, not a list); a `say`
  intent with an extra key `"note":"SECRET6"` (only `text` is blanked); a line with `"why_canned":"SECRET7"`; and a
  `{"client":"left","why":"SECRET8"}` record.

The server doesn't write any of these today, so the six committed logs are clean (verified above). But the tool's
contract, "a copy with every say and vendor line blanked" that "refuses a record it can't read" (712c013's
message), is the thing the public repository relies on. As written, the redactor's safety depends on every future
log being well formed and on no new free-text field ever being added. Two cases make that more than theoretical.
A hand-edited or truncated-and-repaired log would go through silently. And slice 1's own format already changed
shape without a version bump: `line.reply` exists only from session 3 on, while every meta still says
`slice-log-2`. The commit message's "refuses a record it can't read" is overstated: it refuses non-JSON, a
non-object and a non-string text, nothing else. The tests cover only those four refusals.

Failure scenario: a slice 2 change logs a new record that carries the player's words (a typed `look`, a `say`
target name, an echoed refusal), or a log gets edited by hand. `redact` exits 0 and the words go into
`playtest_logs/`.

Fix (verified in the export): fail closed.

1. Parse with an `object_pairs_hook` that refuses repeated keys (`simcore.protocol.strict_json` already states that
   rule).
2. Refuse any record whose top-level key set isn't one the server writes: `meta`; `tick`+`intents`; `line`+`tick`;
   `stats`+`tick`+`work_j`; `end`; `crashed`; `client`+`tick`; `client`+`why`+`tick`.
3. Refuse `intents` that aren't a list of dicts whose key set is exactly the parser's for their `type`.
4. Refuse a `line` whose keys aren't the server's, with `reply` optional for the pre-session-3 logs.

I patched `slice2_server/redact.py` that way in the export. All 8 hostile cases above became `LogRefused`. All six
committed logs still pass and re-redact byte-identically. `test_slice2_redact.py` passes apart from
`case3`, whose expected message changes because a line without `text` is now refused by shape, which is the
intended refusal. Add a parametrized refusal test per hostile shape above (the trust-boundary bar asks for every
rejection path). Whether `client left`'s `why` should be blanked too is the author's call: it is server-generated
today (see "What holds").

### SHOULD-FIX 2: `slice2_server/config.py::_positive` crashes on an integer too large for a float, through `room.yaml` and through a replayed log's meta

`math.isfinite(10**400)` raises `OverflowError`, which isn't a `ValueError`. Two paths reach it:

- `room.yaml` with `capacity_j_k: 999…9` (400 digits) gives `config.load` an `OverflowError`. `read_yaml` passes
  the big int through.
- A log whose meta has `data.room.room.capacity_j_k` set to `10**400` (JSON allows it) makes
  `metrics.read_log` raise `OverflowError`, because it catches only `ValueError`, `KeyError` and `TypeError`. So
  `python -m slice2_server replay <log>` dies with a traceback instead of the documented exit code 2.

Both were run in the export (`exp_yaml.py`, `exp_replay.py`). The defect predates this branch: slice 1's
`_positive` has it, and body, fuel and npc are exposed too. `parse_room` is a new caller of it, and the replay
refusal ("never a crash") is the contract in question. Fix (unverified): in `_positive`, catch `OverflowError`
from the conversion, or convert first with `float(value)` inside a `try` that turns `OverflowError` into the same
`ValueError` naming the key. Add a big-int case to `test_a_bad_room_file_is_refused_by_name` and to the replay
refusal tests.

### NIT 1: `redact.py::redact_log` crashes, rather than refusing, on a non-UTF-8 or deeply nested log

A log with byte `0xff` raises `UnicodeDecodeError`, and `[` nested 100,000 deep raises `RecursionError`. Both get
past `__main__`'s `except LogRefused` as tracebacks. Neither leaks text: the message gives a byte position only,
and nothing is written. But both contradict "refuses a record it can't read". Fix (unverified): read the file as
bytes and decode inside the `try`, and catch `RecursionError` beside `JSONDecodeError`, both raising `LogRefused`.

### NIT 2: `redact.py::redact_log` checks `target.exists()` and then calls `write_text`, which follows a dangling symlink

If `out` is a dangling symlink, `Path.exists()` is `False` and `write_text` writes through it to wherever it
points. Checked on macOS: the write landed in the link's target. That breaks "never writes over a file". The
practical risk is low (the operator chooses `out`). Fix (verified as a primitive): open the target with mode
`"x"`, which raises `FileExistsError` on any existing path, a dangling symlink included, and map that to
`LogRefused`. That also closes the check-then-write race.

### NIT 3: `config.py::_positive` echoes a refused value unbounded

A meta with a 5,000-character string for `room.start_c` gives a 5,098-character `LogRefused` on stderr. `shown`
(`simcore.core.checks`), the bounded echo, is already imported in this module. This is inherited from slice 1.
Fix (unverified): format with `shown(value)`.

### NIT 4: `config.py::parse_room` checks Celsius temperatures as positive numbers and has no cross-field checks

`room.start_c` and `rack.start_c` go through `_positive`, so a room that starts at 0 °C or below is refused as
"must be a finite positive number". That's a category error for a temperature in Celsius, though harmless at
today's values. In the other direction, `rack.start_c >= rack.trip_c` is accepted, and the session opens with the
rack already tripped. `parse_body` has the analogous `warn_c < trip_c` check. Fix (unverified): a finite-number
check for the two temperatures (above absolute zero), and a `rack.start_c < rack.trip_c` refusal with a test.

## Commit-message claims checked

- 712c013: "refuses a record it can't read, writing nothing" is **overstated** (SHOULD-FIX 1, NIT 1). "Every other
  record is copied byte for byte" holds. "Proved by deletion … 9 pass" was **reproduced**.
- 9a9197b: "103 texts: 29 `say` intents and 74 vendor lines" is **reproduced**. "A scan of every string … found only
  digests, intent types and the vendor's state names" is **reproduced**; it also leaves out `npc_line` and `llm`,
  which are harmless. "No path, hostname or address" holds apart from the loopback voice host in the committed npc
  data. The replay and metrics equality of each original against its copy is **not checked here** (the originals
  aren't available).
- dc9f7a4 (room config part): the room section is refused by name for missing, unknown and non-positive keys, as
  tested. SHOULD-FIX 2 and NIT 4 are the gaps.
