# Step 6c round 1: Trust boundary

Reviewer: Trust boundary lens, read-only. Diff: `git diff origin/main..HEAD` on `phase1/intent-log` (HEAD bfe5365).
All experiments ran in a `git archive HEAD` copy under the session scratchpad (`review_trust/`), with the worktree's
venv and `PYTHONPATH` pointed at the copy; nothing in the worktree was touched.

## Summary

No BLOCKER. The log reader is solid where it matters most: in about 5,100 hostile inputs (targeted probes plus a
5,000-example Hypothesis fuzz) it never raised anything but a coded `Refused`, it is all-or-nothing (a `Log` or a
refusal, never a partial one), and nothing a log carries can make replay do more than step the simulation. Two
SHOULD-FIX: refusals often don't name the line at fault, though `read_log` promises they do; and the 64 MiB budget
was never costed (a budget-sized log takes up to 136 s to read, and a file of bare newlines allocates about 500 MiB
before line 1 is checked). Four NITs.

## What I checked, and what held

- **Crash surface.** Targeted probes (`review_trust/probes.py`, 60 cases): non-mapping header and records, wrong
  types in every record field, `invocation` of `0` and `{}`, `schema_version: false`, huge and inverted imagined
  geometry (origins at ±1e308, a box from -1e308 to 1e308, `max_m < min_m`), primitives as a string, `null` or
  `[[1]]`, `strike` and `ignite` with strings, bools, dicts and extreme floats, tick lines in every status/digest/
  raised combination, an extra key, a missing key, uppercase hex, records after a rolled-back tick, BOM, CRLF, an
  empty text, `"\n"`, a blank line mid-log, `first_tick` at 2^53 − 1, and `tick_us = 1`. Every one was accepted or
  refused with a code. None crashed.
- **Fuzz** (`review_trust/fuzz.py`, Hypothesis, 5,000 examples, no database). Each example makes one to three JSON
  mutations of the golden `alley.log`: set any path to a random JSON value, delete a key, duplicate, drop, swap or
  truncate lines, and one in ten also gets a raw character flip. **How deep it got:** 650 accepted (13%), 536 of them
  with at least one tick batch. Refusals spread over every reader stage: `bad_json` 594, `bad_shape` 1,598,
  `missing_field` 485, `unknown_field` 495, `not_int` 432, `bad_version` 282, `bad_identity_key` 232,
  `unknown_kind` 157, `not_a_pid` 36, `not_finite` 35, `out_of_range` 3, `duplicate_key` 1. **Zero non-`Refused`
  exceptions.** The thin counts for `out_of_range` and `duplicate_key` show the fuzz rarely reached the tick rule's
  deeper branches; the unit tests do reach them (below).
- **Stage 2 on reader-valid hostile records** (`review_trust/replay_probe.py`, warnings as errors). Records that pass
  `read_record` but are hostile to the world (strike at 1e308 J with sigma 1e-308, strike at x = 1e300, negative
  energy, ignite at 1e308 W with radius 1e-308, zero radius, an unknown target, an imagined object of 4,096
  primitives, an unknown material) each stepped through `Recorder.step` and came back as a coded stage-2 outcome
  (`out_of_range`, `not_on_region`, `no_region`, `over_budget`, `unknown_material`). None raised.
- **Reach.** `intent_log.py` and `replay.py` import no `os`, clock, network or `maxim`. `replay` touches only
  `Header.read`, `Simulation.step` and dict comparisons, and the header carries no paths. `test_bar_4_...` runs
  with `maxim` blocked. A log can't name a file, a model or a clock.
- **Echo.** Every value a refusal echoes is a validated int, a `WireName` (at most 64 characters of printable ASCII),
  or is passed through `checks.shown`. `Header.read` echoes `tick_digest` without `shown`, but only after the schema
  has held it to a `WireName`.
- **Nesting and size per line.** `strict_json.decode` caps depth at 32 (checked iteratively) and integers below
  2^53, and `MAX_LINE_BYTES` (1 MiB) is checked before parsing. `canonical`'s recursion is therefore bounded too.
- **Branch coverage** of the new gate code, from `test_intent_log`, `test_replay`, `test_formats` and
  `test_refusals` (1,874 passed): `intent_log.py` 99% (172 statements, 44 branches). The only miss is lines 215–216
  (NIT 3). The rejection paths in `read_record`, `Header.read`, `_Ticks.check`, `_digest` and the c14n check each
  have a test.
- **Gate rows.** `read_log`, `Header`, `Header.read`, `read_record`, `read_document`, `read_recipe_documents` and
  `read_log_text` are "meets", and each has refusal tests in `_LOG`. The "no input" rows (`Header.document`,
  `.world`, `.environment`, `.first_tick`, `.config`, `encode_line`, `tick_line`, `TickBatch`, `Log`,
  `record_document`, `LogRecord.intent`) take only values that are already typed. `Recorder`/`Recorder.step` as
  "meets" is honest: what they take is host-built `LogRecord`s, held to the reader's own tick rule (`_Ticks`), and a
  non-`LogRecord` is a `TypeError`, which is a programming error. Every status is honest.
- **Codes.** `not_a_pid` (classed stage 1 shape and load) and `content_mismatch` (load) are appended at the end of
  the enum, and `test_refusals` pins them.

## Findings

### SHOULD-FIX 1: `src/simcore/host/intent_log.py::read_log`: many refusals don't name the line at fault

**Defect.** The docstring promises "a Refused naming the first line at fault". Three classes of refusal don't name
it:
- (a) `strict_json.decode`'s refusals from `_decoded`, every `bad_json`;
- (b) refusals raised inside `LogRecord.__post_init__`, from `read_record`'s field checks;
- (c) refusals raised by the action constructors (`Strike`, `Ignite`, `Imagine`, `primitives_from_data`).

`read_record` passes `what` only to `known_keys`, the version check, the kind check and the params mapping check.
The c14n refusal names `line {n}` without the log's `what`.

**Failure scenario (ran).** A bug report whose log has a bad record at line 9,000 gets refusals like these:
- `not JSON: Expecting value at character 0` (a blank line);
- `actor_id must be a whole number, got True`;
- `malformed spec: box.min_m must be within 1000 of 0 on every axis, got (1e+300, 0.0, 0.0)`;
- `observed_tick must be from 0 to -1, got 0`.

None of them says which line, so whoever triages the report can't find the fault. In the fuzz, 3,420 of the 4,350
refusals named a line and about 930 (21%) didn't. No test asserts that a refusal names its line, which is why the
promise drifted.

**Proposed fix (unverified).** Name `here` on every refusal raised while reading line *n*, keeping its code and
`field`, and add a test that each refusal class carries its line.

### SHOULD-FIX 2: `src/simcore/adapters/loaders.py::MAX_LOG_BYTES`, `src/simcore/host/intent_log.py::read_log`: the 64 MiB budget was never costed, and the whole text is split before line 1 is checked

**Defect.** `boundaries.md` §5.2 classes intent logs and bug reports as "the strictest gate … budget before
allocation". `MAX_LOG_BYTES = 64 MiB` bounds the bytes. But nothing derives it from, or measures it against, what a
budget-sized log costs to read, and `read_log` runs `text[:-1].split("\n")` over the whole text before it validates
line 1.

**Failure scenario (ran, `review_trust/bounds.py`, `linear.py`; Apple Silicon, Python 3.12):**

| 64 MiB input | Result | Read time | Peak RSS (before → after) |
|---|---|---|---|
| bare `"\n"` × 2^26 | refused `bad_json` at line 1 | 0.9 s | 184 → 684 MiB |
| header plus 454,176 published tick lines | accepted | 56 s | 273 → 352 MiB |
| header plus 323,377 records | accepted | 44 s | 235 → 424 MiB |
| header plus 183 `imagine` records of 4,096 primitives each (each line under 1 MiB) | accepted | 136 s | 236 → 321 MiB |

- **Newlines.** The list of 67 million empty strings is about eight times the budget, allocated before any check.
- **Ticks.** Reading cost is linear, about 110 µs a line (10k/20k/40k lines took 1.15/2.60/4.26 s). The profile puts
  most of it in the per-character surrogate scans: `digest._text` and `strict_json._check_value` together make
  about 2.4 million generator calls per 20k lines.
- **Imagine records.** The reader builds every primitive, up to `MAX_PRIMITIVES` = 4,096 per record, although stage
  2's budget is 32.

Nothing crashed and memory stays bounded. But a hostile 64 MiB file holds a reader for more than two minutes. When
step 7 gives the reader a shipped caller (a host loading a log or save at startup, say), that is a hang. There is no
known gap and no budget row recording these numbers.

**Proposed fix.** None from me: review finds, it doesn't design. The numbers above are the measurement a budget
would be derived from.

### NIT 1: `src/simcore/host/intent_log.py::_decoded`: "one form per document" doesn't hold for typed values

**Defect.** The docstring says "two logs that say the same thing are the same bytes". The check compares the line
with `canonical(decoded JSON)`, not with `canonical(record_document(read_record(...)))`. So a record written with
an int where the writer writes a float is accepted, and the typed constructor turns it into the same record.

**Failure scenario (ran, `review_trust/oneform.py`).** Replacing `"power_w":20000.0` with `"power_w":20000` in the
golden's line 2 is accepted, and the record re-encodes to different bytes (`False`). Two different files therefore
replay as the same session. That is harmless to digests, but the claim is false, and a hand-edited line does pass.

**Fix (unverified).** Compare the typed record's re-encoding with the line.

### NIT 2: `src/simcore/core/intents.py::LogRecord.__post_init__`: an `issued_tick` that is too small is blamed on `observed_tick`

**Defect and failure scenario (ran).** `issued_tick: 0` on a record for tick 1 is refused as
`observed_tick must be from 0 to -1, got 0`, so the message names the wrong field and an impossible range. The code
(`out_of_range`) is right.

### NIT 3: `src/simcore/host/intent_log.py::_decoded`: lines 215–216 are an unreachable, uncovered handler in a gate

**Defect.** The `except TypeError` guards against `canonical` refusing a decoded value. But `decode` has already
refused everything `canonical` refuses: non-finite floats, integers of 2^53 and up, lone surrogates, and non-string
keys. So the branch can't run. It is the gate module's only coverage miss, and it would hide a future mismatch
between the two rule sets as a `bad_shape` refusal rather than show it.

**Failure scenario.** None today. Coverage of the gate stays below the 100% aim for a branch no input reaches.

### NIT 4: `tests/test_intent_log.py`: no never-crash property test for a format held by strangers

**Defect.** CLAUDE.md asks for Hypothesis property tests of "validators that never crash on any input" (B9). The
log reader has unit refusal tests only. My fuzz found no crash. But nothing would catch a later change to a
constructor (`Strike`, a primitive schema) that lets a `TypeError` or `KeyError` escape `read_log`.

**Fix (unverified as a committed test).** `review_trust/fuzz.py` is a ready shape: golden-line mutations, accepted
13%, with batches 11%, so it measurably reaches past the header.

## Not findings (checked, rejected)

- **The reader accepts 4,096 primitives against a budget of 32.** This is consistent: the writer can log such a
  record too, and stage 2 refuses it with `over_budget` (ran). The cost side is in SHOULD-FIX 2.
- **`read_log(text)` has no size bound of its own.** Only `read_log_text` holds `MAX_LOG_BYTES`. Neither has a
  shipped caller yet (the author flags this), so it is moot until step 7 gives them one. Then the caller has to go
  through `read_log_text`.
- **`replay` raises an uncoded `ValueError`** for a simulation at the wrong tick, and propagates an unexpected
  exception class on a rolled-back tick. Both are the caller's or the engine's errors, not the log's input: a
  hostile log can make a rolled-back tick propagate only an exception the engine itself raises.
