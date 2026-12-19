# Concurrency and lanes review: phase6/specgen1c-node-gate at 69e2f54

Reviewer lens: Concurrency and lanes. Export: `review-chrome/lanes` (a `git archive` of 69e2f54). The worktree was
only read. Every run used the worktree's `.venv` interpreter with `PYTHONDONTWRITEBYTECODE=1`. The mutation I made for
measurement (a 900 s deadline plus a load-time print in `scripts/chrome.py`) was in my export only, and I restored it
afterwards.

Findings: 0 BLOCKER, 2 SHOULD-FIX, 3 NIT.

## Conditions while I measured

The Mac (8 cores) was heavily loaded the whole time. Load averages ran from 65 to 164. Other reviewers were running
the same page tests at the same moment: three or four other pytest sessions under `pytest-of-<owner>/pytest-52xx`
each had several Chromes open. This is the situation the lens asks about (several sessions sharing one machine), so
I report the numbers as measured, not as the typical case.

## SHOULD-FIX 1: `scripts/chrome.py::TIMEOUT_S` (30 s, used by `Browser.open` → `_await_event`, `Browser.call`, `Tab.evaluate`, `Tab.until`): a fixed wall-clock deadline that a busy shared machine overruns, so the gate's result depends on other sessions' load

**Evidence (measured, in my export):**
- Run 1, the shipped code, `-n 4`, the whole page module, load about 108–130: **6 failed, 5 errors, 0 passed** in
  212 s.
- Run 2, the same, load about 140: **11/11 failed** in 268 s. Every traceback is
  `chrome.py:176 open → _await_event → _read → _chunk: ChromeError: Chrome sent no reply before the deadline`. That
  is the page's `Page.loadEventFired` taking more than 30 s.
- Run 2b, the shipped code, serial (`-p no:xdist`), three tests, load about 142–164: **3/3 failed** the same way.
- Run 3, my export with `TIMEOUT_S` raised to 900 s and the load time printed, serial, the same three tests, load
  about 150: **3 passed**. The load times were `labels.html` 27.3 s and 21.6 s, and `panel.html` **51.2 s**.
- Run 4, the same mutation, `-n 4`, the whole module, load about 65–120: **11 passed**, but in 830 s. The 18 page
  loads took 6.6–20.0 s for `labels.html` and 23.8, **50.6 and 59.6 s** for `panel.html`. Two of the three panel
  loads miss the shipped 30 s deadline.

So the pages are correct and the only cause of the failures is the deadline.

A trivial page (`<p>hi</p>`) loads in 0.5 s under the same load. What is slow is the pages' inline three.js and
SwiftShader work before the load event.

**Failure scenario:** two sessions gate at once on the mini, or one session gates while another runs its suite. The
gate's pytest is `-n auto` and runs the 0.05 m tier and the Godot fixtures alongside the page tests. Each Chrome adds
a SwiftShader thread pool and four raster threads on top. The panel page's load event goes past 30 s, and the gate
fails `prepush` with `Chrome sent no reply before the deadline`, a red that the branch did not cause. The run is
nondeterministic, so it may pass on a rerun. That is exactly the shared-machine coupling the CLAUDE.md "Assume other
agents are working" rule exists to prevent. The mini gate lock is per branch, not per machine
(`scripts/remote_gate.py::GATE_SCRIPT`, `gatelock=.../${name}.lock`), so nothing serializes two sessions' gates
there.

The 30 s figure is not derived from a measurement under the gate's own concurrency (`-n auto` plus the full suite).
The brief's "~40 s with `-n 4`" is the module's wall time on a quiet machine. I could not measure on a quiet machine
or on the mini (off-limits to me).

**What the author should establish (not designing the fix):**
- the load time per page under `scripts/prepush.sh` itself, at `-n auto`, on this Mac, the mini and CI
- whether the page tests' own fan-out (up to one Chrome per xdist worker, two per test in the `saved` / `fresh` cases)
  is the main contributor

Possible directions, all unverified: a deadline derived from that measurement, a single `xdist_group` so the page
tests occupy one worker, or capping Chrome's thread pools.

Related: the deadlines are bound as default arguments when the functions are defined (`call`, `_await_event`,
`evaluate`, `until` all take `timeout_s: float = TIMEOUT_S`). Changing `chrome.TIMEOUT_S` at run time therefore moves
only `__exit__`'s `proc.wait`, not the protocol waits.
`tests/test_chrome.py::test_a_browser_that_never_answers_misses_its_deadline_and_is_killed` monkeypatches
`TIMEOUT_S = 0.2` and still has to pass `timeout_s=0.2` explicitly, which shows this.

## SHOULD-FIX 2: `scripts/chrome.py::Browser._chunk` / `Browser.call` / `Browser._await_event`: the deadline is checked only when the pipe is idle, so a steady stream of DevTools events defers it forever (and nothing backs it up: the repo has no pytest-timeout)

`_chunk` calls `sel.select(max(0.0, deadline - now))`. After the deadline that becomes `select(0)`, which still
returns "readable" whenever bytes are waiting. `call` and `_await_event` loop `while True` and only exit on their
reply or event, so the deadline raises only on an idle pipe.

**Evidence (measured, against the original `chrome.py`):** I used a fake Chrome that never answers but writes
`Runtime.consoleAPICalled` events back to back (probe `review-chrome/lanes-probe/stream.py`). `call(...,
timeout_s=1.0)` was **still blocked after 10 s**, and I killed it. With a 10 ms gap between events, the deadline fired
at 1.0 s.

**Failure scenario:** a page defect that logs or throws in a tight loop makes the renderer flood
`Runtime.consoleAPICalled` or `Runtime.exceptionThrown`. `Runtime.enable` is on, so these reach the driver, and the
loop also grows `Tab.errors` without bound. The pending `Runtime.evaluate` never returns, and that xdist worker, and
with it the whole gate, hangs with no deadline. The module docstring's "Every wait has a deadline" is then false. This
is a defect in a test of the very pages under test, which is the case the gate exists to catch.

Unverified fix direction: compare `time.monotonic()` with the deadline in the `call` and `_await_event` loops as well.

## NIT 1: `ci/install_chrome.sh`: no lock and no atomic install into the shared `~/.cache/maxim-overdrive/chrome/<version>`

It downloads to `$dest/<zip>` and runs `unzip -o` straight into `$dest`. If two sessions install at once (both told
to by `CLAUDE.md` on a machine that lacks Chrome), they write the same zip path, so one can truncate the file while
the other has already passed the SHA-256 check and is unzipping. A reinstall during another session's gate overwrites
files under a running Chrome. The bytes are the same version, so this is mostly harmless, but a half-extracted tree
whose binary exists passes `chrome.find` (`is_file`). Only `check_version` stands between it and a run.

It is a one-time setup step, so NIT. Extracting to a temporary sibling directory and renaming it into place would
close it (unverified).

## NIT 2: the mini needs the install before this merges, or every remote gate goes red

`scripts/remote_gate.py::GATE_SCRIPT` runs the gate under `env -i PATH HOME LANG GODOT`, with no `CHROME`, so the mini
gate looks only at `$HOME/.cache/maxim-overdrive/chrome/159.0.8154.112/...` and `scripts/chrome.py` fails the gate
until someone installs it there. O198 says the coordinator is told before the merge. I record it so it isn't lost. I
did not check the mini (off-limits).

## NIT 3: `scripts/chrome.py::Browser._send`: a blocking write with no deadline

stdin is a blocking pipe and `stdin.write` loops until the whole message is written. If Chrome stopped reading fd 3
while the pipe buffer was full, this would block with no deadline. Today's messages are small (well under the
16–64 KB pipe buffer), so it is theoretical. I note it only because of the docstring's "every wait has a deadline".

## Checked and found sound

- **Profiles:** each test gets its own `--user-data-dir` under its `tmp_path`, so there is no shared profile across
  xdist workers or sessions. I saw dozens of concurrent Chromes from 4–5 sessions with distinct profile paths.
- **Files written outside the workdir:** I made a marker file, then ran the page module (runs 1–4, 40+ Chrome
  launches) and a PATH-only `--version`. I then listed files newer than the marker under:
  - `~/Library/Application Support` and `~/Library/Caches` (no Containers)
  - `~/Library/Preferences`, `~/Library/Saved Application State`, `~/Library/HTTPStorages`, `~/Library/Logs`,
    `~/Library/WebKit`
  - `DARWIN_USER_TEMP_DIR` and `DARWIN_USER_CACHE_DIR`

  There was **no Chrome or Google file** anywhere. The only hits were Safari's SafeBrowsing cache, which isn't ours.
  `~/Library/Application Support/Google/{Chrome for Testing,Chrome-headless,ChromeForTesting}` have nothing newer than
  2026-12-15, and `com.google.chrome.for.testing.plist` is dated Sep 19. The existing `.com.google.Chrome.*` temp
  files in `T/` predate the marker (the owner's own Chrome). Inside the workdirs (17 checked), `home/` and `tmp/` stay
  **empty**: on macOS the headless shell writes only into `profile/` (about 6.8 MB per browser). There is no Crashpad
  directory and no singleton socket.
- **Spawns (`tests/test_isolation.py::ALLOWED_SPAWNS`):** the three new sites are all `"given"` with an explicit
  `env=`:
  - `chrome.py::check_version` takes the caller's env. The gate passes PATH only, and the tests pass `ENV`.
  - `chrome.py::__enter__` uses `child_env(workdir)`: HOME and TMPDIR in the workdir, plus PATH.
  - `test_chrome.py::_detected` passes PATH plus a fake `uname`.

  The fake Chrome in `tests/test_chrome.py` is started only through `Browser.__enter__`. `Popen` keeps
  `close_fds=True`, so no xdist or execnet descriptor leaks into Chrome to keep a pipe open.
- **Orphans (measured with probe `lanes-probe/orphan.py`):**
  - The `sh -c exec` wrapper replaces itself, so the PID that `Popen` holds is Chrome's.
  - If the driver exits without `__exit__`, or is SIGKILLed mid-session, the browser sees EOF on fd 3 and exits in
    about 10–11 s (load about 110).
  - SIGKILLing the browser (`__exit__`'s fallback) takes its three helper processes down within 0.6 s.
  - After all my runs there were 0 `chrome-headless-shell` processes re-parented to PID 1.
  - Chrome shares the xdist worker's process group, so a Ctrl-C reaches it too.
- **Teardown under failure:** `__exit__` sends `Browser.close` and waits at most 30 s before it kills. I measured a
  30.02 s teardown in run 1. That is bounded, but it adds up to 30 s per failing test.
- **Shared install:** the default binary path under `~/.cache` is only read at run time, never written by tests.
  Several sessions running the same read-only binary at once worked.
- **The pytest basetemp** (`$TMPDIR/pytest-of-<owner>/pytest-N`) is shared numbering across sessions, but that
  predates this branch, and pytest's locks keep live directories.

## Probes and logs (scratch, not committed)

- `review-chrome/lanes-run2.txt`: the shipped code, 11/11 deadline failures, with tracebacks
- `review-chrome/lanes-run3.txt` and `lanes-run4.txt`: the 900 s mutation, all pass, with load times
- `review-chrome/lanes-probe/orphan.py` and `stream.py`: the orphan and event-flood probes
