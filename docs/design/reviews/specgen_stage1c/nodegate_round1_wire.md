# Wire integrity review: phase6/specgen1c-node-gate at 69e2f54 (base a961fda)

Reviewer: Wire integrity lens. Export: `review-chrome/wire` (git archive of 69e2f54). Nothing in the worktree was
touched.

## Rule breach to disclose first

While looking for the label page's download name, I ran `grep -rln createObjectURL spikes` over the export. It
matched (and so grep read) `spikes/specgen1b/labels/test/label.html`, which is in the sealed test set. Only the file
name came back to me: no content was printed, and I opened nothing under that path afterwards. The match is the
stage 1 page template (it holds `createObjectURL`), but the file was still read by a tool I ran. The owner should know.

## Contract table

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets |
|---|---|---|---|
| Gate switch `MAXIM_OVERDRIVE_CHROME` | none → `scripts/prepush.sh` (the pytest line) | none → `test_specgen1c_pages_chrome.py` pytestmark | the gate sets it, so the page tests run. Without it they skip (plain `pytest`). Owner: CLAUDE.md Commands, O198 |
| Gate step `scripts/chrome.py` (main) | none → prepush step before the tests | the gate's exit status | refuses a missing binary or the wrong version before the suite runs |
| Env `CHROME` | none → CI `Install Chrome` steps (`$GITHUB_ENV`) | none → `chrome.find` | CI: the path the installer printed. Mac and mini: unset, so `$HOME/.cache/maxim-overdrive/chrome/<ver>/...` |
| Pin file `ci/chrome.env` | new | `ci/install_chrome.sh` (sources it), `chrome.pins` (regex) | one source, both readers |
| Installer CLI `ci/install_chrome.sh <dest> [platform]` | new | test.yml, drift.yml, nightly.yml, CLAUDE.md's one-time install line | prints the binary path on stdout |
| Remote gate env (`env -i PATH HOME LANG GODOT`) | unchanged | prepush.sh → `chrome.find` | `HOME` survives, so the default path is used. `CHROME` never reaches the mini's gate |
| Label file `specgen1c-labels` v1 (page save → `labels.read_labels`, `scorer.read_label_sets`, `closed.labels_digest`) | the page's save, unchanged | `read_labels` (now driven by the page's real output) | see below |
| Spawn allowlist `ALLOWED_SPAWNS` | +3 entries | `tests/test_isolation.py` | each one has an explicit env |
| Claims: O198 record, CLAUDE.md, commit message | new | readers | see N2 |

## What I verified

- **The gate runs the page tests with the switch.** `prepush.sh` runs `scripts/chrome.py` as its own step before the
  tests, and the pytest line exports `MAXIM_OVERDRIVE_CHROME=1`. `pyproject.toml` `testpaths` includes
  `spikes/specgen1c/tests`, so the gate's bare `pytest` collects the module. I confirmed this with `--collect-only`
  under the switch. `tests/test_chrome.py::test_the_gate_checks_chrome_before_the_tests_and_switches_its_page_tests_on`
  holds the string. Without the binary the tests `pytest.fail` rather than skip, so the gate can't pass by skipping them.
- **CI installs Chrome before the gate on every OS.** In `test.yml` and `drift.yml` the matrix is
  `[ubuntu-26.04, macos-latest]` × `[3.12, 3.14]`, and `nightly.yml` runs `[macos-latest]`. Each job puts
  `Install Chrome` before `Gate` with no per-OS condition. The installer maps `Linux/x86_64` and `Darwin/arm64`, and
  macos-latest is arm64. No other workflow runs `prepush.sh` or pytest (I grepped `.github/workflows/`).
  `test_every_job_that_runs_the_gate_installs_the_pinned_chrome_first` checks the order in all three jobs.
  **Not verified:** whether the headless shell's shared libraries are present on `ubuntu-26.04`. If any are missing,
  the installer's own `--version` check fails the install step loudly, so the risk is a red job, never a silent pass.
  I made no network call to check CI results.
- **The mini's env.** `remote_gate.py`'s `env -i` passes `HOME`, and `chrome.find` falls back to
  `$HOME/.cache/maxim-overdrive/chrome/159.0.8154.112/chrome-headless-shell-mac-arm64/chrome-headless-shell`. The binary
  is called by absolute path, and `check_version` and `child_env` pass only `PATH` (plus HOME and TMPDIR inside the
  workdir), so the stripped env is enough. **Not verified:** whether the build is installed on the mini. The brief
  forbade touching it. See S2.
- **The tests run the real pages, not copies.** The label page comes from `labelpage.build(items.jsonl)` and the panel
  page from `panelpage.build(rs, BOTH)`, the same builders the CLIs use. three.js is inlined (`build3d.py:1`), so
  the pages make no outward request. The only stubs are the save's `URL.createObjectURL`, the anchor `click` (so no
  real download happens) and, in one test, `renderThumbs` and `snap`, which that test names explicitly.
- **Saved file → `read_labels`.** The page's blob text is written to `<set>/labels.jsonl`, the path
  `scorer.read_label_sets` reads, and passed to `labels.read_labels` with the set's real `key/key.jsonl` from
  `labels.write_set`. The rater is `owner` and the values and reasons round-trip. This is the scoring path's reader.
  See N1 for the one hop left untested.
- **Driver smoke test.** A trivial page through `chrome.Browser` started, answered `Browser.getVersion`, opened and
  evaluated in 0.45 s on this Mac (probe in `review-chrome/wireprobe/probe.py`).

## Findings

### S1 SHOULD-FIX: `scripts/chrome.py::TIMEOUT_S` (30 s, fixed) with the page tests' heavy WebGL work. Every page test misses its deadline on a loaded machine.

What I ran: `MAXIM_OVERDRIVE_CHROME=1 pytest -n 4 spikes/specgen1c/tests/test_specgen1c_pages_chrome.py
tests/test_chrome.py` in the export, twice. Both runs gave **6 failed, 19 passed, 5 errors**, about 4m45 each. All 11
page tests failed or errored, and every failure was `ChromeError: Chrome sent no reply before the deadline` at
`chrome.py:229` (`_chunk`). All 14 tests in `test_chrome.py` passed. A serial rerun of
`test_the_label_page_saves_lines_the_labels_reader_takes` also failed: the call phase took 51.5 s (open took about
21 s, then `evaluate(_LABEL_TWO)` missed its 30 s deadline), and teardown took 28 s.

The machine was heavily loaded: load average 136 to 156 on 8 cores, from other reviewers' Chrome and pytest runs (23
headless-shell processes). So this is not proof that the pages are broken. A trivial page answers in 0.45 s, and the
brief reports about 40 s at `-n 4` on a quiet machine. But the failure shows on the shipped path:

- The gate runs these tests inside `pytest -n auto` alongside the whole suite, which already uses every core.
- SwiftShader renders WebGL on the CPU, and three.js scenes plus the strip's thumbnails are the heaviest work here.
- The `macos-latest` runner has 3 vCPUs.

The 30 s deadline per `Runtime.evaluate` or `Page.loadEventFired` was not derived from any measured margin. Failure
scenario: the mini's gate or a CI macOS job runs the page tests while the 0.05 m tier is saturating the cores, a
`setLabel` re-render takes more than 30 s, and the gate goes red with "no reply before the deadline". That reads as a
driver or page defect, and it will come and go.

What would settle it (unverified, for the author to decide): the mini gate log and both CI OSes' `--durations` for
these tests at 69e2f54. If their worst call is well under 30 s under the full gate, this drops to a NIT. Otherwise
the deadline needs a measured basis, or the page tests need their own xdist group so they don't contend with each
other.

### S2 SHOULD-FIX: operator surface. `scripts/remote_gate.py` and every session's machine need a one-time Chrome install that nothing checks or reports before the gate runs.

Godot on the mini has its own `--godot` argument and a path the gate script resolves. Chrome relies on the mini's
`$HOME/.cache/...` default being installed. Once this merges, every session's remote gate fails at the
"Chrome: the pinned headless shell" step until someone runs `ci/install_chrome.sh` on the mini, and so does every
local gate on a session's Mac. The failure is loud (`chrome: refused: no Chrome at ...` with the install command),
which is good, but it comes after lint, mypy and the Godot step. O198 says "the coordinator is told before it
merges". That is a process promise, not a check. Failure scenario: this merges, the mini isn't provisioned, and every
concurrent session's next `remote_gate.py` run goes red at the Chrome step. Whether the mini has the build is
unverified (the brief forbade touching it). Needed before merge: confirm the install on the mini and say so in the
hand-off. This is the same precondition the coordinator's "keep it on the mini" ruling depends on.

### N1 NIT: `test_specgen1c_pages_chrome.py::_SAVE`. The download's file name is stubbed away, and nothing checks it.

The test replaces `HTMLAnchorElement.prototype.click` and reads the blob. The name the owner's browser saves is
`a.download = "labels.jsonl"` (stage 1's `build3d.py:753`, carried through the template). That is the exact file
name `scorer.read_label_sets` and `closed.labels_digest` read. It is untested. If a template substitution changed it,
the owner would save `<something else>.jsonl` and scoring would say no labels file. That failure is loud, which is
why this is only a NIT. Checking the anchor's `download` attribute inside the stubbed `click` would close it
(unverified). The test also writes `await blob.text()` back with `write_text`, a decode and re-encode, rather than
the blob's bytes. That is identical for UTF-8, but it isn't literally the bytes `labels_digest` seals.

### N2 NIT: claims. The O198 record (`docs/design/decisions/npcs_and_sem/O198-*.md`) says the driver uses `websockets`, but the code uses the DevTools pipe.

The record says "Python already does that with `websockets`, a locked runtime dependency. The owner chose Python as
the driver." `scripts/chrome.py` uses `--remote-debugging-pipe` (fd 3 and 4, no port). That is arguably better (no
port, matching the isolation rule), and the commit message says "DevTools pipe" correctly. But the decision record
now describes a transport the build doesn't use. A reader of the record would expect a WebSocket or port and an
`ALLOWED_SPAWNS` and port-0 story that doesn't exist. Decision records are append-only, so the fix is a sentence the
owner rules on, not an edit.

## Counts

BLOCKER 0, SHOULD-FIX 2 (S1 deadline under load, S2 the mini and session-machine install precondition), NIT 2.
