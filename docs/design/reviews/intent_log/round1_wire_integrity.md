# Step 6c round 1: Wire integrity

Diff: `origin/main..HEAD` on `phase1/intent-log` (HEAD bfe5365). Read: the charter's Wire integrity section, the
brief, the review README (stop rule and author's flags), boundaries §6.2–§6.3, sim_core §9 and §14,
`host/intent_log.py`, `host/replay.py`, `host/environment.py`, `core/intents.py`, `core/digest.py`,
`protocol/strict_json.py`, `adapters/loaders.py` (diff), the three line goldens, `alley.log`, `schemas.txt` and the
golden tests. `tests/test_intent_log.py` and `tests/test_formats.py` pass here (1825 passed). Every reproducer below
ran against the worktree's code from a scratch script (`review_wire/exp1.py` in the session scratchpad). Nothing in
the worktree was modified.

No BLOCKER. Four SHOULD-FIX, five NIT.

## What was checked and held (the table the charter asks for)

| Property | Result |
|---|---|
| Every line is its own c14n-1 text, enforced on read (`_decoded`: `canonical(decode(line)) == line`) | holds; CRLF refused (`bad_shape`), BOM refused (`bad_json`), whitespace, `1E+16`, `-0`, `-0.0` texts all non-canonical |
| Duplicate keys | refused by `strict_json` (`bad_json`) before the canonical check |
| Integers | `strict_json` caps at 2⁵³−1; `Whole(1, 2⁵³−1)` for ticks; `LogRecord` bounds below 2⁵³; consistent |
| Floats | `repr` both ways; non-finite refused at decode; float/int distinction kept by text (`500000.0`) |
| Unicode | raw UTF-8 out, strict UTF-8 in (`_text_of`); C0 escaped, so no `\n` inside a line; U+0000 and lone surrogates can't reach a field (identity rules) |
| Empty log `""` | refused, `bad_shape` |
| `"\n"` / blank line after header | refused, `bad_json` |
| Header-only log | reads, zero batches, empty tail |
| Final line without `\n` | refused, `bad_shape` (see N1) |
| Tail after `rolled_back` / tick after `rolled_back` | refused, `bad_shape` |
| Unknown header version, digest scheme, vocabulary | `bad_version` |
| A future v1 | distinguishable: header `version`, record `schema_version`; tick lines inherit the header's version |
| Record round trip (strike, ignite, douse, imagine box and cylinder) | `read_record(record_document(r)) == r`, but see N2 for `-0.0` |
| Header round trip | `encode_line(Header.read(doc).document())` byte-equal, golden test |
| Tick line round trip | golden test, `bytes(range(32))` |
| Goldens per line kind committed | yes, three, plus `alley.log`; but see S3 on "byte for byte" |

## SHOULD-FIX

### S1. `src/simcore/host/intent_log.py::Recorder.step`: the writer logs records its own reader refuses

`Recorder.step`'s docstring and `_Ticks`' docstring both promise "a writer can't log a batch its reader refuses".
`_Ticks.check` shares the tick rule (ordering, ticks, intents), but nothing holds a record's line to
`read_record` or to `MAX_LINE_BYTES` before it is sunk. `LogRecord`'s constructor does not enforce everything
`read_record` does, so two classes of hand-built record are logged and then make the entire log unreadable:

- **More primitives than the reader's list cap.** `Imagine.__post_init__` accepts any tuple length;
  `primitives_from_data` (via `PRIMITIVES = ListOf(PRIMITIVE, 4096)`) refuses more than 4096. Reproducer: a
  record of `Imagine("big", ..., 4097 boxes)` through `Recorder.step`: the step runs (stage 2 refuses the object
  as it should), the recorder writes 3 lines (record line 364,851 bytes), and `read_log(tape.text)` raises
  `Refused: over_budget primitives holds at most 4096 items`.
- **A line past `MAX_LINE_BYTES` (2²⁰).** 4096 cylinders (within the reader's count) with 128-character materials
  and 63-character names: record line 1,495,258 bytes; `read_log` raises `bad_json ... past the 1048576-byte cap`.

The stage-1 budget (`Budget.max_primitives = 32`, name length) is held by `imagination.parse`, not by `Imagine`
or `LogRecord`, so any producer that builds an `Imagine` by hand (tests today, the SEM port or the step-7 host
tomorrow) bypasses it. boundaries §5.x's pipeline is "decode → stage-1 → log → stage-2"; the Recorder's input type
does not prove stage 1 ran. Since a refused record is still logged (correctly, §6.2), one oversize refused intent
turns the session's whole log into one the reader refuses, i.e. no bug report. Severity is SHOULD-FIX rather than
BLOCKER only because `Recorder` has no shipped caller yet (author's flag); it becomes a BLOCKER at step 7.

Direction (unverified): the recorder could round-trip each line through `_decoded` and `read_record` before the
sink, which makes the docstring's claim true by construction; or the stage-1 caps could move into the typed
constructors. Which is Architecture's call.

### S2. `src/simcore/host/intent_log.py::Recorder.step` / `tick_line`: a crash's tick line can fail its own reader

On an exception, the recorder writes `raised = type(exc).__name__` unchecked; the reader holds `raised` to
`WireName` (identity key, ≤64 printable ASCII, no `:`). Python class names are not bounded to that: any length,
non-ASCII identifiers, and `type()`-made names with any character. Reproducers (sim.step patched to raise):

- class name of 65 `E`s: the recorder writes the tick line, then `read_log` raises
  `bad_identity_key intent log line 2.raised must be a printable string of 1 to 64 characters ...`;
- class named `Bad:Name`: same refusal.

Likelihood is low for the engine's own exceptions, but this is exactly the path the module docstring calls the one
"a bug report most needs": the log of a crash, and the crash is by definition the unexpected exception. Unlike S1
the step has already happened, so the writer cannot refuse it; the line format and the reader must agree on what a
writer can always emit. Fix not proposed; not verified.

### S3. `tests/test_intent_log.py::test_each_golden_line_is_what_the_writer_writes_and_reads_back`, `tests/test_replay.py` (golden reads), `.gitattributes`: the goldens are not checked byte for byte

Both golden tests read with `Path.read_text()`, which opens in text mode with universal newlines and turns `\r\n`
into `\n`. The shipped reader path (`loaders.read_log_text`) reads bytes and decodes without newline translation,
and `read_log` refuses `\r`. Reproducer: `alley.log` and `intent_log_record.json` rewritten with CRLF endings in
scratch: `read_text()` returns text equal to the originals (`True`, `True`), `read_log(read_text(...))` reads all
14 batches, while `read_log(read_log_text(...))` raises `bad_shape line 1 is not in c14n-1 form`. Separately,
`.gitattributes` pins `client/tests/fixtures/wire/**` as `-text` after review D4 for exactly this reason, but not
`tests/fixtures/formats/v0/*` or `tests/fixtures/replay/v0/*`; on a checkout with `core.autocrlf=true` both
goldens become CRLF, the tests stay green, and a log copied from that checkout is refused by the format's own file
gate. Also, the line golden test parses with `json.loads`, not the strict decoder the format uses. Direction
(unverified): read goldens as bytes (`read_bytes().decode("utf-8")` or `read_log_text`) and add the two fixture
directories to `.gitattributes` as `-text`.

### S4. `src/simcore/adapters/loaders.py::MAX_LOG_BYTES` vs `Recorder`: a long session writes a log its file gate refuses

`read_log_text` refuses a log over 64 MiB; `Recorder` has no cap, no rotation, and no rule that opens a new segment
(segments open only on restore, §6.3). Measured from `alley.log` at T3 (`tick_us` 100,000, 10 ticks/s): a tick line
is 143 bytes, a record 166–309 bytes, the header 1,791 bytes. An idle session reaches 64 MiB in about
67,108,864 / 1,430 ≈ 46,900 s ≈ 13 h; with ten agents acting once a second (≈200 B each) about 5.4 h. Past that,
the session's log is one the shipped reader refuses outright (`over_budget`), so no part of it replays. Neither
budget (`MAX_LOG_BYTES`, `MAX_LINE_BYTES`) appears in boundaries §5.4 or §6.3 or sim_core §14, although
`MAX_LOG_BYTES`' comment cites §5.4; a budget another tool must respect is contract by the design-holds-the-contract
rule. Either the writer is held to the reader's budget (a cap or a segment rule), or this is a Known gap with these
numbers and a trigger (step 7, when a host records live sessions). Not verified.

## NIT

### N1. `src/simcore/host/intent_log.py::read_log`: a torn last line refuses the whole log

The docstring and sim_core §14 say a log may end mid-tick and the reader keeps the tail "rather than refusing the
log a bug report most needs". That holds only for a stop between lines. A crash or full disk mid-write leaves a
final line without `\n` (or a truncated JSON prefix), and the whole log is refused (`bad_shape`). Refusing may be
the right rule, but the documents don't say so, and the case the docstring motivates is the one most likely to
produce a torn line. Trigger: step 7's host (whether it writes whole lines atomically, flushes per line).

### N2. `src/simcore/core/intents.py::record_document`: `-0.0` does not round-trip bit for bit

c14n-1 writes `-0.0` as `0.0` by design, so a record built with `point_m = (-0.0, 2.0, 1.5)` is applied live with
sign bit set (`8000000000000000`) and replayed with `0000000000000000`; `back == r` is still `True`, so no
equality-based test sees it. No current law is sign-sensitive at a zero coordinate as far as I read, so replay
digests should agree, but "the log reproduces the session bit for bit" now depends on that. Either normalise in the
typed constructors (so the live run applies what the log says) or record the assumption. Not verified against a law.

### N3. `src/simcore/host/environment.py::capture`: an empty `PYTHONHASHSEED` makes a header impossible

`os.environ.get("PYTHONHASHSEED")` returns `""` when the variable is set empty, which CPython treats as unset
(random). `WireName` refuses `""`. Reproducer: `PYTHONHASHSEED= python ...`: `sys.flags.hash_randomization == 1`,
`capture()["hash_seed"] == ''`, and `replay.header(...)` raises `bad_identity_key ...environment.hash_seed must be
a printable string of 1 to 64 characters`. The same applies to `platform.machine()`, which is documented to return
`""` when undeterminable, and to any BLAS string over 64 characters. A host on such a machine cannot start
recording at all. Trigger: step 7.

### N4. `src/simcore/host/intent_log.py::Header.read`: `protocol` and `engine` are versions the header reader doesn't check

`tick_digest` and `vocabulary` are checked by name (`bad_version`); `protocol` is a version too, but
`Header.read` accepts `protocol: 99` and `engine: "9.9.9"` (reproduced). Replay later refuses them as
`content_mismatch`, which is loud, so this only matters for a reader that reads a header without replaying (an
inspector, a bug-report triage tool): it gets a header claiming a protocol this build doesn't know, without a
refusal. CLAUDE.md: "Readers refuse versions they don't know".

### N5. Documents vs code

- boundaries §6.2 says `apply_us` is int64; the code bounds it below 2⁵³ and below `tick_us`, and the log can carry
  nothing larger. The int64 text is now wrong for the one format that carries it.
- boundaries §6.2 lists "the raw payload is an optional audit field"; `read_record` refuses any key outside
  `_FIELDS`, so v0 has no audit field and a log carrying one is `unknown_field`. Fine for v0, but the document reads
  as if it were optional within v0.
- The tick line's fields (`kind`, `tick`, `status`, `digest` as 64 lowercase hex, `raised`) and the two byte budgets
  are stated only in code; sim_core §14 names the statuses but not the line's keys or the digest's text form, and
  boundaries §6.3 now points to `HEADER` in code for the header. A second implementation (a triage tool, the Godot
  side if it ever reads a log) has no document to build from.
- `encode_line` returns `str`; UTF-8 on disk is the sink's responsibility (sim_core §14 says UTF-8). Nothing on the
  writer side pins it; trigger step 7's file sink.

## Outside my lens, noted for the Determinism lens

`tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_on_its_environment` asserts
`result.ticks == 14` on every machine. Replay stops at the first difference, so on a non-recording environment
(CI's Linux runners) the test fails if any digest from tick 1 to 13 differs, contrary to its docstring ("on another,
replay runs ... promises only the outcome class"), and passes if only tick 14 differs. The bar it actually applies
off the recording machine is accidental in both directions.
