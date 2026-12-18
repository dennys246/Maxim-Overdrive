# Delta review 1: phase6/specgen1c-node-gate, fold commit 7a29087 (against 69e2f54)

Reviewer: delta reviewer for fold 1. I read the tree of 7a29087 (export `review-chrome/delta1`), not the author's account.
Every plant was made in the export with `PYTHONDONTWRITEBYTECODE=1`, run with the worktree's `.venv` interpreter, and
restored (`cmp` against a saved original after each set). The worktree was only read. I opened nothing in the sealed
paths.

Totals: **1 BLOCKER, 1 SHOULD-FIX, 6 NIT** new. Fold table: **15 fixed, 4 open (one is a round-1 finding the table
leaves out), 2 deferred, 3 rejected**.

## Plants (what I broke, and whether a test went red)

Fake-Chrome suite `tests/test_chrome.py`: 33 passed at baseline, in 8 s.

| # | Plant in the export | Result |
|---|---|---|
| P1 | `Browser._read`: delete the `time.monotonic() > deadline` check before each message | **Survived.** 33/33 green. Rerun 3 more times with `-k stream`: green each time, in 4.9 s, 13.9 s and 2.2 s, against a 0.5 s deadline |
| P2 | `Browser._send`: replace the deadline `select` and its raise with `sel.select(None)` | Red as a hang: the deaf test never returned, and the `perl alarm 60` wrapper killed it (exit 142) |
| P2b | `__enter__`: drop `os.set_blocking(..., False)` (a blocking write) | Red as a hang, the same way |
| P3 | `_page_error`: the `Runtime.consoleAPICalled` branch made dead | Red: `test_a_tab_evaluates_reports_a_throw_and_keeps_what_the_page_threw` |
| P3b | `_page_error`: `{"error", "assert"}` narrowed to `{"error"}` | Red (same test) |
| P4 | `_page_error`: the `Log.entryAdded` branch made dead | Red (same test) |
| P5 | `FLAGS`: add `--allow-file-access-from-files` back | Red: `test_chrome_runs_sandboxed_on_its_pipe_with_no_port_and_no_cross_file_access` |
| P6 | `_read`: the `MAX_MESSAGE` check made dead | Red: `test_output_outside_the_protocol_is_refused[huge]` |
| P7 | `_await`: append errors to the first tab, whatever the session | Red: the evaluate test |
| P8 | `open`: drop `Log.enable` | Red: the evaluate test (the fake now gates events on enable) |
| I1 | `install_chrome.sh`: the digest check made `if false` | Red: `...refuses_a_download_that_isnt_the_pin[digest]` |
| I2 | installer: drop `rm -f "$local_zip"` on a bad digest | Red (same case) |
| I3 | installer: the version comparison made `true` | Red: `...[wrong version]` |
| I4 | installer: drop `rm "$local_zip"` after unzip | Red: both the install test and the wrong-version case |
| L1 | `labelpage.py`: `ignoreBOM: true` set to `false` (real Chrome, `-k label`, 8 tests) | **Survived**: 8 passed in 90 s |
| L2 | `labelpage.py`: the save's escape set `[\u0085\u2028\u2029]` narrowed to `[\u2028]` (real Chrome) | **Survived**: 8 passed in 54 s |
| S1 | `panelpage.py`: delete `radius = rowR` (real Chrome, `-k strip`) | Red: `test_the_panel_strip_draws_a_row_at_one_scale_through_the_caster` (the author's claim holds) |

I did not rerun the author's real-Chrome plants for `Runtime.enable`, for `xray = false`, or for the late-throw test.
The fake's P8 and the S1 rerun agree with the author's account.

## Fold table: statuses (set by me, from the tree)

| Finding (lenses) | Status | Evidence |
|---|---|---|
| Console and Chrome-logged errors never seen; late errors missed (A1, Exec 2) | **fixed** | `_page_error` has all three sources, `open` enables Log, every page test ends with `settled_errors() == []`. P3, P3b, P4 and P8 are red. Late-throw test in real Chrome not rerun by me |
| Strip's one scale per row untested (Exec 1, A2) | **fixed** | S1 red in real Chrome |
| Deadline only while idle; writes have none (Lanes S2, Trust N2, Exec N6) | **open** | The code is there, and the write half is guarded (P2 and P2b hang the deaf test). The read half isn't guarded: P1 survives 4 of 4 runs. See new finding D1 |
| 30 s deadline unmeasured (Exec 4, Lanes S1, Wire S1) | **fixed** | `TIMEOUT_S = 300.0` is derived from Lanes' measured 59.6 s panel load. Every wait looks it up when called (`_await`, `until`, `check_version`, `_send`, `__exit__`). Cost of a real hang: see D5 |
| `--allow-file-access-from-files` (Trust S1) | **fixed** | Removed. P5 is red. Every label and strip test I ran passes without it |
| Nothing holds sandbox and pipe flags (Trust S2) | **fixed** | The test exists, and P5 is red |
| Installer refusals untested (Trust S3) | **fixed** | I1–I4 all red. See D4 for the one case that can't fail |
| Chrome's stderr discarded (Exec 6, A7) | **fixed** | `chrome.stderr` is in the workdir, and the read path's closed-pipe error quotes it (the fake exit test). The write path doesn't: D3 |
| Stale text checks; the plan's "deferred" line (A2) | **open** | The plan's line is fixed. But retiring `test_the_pages_resume_keeps_its_guards` dropped two guards that no Chrome test holds (L1 and L2 survive). See D2 |
| Remote gate and the mini's install (A3, Wire S2, Lanes N2) | **fixed (author's, on the owner's ruling)** | CLAUDE.md now states the convention. I couldn't verify the ruling or the mini's install (the mini is off-limits to me). Wording: D8 |
| `pins()` drops a malformed line; a missing pin is a `KeyError` (A4) | **fixed** | Strict per-line parse, missing keys refused, and `main` reports `pins()` errors. Tested |
| Malformed pipe output and a hung `--version` aren't `ChromeError` (Trust N1, Exec N3) | **fixed** | `garbage`, `array` and `mute` fakes. One more path still escapes: D3 |
| Fake's other-session load can't test the session check (Exec N1) | **fixed** | P7 is red |
| Page tests never check the version (Trust N4, Exec N4) | **fixed** | The `binary` fixture calls `check_version` |
| Blank-strip check reads 160×160 (Exec N5) | **fixed** | `getImageData(0, 0, cv.width, cv.height)` |
| Save's download name unchecked (Wire N1) | **fixed** | `assert name == "labels.jsonl"` |
| O198 says `websockets` (A9, Wire N2) | **fixed** | The as-built sentence is added, and the decisions index is regenerated |
| Platform list in two places (A5); default path in four (A6), author proposes rejected | **A5 open; A6 rejected (accepted)** | A5: the stated reason isn't true. `test_the_chrome_installer_picks...` checks only the installer's `detect`, and `test_every_job...` checks only workflow text. Nothing ties the installer's platforms to `PLATFORM_BIN`: a third `case` arm in the installer turns no test red. A6: the extra mentions are documentation and an error hint, so rejection is acceptable |
| `chrome.py` mixes two concerns (A8), author proposes deferred | **deferred (accepted)** | 322 lines, confirmed. Trigger: a second module drives Chrome, or the file passes 450 lines |
| Installer not atomic or locked (Lanes N1), author proposes deferred | **deferred (accepted)** | Trigger as stated. Note that no check can observe "an install by more than one session at once". In practice the trigger is a gate or test that installs, which is checkable in review |
| Two test files load `chrome.py` by path (A10), author proposes rejected | **rejected (accepted)** | The repo's pattern. Each file matches its own `ChromeError` |
| Chrome takes ~10 s to exit (Exec N2), author proposes rejected | **rejected (accepted)** | It is a cost, not a defect. It stays bounded by `__exit__`'s wait |
| *(missing from the table)* A failed download leaves a partial zip (Trust N3) | **open** | Not folded and not listed. See D4 |

## New findings

### D1. BLOCKER: `tests/test_chrome.py::test_a_stream_of_events_cannot_hold_a_wait_past_its_deadline` passes with the guard it names deleted

**Evidence (P1).** I deleted the `if time.monotonic() > deadline: raise` in `scripts/chrome.py::Browser._read`. The
whole fake suite stayed green, and the `-k stream` test stayed green in all three further runs. It took 2.2 s to 13.9 s
against its 0.5 s deadline. The wait escapes another way. Past the deadline, `_chunk` calls `select(0)`, and that
returns empty whenever the reader has drained the pipe faster than the Python fake refills it. The test never asserts
when the refusal came, so a refusal that is many deadlines late still passes. This is exactly the defect Lanes S2
reported, only made nondeterministic. Lanes' original probe stayed blocked for more than 10 s.

**Failure scenario.** A later edit drops or moves the check, perhaps in the A8 split, and the gate stays green.
Then a page that logs in a tight loop makes Chrome write faster than the driver parses. That is the case Lanes S2
named, and it is also what happens when a large backlog is already in `_buffer`, because the `while b"\0" not in
self._buffer` loop never reaches `_chunk` then. The wait goes past its deadline with no bound, and nothing turns red.
CLAUDE.md says: "A test that cannot fail is a BLOCKER." This test is the only evidence for the fold's headline
deadline fix.

**Direction (unverified).** Make the stream deterministic, so the pipe is never empty at a `select(0)`. Assert the
elapsed time against the deadline. Or prove the check with a clock the test controls. The plant must then go red.

### D2. SHOULD-FIX: retiring `test_the_pages_resume_keeps_its_guards` left two of its guards unheld (`spikes/specgen1c/labelpage.py`, its loader's `TextDecoder` and `line`)

**Evidence (L1, L2, real Chrome, all 8 label-page tests).** `ignoreBOM: true` → `false`: 8 passed. Escape set
`[\u0085\u2028\u2029]` → `[\u2028]`: 8 passed. The deleted static test pinned both strings, and no Chrome test feeds
a BOM or a note holding U+0085 or U+2029. The fold table says "each guard runs in Chrome", and for these two that is
false. (The other strings it pinned are exercised: the header and per-row checks by the refusal cases, `\u2028` by the
save test.)

**Failure scenario.** A regression narrows the escape set. A note with U+2029 (paste from a PDF, say) is saved
unescaped. `specgen1b/strict.py::read_jsonl` splits on `str.splitlines()`, which breaks at U+2029 and U+0085, so the
owner's saved `labels.jsonl` is refused or misread at scoring. The gate stays green. Likewise a BOM-prefixed file is
accepted on load once `ignoreBOM` is dropped, against D1-N1's "strict decoding" rule.

**Direction (unverified).** Add a Chrome case per retired guard: a note with each separator, round-tripped through the
labels reader, and a BOM-prefixed file refused.

### D3. NIT: `scripts/chrome.py::Browser._send`: a Chrome that died between commands raises `BrokenPipeError`, not `ChromeError`, and no stderr

**Evidence (probe, scratch `d1probe/probe.py`).** I used the `exit` fake, slept 2 s inside the `with`, then `call`.
Result: `BrokenPipeError [Errno 32] Broken pipe`. The class docstring says a failed browser is a `ChromeError`, and the
fold quotes stderr only on the read path. This was pre-existing, but the fold rewrote `_send` and closed the sibling
paths (Trust N1, Exec N3) without this one.

**Failure scenario.** Chrome crashes mid-test on a CI runner. The log shows a bare `BrokenPipeError` traceback without
`chrome.stderr`'s tail, which is the diagnostic Exec 6 asked for.

### D4. NIT: Trust N3 (a partial zip left on a failed download) is missing from the fold table, and the new test's assertion for that case can't fail (`tests/test_chrome.py::_install`, `ci/install_chrome.sh`)

The `fetched=False` case asserts `not (dest / "<zip>").exists()`, "a refused zip is never left to unpack". But the
stand-in curl writes nothing before failing. The real installer still leaves a partial `$local_zip`, because `curl`
fails under `set -e` before any `rm`, and there is no `trap`. I found this by reading the code. The assertion states a
property the installer lacks, and the round-1 finding behind it is silently dropped from the table.

### D5. NIT: the deadline guards go "red" only as a hang, and a real hang costs about 10 minutes per test

P2 and P2b made the deaf test block until my external alarm killed it. The repo has no pytest-timeout, so a
regression there stalls the gate rather than failing it, and D1 is the same. Separately, `TIMEOUT_S = 300` also bounds
`__exit__`'s `Browser.close` write and its `proc.wait`. A hung Chrome holds each page test for up to 300 s in the call,
then 300 s more in the exit, before the kill. With about 16 browsers in the page module, a hang-class regression costs
the gate the better part of an hour across the workers. That is a cost the "hang detector" framing should state, not a
blocker.

### D6. NIT: `scripts/chrome.py::Browser._read`: a byte trickle with no NUL isn't bounded by the deadline

The inner `while b"\0" not in self._buffer` loop checks `MAX_MESSAGE` but not the deadline. `_chunk`'s `select(0)`
succeeds while bytes keep arriving, so a partial message dribbling in holds the wait until 64 MiB. The docstring
promises "refused past the deadline even while messages keep coming", and that holds per message, not per byte. Real
Chrome is unlikely to do this. I found it by reading the code.

### D7. NIT: an owner ruling recorded only in a review fold table

The ruling "yes, keep it on the mini" lives in `nodegate_round1_fold.md` (a review artifact) and is paraphrased in
CLAUDE.md. No decision record holds it. CLAUDE.md's "record the decision" rule wants it in O198 or its own record.

### D8. NIT: dates and wording

The fold table dates the owner's ruling 2026-12-18. The fold commit is dated 2026-12-17 22:30 local (-0700), so the
date looks like UTC while the repo's other dates are local. `ci/chrome.env`'s "2026-12-18" comes from 69e2f54 and has
the same issue. CLAUDE.md's "the remote gate keeps only `HOME`" is imprecise: `scripts/remote_gate.py`'s `env -i`
line passes `PATH`, `HOME`, `LANG` and `GODOT`. The point is that it doesn't pass `CHROME`.

## Notes

- I ran real Chrome only for L1, L2 and S1, with load around 5 to 25 at the time.
- I left nothing behind in the export: `scripts/chrome.py`, `ci/install_chrome.sh`, `spikes/specgen1c/labelpage.py`
  and `panelpage.py` are each byte-identical to their saved originals. The probe lives outside the export.
