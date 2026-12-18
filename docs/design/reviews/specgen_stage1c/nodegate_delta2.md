# Delta review 2: phase6/specgen1c-node-gate, fold commit 03523f3 (against 7a29087)

Reviewer: delta reviewer for fold 2. I read the tree of 03523f3 in an export (`<scratchpad>/review-chrome/delta2`),
not the author's account. Every plant was made in the export with `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`,
run with the worktree's `.venv` interpreter, and restored afterwards. `scripts/chrome.py`, `ci/install_chrome.sh`,
`spikes/specgen1c/labelpage.py` and `tests/test_chrome.py` are each byte-identical to both my saved originals and
`git show 03523f3:<file>`. The worktree was only read. I opened nothing in the sealed paths. No Chrome process I
started is left running.

Totals: **0 BLOCKER, 0 SHOULD-FIX, 4 NIT** new. Fold table: fold 1's section has **18 fixed, 2 deferred, 3 rejected,
0 open**. That counts A5 and A6 separately and includes Trust N3, which is now D4's row. Fold 2's section has **8
fixed, 1 deferred (accepted), 0 open**. Every delta-1 finding is closed.

Baseline: `tests/test_chrome.py` 36 passed in 12.9 s. The real-Chrome `-k label` set (9 tests) passed in 305 s at load
around 25 to 77, so all real-Chrome times below are inflated by load.

## Plants

| # | Plant (in the export) | Run | Result |
|---|---|---|---|
| P1 | `Browser._read`: delete the per-chunk `time.monotonic() > deadline` check | `-k keeps_sending`, 4 runs | **Red 4 of 4.** Both `[stream]` and `[trickle]` fail with "Regex pattern did not match" (the idle path's message fires instead), in 2.9 s to 6.6 s. No hang |
| P1b | Move the check back to once per message, before the chunk loop (fold 1's shape, D6's hole) | `-k keeps_sending`, 2 runs | Red 2 of 2: `[trickle]` fails and `[stream]` passes, as intended |
| P1c | Check against `deadline + 8` (a late refusal) | `-k keeps_sending` | Red: both fail in under 2 s, because the idle path fires first. See N1 for what this says about the test |
| P2 | `_send`: delete the `try/except BrokenPipeError` | full fake suite | Red: `test_a_browser_that_dies_between_commands...` gets a bare `BrokenPipeError` |
| P2b | `_send`: keep the `ChromeError` but drop `{self._said()}` | `-k dies_between` | Red |
| I1 | Installer: delete the `rm -f "$local_zip"` in the curl-failure branch | `-k installer` | Red: `...refuses_a_download_that_isnt_the_pin[...curl: (22) 404]` |
| I1b | Installer: restore the pre-fold bare `curl ... -o` line (`set -e` exits, no rm) | `-k installer` | Red (same case) |
| A | Installer: add a `linux-arm64)` arm naming new `$CHROME_LINUX_ARM64_*` vars | `-k "same_platform or installer or every_job"` | Red: `test_the_installer_and_the_driver_know_the_same_platform_builds` |
| B | Installer: add a one-line `macos-x86_64)` arm that reuses the macOS arm64 vars | same | Red (same test, by the arm-name set) |
| C | As B, but with the arm's body on the next line (`  macos-x86_64)` then `    zip=...`) | same | **Survived**: 11 passed. See N2 |
| D | Driver: `PLATFORM_BIN` gains `"win32": "CHROME_WIN64_BIN"` | same | Red: collection error, because `pins()` refuses `ci/chrome.env` without the key |
| E | Installer `detect`: `Darwin/arm64` widened to `Darwin/*` | same | Red: `...refuses_a_machine_with_no_pinned_build[Darwin-x86_64]` |
| L1 | `labelpage.py`: `ignoreBOM: true` set to `false` | real Chrome, `-k label` | **Red**: only the new BOM case, `...isnt_its_own_whole[<lambda>-Refused: that file isn't this1]`. 1 failed, 8 passed, 266 s |
| L2 | `labelpage.py`: the escape set `[\u0085\u2028\u2029]` narrowed to `[\u2028]` | real Chrome, `-k label` | **Red**: the save test, plus three refusal cases whose fixture is the save. 4 failed, 680 s |
| L3 | Escape set narrowed to `[\u2028\u2029]` (only U+0085 dropped) | real Chrome, `-k label` | **Red**: the same 4 fail, 179 s |
| R | Unchanged code: rerun `-k keeps_sending` 30 times in a loop (60 cases), load about 21 to 25 | | 0 failures. See N1 |

Lint: `ruff check` and `ruff format --check` pass on the three changed Python files. I didn't run mypy or the full
gate. The author's PASS line has to show them.

## Fold table: statuses (set by me, from the tree)

### Round 1 rows (`nodegate_round1_fold.md`, first table)

| Finding (lenses) | Status | Evidence |
|---|---|---|
| Console and Chrome-logged errors never seen; late errors missed (A1, Exec 2) | **fixed** | Unchanged since delta 1, which confirmed it. Not re-planted |
| Strip's one scale per row untested (Exec 1, A2) | **fixed** | Unchanged since delta 1 (S1 red) |
| Deadline only while idle; writes have none (Lanes S2, Trust N2, Exec N6) | **fixed** (was open) | The read half is now guarded: P1 is red 4 of 4, P1b is red, and the write half was already red as a hang in delta 1 (P2, P2b). The write half still fails only as a hang: N4 and D5 |
| 30 s deadline unmeasured (Exec 4, Lanes S1, Wire S1) | **fixed** | Unchanged. `TIMEOUT_S`'s comment now states its cost |
| `--allow-file-access-from-files` (Trust S1) | **fixed** | Unchanged |
| Nothing holds sandbox and pipe flags (Trust S2) | **fixed** | Unchanged |
| Installer refusals untested (Trust S3) | **fixed** | I1 and I1b are red. The failed-download case can now fail (D4) |
| Chrome's stderr discarded (Exec 6, A7) | **fixed** | Both the read path and, now, the write path quote it (P2b is red) |
| Stale text checks; the plan's "deferred" line (A2) | **fixed** (was open) | L1, L2 and L3 are red in real Chrome. Every guard the retired text test pinned now has a Chrome test that fails without it |
| Remote gate and the mini's install (A3, Wire S2, Lanes N2) | **fixed (author's, on the owner's ruling)** | The ruling is now in O198 (D7). CLAUDE.md's wording matches `scripts/remote_gate.py`'s `env -i` line. I still can't verify the ruling or the mini's install myself |
| `pins()` malformed line / missing pin (A4) | **fixed** | Unchanged. Plant D also shows the missing-key refusal working |
| Malformed pipe output / hung `--version` (Trust N1, Exec N3) | **fixed** | Unchanged. The one remaining escape, `BrokenPipeError`, is closed (D3) |
| Fake's other-session load (Exec N1) | **fixed** | Unchanged |
| Page tests never check the version (Trust N4, Exec N4) | **fixed** | Unchanged |
| Blank-strip check reads 160×160 (Exec N5) | **fixed** | Unchanged |
| Save's download name unchecked (Wire N1) | **fixed** | Unchanged |
| O198 says `websockets` (A9, Wire N2) | **fixed** | Unchanged |
| Platform list in two places (A5) | **fixed** (was open) | Plants A, B, D and E are red. One formatting-dependent hole remains (plant C): N2. Its table cell still reads "A5 open". See the second table |
| Default path in four places (A6) | **rejected (accepted)** | Unchanged reasoning |
| `chrome.py` mixes two concerns (A8) | **deferred (accepted)** | 327 lines now, under the 450-line trigger |
| Installer not atomic or locked (Lanes N1) | **deferred (accepted)** | Unchanged. An interrupted download (SIGINT, no `trap`) still leaves a partial zip. That belongs to this deferral, not to D4 |
| Two test files load `chrome.py` by path (A10) | **rejected (accepted)** | Unchanged |
| Chrome takes ~10 s to exit (Exec N2) | **rejected (accepted)** | Unchanged |
| Trust N3: a failed download leaves a partial zip | **fixed** | Now listed as D4's row. I1 and I1b are red |

### Fold 2 rows (second table)

| Finding | Status | Evidence |
|---|---|---|
| D1 (BLOCKER): the read deadline's test can't fail | **fixed** | P1 is red 4 of 4. It turns red by the refusal's wording ("though it kept sending"), not by timing, and that wording is what makes the test deterministic under the plant. The author's "Planted: both red" holds. Residual: N1 |
| D2: two retired guards unheld | **fixed** | L1, L2 and L3 are red in real Chrome. The save test's two new asserts check each separator, both raw and escaped |
| D3: `BrokenPipeError` between commands | **fixed** | P2 and P2b are red. The `once` fake proves the exit code and stderr's tail are quoted |
| D4: a partial zip on a failed download; its assertion couldn't fail | **fixed** | The stand-in curl writes `partial` before failing. I1 and I1b are red |
| D5: hang-class regressions cost about 10 minutes, no pytest-timeout | **deferred (accepted)** | Reason: adding pytest-timeout is a lock change (B66). `TIMEOUT_S`'s comment now states the cost. The trigger ("a gate or CI run stalls on a Chrome hang") is observable. The row's justification overstates one thing (N4) |
| D6: a byte trickle isn't bounded | **fixed** | P1b turns `[trickle]` red while `[stream]` passes. The `trickle` case is what holds the per-chunk placement |
| D7: the mini ruling lives only in a fold table | **fixed** | O198's record and the regenerated index both carry the ruling with its quote |
| D8: dates and wording | **fixed** | CLAUDE.md names `PATH`, `HOME`, `LANG` and `GODOT`, which matches `remote_gate.py:133`. `ci/chrome.env` says UTC. A residual inconsistency in O198's date is N3 |
| A5: platforms named twice | **fixed** | See plants A to E. Residual: N2 |

## New findings

### N1. NIT: `tests/test_chrome.py::test_a_browser_that_keeps_sending_cannot_hold_a_wait_past_its_deadline` can fail spuriously, and its "late refusal" protection comes from the fake being slow

**Evidence.** The test tells the two refusals apart by wording, and that is what makes P1 red. But on unchanged code,
`_read` checks the deadline and then calls `_chunk(deadline)`, which `select`s for the time remaining. If the Python
fake pauses (descheduled, or outrun by the reader) across the instant the deadline passes, `select` returns empty and
the idle path's "Chrome sent no reply before the deadline" fires. The `match=` then fails on correct code. P1c shows
how often such gaps occur: with the check moved to `deadline + 8`, the idle path fired within about 1.2 s of the
deadline in both modes. I measured 0 spurious failures in 60 runs at load around 21 to 25, so the window is narrow:
the last `select` before the deadline has to straddle a gap. It is still a nondeterministic red in a gate that runs
under xdist on loaded machines.

**Failure scenario.** A heavily loaded gate run (the mini, or a parallel session at load 70 like this one) fails this
test once. Someone retries, it passes, and the test acquires a "flaky" reputation that invites a loosened match.

The same mechanism has a second side. P1c (a refusal 8 s late) was caught only because the fake can't keep the pipe
full. Against a fake fast enough to keep the pipe full, a late per-chunk check would pass, because the test asserts no
elapsed time. Today that is harmless, but the test's power depends on fake speed in both directions.

**Direction (unverified).** Make the outcome independent of pipe timing. For example, accept either refusal but
assert the elapsed time is under a bound derived from the 0.5 s deadline. Or drive `_read` with a monkeypatched clock.

### N2. NIT: `tests/test_chrome.py::test_the_installer_and_the_driver_know_the_same_platform_builds` depends on each `case` arm being on one line, and its arm set is a third copy of the platform list

**Evidence (plant C).** An installer arm written as `  macos-x86_64)` with `zip=...` on the next line, reusing the
existing macOS `_BIN` variable, leaves all 11 related tests green. The regex `^  ([a-z0-9_-]+)\) zip=` skips it, and
the `_BIN` set is unchanged. The second assertion also compares against a literal `{"linux-x86_64", "macos-arm64"}`,
not against anything derived from `PLATFORM_BIN`. The fold row's "ties the installer's case arms to `PLATFORM_BIN`" is
true for the `_BIN` variables but not for the arm names. (The two vocabularies differ, `sys.platform` against
installer names, so a literal may be the honest choice. Then the row should say so.)

**Failure scenario.** A contributor adds an x86 macOS arm (multi-line, as shell style often has it) that installs the
arm64 build. The test stays green. That is the "a third platform in one alone" case the test's own comment names.

### N3. NIT: O198's dates are mixed after D8's fold

The new sentence says "2026-12-18 UTC". O198's heading "(owner, 2026-12-18)" and its decided column "owner,
2026-12-18" carry no zone, and the decision record's other dates in this repo are local. The fold row says "O198 and
`ci/chrome.env` say UTC", which is true of one sentence only. Pick one convention for the record and use it throughout.

### N4. NIT: D5's row says the deadlines are "each now proved red". The write deadline's proof is a hang

The read deadline now fails as an assertion (P1 and P1b go red in seconds). The write deadline (`_send`'s `select`,
the non-blocking pipe) is held only by the deaf test, and delta 1's P2 and P2b showed that it fails by hanging until
an external alarm. In the gate that means a stall bounded by CI's job timeout, which is exactly D5's concern. The
deferral itself is acceptable, but the stated justification overclaims. It should read "the read deadline proved red,
the write deadline red only as a hang".

## Notes

- I accepted D5's deferral. Its trigger is observable, the cost is now written where the constant lives, and the fix
  (a timeout plugin) is a lock change with its own process. If the owner wants the write deadline to fail fast without
  a new dependency, that is a design choice for the author, not a finding.
- With D1 to D8 and A5 closed and no new BLOCKER or SHOULD-FIX, this round introduces no new blockers. The four NITs
  can fold or be rejected with reasons. A further delta is needed only for the folds' own diff.
