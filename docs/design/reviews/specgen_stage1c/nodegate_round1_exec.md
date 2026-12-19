# Executor review: phase6/specgen1c-node-gate at 69e2f54 (base a961fda)

Lens: Executor. Export: `review-chrome/exec` (restored to 69e2f54 byte for byte after the plants; checked with
`git show 69e2f54:<f> | diff`). Probes live in `review-chrome/exec-probe/` and `review-chrome/mut/`.

**Environment caveat, read first.** This Mac's load average was 80 to 180 for the whole review (other reviewers'
Chromes and suites). Every timing below was measured under that load, so it overstates what an idle machine or the
mini sees. The correctness results (which plants go red) don't depend on it.

**Disclosure.** One of my greps (`grep -rln three ../spikes/specgen1b/ ...`) listed the file name
`spikes/specgen1b/labels/test/label.html` in its output. I did not open, read or grep its contents, and I excluded the
path after that. Only the name was printed.

## What I ran

- `tests/test_chrome.py`: 19 passed (9 to 16 s).
- The page tests with the shipped `TIMEOUT_S = 30.0`, `-n 4`: **6 failed, 5 errors**, every one of them
  `ChromeError: Chrome sent no reply before the deadline`, from `Browser.open` → `_await_event("Page.loadEventFired")`.
  Run alone (`-k saves_lines`, no xdist), the same failure: 30.13 s in the call, then 15.7 s in teardown.
- The same page tests with `TIMEOUT_S` raised to 300 in the export, serially: **11 passed in 1,433 s**. The longest
  steps were 360 s (one setup, several calls), 161 s (a teardown) and 139 s (a call).
- The real Chrome over the pipe (`exec-probe/probe.py`): message order for `open` is navigate reply (id 5) → commit →
  `domContentEventFired` → `loadEventFired`, so the load event can't arrive before the navigate reply and get eaten by
  `call`. The about:blank target sends no `loadEventFired` after `Page.enable`. `Tab.until("false", 1.0)` rejects at
  1.01 s with "timed out"; rAF runs in two tabs at once (30 frames in about 0.5 s each); a navigation during an
  `evaluate` becomes a `ChromeError` ("Inspected target navigated or closed"). No orphan Chrome processes after my
  runs. Chrome writes only under the workdir (`home/`, `tmp/`, `profile/`); nothing new appeared under
  `~/Library/Application Support/Google` or `~/Library/Caches`.

## Plants

| # | Plant | Result | Guard holds? |
|---|---|---|---|
| U2 | `_await_event` drops the `sessionId == session` check | 19 passed | **No** (finding 3) |
| U6 | `_read` drops `errors.append` | red (fake test) | yes |
| U7 | `open` drops `Runtime.enable` | 19 passed; real Chrome then reports `errors == []` for a page that throws three times | **No** (finding 2) |
| U8 | `child_env` passes all of `os.environ` | red | yes |
| U9 | no `--user-data-dir` | 19 passed | harmless: HOME is per workdir, so the profile is still per browser |
| P1 | label page `line()` stops escaping U+2028/2029 | red (reader refuses, `"\\u2028" in text` fails) | yes |
| P2 | panel `drawStrip` drops `radius = rowR` (each column at its own scale) | **both strip tests pass** | **No** (finding 1) |
| P3 | panel `drawStrip` drops `xray = xr` | red (`[False, True, True, True]`) | yes |

## Findings

### 1. SHOULD-FIX: the strip's one scale is claimed but not guarded
`spikes/specgen1c/tests/test_specgen1c_pages_chrome.py::test_the_panel_strip_draws_each_column_at_the_viewers_own_radius`
(and `panelpage.py::_STRIP_JS` `drawStrip`). The module docstring says the panel page "draws every column of a row at
one scale". The test checks two other things: `primR(it)` agrees with `loadItem`'s radius for every item, and no column
is blank. Plant P2 deletes `radius = rowR;`, so every column renders at its own item's radius and sizes stop being
comparable across the row, which is what the strip is for. Both strip tests stay green (2 passed, 81 s). Failure
scenario: a refactor of `drawStrip` or `loadItem` that resets `radius` after the assignment (or reorders the two)
ships a strip where a 2 m object and a 0.1 m object look the same size, and the gate passes. A test that can fail:
read the radius or camera extent the strip actually rendered each column with (for example, wrap `orthoFor` to record
`radius` on each call during `drawStrip(stripRow)`) and assert it is `rowR` for every column. Unverified.

### 2. SHOULD-FIX: nothing guards that page exceptions reach `tab.errors` on the real browser
`scripts/chrome.py::Browser.open` (the `Runtime.enable` call) and every `assert tab.errors == []` in the page tests.
`Runtime.exceptionThrown` is sent only after `Runtime.enable`. Plant U7 removes `Runtime.enable` from `open`:
`tests/test_chrome.py` stays 19/19 green, because the fake Chrome sends `exceptionThrown` regardless. Against the
pinned Chrome (`exec-probe/errs.py`, a page that throws on load, rejects a promise and throws in a timer), the shipped
code records all three errors and the planted code records `[]`. So seven `tab.errors == []` assertions in the page
tests can go vacuous without any test turning red. A related gap with the same consequence: an exception from a later
frame or timer that lands after the last reply Python read is never seen, because errors are recorded only while
Python reads the pipe. Fix direction: one page test that loads a page which throws and asserts the throw reaches
`tab.errors`, and drain pending events (or evaluate a short await) before asserting `errors == []`. Unverified.

### 3. NIT: the fake's "another session's load event" can't test the session check
`tests/test_chrome.py::test_a_tab_evaluates_reports_a_throw_and_keeps_what_the_page_threw` and `_FAKE`. The comment
says "another session's load event was passed over", but the fake sends that event *before* the `Page.navigate`
reply, so `call()` discards it while waiting for the id, and `_await_event` never sees it. Plant U2 (drop the
`sessionId == session` test) passes 19/19. Moving the foreign `loadEventFired` after the reply in the fake would make
it bite. Unverified.

### 4. SHOULD-FIX: the 30 s per-step deadline fails the page tests when the CPU is contended, and the gate contends it
`scripts/chrome.py::TIMEOUT_S`, as the page tests use it under `prepush.sh`'s `pytest -n auto`. Measured here: with
30 s, 11 of 11 page tests failed (deadline on the label page's load event, which parses an inlined three.min.js and
starts WebGL on SwiftShader); with 300 s, all 11 passed. That is the deadline working as designed, and this Mac was
oversubscribed by other sessions, far past what the gate does to itself. But the gate also runs these tests next to
the whole suite on every core, and the margin was never measured: the brief's "~40 s with `-n 4`" is the figure to
compare, and I couldn't measure the uncontended case on this machine. Failure scenario: a gate on a loaded mini or a
slow macOS runner goes red with "Chrome sent no reply before the deadline", which reads like a Chrome or page bug.
Fix direction: measure the slowest `open` and `until` on the mini under the full gate, then set the deadline from
that, or put the page tests in an `xdist_group`. Unverified.

### 5. NIT: Chrome often takes about 10 s to exit after `Browser.close`
`scripts/chrome.py::Browser.__exit__`. Measured with `exec-probe/exit.py`/`exit2.py`: teardown takes either about 1 s
or about 10.0 to 10.3 s (6 of 9 runs were about 10 s), whether Python sends `Browser.close`, closes stdin, does both,
or drops SwiftShader for `--disable-gpu`. The step at a near-constant 10 s looks like a shutdown timeout inside Chrome,
not load. The page tests start about 16 browsers (the `saved` fixture and the `fresh` profile add one each), so this is
up to about 160 s of teardown spread across the workers. No fix verified. Worth knowing before tuning finding 4.

### 6. SHOULD-FIX: Chrome's stderr is thrown away, so a CI start failure can't be diagnosed
`scripts/chrome.py::Browser.__enter__` (`stderr=subprocess.DEVNULL`). When Chrome dies at start, the only report is
`Chrome closed its DevTools pipe (exit N)`. The likeliest first-run failure on `ubuntu-26.04` is Chrome refusing to
start without a usable sandbox (no `--no-sandbox`, by design here, and newer Ubuntu restricts unprivileged user
namespaces through AppArmor), or a missing shared library. Both say why on stderr only. I couldn't check whether CI
has run this commit (no network). Fix direction: send stderr to a file in the workdir and quote its tail in the
`ChromeError`. Unverified. If CI hasn't run green on Linux yet, that run decides whether the sandbox is a problem.

### 7. NIT: two failure paths escape as something other than `ChromeError`
`scripts/chrome.py::check_version`: a binary that hangs on `--version` raises `subprocess.TimeoutExpired`, which
`main` doesn't catch, so the gate prints a traceback instead of `chrome: refused: ...`.
`scripts/chrome.py::Browser._read`: a frame that isn't JSON raises `json.JSONDecodeError`, which the class docstring
("broke the protocol") says is a `ChromeError`. Neither path has a test. Found by reading; no plant run.

### 8. NIT: the page tests run whatever `$CHROME` names
`spikes/specgen1c/tests/test_specgen1c_pages_chrome.py::binary` calls `find` but never `check_version`. Under the gate
that's fine, because `scripts/chrome.py` runs first with the same environment. Run on its own with another build in
`$CHROME`, the module tests that build while O198 says any other version is refused.

### 9. NIT: the blank-column check reads part of the canvas
`test_the_panel_strip_draws_each_column_at_the_viewers_own_radius`, `getImageData(0, 0, 160, 160)`. The canvases are
`STRIP_PX = 220` pixels (160 is the CSS display size), so the check reads the top-left 53% of each column. A centred
object passes, but an object drawn off-centre toward the bottom right counts as blank. Use `cv.width`/`cv.height`.

### 10. NIT: `_send` can block with no deadline
`scripts/chrome.py::Browser._send`. A write to Chrome's stdin blocks if the pipe is full. Then `__exit__`'s
`Browser.close` blocks before it reaches the kill, and nothing in the suite has a pytest timeout. This needs Chrome to
stop reading about 64 KiB of commands, which these tests never send, so it's latent. It does contradict the module's
"every wait has a deadline". Found by reading.

## What held

The version refusal; `find`'s order and its refusals; the deadline and kill on a silent browser (pipes closed,
process reaped); exit-code reporting; the label page's escaping, storage resume, file resume, and each refusal it
tests; the strip restoring x-ray; the empty-row notice; Chrome's files staying inside the workdir; no orphaned
processes; the installer's platform map; the gate and CI wiring checks.

Counts: BLOCKER 0, SHOULD-FIX 4 (1, 2, 4, 6), NIT 6 (3, 5, 7, 8, 9, 10).
