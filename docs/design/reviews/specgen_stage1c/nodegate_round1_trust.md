# Trust boundary review: phase6/specgen1c-node-gate at 69e2f54 (base a961fda)

Reader: Trust boundary lens. Export: `review-chrome/trust` (git archive of 69e2f54). Probes and mutated copies live in
`review-chrome/trust-probe/` (scratch only; nothing in the worktree was touched, nothing was downloaded).

Counts: 0 BLOCKER, 3 SHOULD-FIX, 4 NIT.

## What I checked, and what held

| Property | Result | How |
|---|---|---|
| Download is HTTPS-only, including redirects | holds | `ci/install_chrome.sh`: `curl -sSfL --proto '=https'`; the URL in `ci/chrome.env` is `https://storage.googleapis.com/...` |
| Digest mismatch is refused and the bytes deleted | holds | ran the installer with a stand-in `curl` on PATH that writes `tampered`: shasum reports FAILED, the script prints "the download's SHA-256 is not the pinned ...; deleted it", exits 1, `dest/` is empty |
| Partial or failed download | refused (exit 22 via `set -e`), but the partial zip is left behind | stand-in `curl` exiting 22; see N3 |
| Zip extraction | acceptable | unzip runs only after the pinned digest matched, so the archive's paths are the measured archive's; zip-slip needs a digest collision |
| Post-install version check | holds | `"$dest/$bin" --version` must equal `Google Chrome for Testing $CHROME_VERSION` |
| CI never restores a cached binary that skipped the digest check | holds | the three workflows run `ci/install_chrome.sh "$RUNNER_TEMP/chrome"` each time; no `actions/cache` of it |
| Sandbox kept | holds today | `FLAGS` has no `--no-sandbox` (but nothing checks it: S2) |
| No listening port | holds today | `--remote-debugging-pipe`, no `--remote-debugging-port` (unchecked: S2) |
| No shell injection through the binary path | holds | `_EXEC` is a fixed string; the binary goes in as `$0`, never interpolated |
| Profile, HOME, TMPDIR confined to the work dir | holds | `child_env` and `--user-data-dir`; after a full page-test run I listed files newer than a marker under `~/Library`, `~/.cache`, `~/.config`, `~/.local`: nothing from Chrome (only other apps); each test's `chrome/` held `home`, `tmp`, `profile` |
| What a crafted run file could make the gate do | nothing today | the gate's page tests build pages only from in-repo fixtures (`DRAWN`, `TEXTS`, `panel_tests.runs`); no run file from outside the tree reaches Chrome in the gate. `panelpage` escapes every `<` in its JSON; `labelpage` escapes `</` only (pre-existing, from 1b, out of this diff) |
| Driver unit tests | 19 passed | `tests/test_chrome.py` in the export |

## SHOULD-FIX

### S1. `scripts/chrome.py::FLAGS` grants every page read access to every local file, and nothing needs it

`--allow-file-access-from-files` lets script in a `file://` page read any `file://` URL the user can read. With it, a
page in this gate can read `~/.ssh/*`, `.env` files and other sessions' worktrees. Network isn't restricted (no proxy or
resolver rule), so whatever it reads can also be sent out. `--enable-unsafe-swiftshader` is Chrome's own label for
SwiftShader WebGL being unsafe on untrusted content; that is defensible for pages we build, and it makes the extra file
reach worse, not better.

Evidence (verified, run on the pinned 159.0.8154.112):
- With the shipped `FLAGS`, a `file://` page ran a sync XHR to `file:///etc/hosts` and got its 217 bytes back. With the
  flag removed, the same XHR threw.
- Without the flag, `localStorage` set/get on `file://` worked and `getContext("webgl2")` returned a context.
- Without the flag (copy at `trust-probe/noflag`, the flag line deleted and `TIMEOUT_S` raised to 150 because this Mac
  was at load 70 to 134, see the note at the end), all 11 tests in
  `spikes/specgen1c/tests/test_specgen1c_pages_chrome.py` passed (`-n 2`, 806 s).
- The pages inline three.js and their data, and the tests hand files in through `DataTransfer`. None of them fetches a
  `file://` URL.

Failure scenario: a later test (or a stage 1c page built from real run output, the next step's natural use) puts an
unescaped model string into the label page. `labelpage.build` escapes only `</`, not every `<`. Once that string runs
as script, it reads the gate user's files and posts them anywhere, with the gate's own privileges, on this Mac, the mini
or a CI runner, where the job's `GITHUB_ENV` and checkout are readable. The flag turns "a page broke" into "a page read
the disk". Fix (verified as above): delete the flag. Add a test that pins it out (see S2).

### S2. The driver's trust properties are stated in its docstring but no test holds them

`scripts/chrome.py`'s docstring promises "never started with `--no-sandbox`" and "nothing listens on a port". No test
asserts either. `tests/test_chrome.py` never inspects `FLAGS` or the argv `Browser.__enter__` builds. The likely way
this breaks is concrete: on Ubuntu runners with AppArmor's unprivileged-userns restriction (23.10 and later), Chrome's
sandbox can fail to start, and the quick fix anyone reaches for is `--no-sandbox` or `--remote-debugging-port=0`. The
gate would stay green. (Unverified: I did not run on a Linux runner and did not read CI's result for this branch.)
CLAUDE.md asks that a guard be proved by deleting what it guards; these properties have no guard to delete. Fix
(unverified): one test asserting that `FLAGS` contains `--remote-debugging-pipe`, contains none of `--no-sandbox`,
`--remote-debugging-port`, `--allow-file-access-from-files`, `--disable-web-security`, and that the argv the fake
receives matches. Proved by planting each flag.

### S3. The installer's rejection paths are untested

CLAUDE.md, Testing: trust boundaries ("every loader") need every rejection path tested and a row in the gate registry.
`ci/install_chrome.sh` is the only gate between an unauthenticated download (Chrome for Testing publishes no checksums,
so the pin is trust-on-first-use, as `ci/chrome.env` says) and a binary the gate executes. `tests/test_chrome.py`
covers only `--platform`. Three paths have no test: the digest mismatch (delete and exit 1), the post-install version
mismatch, and a failed `curl`. A refactor that, say, drops `-c` or swaps `sha256sum -c -` for a `sha256sum` that only
prints would pass every test and install whatever the URL served. I checked by hand that the mismatch path works today
(stand-in `curl` on PATH, see the table). The same test pattern already exists (`_detected`'s stand-in `uname`). Fix
(unverified as a test, verified as a mechanism): a stand-in `curl` that writes wrong bytes; assert exit 1, the message,
and an empty dest. Then a stand-in that writes a zip whose digest is patched into a copied `chrome.env` and whose binary
prints another version, and assert that is refused. `install_godot.sh` has the same gap (pre-existing, out of this
diff); fixing both together is the root fix.

## NIT

### N1. `scripts/chrome.py::Browser._read` lets malformed pipe output escape as other exception types

`ChromeError`'s docstring says a broken protocol is a `ChromeError`. Verified with stand-in Chromes
(`trust-probe/fake_*.py`, driven by `trust-probe/probe.py`):
- non-UTF-8 bytes raised `UnicodeDecodeError` from `json.loads`
- a JSON array (`[1,2]`) raised `AttributeError: 'list' object has no attribute 'get'`
- a `Runtime.exceptionThrown` event with no `exceptionDetails` raised `KeyError`
- an `error` reply whose `error` isn't a mapping would raise `AttributeError` in `call` (read, not run)

Each still fails the test and `__exit__` still stops Chrome, so this fails closed. It is a contract mismatch, and a
`pytest.raises(chrome.ChromeError)` written against a protocol fault would miss these. Fix (unverified): parse the
message through one checked reader that refuses a non-object, or a wrong-typed `error` or `params`, as `ChromeError`.

### N2. The deadline holds only while the pipe is momentarily idle, and `_send` has none

`_chunk` passes `max(0.0, deadline - now)` to `select`. Once the deadline has passed, `select(0)` still reports ready
whenever a byte is waiting, so `call` and `_await_event` keep reading for as long as Chrome keeps writing. A page that
logs in a tight loop (`Runtime.enable` turns that into a stream of `consoleAPICalled` events) holds the wait open past
its deadline. In my probe the Python reader drained the pipe faster than the stand-in wrote, so the deadline still fired
(1 s timeout, ~5 s with the exit wait). Native Chrome writes faster. Two more gaps: `_buffer` grows without bound, at
about 190 MB after 3 s of a stream with no NUL, with a quadratic `in` scan over it; and `_send`'s blocking `write` has
no deadline if Chrome stops reading stdin. Fix (unverified): check `time.monotonic() > deadline` in the read loops
before every `select`, and cap the buffer.

### N3. A failed download leaves a partial zip in `<dest>`

The `curl` exit under `set -e` skips the `rm`. It is harmless today, because the next run overwrites it and checks the
digest again before unzipping. But the script's header says it refuses bad downloads, and a partial file named like the
real one is left in the default cache directory. Fix (unverified): a `trap` that removes `$local_zip` on any exit
before the digest passes.

### N4. The page tests never check the version of the binary they run

`spikes/specgen1c/tests/test_specgen1c_pages_chrome.py::binary` calls `chrome.find` but not `check_version`. Inside
the gate, `scripts/chrome.py` runs first in the same environment, so the gate is covered. A plain
`MAXIM_OVERDRIVE_CHROME=1 pytest` with `CHROME` pointing at any Chrome runs the pages and passes. More generally, the
binary is trusted by path plus a `--version` string, with no digest of the installed file. That is acceptable, because
anyone who can write `~/.cache` or set `CHROME` already runs code as the user, but it is worth one line in the module
docstring. Fix (unverified): call `check_version` in the fixture.

## Note outside my lens (for Executor or Performance)

On this Mac at load average 69 to 134 (other sessions), the shipped 30 s `TIMEOUT_S` failed every page test:
`-n 4`, 6 failed and 5 errors in 252 s, all "Chrome sent no reply before the deadline", waiting on
`Page.loadEventFired`. A single test alone passed in 58 s. With `TIMEOUT_S = 150` all 11 passed in 806 s at `-n 2`. The
gate runs `-n auto`, alongside the Godot fixtures and every tier, so on a busy machine these tests may be the
flaky part of the gate. Separately, under pytest's default basetemp in `/var/folders`, a single page test timed out
in my agent shell while the same test passed with `--basetemp` in the scratchpad. I put that down to my shell's sandbox,
not the code, but say so in case someone else sees it.
