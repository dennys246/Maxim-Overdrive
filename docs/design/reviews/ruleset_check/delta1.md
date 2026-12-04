# Ruleset check review, Delta 1: Executor, Architecture and Wire integrity (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `b1b7d3a` against `29ca037`. Its fold table sets round 1's statuses (O25); its NITs stay here (O80).

---

Delta review of b1b7d3a against 29ca037 (Executor, Architecture, Wire integrity)

Fold table (statuses read from the tree):
- SF Executor (nothing tested the exit-status plumbing): fixed. The test now pins `|| status=$?`, the step id, and the last two lines (echo to GITHUB_OUTPUT, then exit). I ran the test: it passes. I did not re-run the commit's red proofs. NIT 1 below is a remaining hole.
- SF Wire (`if: failure()` opened the issue on any failure): fixed. The condition is now `failure() && steps.compare.outputs.status == '3'`. If gh api fails, `bash -e` stops the step before the echo, so the output is empty and `'' == '3'` is false. If the script crashes, the step records 1. Either way the run goes red and no issue opens.
- NIT Wire (the issue is never commented on or closed): deferred, and the status is mine because the author set none. Reason: a nightly that only opens the issue is enough for a setting the owner edits by hand. Trigger: a drift issue that stays open after the ruleset is fixed, or a second drift that stays hidden behind an issue already open.
- NIT Wire (what required_checks doesn't see): fixed in part. B49 now names classic branch protection and the fields it doesn't compare (integration_id, the strict policy, bypass actors). Pagination past 30 rules is only in the commit message, not in B49, so it stays open as a one-clause addition to B49.
- NIT Executor ("readable with the job's token" was reasoned, not measured): fixed. The commit message corrects it and names the first nightly after merge as the real check.
- NIT Architecture (the list stated in three places): fixed. B49 cites `scripts/check_ruleset.py::REQUIRED` and the test checks that citation. O102 still names the macOS pair it drops, which is correct.

Checks on the fold:
- Exit codes: an uncaught exception exits 1 and an argparse error exits 2. I ran both under `bash -ec`. So DRIFT=3 is distinct. A signal kill (for example 137) also gives a red run with no issue, which is correct.
- `status=$?` after `||` does not trip `-e`. findings.txt is created by the redirect, so `cat` cannot fail. The echo therefore runs before the exit on every path that reaches the python line.
- Step outputs are strings, so `== '3'` compares string to string. GitHub would also coerce a number. Correct.
- B49's new wording is accurate apart from the pagination omission above.

New findings:

NIT 1, tests/test_workflows.py::test_the_nightly_reads_main_s_rules_and_opens_one_issue_when_they_drift. The test pins the python line and the last two lines, not what runs between them. Failure scenario: someone changes the `cat` line to `cat "$RUNNER_TEMP/findings.txt"; [ "$status" = 3 ] || status=0`. A crash then turns into a green run and the test still passes. Verified: I made that mutation, the test passed, and I restored the file byte for byte (`git status` is clean). Deleting `status=0` is also unguarded, and with it gone a successful run ends in `exit ""`. Proposed fix, unverified: turn the commit's ad hoc proof into the test. Run the step's own `run` text under `bash -e` with stub `gh` and `python3` on PATH and `GITHUB_OUTPUT` and `RUNNER_TEMP` in tmp_path. Assert exit 3 with status=3 on a drift, 1 with no issue on a crash, 0 on a match. Process starts in tests must be listed in `tests/test_isolation.py::ALLOWED_SPAWNS`, with an explicit environment.

NIT 2, docs/standards_backlog/B49-...md. B49 doesn't mention pagination (30 rules per page, 5 today). Add it to B49's "not compared" clause.

No blockers, no should-fix.
