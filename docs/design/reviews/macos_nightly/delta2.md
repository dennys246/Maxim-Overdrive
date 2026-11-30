# macOS nightly review, Delta 2: Executor, Architecture and Wire integrity (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `182e81a` against `adc7779`. Its fold table sets delta 1's statuses (O25); its open NITs stay here (O80).

---

Fold table (statuses set by me from the tree at 182e81a)

- SF1: fixed. `scripts/nightly_report.py::report_body` now counts any leg that ran with a conclusion other than "success" as a bug. The new test `test_a_leg_cancelled_after_it_started_is_a_bug_not_a_rerun` goes red when I put back `== "failure"` (I ran it: 1 failed, 6 passed). I restored the file byte for byte, it passes again, and `git status` is clean.
- SF2: fixed. B49's `lands_with` (the record and the generated row) now waits for the owner's edit of `main-protection`. The endpoint is correct: `GET /repos/dennys246/Maxim-Overdrive/rules/branches/main` returns HTTP 200 with no token (curl, unauthenticated). Its `required_status_checks` today still lists `prepush (macos-latest, 3.12/3.14)`, so a check landing now really would go red. The reason the record gives is accurate.
- SF3: fixed. The report job has `actions: read`. `PERMISSIONS` in `tests/test_client_project.py` compares each job's permission map exactly, so dropping it goes red. That matches the commit's claim; I didn't rerun that mutation. On scope: `gh run view --json jobs` reads the run and its jobs under `/actions/runs/{id}`, and both need only `actions: read`. Once a `permissions:` block is present, any scope it leaves out is `none`. The repo is public today (`private: false`), so the scope is right and enough.
- NIT 1: half fixed, half open. The test name is fixed. The second half, that the `case` check only looks for labels and not what each one runs, is untouched. I'm leaving it open: nothing in the commit defers or rejects it.
- NIT 2: open. `main()` still does a bare `["jobs"]`, and `legs`, `describe` and `decide` still do bare `["name"]`/`["conclusion"]`/`["title"]`. The commit doesn't mention NIT 2. If the author meant to reject it, they have to say so and give a reason.

New findings in this fold

No blocker, no should-fix.

On the `!= "success"` rule:
- `skipped`: can't happen. The `nightly` job has no `if:` and no `needs:`.
- `neutral`: GitHub Actions jobs never end with it.
- `timed_out`: if the jobs API returns it rather than `cancelled`, it is still "not success" and correctly a bug.
- An empty or null conclusion can't happen, because `report` waits on the job with `needs: nightly`.
- The fallback advice, "Every leg that ran passed; the rest were never placed", is always true when it prints. It only prints when no leg broke and not all succeeded, which means at least one leg has no steps.

- NIT A: `scripts/nightly_report.py::describe`, a wording problem that predates this fold, though the fold's docstring leans on it now. A leg cancelled while still queued (someone cancels the run by hand) also has no steps. It gets reported as "never placed (GitHub found no runner)", which names the wrong cause. The advice to rerun is still right. Fix (unverified): change the text to "never started: rerun it".
- NIT B: B49's `lands_with` puts the drift check inside the nightly's report job. That job's one job is managing the issue (`scripts/nightly_report.py` docstring: "the workflow only carries it out"). A ruleset check would be a second reason for the job to change, and a drift failure would show up as a red nightly that has nothing to do with macOS. Fix (unverified): change the wording to "a scheduled job (the nightly may host it as its own job)".

Checks I ran: one mutation of the rule (red, restored), the nightly and permissions tests (7 passed), and live reads of the rules endpoint (with and without a token) and of the repo's `private` flag.
