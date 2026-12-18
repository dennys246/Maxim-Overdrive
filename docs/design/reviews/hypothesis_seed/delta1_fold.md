# Delta round 1's fold

The delta round is the last (README, the stop rule), so no reviewer reads this fold. The statuses below are the
author's, marked as such (O25). The delta found no BLOCKER, so nothing goes to the owner for a ruling.

| Finding | Author's fold | Status (author's) |
|---|---|---|
| SF1 SHOULD-FIX: "reproduces on the gate's Python (3.14)" is false; CI's merge-blocking 3.12 jobs run the gate (O188) | The docstring and O193 now say a failure reproduces on the Python minor version of the run that found it, and that the mini's gate runs 3.14 while CI runs 3.12 and 3.14. The two chemistry fuzzes merged from `main` were measured on both versions: identical examples (6,275 verbose lines, no difference), so the count is 7 of 32 | fixed |
| Det SF2, Wire W3 (reopened by SF1) | As SF1. `print_blob`'s reason now reads: fixed examples rerun on the same Python minor version don't need a blob. Whether a blob replays across versions stays unmeasured | fixed |
| N1 NIT, Exec NIT2: the scan misses `settings(parent=...)` and `settings.get_profile(...)` | Both refused, with a case each in `test_the_scan_finds_each_way_to_draw_unfixed_examples`. A settings object bound to a name and applied as a bare decorator still escapes the scan; the `_findings` docstring says so, and the collection hook checks every collected test | fixed; the bare-decorator case left |
| N2 NIT, Wire W4: the spike floor is wrong and a line is stray | Measured: `3/plan_ref/duplicate_name` is the least-reached required cause, at 10. The comment says 10 and is rewrapped | fixed |
| N3 NIT: the Det NIT3 and Exec NIT2 rows overstate | The rows stay as written, since they record what the fold claimed; the reviewer's statuses in `round1_fold.md` say where they overstate | left |
| N4 NIT: the cache test reloads the profile mid-session, so later tests in that worker lose `--hypothesis-verbosity` | Left: examples don't change, only the log's verbosity. Trigger: a measurement that reads verbose logs from a whole-suite run, which should then run that test last or alone | left |
