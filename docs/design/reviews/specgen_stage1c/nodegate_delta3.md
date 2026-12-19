# Delta review 3: phase6/specgen1c-node-gate, fold commit fdc25e6 (against d2e5a85)

Reviewer: delta reviewer for fold 3. I read the tree of fdc25e6 in an export (`<scratchpad>/review-chrome/delta3`), not
the author's account. Plants were made only in the export, with `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider` and
a perl alarm, using the worktree's `.venv` interpreter. Afterwards `scripts/chrome.py`, `tests/test_chrome.py` and
`ci/install_chrome.sh` are byte-identical to my saved originals and to `git show fdc25e6:<file>`. The worktree was
only read. I opened nothing in the sealed paths. No process I started is still running. Two `fake-chrome` processes
in `test_a_browser_that_takes_no_i0` (the deaf fake), each about 69 minutes old, predate this review and are not
mine. They look like orphans from an earlier alarm-killed hang plant. I left them running.

The fold changes only `tests/test_chrome.py`, O198 (its record and the two generated indexes) and the fold table.
`scripts/chrome.py` and the installer are unchanged.

Totals: **0 BLOCKER, 1 SHOULD-FIX, 2 NIT** new. Fold 3: **4 fixed, 0 open**. F1 is a residual of N1's second half,
and it contradicts the fold row's "both red three runs in three".

Baseline: `tests/test_chrome.py` 36 passed in 10.3 s. `-k keeps_sending` passed 10 of 10 (about 1.5 s each). Under
xdist (`-n 2`, with the file listed twice) all 36 passed 3 of 3. `ruff check`, `ruff format --check` and `mypy` pass
on the test file.

## Plants

| # | Plant | Run | Result |
|---|---|---|---|
| P1 | `Browser._read`: delete the per-chunk deadline check | `-k keeps_sending`, 6 runs, both modes | 5 runs red, **1 run hung** until the alarm at 120 s |
| P1-s | P1, `[stream]` only | 6 runs | Red 6 of 6, in 1 to 3 s |
| P1-t | P1, `[trickle]` only | 6 runs, 40 s alarm | **Red 4 of 6** (1 to 26 s). **Hung 2 of 6.** The pytest process's RSS grew 1.8, 4.1 and 5.2 GB at 3, 18 and 33 s |
| P1b | The check moved to once per message (fold 1's shape) | 4 runs per mode, 30 s alarm | `[stream]` passed 4 of 4, as intended. `[trickle]` was **red 2 of 4 and hung 2 of 4** |
| V | Unverified fix, made verified: the test caps `MAX_MESSAGE` at `1 << 20`, and the `_chunk` wrapper asserts it read fewer than 1,000 chunks after arming | correct code 5 runs; P1 8 runs | Correct code green 5 of 5. **P1 red 8 of 8** (2 to 10 s), no hang |
| G8 | Installer: a third arm on two lines (`macos-x86_64)`, then its body) | `-k "same_platform or installer or every_job"` | Red (delta 2's plant C is now caught) |
| G3 | First arm `linux-x86_64\|macos-x86_64)` | same | Red |
| G4 | Second arm `macos-x86_64\|macos-arm64)` | same | Red |
| G5 | Last arm `"macos-x86_64")`, quoted, placed before `*)` | same | Red |
| G7 | A comment with `*)` placed before the arms | same | Red. This is a false red on valid shell, a nuisance only |
| **G1** | **First arm `"macos-x86_64")`, quoted, reusing the macOS arm64 vars; `bash -n` passes** | same | **Green, 11 passed** |
| **G2** | **First arm `(macos-x86_64)`, the POSIX leading-paren form; `bash -n` passes** | same | **Green, 11 passed** |

## Answers to the focus questions

1. **Keeps-sending test.**
   - *Can it fail on correct code?* No, apart from the fake stalling for more than 60 real seconds. On the second call
     the clock reads 0 until the wrapped `_chunk` has returned data. The next check then sees 3600 or more, which is
     past 60, so the "kept sending" refusal always fires first.
   - *Can it hang on correct code?* No.
   - *`__exit__`:* the close's `select` gets a timeout of 0 on a pipe that has room. `proc.wait(0.5)` uses
     `subprocess`'s own clock, not the patched one, so the kill follows within about 0.5 s.
   - *Leaks under xdist:* none. `monkeypatch` restores `chrome.time` and `Browser._chunk`, the other tests that run
     after it in the same process pass, and the workers are separate processes.
   - *Red with the check deleted, or moved to once per message?* Not reliably. Both plants are red or hang: see F1.
2. **Platform tie.** The tie catches multi-line arms and arms that name two builds. It misses a first arm whose
   pattern doesn't match `^\s*[a-z0-9_-]+\)`: see F2.
3. **O198.**
   - *Body length:* 359 words by `records.words` (`text.split()` of the body), under the 400-word budget for a
     decision.
   - *Accuracy:* the trust-on-first-use sentence matches the comment in `ci/chrome.env`. The comment says the digest
     was measured from the HTTPS fetch and that no checksums are published. The installer refuses any later zip with
     a different digest. On this Mac the installed binary's `codesign -dv` reads `Signature=adhoc`, with no
     TeamIdentifier. "Proves every later install matches that download" is accurate for installs. It doesn't cover a
     binary already on disk: the gate checks only `--version`.
   - *Scope of the ruling:* see F3.
4. **Fold-table edits.** They match delta 2's report:
   - Round 1's deadline row, its stale-checks row and A5 now read fixed (delta 2); A6 stays rejected.
   - D1 to D4 and D6 to D8 are fixed, and D5 is deferred with delta 2's trigger.
   - The Fold 3 preamble matches delta 2's totals (0, 0, 4).

## Fold 3 statuses (set by me, from the tree)

| Finding | Status | Evidence |
|---|---|---|
| N1: the keeps-sending test can fail on correct code | **fixed** | The fake clock moves only after a chunk is read in the armed call, so which refusal fires no longer depends on timing (10 of 10 green, plus the xdist runs). The fold row's planted claim is overstated: see F1 |
| N2: the platform tie sees only one-line arms; a third literal list | **fixed** | G8 and delta 2's plant C are red, and the literal set is gone. The bins are compared with `PLATFORM_BIN.values()`. Residual: F2 |
| N3: O198's dates are mixed | **fixed** | The title, heading and both quoted rulings say UTC. The front-matter `date:` and the generated "owner, 2026-12-18" column carry no zone; they are schema date fields, so I accept that |
| N4: D5's row says every deadline is proved red | **fixed** | The row now says the write deadline goes red "only as a hang (delta 2, N4)" |

## New findings

### F1. SHOULD-FIX: `tests/test_chrome.py::test_a_browser_that_keeps_sending_cannot_hold_a_wait_past_its_deadline` goes red on a regression only when the reader catches the pipe empty; otherwise it hangs and grows without bound

**Evidence.** Once the fake clock passes the deadline, each `_chunk` calls `select` with a timeout of 0. When the
per-chunk check is deleted, the only thing that ends the wait is a `select(0)` that finds the pipe momentarily empty.
That fires the idle refusal, and the `match=` turns it red. If the fake keeps the pipe full, the loop never ends:

- In trickle mode, `_buffer` grows toward the test's own `MAX_MESSAGE = 1 << 40`. Each pass rescans and copies the
  whole buffer, so the reader slows down and the pipe stays full.
- P1-t hung 2 of 6 runs, at about 150 MB/s of RSS.
- P1b's trickle case hung 2 of 4.

The fold row's "Planted: the check deleted, both red three runs in three" does not reproduce. Delta 2's N1 also
named this side ("its power depends on fake speed in both directions"), and the fold fixed only the correct-code
side.

**Failure scenario.** A later edit drops or misplaces the per-chunk check. On a loaded runner (CI, or the mini under
`-n auto`), the trickle case doesn't go red. Instead one xdist worker allocates gigabytes a minute until the runner
swaps or is OOM-killed. A guard's failure mode should be a clean red, not a resource exhaustion that can take down
other sessions' gates on a shared machine.

**Direction (verified, plant V).** Bound the test itself rather than leaning on fake speed:

- Set `MAX_MESSAGE` to `1 << 20` instead of `1 << 40`. Under correct code the deadline check fires after one chunk,
  so the cap is never reached.
- Count the chunks the wrapper reads after arming, and fail at 1,000.

With these, correct code was green 5 of 5 and P1 was red 8 of 8 with no hang. Then restate the fold row's planted
claim from a rerun.

### F2. NIT: `tests/test_chrome.py::test_the_installer_and_the_driver_know_the_same_platform_builds` silently drops a first arm whose pattern is quoted, parenthesised or an alternation

**Evidence.** `re.split(...)[1:]` discards everything before the first arm the regex recognises. A first arm written
`"macos-x86_64")` (G1) or `(macos-x86_64)` (G2) is valid shell. It reuses `$CHROME_MACOS_ARM64_BIN`, and the test
passes it, 11 passed. A later arm in either form is caught (G5).

**Failure scenario.** Delta 2's N2 case, an x86 macOS arm installing the arm64 build, written in the POSIX
leading-paren style and placed first. The test stays green.

**Direction (unverified).** Assert that the text before the first recognised arm is only the `case` line. Or split on
`;;` instead of on arm patterns.

### F3. NIT: `docs/design/decisions/npcs_and_sem/O198-…md` widens the relayed ruling's scope

The quote is "yes, accept the mini's Chrome as pinned", which names one machine and one build (macOS arm64). The
record says "The owner accepted the pin as trust on first use" and "each SHA-256 in `ci/chrome.env`". That covers the
Linux x86_64 digest too, and the mini doesn't run the Linux build. This may be what the owner meant, but I can't see
the question the owner was asked.

**Failure scenario.** A later reader cites O198 as the owner's acceptance of the Linux digest when the owner only
saw the mini's build.

**Direction (unverified).** Either quote the question the owner answered, or say the acceptance names the macOS
build and the Linux digest rests on the same procedure, on the author's word.
