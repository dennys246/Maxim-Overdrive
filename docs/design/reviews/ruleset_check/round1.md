# Ruleset check review, Round 1: Executor, Architecture and Wire integrity (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `29ca037` against `fcb5342`.

---

SHOULD-FIX (Executor) .github/workflows/nightly.yml::ruleset, the "Compare" step. No test holds the exit-status plumbing. I changed `|| status=$?` to `|| true` and ran tests/test_workflows.py and tests/test_client_project.py (filtered, 9 selected): all passed. With that change a drift exits 0, the job goes green and no issue opens. That is the exact failure the commit says it guarded against for `tee`. Deleting `exit "$status"` would get past the tests the same way, since none of them looks at it (I didn't run that one). The no-pipe regex covers one spelling of the bug. Fix (unverified): assert that the step contains `|| status=$?` and ends with `exit "$status"`. Better, run the step's script under `bash -e` with a stub check_ruleset that exits 1, and assert it exits 1. File restored byte for byte; `git status` is clean.

SHOULD-FIX (Wire/Executor) nightly.yml::ruleset, the issue step under `if: failure()`. That step also runs when the checkout fails, when `gh api` fails (5xx, rate limit), or when the script crashes, for example with a KeyError if a `required_status_checks` rule arrives without `parameters`. If the script crashes, findings.txt is empty because the traceback goes to stderr. An issue then opens titled "Required checks on main differ from O102" with an empty body, which is a false claim. If `gh api` fails, findings.txt doesn't exist, `--body-file` fails and no issue opens at all. Fix (unverified): open the issue only when the compare step failed with status 1 (a step output), or write a body that says which kind of failure it was.

NIT (Wire) nightly.yml::ruleset, issue lifecycle. The job opens an issue but never comments on it or closes it. Once the ruleset is fixed the issue stays open. A second, different drift while it's open adds nothing, so the issue shows the first night's findings. The report job closes its own issue after a pass and comments on new failures. This job's behaviour is a known asymmetry, not a defect in what the commit claims.

NIT (Wire) scripts/check_ruleset.py::required_checks, coverage of the endpoint. I traced the live shape with `gh api repos/dennys246/Maxim-Overdrive/rules/branches/main`. It returns one flat array of rules, five today, and only main-protection (27865484) carries `required_status_checks`. The live file gives "matches O102 (3 required checks)" with exit 0, which confirms the commit's measurement. A second repo or org ruleset is handled by the union, since every rule carries `ruleset_source_type`. The check doesn't see three things:
- (a) Classic branch protection. It's absent today (`branches/main/protection` returns 404), but if added it could require a macOS check unseen.
- (b) Pagination. The endpoint pages at 30 by default and `gh api` without `--paginate` reads only the first page. That's harmless at 5 rules. Adding `--paginate` without `--slurp` would emit concatenated arrays that `json.loads` refuses, so a fix shouldn't be done naively.
- (c) Only `context` is compared. A changed or dropped `integration_id`, `strict_required_status_checks_policy`, or bypass actors drift silently.

None of these is in scope for O102's wording, but B49's "Checked since" sentence could name (a) and (c) so nobody over-reads it.

NIT (Executor) commit message, "readable with the job's token". This wasn't, and couldn't be, measured on a runner: `if: github.ref == 'refs/heads/main'` skips the job on a dispatch from a branch, and the local run used the owner's `repo`-scoped token. It is very likely true, because the repo is public and the endpoint needs only metadata read, which GITHUB_TOKEN always has. Still, word it as reasoned, not observed, and name the first nightly on main as the real check. The skip on a branch dispatch is correct behaviour, but it means no pre-merge dry run exists.

Checked and fine (Executor): `status=0; false || status=$?; exit $status` under `bash -e -c` gives status=1 and exit 1, so the construct works. gh's built-in jq reads `env.TITLE`: `TITLE="a b" gh api repos/... --jq '[env.TITLE]'` printed `["a b"]`, and the full `gh issue list ... --jq 'map(select(.title == env.TITLE))[0].number // empty'` ran with rc 0 and empty output. nightly_report.py::legs filters on `nightly` and `nightly (`, so the new job in the same run can't be misread as a macOS leg.

Architecture:
- One owner per contract. The list now lives in three places: REQUIRED in the script, the names in B49's body, and O102, which names the dropped pair. test_the_list... ties all three together (REQUIRED equals the PR checks minus the macOS ones O102 names, and B49 names each), so a stale copy goes red. I find that acceptable as a test-bound restatement. Strictly, CLAUDE.md asks for one owner. The cleaner reading is that O102 owns the rule and the script owns the list, and B49 says "the list in scripts/check_ruleset.py::REQUIRED" instead of restating it. NIT.
- Job placement. Putting the job in nightly.yml is reasonable: nightly.yml already runs on a schedule, already gates on main, and already holds an issue-write token. Running it as a separate job keeps report.py's view clean.
- The test-move deferral. Leaving the older tests where they are because O101 and CLAUDE.md cite them by path is a fair reading of a deferral to "the next CI-wide test". New tests start in the new file.
- B49's "done in part". The status is honest about the fix-first half, but see the (a)/(c) wording above. O102 still says "nothing in the tree can see the ruleset (B49)". It's a record, so leave it as it is; B49 carries the update.

No BLOCKERs.
