# Architecture lens: `origin/main..f6c23cb` (phase1/velocity-cuts)

The report as the reviewer returned it (the harness refused the reviewer a file write); saved by the author unedited
apart from this line.

**Verdict.** The `PREPUSH_COVERAGE` switch is not a band-aid: it is a declared change of a CI job's promise. The cost it
avoids is upstream (coverage 7.17.3 has no branch-measuring `sysmon` core before 3.14), not a hidden defect here, and
it is fenced: `on|off` only, refused outside GitHub Actions (and `CI` alone doesn't unlock it), named on the PASS line,
pinned to where it may be set by `tests/test_workflows.py`. The coverage contract (floor, ratchet, diff coverage) still
holds on every merge through the required 3.14 job and every local gate. What it gives up is 3.12 as a merge-blocking
platform, and O188 states that cost more narrowly than it is (S2, S3). No BLOCKERs.

## Findings

**S1 SHOULD-FIX: `docs/design/decisions/boundaries/O188-*.md::amends`: the amendment isn't declared.** O188's body
says it amends O102's required list, but its frontmatter has no `amends:`; O153 and O169 both declare theirs. So the
generated index shows O102 as `live; amended by O153; amended by O169`, and O153 (3) still names
`prepush (ubuntu-26.04, 3.12)` as required. Failure: a session reads the required list from the index, never reaches
O188, and "restores" the 3.12 check or reports a drift that isn't there. Fix (verified): add `amends: [O102, O153]`
and rerun `scripts/records.py index`; in an export this printed `16 generated file(s), 446 record(s)` and O102's line
became `...; amended by O188`. Whether O153 belongs in the list is the author's call.

**S2 SHOULD-FIX: O188 point 3: "Nothing a PASS promises changes" is false.** Before, 3.12 was proven before a merge by
the mini's gate and the required ubuntu 3.12 job. After, no merge-blocking check runs the suite on 3.12: the mini gates
on 3.14, ubuntu 3.12 is advisory, macOS 3.12 was already advisory (O102), and the nightly is macOS-only
(`nightly.yml` `os: [macos-latest]`), so "the 3.12 nightly" is not Linux. What remains for 3.12 is static or partial:
ruff `target-version = "py312"` and mypy `python_version = "3.12"` (run inside the 3.14 job), and the golden and
windows-shaders jobs, which install the 3.12 lockfile but run no pytest. The "Python 3.12 or later" floor has lost its
runtime proof at merge. Failure: a PR breaks something only at runtime on 3.12 that mypy's 3.12 stubs don't flag; it
merges on green 3.14, and main's advisory ubuntu 3.12 goes red with no one bound to act (O102 records that such a red
commit "tells no one"). Fix (unverified): name this cost in O188 as O102 names its accepted costs, and say who acts on
a red ubuntu 3.12 on main; or put back to the owner the alternative of keeping ubuntu 3.12 required with coverage off,
which by O188's own mini figures costs about 98 to 124 s of pytest.

**S3 SHOULD-FIX: CLAUDE.md "Dependencies are locked": "both lockfiles resolve one numerical stack" loses its only
merge-blocking guard.** The replay golden `alley.log` was recorded on Python 3.12.16, numpy 2.5.5, scipy 1.18.1 and
scipy-openblas 0.3.34.237.2. `tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_where_its_bits_match`
asserts, on any GitHub Actions Linux job regardless of Python (`_on_ci_linux`), that numpy, scipy and the BLAS match
the recording. The required ubuntu 3.12 job ran that assertion against `py3.12.txt`, and the required 3.14 job against
`py3.14.txt`; together they held "one stack" at merge. No test in `tests/test_check_lock.py` compares the two
lockfiles' numerical pins. Failure: a lock regeneration bumps numpy in `py3.12.txt` only; ubuntu 3.12 goes red but is
advisory, the PR merges, and the lockfiles resolve two stacks without the decision CLAUDE.md requires (the golden
Docker image installs from `py3.12.txt` but compares no replay digest). Fix (unverified): a cheap always-run test that
every `constraints/py*.txt` pins numpy, scipy and scipy-openblas equal, cited as the rule's Guard; otherwise O188 must
name the loss and file a backlog row.

**S4 SHOULD-FIX: `docs/plans/dev_velocity.md` §6: O188 reverses a recorded rejection without saying so.** §6
"Rejected" lists "Weakening the gate for speed: coverage on 3.14 only, the 0.05 m tier off PRs, testmon in the gate".
O188 neither cites nor reverses it. Failure: a later velocity session reads §6, treats O188 as a mistake and proposes
reverting it, or treats it as precedent for the other two items on that line. Fix (unverified): one sentence in O188,
on O180's "this record, not the plan" pattern: it reverses §6 for CI's 3.12 jobs only; local gates still measure.

**S5 SHOULD-FIX: `scripts/prepush.sh::coverage_choice` and O188 point 1: the premise and reopen trigger "no code
branches on the Python version" have no detector.** The premise holds today: a grep of `src/` and `scripts/` for
`version_info`, `python_version(`, `hasattr(sys|threading|...)` and `except ImportError` finds only `check_lock.py`'s
lockfile choice, the version echo in `prepush.sh` and `remote_gate.py`, `environment.py`'s capture, and `bridge.py`'s
`maxim` fallback (not version-dependent). But nothing checks it, and CLAUDE.md requires a rule held only by attention
to cite a backlog row. Failure: someone adds a `sys.version_info < (3, 13)` fallback; its 3.12 arm is never measured
anywhere, diff coverage still passes, and the trigger never fires. Fix (unverified): a lint or test refusing
version-conditional code outside an allowlist of those sites, or a backlog row naming the gap.

**N1 NIT: `scripts/check_ruleset.py::findings`/`main` and `nightly.yml` ruleset job `TITLE`.** The messages say "not
in O102", "differs from O102" and "Required checks on main differ from O102", but the list is now O102 as amended by
O153, O169 and O188. Predates this diff, but the diff adds a third amendment and edits the same comment block. Fix
(unverified): point the messages at `check_ruleset.py::REQUIRED`. Renaming `TITLE` orphans an open issue in B49's
window between merge and the owner's ruleset edit, so time it with that in mind.

**N2 NIT: the reason is restated four times.** The `prepush.sh` comment, both workflow comments ("its tracer doubles
the suite") and CLAUDE.md's new sentence restate the reason O188 owns, and "doubles" is already loose against O188's
data (604 vs 240 s on CI; 166 to 225 vs 98 to 124 s on the mini). Fix (unverified): cut each to "(O188)" plus what the
reader needs.

**N3 NIT: `docs/plans/dev_velocity.md` §1** cites "the required `prepush (ubuntu-26.04, 3.12)` job": a historical
measurement in a frozen plan; leave it. Apart from §6 (S4), nothing else in the plan is stale.

**N4 NIT: B71 `lands_with`.** Checkable from the gate's `--durations=30` and the 26,041 count, but "the gate's
Python" now means two Pythons: say "on the required 3.14 job". B71 also repeats O188's 61 s figure.

## Checked and fine

- The required list has one statement, `REQUIRED`: O188 names it, B49 cites it, `test_workflows.py` ties each dropped
  check to the record that drops it. B49 is not stale.
- The switch's semantics live only in `prepush.sh`, and every branch is tested: local refusal, `CI` alone refused,
  Actions allowed, the on and empty defaults, junk values refused.
- `test.yml` and `nightly.yml` Gate steps stay equal, as `test_check_lock.py` holds them.
- `drift.yml` doesn't set the switch, so the weekly drift job measures coverage on both Pythons.
- The mini's 3.14 gate is coherent with the replay golden: Python is not a bit entry (`intent_log.BIT_ENTRIES`), and
  the test docstring already names the 3.14 job as the one that measures the golden; the gap is the 3.12 lockfile's
  half (S3).

## Summary

No BLOCKERs, five SHOULD-FIX, four NITs. The switch is a declared, fenced change of job scope, and both the required
list and the switch's semantics are each stated once. The weak part is the record around it: S1 (no `amends`,
verified fix), S2 (no merge-blocking 3.12 runtime check, cost unnamed), S3 (the one-stack rule's only merge-blocking
guard becomes advisory), S4 (§6 rejected "coverage on 3.14 only"), S5 (the no-version-branching premise is unchecked).
