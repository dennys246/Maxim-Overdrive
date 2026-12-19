# Architecture lens: phase6/specgen1c-node-gate at 69e2f54 (base a961fda)

Reviewer: Architecture. Export: `review-chrome/arch` (git archive of 69e2f54). Ran: `tests/test_chrome.py` in the
export (19 passed); two probes against the pinned Chrome on this Mac (below); `chrome --version` under an empty HOME
(writes nothing, so the PATH-only env in `main` is sound).

Overall: the split mirrors the Godot precedent well where it matters. One pin file sourced by the installer and
parsed by the checker (`ci/chrome.env` and `ci/godot.env`), an installer with the same shape (`detect`,
`--platform`, an https-only curl, a SHA-256 refusal, a post-install `--version` check), a gate step that refuses any
other version before the tests run, CI install steps in every job that runs the gate (with a test that holds them
there), and ALLOWED_SPAWNS rows with explicit environments. The driver over the pipe (no port, no polling, deadlines
everywhere) is a sound root-cause choice over node. My findings are where the precedent was not followed, and where
the change leaves the stand-ins it replaces in place.

## SHOULD-FIX

**A1. `scripts/chrome.py::Browser._read` / `Tab.errors`: the page tests see only uncaught exceptions, and only those
drained before the assert. The Godot gate's full error scan is not mirrored.**
`godot_check.error_findings` fails a run on any engine error line, which is what makes a GDScript guard provable
(the B6 precedent). `Tab.errors` records only `Runtime.exceptionThrown`, and only while some other reply is being
read. It never records `console.error` (`Runtime.consoleAPICalled`) or browser log entries (`Log.entryAdded`: WebGL
and resource errors). Three.js reports shader compile and link failures and many WebGL problems through
`console.error`, without throwing. Those rendering-side defects are what O198 gives as the reason for choosing a real
browser over jsdom. Probe (verified, `arch-probe/probe.py`): a page that runs
`console.error('THREE.WebGLProgram: shader error')` and then throws from a `setTimeout` gives `tab.errors == []` after
`open`. The late throw shows up only after a later `evaluate` happens to drain it, and the console error never
shows up. Failure scenario: a panel-page change breaks the strip's material, so three logs a shader error and draws
nothing for that mesh. `test_the_panel_strip_draws_each_column_at_the_viewers_own_radius` still passes if any pixel
differs from BG (a helper or the background clear), and `tab.errors == []` holds. Unverified fix direction: enable
`Log`, record `consoleAPICalled` of type error and assert, and drain pending events before each `errors` check.
Executor and Client lenses may also report this; it is here because it breaks the precedent this design claims to
follow ("pinned as Godot is").

**A2. The text pins this branch replaces are left in place, and their comments are now false:
`spikes/specgen1c/tests/test_specgen1c_labels.py::test_the_pages_resume_keeps_its_guards`,
`spikes/specgen1c/tests/test_specgen1c_panel.py` (the "pinned as text" block, around line 275), and
`docs/design/research/specgen_spike/stage1c_plan.md` line 103.**
The labels test says "running the script needs node, which the gate lacks"; the panel block says "the page's script
runs in no gate (S6)"; the plan still lists "a gated run of the label page's script" as **Deferred**. This branch
is that gated run. Pinning a page's source text was the recorded stand-in for not running it, and it is brittle: any
equivalent rewrite of `line(HEADER)` turns it red while a behavioural break that keeps the string passes. Leaving it
after the real guard lands means two guards with different meanings and docs that contradict the tree. Failure
scenario: the next reader trusts the plan, thinks S6 is still open, and builds it again or re-asks the owner. Scope
note, from a read of the tests: the Chrome tests cover the label pins (escape, strict UTF-8, exact header, each row's
line, round trip through the reader) and the panel's viewer-restore and xray pins. They do **not** cover "one scale
per row" (`radius = rowR`): the D3 test compares `loadItem`'s radius with `primR`, not that every column of a strip
row is drawn at one shared `rowR`. So retire the covered pins, keep or replace the uncovered one, and update the
plan's Deferred line in this branch. (Ask the plan's owner section whether an edit to it needs a ruling.)

**A3. `scripts/remote_gate.py` (unchanged) leaves the mini to an implicit HOME-cache default, unlike Godot, which it
passes explicitly.**
The remote gate runs `env -i PATH HOME LANG GODOT=<gate_root>/godot/...` and has a `--godot` option whose default
is under the gate root. Chrome gets no `--chrome`, no `CHROME=` in the `env -i` line, and no gate-root default, so
the mini's gate finds Chrome only at `$HOME/.cache/maxim-overdrive/chrome/159.0.8154.112/...` on the mini. The
owner's standing rule sends suites and gates to the mini. O198 itself says every session's gate, the mini's
included, will need Chrome, yet the branch neither wires the mini nor records how it gets installed there. Failure
scenario: the first remote gate after merge fails at the "Chrome:" step with "no Chrome at /Users/<mini>/.cache/...".
Nothing in the remote tooling can point it at an install anywhere else, such as beside Godot under
`~/overdrive-gate/`, short of editing the script. The error is clear and the fix is one install, so this is not a
blocker. But it is a second, divergent convention for where a pinned tool lives on a gate machine, and it is
undocumented where Godot's is documented. Unverified fix direction: mirror `--godot` (a `--chrome` option, a gate-root
default, `CHROME=` in the `env -i` line) with the matching `tests/test_remote_gate.py` case, or record the HOME-cache
convention for the mini as a deliberate choice.

## NIT

**A4. `scripts/chrome.py::pins` / `PLATFORM_BIN`: the pins are an untyped `dict[str, str]`, so a malformed pin fails as
a traceback, not a refusal.** Verified: `pins("CHROME_VERSION=1 # comment\n")` returns `{}`, because the trailing
comment fails `\S+$`. `find` then raises `KeyError: 'CHROME_VERSION'`, which `main` doesn't catch (it catches only
`ChromeError`), so the gate step prints a traceback. `godot_check.pinned_version` raises a named `ValueError` for a
missing line. CLAUDE.md's "push invariants into types" points to a frozen `Pins` (version, bin and sha per platform)
built once and refused on a missing key. That would also replace the test's string surgery
(`key.removesuffix("_BIN") + "_SHA256"`).

**A5. The platform map has two owners: `ci/install_chrome.sh::detect` (uname: Linux/x86_64, Darwin/arm64) and
`scripts/chrome.py::PLATFORM_BIN` (sys.platform: linux, darwin).** No test ties them together. On an Intel Mac,
`find` looks for the arm64 build and tells you to run the installer, which then refuses the machine. That is
harmless today, but adding a platform to one map and not the other drifts silently. Godot's checker has no platform
map of its own (it takes `GODOT`, then `which`). Either derive Python's key from the same `uname` facts or add a test
that every platform the installer accepts maps to a `*_BIN` key that `PLATFORM_BIN` knows.

**A6. The default install path is stated in four places:** `chrome.py::default_binary`, `chrome.py::find`'s error
message, `ci/install_chrome.sh`'s header and CLAUDE.md. The installer, the only writer of that path, doesn't default
to it (`dest` is required). Making the installer default `dest` to the path, or having `find`'s message come from
`default_binary`'s result rather than a second spelled-out template, would cut that to one owner per language.

**A7. `scripts/chrome.py::Browser.__enter__`: Chrome's stderr goes to DEVNULL.** A launch failure surfaces only as
"Chrome closed its DevTools pipe (exit N)". `godot_check.run_godot` captures the engine's output and reports it.
Capturing stderr to a file in the workdir and naming that file in the `ChromeError` would follow the precedent and
make a CI failure diagnosable from its log.

**A8. `scripts/chrome.py` mixes two concerns, each with its own reason to change:** the pin, location and version
check (changes when the pin layout or install convention changes) and a DevTools-protocol client (changes when CDP
usage changes). At 255 lines it is far from the size tripwire, and `godot_check.py` mixes similarly, so this is a
watch item, not a split request. If A1's error collection lands, the driver half grows, and that is the moment to
split.

**A9. `docs/design/decisions/npcs_and_sem/O198-*.md`: the record's rationale says Python drives Chrome "over a
WebSocket ... with `websockets`", but the code uses `--remote-debugging-pipe` and does not import `websockets`.** The
title, "over its DevTools protocol", still holds. The body names a mechanism that wasn't built, and the module
docstring gives the real reason (no port, nothing polled). A decision body is append-only history, so this may be
acceptable as is. If records here may be amended before merge, one clause ("built over the pipe instead, so nothing
listens on a port") keeps the record honest.

**A10. `scripts/chrome.py` is loaded by file path and registered as `sys.modules["chrome"]` in two places**
(`tests/test_chrome.py` and `spikes/specgen1c/tests/test_specgen1c_pages_chrome.py`, the latter through `_chrome()`). The
second load in a worker replaces the first module object, so the two files hold distinct `ChromeError` classes. That
is harmless today, because each file raises and matches with its own copy, but it is a trap for a shared helper. The
loader exists in this form across `tests/`, so this is a precedent, not a defect in this diff.

## Checked and fine
- The pin, installer and gate-step split matches `godot.env`, `install_godot.sh` and `godot_check.py`. The gate's
  version step runs before the tests, and a test holds that order. Every gate-running workflow installs Chrome before
  `Gate`, and a test holds that too. The Windows job runs only goldens, not the gate, so it rightly gets no install step.
- ALLOWED_SPAWNS: three rows, each with an explicit env. Chrome's HOME, TMPDIR and profile are in the caller's
  workdir, and a test holds it. `--version` writes nothing under HOME (measured).
- Layering: a spike test that imports a `scripts/` module by path has precedent (`spikes/slice2`). Nothing under `src/`
  is touched, so the import contracts are unaffected.
- No band-aid markers, no `noqa`, no swallowed exception. The one `contextlib.suppress(ChromeError, OSError)` on
  `Browser.close` is followed by a `wait` and a kill, which handles the failure rather than hiding it.

## Counts
BLOCKER 0, SHOULD-FIX 3 (A1–A3), NIT 7 (A4–A10).
