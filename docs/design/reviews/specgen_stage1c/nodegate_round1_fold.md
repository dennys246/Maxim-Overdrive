# The pinned Chrome gate (O198), round 1: the folds (author's account; statuses are the delta reviewers')

Round 1 read 69e2f54 with five lenses: Executor, Architecture, Wire integrity, Trust boundary, and Concurrency and
lanes. Their reports are `nodegate_round1_*.md`. Totals: 0 BLOCKER, 14 SHOULD-FIX, 22 NIT, several of them the same
defect found by more than one lens. The fold is the commit after 69e2f54.

**Corrections of the author's own claims, first.**
- 69e2f54's commit message said each page test "goes red" when its guard is planted, and that `errors == []` held
  each page clean. Two guards couldn't fail. Deleting `radius = rowR` left both strip tests green (Exec 1). With
  `Runtime.enable` gone, every `errors == []` held vacuously, and the fake Chrome sent events whatever was enabled
  (Exec 2).
- The driver's docstring said "every wait has a deadline". The deadline was checked only while the pipe was idle,
  so a stream of events held a wait for ever (Lanes S2, proved with a fake). Writes had no deadline at all.
- `TIMEOUT_S = 30.0` was a guess, not a measurement (Exec 4, Lanes S1, Wire S1).
- O198 said Python would drive Chrome with `websockets`; the driver uses Chrome's pipe (Arch A9, Wire N2).

Before the review, the mini gate on 69e2f54 failed only on coverage: `__exit__`'s `if pipe is not None` was never
false (99.99% against the 100% floor).

| Finding (lenses) | What the fold does | Status |
|---|---|---|
| Console and Chrome-logged errors are never seen; late errors are missed (Arch A1, Exec 2) | `_page_error` counts a throw, `console.error`, `console.assert` and a `Log.entryAdded` error; `Log.enable` joins `Runtime.enable`. `Tab.settled_errors` reads after two more frames, and every page test uses it. The fake sends a domain's events only once it is enabled. Tests: `test_a_tab_evaluates_reports_a_throw_and_keeps_what_the_page_threw`, `test_a_page_s_late_throw_and_console_error_reach_its_errors` (real Chrome). Planted: no `Runtime.enable` and no `Log.enable`, both red | fixed (delta 1) |
| The strip's one scale per row is untested (Exec 1, Arch A2) | `test_the_panel_strip_draws_a_row_at_one_scale_through_the_caster`: one column at three times the size, every strip render recorded at the row's radius and never in x-ray. Planted: `radius = rowR` deleted, red; `xray = false` deleted, red | fixed (delta 1) |
| The deadline holds only while the pipe is idle; writes have none (Lanes S2, Trust N2, Exec N6) | `_read` refuses past the deadline before every message; a buffer over `MAX_MESSAGE` with no message end is refused; writes go through a non-blocking pipe and `select` against the deadline. Tests: a streaming fake, a deaf fake given more than a pipe holds | fixed (delta 2) |
| The 30 s deadline fails under load and was never measured (Exec 4, Lanes S1, Wire S1) | `TIMEOUT_S = 300.0`: five times the slowest measured load, 60 s (the panel page, this Mac at load 65 to 164 on 8 cores, Lanes). It is a hang detector, read when called, not a speed bar. CI's durations on the push measure the slowest runner | fixed (delta 1) |
| `--allow-file-access-from-files` lets a page read local files (Trust S1) | Removed; every page test passes without it (Trust's verified run, and this fold's) | fixed (delta 1) |
| Nothing holds the sandbox and pipe flags (Trust S2) | `test_chrome_runs_sandboxed_on_its_pipe_with_no_port_and_no_cross_file_access` | fixed (delta 1) |
| The installer's refusals are untested (Trust S3) | `_install` runs a copy of `ci/install_chrome.sh` with a stand-in curl and a zip built in the test: installed, wrong digest, wrong version, failed download | fixed (delta 1) |
| Chrome's stderr is discarded (Exec 6, Arch A7) | Written to `chrome.stderr` in the work directory; a closed pipe's refusal ends with it | fixed (delta 1) |
| Stale text checks and the plan's "deferred" line (Arch A2) | `test_the_pages_resume_keeps_its_guards` and the panel's "pinned as text" block removed; each guard runs in Chrome. `stage1c_plan.md` names O198 | fixed (delta 2) |
| The remote gate can't be pointed at Chrome; the mini's install is unstated (Arch A3, Wire S2, Lanes N2) | The owner ruled the mini keeps the pinned build at its default path ("yes, keep it on the mini", 2026-12-18); CLAUDE.md says the remote gate uses it. No `--chrome` flag: nothing needs one yet | fixed (author's, on the owner's ruling; delta 1) |
| `pins()` drops a malformed line and a missing pin is a `KeyError` (Arch A4) | Every line is a pin, a comment or blank, and the driver's pins must all be there, or `ChromeError`; `main` reports it | fixed (delta 1) |
| Malformed pipe output isn't a `ChromeError`; a hung `--version` is `TimeoutExpired` (Trust N1, Exec N3) | Both are `ChromeError`s; tested | fixed (delta 1) |
| The fake's other-session load event can't test the session check (Exec N1) | The fake now sends it after the navigate reply and before this tab's events; the test reads `errors` right after `open`. Planted: the session check dropped, red | fixed (delta 1) |
| The page tests never check the version (Trust N4, Exec N4) | The `binary` fixture runs `check_version` | fixed (delta 1) |
| The blank-strip check reads 160×160 of a larger canvas (Exec N5) | It reads the canvas's own size | fixed (delta 1) |
| The save's download name is unchecked (Wire N1) | The save test asserts `labels.jsonl` | fixed (delta 1) |
| O198 says `websockets` (Arch A9, Wire N2) | O198 adds the as-built sentence: DevTools over the pipe | fixed (delta 1) |
| Platform list in two places; default path in four (Arch A5, A6) | Not folded: the installer is shell and the driver Python; each names what it must, and `test_every_job...`/`test_the_chrome_installer_picks...` hold both to the same two platforms | A5 fixed (delta 2); A6 rejected (delta 1) |
| `chrome.py` mixes the version check and the driver (Arch A8) | 322 lines after the fold, under every size limit; a split waits for a second driver user | deferred (delta 1; trigger: a second module drives Chrome, or the file passes 450 lines) |
| The installer isn't atomic or locked in the shared cache (Lanes N1) | Not folded: one install per machine, by hand or by CI into its own temp dir | deferred (delta 1; trigger: an install run by more than one session at once) |
| Two test files load `chrome.py` by path (Arch A10) | Not folded: the repo's pattern for scripts | rejected (delta 1) |
| Chrome often takes about 10 s to exit after `Browser.close` (Exec N2) | Not folded: within the exit's deadline; measured, not a defect | rejected (delta 1) |

## Fold 2 (after delta 1, `nodegate_delta1.md`)

Delta 1 read 7a29087: 1 BLOCKER, 1 SHOULD-FIX, 6 NIT new, and Trust N3 missing from the table above.

**Correction of the author's own claim, first.** Fold 1 said the streaming fake proved the read deadline and that
every retired text check now runs in Chrome. Both were false: with the deadline check deleted the stream test stayed
green four runs in four (D1), and the BOM and two of the three line-separator escapes had no Chrome test (D2).

| Finding | What the fold does | Status |
|---|---|---|
| The read deadline's test can't fail (D1, BLOCKER) | `_read` checks the deadline before every chunk, not only every message. The fakes `stream` (events) and `trickle` (bytes with no message end) reply to the first command and then never stop sending, so the pipe is never idle; the test's second call has a 0.5 s deadline and must be refused "though it kept sending". Planted: the check deleted, both red | fixed (delta 2) |
| Two retired guards unheld (D2) | The label note holds U+2028, U+2029 and U+0085; the save test asserts none is raw and each is escaped. A BOM-prefixed file is a refusal case. Planted: the escape set narrowed to `[\u2028]`, red; `ignoreBOM: false`, red | fixed (delta 2) |
| A Chrome that died between commands raises `BrokenPipeError` (D3) | `_send` turns it into `ChromeError` with the exit code and stderr's tail. Test: the `once` fake exits after one reply | fixed (delta 2) |
| Trust N3: a failed download leaves a partial zip; its assertion can't fail (D4) | The installer removes the zip when curl fails; the stand-in curl now writes a partial file before failing | fixed (delta 2) |
| A hang-class regression costs about ten minutes per test; no pytest-timeout (D5) | Not folded: pytest-timeout is a lock change (B66), and the deadlines it would back up are the driver's own, proved red, the write deadline only as a hang (delta 2, N4). The cost is stated in `TIMEOUT_S`'s comment | deferred (delta 2; trigger: a gate or CI run stalls on a Chrome hang) |
| A byte trickle isn't bounded by the deadline (D6) | Fixed with D1: the deadline is checked per chunk; the `trickle` fake | fixed (delta 2) |
| The mini ruling lives only in a fold table (D7) | O198 records it | fixed (delta 2) |
| Dates and wording (D8) | O198 and `ci/chrome.env` say UTC; CLAUDE.md names what the remote gate passes | fixed (delta 2) |
| Platforms named twice (A5) | `test_the_installer_and_the_driver_know_the_same_platform_builds` ties the installer's `case` arms to `PLATFORM_BIN` | fixed (delta 2) |

## Fold 3 (after delta 2, `nodegate_delta2.md`)

Delta 2 read 03523f3: 0 BLOCKER, 0 SHOULD-FIX, 4 NIT new; every earlier finding fixed, deferred or rejected.

| Finding | What the fold does | Status |
|---|---|---|
| The keeps-sending test can fail on correct code if the fake pauses as the deadline passes (N1) | The deadline passes on a clock the test moves, the moment the wait has read a chunk, so which check fires no longer depends on the fake's timing; no wall clock. Ten parallel runs green. Planted: the check deleted, both red three runs in three (delta 3 could not reproduce that: the trickle hung 2 runs in 6; see F1) | fixed (delta 3) |
| The platform tie sees only one-line arms and lists the platforms a third time (N2) | Each arm of the platform case, however laid out, must name exactly one driver build, and together they are `PLATFORM_BIN`'s; no literal. Planted: a third arm on two lines, red; an arm naming two builds, red; a two-line arm alone, green | fixed (delta 3) |
| O198's dates are mixed (N3) | Every date in O198 says UTC | fixed (delta 3) |
| D5's row says every deadline is proved red (N4) | The row says the write deadline goes red only as a hang | fixed (delta 3) |

## Fold 4 (after delta 3, `nodegate_delta3.md`)

Delta 3 read fdc25e6: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT new; fold 3's four rows fixed.

**Correction of the author's own claim, first.** Fold 3's row said the deleted-check plant went red three runs in
three. Delta 3 saw the trickle case hang 2 runs in 6, its memory past 5 GB in 33 s: with the check gone, a wait past
a moved clock could read for ever. Red in every run of the author's was luck, not a property of the test.

| Finding | What the fold does | Status |
|---|---|---|
| A broken deadline hangs the keeps-sending test and grows its memory (F1, SHOULD-FIX) | The test's size cap is 1 MiB, and its chunk wrapper fails once the wait has read 1000 chunks past the deadline. Correct code green 5 runs in 5. Planted: the check deleted, both cases red 8 runs in 8; the per-message shape, the trickle red 8 in 8 and the stream green; no hang, no fake left running | fixed (delta 4) |
| A first arm the platform parse can't read is skipped (F2) | Nothing may stand between `case "$platform" in` and the first arm the parse reads. Planted: a quoted `"macos-x86_64")` first arm (valid shell), red | fixed (delta 4) |
| O198 extends a ruling about the mini's build to the Linux pin (F3) | O198 records the acceptance for the macOS build only and says no ruling covers the Linux pin, which only CI installs | fixed (delta 4) |

## Fold 5 (after delta 4, `nodegate_delta4.md`)

Delta 4 read 3db3f1b: 0 BLOCKER, 0 SHOULD-FIX, 2 NIT new in the fold, and a SHOULD-FIX that predates it (P0).

| Finding | What the fold does | Status |
|---|---|---|
| The exit code is read before the process has ended, so a refusal says "exit None" and its test fails about 1 run in 18 (P0) | `_exit_code` waits for the process, as long as any other wait, and says `None` only if it outlives that. Red first: a fake whose pipe ends a second before it exits failed three runs in three. Tests: that fake, and one that never exits. Planted: `poll()` back, red; no timeout handler, red. 21 of 22 whole-file runs under `-n 6` green at load 88 to 174; the other had 3 failures at load 125, not captured (delta 5: O1) | fixed (delta 5) |
| Arms after a stray `*)` are skipped (N1) | The block is cut at a line-anchored fallback arm. Planted: a `macos-*)` glob arm, red; a comment holding `*)` before a third arm, red | fixed (delta 5) |
| The Linux pin has no ruling and nothing tracks it (N2) | Asked the owner before the push; O198 records the ruling ("yes, accept the Linux pin too") | open (delta 5: no ruling recorded yet; author's: ruled since) |

Fold 5's gate failed on coverage only (99.98%): `_exit_code` kept a guard no caller can reach. 407d183 makes
`_started()` hand over the process with its pipes, so the guard is gone; no test was added to reach a dead line.

## Fold 6 (after delta 5, `nodegate_delta5.md`)

Delta 5 read c38523e and 407d183: 0 BLOCKER, 0 SHOULD-FIX, 1 NIT new in the fold, and O1, a SHOULD-FIX from round 1's
fold, captured in its addendum.

| Finding | What the fold does | Status |
|---|---|---|
| The refusal-case test's 5 s call deadline can pass before a slow-starting fake has spoken: "Chrome sent no reply before the deadline", 3 runs in 31 under coverage at load about 100 (O1, SHOULD-FIX) | The call's deadline is 60 s, so the fake's output, not the wait, ends it. Planted: a fake that waits 6 s before starting, red at 5 s (3 of 3) and green at 60 s (3 of 3), the reviewer's run and the author's. Ten runs of the file under coverage with `-n 6` green, at load 20 to 60 | open |
| Refusal waits stack: up to 2 or 3 times `TIMEOUT_S` on a path where Chrome already failed (N3, NIT) | Not folded | deferred (delta 5; trigger: the next change to `Browser.__exit__` or `_exit_code`, or the first gate or CI log with an "exit None" refusal) |
| The page tests can't start Chrome on ubuntu-26.04: AppArmor's user-namespace restriction stops its sandbox, exit -5 (CI on #174's first push, 20 page tests per Ubuntu job; the mini, macOS, never sees it) | `ci/chrome_apparmor.sh` loads an AppArmor profile that grants `userns` to the pinned binary only, as Chromium's AppArmor document advises, where the restriction is on, and does nothing elsewhere; the test, drift and nightly jobs run it after installing Chrome. Not the machine-wide sysctl and not `--no-sandbox`. Tests: the profile's text, the load, the no-op and each refusal, with stand-in `sudo` and `apparmor_parser`; the workflow order. Planted: no `userns`, the sysctl ignored, the quote and absolute-path checks gone, drift's step gone, each red. Only CI's Ubuntu jobs can prove it loads | open |
