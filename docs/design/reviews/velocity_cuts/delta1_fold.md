# Velocity cuts, delta 1: the author's folds

Rounds stop after one delta, so these folds are the author's and unreviewed; CI and the gate on the pushed head are the
only checks they get before the owner reads them.

| Delta finding | Author's fold (unreviewed) |
|---|---|
| NIT 1: diff coverage's threshold and failure unasserted | The whole-gate test asserts the full diff-cover line (`--compare-branch=main --fail-under=95`); `test_a_diff_coverage_failure_fails_the_gate` makes the fake fail diff_cover and checks the gate got there and failed; `{calls}` quoted. Red on `|| true` (1 failed) and on dropping `--fail-under=95` (3 failed). A first version matched `diff_cover` in the gate's tools check and passed for the wrong reason; it now matches `diff_cover.diff_cover_tool` |
| NIT 2: the version scan misses aliases, `getattr`, feature detection | `_branches_on_the_python` tracks aliases, `getattr`/`hasattr` on them and `except ImportError`/`ModuleNotFoundError`; `bridge.py` is a named site. Red on each of the three escaped spellings |
| NIT 3: the version query fails silently; a restated reason | `|| die "could not read the version of '$PY'"`; the comment cites O188 |
| NIT 4: O188's title too general; `NUMERICAL_STACK` restates `BIT_ENTRIES` | The title names the pull-request and nightly 3.12 jobs; `NUMERICAL_STACK` is `BIT_ENTRIES` filtered by the 3.12 lock's pins, asserted to be numpy and scipy today |
