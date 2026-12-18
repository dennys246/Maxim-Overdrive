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
| Console and Chrome-logged errors are never seen; late errors are missed (Arch A1, Exec 2) | `_page_error` counts a throw, `console.error`, `console.assert` and a `Log.entryAdded` error; `Log.enable` joins `Runtime.enable`. `Tab.settled_errors` reads after two more frames, and every page test uses it. The fake sends a domain's events only once it is enabled. Tests: `test_a_tab_evaluates_reports_a_throw_and_keeps_what_the_page_threw`, `test_a_page_s_late_throw_and_console_error_reach_its_errors` (real Chrome). Planted: no `Runtime.enable` and no `Log.enable`, both red | open |
| The strip's one scale per row is untested (Exec 1, Arch A2) | `test_the_panel_strip_draws_a_row_at_one_scale_through_the_caster`: one column at three times the size, every strip render recorded at the row's radius and never in x-ray. Planted: `radius = rowR` deleted, red; `xray = false` deleted, red | open |
| The deadline holds only while the pipe is idle; writes have none (Lanes S2, Trust N2, Exec N6) | `_read` refuses past the deadline before every message; a buffer over `MAX_MESSAGE` with no message end is refused; writes go through a non-blocking pipe and `select` against the deadline. Tests: a streaming fake, a deaf fake given more than a pipe holds | open |
| The 30 s deadline fails under load and was never measured (Exec 4, Lanes S1, Wire S1) | `TIMEOUT_S = 300.0`: five times the slowest measured load, 60 s (the panel page, this Mac at load 65 to 164 on 8 cores, Lanes). It is a hang detector, read when called, not a speed bar. CI's durations on the push measure the slowest runner | open |
| `--allow-file-access-from-files` lets a page read local files (Trust S1) | Removed; every page test passes without it (Trust's verified run, and this fold's) | open |
| Nothing holds the sandbox and pipe flags (Trust S2) | `test_chrome_runs_sandboxed_on_its_pipe_with_no_port_and_no_cross_file_access` | open |
| The installer's refusals are untested (Trust S3) | `_install` runs a copy of `ci/install_chrome.sh` with a stand-in curl and a zip built in the test: installed, wrong digest, wrong version, failed download | open |
| Chrome's stderr is discarded (Exec 6, Arch A7) | Written to `chrome.stderr` in the work directory; a closed pipe's refusal ends with it | open |
| Stale text checks and the plan's "deferred" line (Arch A2) | `test_the_pages_resume_keeps_its_guards` and the panel's "pinned as text" block removed; each guard runs in Chrome. `stage1c_plan.md` names O198 | open |
| The remote gate can't be pointed at Chrome; the mini's install is unstated (Arch A3, Wire S2, Lanes N2) | The owner ruled the mini keeps the pinned build at its default path ("yes, keep it on the mini", 2026-12-18); CLAUDE.md says the remote gate uses it. No `--chrome` flag: nothing needs one yet | open |
| `pins()` drops a malformed line and a missing pin is a `KeyError` (Arch A4) | Every line is a pin, a comment or blank, and the driver's pins must all be there, or `ChromeError`; `main` reports it | open |
| Malformed pipe output isn't a `ChromeError`; a hung `--version` is `TimeoutExpired` (Trust N1, Exec N3) | Both are `ChromeError`s; tested | open |
| The fake's other-session load event can't test the session check (Exec N1) | The fake now sends it after the navigate reply and before this tab's events; the test reads `errors` right after `open`. Planted: the session check dropped, red | open |
| The page tests never check the version (Trust N4, Exec N4) | The `binary` fixture runs `check_version` | open |
| The blank-strip check reads 160×160 of a larger canvas (Exec N5) | It reads the canvas's own size | open |
| The save's download name is unchecked (Wire N1) | The save test asserts `labels.jsonl` | open |
| O198 says `websockets` (Arch A9, Wire N2) | O198 adds the as-built sentence: DevTools over the pipe | open |
| Platform list in two places; default path in four (Arch A5, A6) | Not folded: the installer is shell and the driver Python; each names what it must, and `test_every_job...`/`test_the_chrome_installer_picks...` hold both to the same two platforms | author proposes rejected |
| `chrome.py` mixes the version check and the driver (Arch A8) | 322 lines after the fold, under every size limit; a split waits for a second driver user | author proposes deferred (trigger: a second module drives Chrome, or the file passes 450 lines) |
| The installer isn't atomic or locked in the shared cache (Lanes N1) | Not folded: one install per machine, by hand or by CI into its own temp dir | author proposes deferred (trigger: an install run by more than one session at once, e.g. a gate that installs) |
| Two test files load `chrome.py` by path (Arch A10) | Not folded: the repo's pattern for scripts | author proposes rejected |
| Chrome often takes about 10 s to exit after `Browser.close` (Exec N2) | Not folded: within the exit's deadline; measured, not a defect | author proposes rejected |
