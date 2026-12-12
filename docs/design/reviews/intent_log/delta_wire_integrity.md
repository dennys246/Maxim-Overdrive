# Delta round, Wire integrity

Diff: `bfe5365..3299cc1` on `phase1/intent-log`. Read: the fold diff, `host/recorder.py`, `host/intent_log.py`,
`host/environment.py`, `adapters/loaders.py` (diff), `.gitattributes`, sim_core §14, boundaries §6.2–§6.3 (diff),
the three line goldens, `alley.log`, `schemas.txt`, O152 and the README's "Round 1's fold". Ran
`tests/test_intent_log.py tests/test_replay.py tests/test_formats.py tests/test_inputs.py`: 1864 passed. Probes ran
from a scratch script against the worktree's code (`PYTHONDONTWRITEBYTECODE=1`); nothing in the worktree was changed.

No BLOCKER, no SHOULD-FIX. Three new NITs.

## Round-1 statuses

| Finding | Status | What I read or ran |
|---|---|---|
| S1 (writer logs records its reader refuses) | **fixed** | `recorder._line` encodes each record, refuses it past `MAX_LINE_BYTES`, then decodes it with the reader's decoder and `read_record` and compares. Probe: an `Imagine` of 4,097 boxes through `Recorder.step` is refused `over_budget` with 1 line written and `sim.tick == 1` (round 1: 3 lines written, then the log was unreadable). Records built from ints (`Strike(500000, 0.2, (11, 2, 1))`, `Ignite(20000, 1)`) are written as floats and read back. The writer's check doesn't repeat the reader's one-form check (`_record`), but it doesn't need to: the writer's line is `encode_line(record_document(r))`, and anything `==` to `r` encodes to the same bytes (I checked `-0.0`, which c14n writes as `0.0` on both sides). |
| S2 (a crash's tick line fails its reader) | **fixed** | `raised_name` maps everything outside 0x21–0x7E, and `:`, to `_`, cuts the name to 64 characters and turns an empty name into `_`; `test_an_exceptions_class_is_named_as_a_wire_name_its_reader_takes` reads back a 64-character name. The reader accepts a name made of 64 `\` (probe). For the byte budget see new NIT D1. |
| S3 (goldens not byte for byte, `.gitattributes`) | **fixed** | `.gitattributes` now has `tests/fixtures/formats/** text eol=lf` and `tests/fixtures/replay/** text eol=lf`, so even an `autocrlf` checkout keeps LF. `git ls-files --eol` shows all 15 files as `i/lf w/lf attr/text`. Both replay golden tests read through `read_log_text`. What's left is D3. |
| S4 (a long session's log fails the file gate) | **fixed** | `Recorder.step` counts the header and every line it writes, and refuses a tick before logging or stepping it when its record lines plus `_TICK_LINE_BYTES` would pass `MAX_LOG_BYTES` (`test_a_tick_that_could_take_the_log_past_its_budget_is_refused_before_anything_happens`). sim_core §14 states both budgets. The writer's check is `>` and the file gate's (`_text_of`) is `len > budget`, so they agree at exactly 64 MiB. Exactness: D1. What happens after the budget: D2. |
| N1 (a torn last line refuses the whole log) | **deferred**, trigger replaced: **step 7** | The author proposes step 9. Torn lines come with the first file sink and the first crashed live session, and that is step 7's host. Step 9 is only when a save first resumes from such a log. The deferral exists only in the review README. Neither the step 7 nor the step 9 checklist mentions it, so nothing a step-7 session reads will bring it up. It should be carried into `docs/plans/checklists.md`. |
| N2 (`-0.0` reads back as `0.0`) | **deferred**, trigger confirmed: step 7 (client positions first reach a record) | Same caveat as N1: it is recorded only in the README, not in a checklist. |
| N3 (empty `PYTHONHASHSEED`, empty machine) | **fixed** | `capture`: `os.environ.get("PYTHONHASHSEED") or None`, `platform.machine() or "unknown"`, and `_os()` falls back to `unknown` for each part. Left over: `_blas()` (`f"{name} {version}"`) still has no bound of 64 characters, so a long BLAS build string would make `header_of` refuse. Today's strings are 18 to 27 characters. A NIT, trigger step 7. |
| N4 (`protocol`, `engine` versions unchecked by the header reader) | **half fixed, half open** | `engine` has left the header (`schemas.txt`, both goldens). `protocol` has not: `Header.read` still accepts `protocol: 99` (probe on the committed header golden). Replay refuses it as a content mismatch, but a reader that only reads headers doesn't. The README calls this "half" and gives no reason or trigger for the other half, so it stays **open** (NIT) until one is given or `Header.read` checks `protocol` the way it checks `vocabulary`. |
| N5 (documents vs code) | **fixed** | sim_core §14 now gives the tick line as `{kind: tick_digest, tick, status, digest, raised}`, the digest as 64 lowercase hex and `raised` as a wire name, all matching `_TICK`/`_digest`/`raised_name`. boundaries §6.2 says `apply_us` is "below `tick_us`" (matches `TickRule.check`) and that the audit field is "absent from v0" (matches `read_record`'s key set). UTF-8 on disk is still the sink's job, but the recorder now counts budgets as UTF-8 bytes (`len(line.encode())`), so a step-7 file sink must write UTF-8 or the count is wrong. It belongs with D2's checklist item. |

## Goldens

- `alley.log` and `tests/fixtures/replay/` don't exist on `origin/main` (`git log origin/main -- tests/fixtures/replay`
  is empty), so regenerating it on the branch rewrites no shipped v0 fixture. The new header drops `engine` and adds
  `environment.os` (`Linux-glibc-2.39`, `x86_64`, scipy-openblas), which agrees with
  `test_the_golden_is_the_scripted_session_recorded_on_linux` and with O152 (4).
- Only the header line and tick 3's digest changed against the arm64 recording, while ticks 4 to 14 are byte-equal.
  That fits a per-tick transient (tick 3's strike load) differing in its last bits and then being cleared. It
  belongs to the Determinism lens; noted only because it shows the golden's digests aren't independent per tick.
- `intent_log_header.json` and `schemas.txt` match `HEADER` after the change (`engine` removed, `os` added), and the
  golden and format tests pass. The line goldens weren't on main either.

## New findings

### D1 (NIT). `src/simcore/host/recorder.py::_TICK_LINE_BYTES`: the tick line's bound misses c14n escapes

`_TICK_LINE_BYTES` is computed with `raised = "x" * 64`, which gives 160 bytes. `raised_name` allows `"` and `\`
(both are in 0x21–0x7E), and c14n writes each of them as two bytes. Probe: an exception whose `__name__` is 64
backslashes produces a tick line of **224 bytes**, 64 more than the bound, and the reader accepts that line. So a log
the writer let up to exactly `MAX_LOG_BYTES` can end 64 bytes over the budget, and `read_log_text` then refuses all
of it (`over_budget`). That is the case S4 was meant to close, on the crash path S2 was meant to protect. Reaching
it takes a class name containing `"` or `\`, which only `type()` or an assignment to `__name__` can make, and a log
within 64 bytes of its cap, so it is a NIT. Either `raised_name` also maps `"` and `\`, or the bound is computed from
the longest encoding (`"\\" * 64`). Unverified.

### D2 (NIT, trigger step 7). `src/simcore/host/recorder.py::Recorder.step`: past the budget, a host can't step its world until step 9

From the fold on, `Recorder` is the only way the host steps its world (the Step 7 checklist item), and at the budget
it refuses every tick with "open the next segment". Opening a segment from a checkpoint is step 9 in both the
docstring and the checklist. So a step-7 host stops dead when a session reaches its budget: about 13 h idle at T3,
or about 5.4 h with ten agents acting once a second (round 1's numbers, which still hold: a tick line is 143 bytes,
and the header is a few bytes shorter without `engine`). That is better than round 1's unreadable log, but no
document states what happens to a step-7 session in that case. No known gap, and no step-7 checklist test. Trigger:
step 7. Either record it in the Step 7 checklist item, or give step 7 a segment rule.

### D3 (NIT). `tests/test_intent_log.py::test_each_golden_line_is_what_the_writer_writes_and_reads_back` and `.gitattributes`

- The line golden test still reads with `Path.read_text()` (universal newlines) and parses with `json.loads`, not
  the format's strict decoder, so it isn't "read as a host reads it" the way the replay golden tests now are. The
  `eol=lf` attribute closes the checkout case, so this is test hygiene only.
- `text eol=lf` doesn't mean "no conversion", although the new comment says the goldens' line endings must not be
  converted. It normalises CRLF to LF when a file is added. A future CRLF fixture committed on purpose under
  `tests/fixtures/formats/**` or `tests/fixtures/replay/**` (a refusal case, say) would be committed as LF without a
  word, and its test would then test something else. The wire fixtures use `-text` for this reason. None exists
  today (all 15 files are `i/lf`).

## Caller on the shipped path

`Recorder`, `raised_name`, the budgets and `header_of` still have no shipped caller (the author's flag, unchanged).
The fold adds a Step 7 checklist item that names `Simulation.from_documents` and `Recorder` as the host's only
stepping path. That makes the trigger concrete, but every fix above is measured in tests and probes, not on a shipped
path. The step-7 host is where they become fixes in the "ships with a caller" sense, and D1, D2 and the deferred
N1/N2 should be listed in its checklist item.
